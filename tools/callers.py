#!/usr/bin/env python3
"""callers.py - quién llama a cada función importada (stub) en un PRX de PSP.

Uso:
  python3 tools/callers.py baserom/EBOOT.BIN --nids nids.txt
  python3 tools/callers.py baserom/EBOOT.BIN --nids nids.txt --small 0x40
  python3 tools/callers.py baserom/EBOOT.BIN --nids nids.txt --csv docs/callers.csv

Busca instrucciones `jal`/`j` cuyo destino es un stub de import y las agrupa por
la función del juego que las contiene.

Los límites de función son una HEURÍSTICA (destinos de `jal` + prólogos
`addiu sp,sp,-N`), así que inicio y tamaño son aproximados; las direcciones de
las llamadas sí son exactas. Requiere tools/imports.py en la misma carpeta.
"""
import argparse
import bisect
import struct
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from imports import load_image, load_nids, module_info, parse_imports, u16, u32  # noqa: E402

OP_J, OP_JAL = 2, 3


def text_range(d, segs):
    """(lo, hi) de la sección .text si existe; si no, todo el segmento 0."""
    try:
        shoff = u32(d, 0x20)
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", d, 0x2E)
        strtab_off = u32(d, shoff + shstrndx * shentsize + 0x10)
        for i in range(shnum):
            o = shoff + i * shentsize
            name_off = u32(d, o)
            end = d.index(b"\0", strtab_off + name_off)
            if d[strtab_off + name_off:end] == b".text":
                addr, size = u32(d, o + 0x0C), u32(d, o + 0x14)
                if size:
                    return addr, addr + size
    except (struct.error, ValueError, IndexError):
        pass
    s = segs[0]
    return s["vaddr"], s["vaddr"] + s["filesz"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eboot")
    ap.add_argument("--nids", help="archivo 'NID nombre' (ver make_nids.py)")
    ap.add_argument("--max-callers", type=int, default=6, help="funciones a listar por import (def. 6)")
    ap.add_argument("--small", type=lambda x: int(x, 0), metavar="BYTES",
                    help="lista las funciones de hasta BYTES que llaman a algún import, "
                         "con líneas listas para config/symbols.txt")
    ap.add_argument("--csv", help="escribe un CSV: funcion,tamano,import,libreria,llamada")
    args = ap.parse_args()

    d, img, phdrs, segs = load_image(Path(args.eboot).read_bytes())
    info = module_info(d, img, phdrs, segs)
    libs = parse_imports(img, info["stub_top"], info["stub_end"])
    names = load_nids(args.nids) if args.nids else {}

    stubs = {}
    for lib in libs:
        for nid, addr in lib["funcs"]:
            stubs[addr] = (lib["name"], names.get(nid) or f"nid_{nid:08X}")

    lo, hi = text_range(d, segs)
    starts, calls = set(), []          # calls: (sitio, destino_stub)
    for a in range(lo, hi - 3, 4):
        w = u32(img, a)
        op = w >> 26
        if op in (OP_J, OP_JAL):
            tgt = (w & 0x03FFFFFF) << 2
            if tgt in stubs:
                calls.append((a, tgt))
            elif op == OP_JAL and lo <= tgt < hi:
                starts.add(tgt)
        elif (w >> 16) == 0x27BD and (w & 0x8000):      # addiu sp, sp, -N
            starts.add(a)
    starts.add(lo)
    order = sorted(starts)

    def func_of(addr):
        i = bisect.bisect_right(order, addr) - 1
        start = order[i]
        end = order[i + 1] if i + 1 < len(order) else hi
        return start, end - start

    by_func = defaultdict(list)        # inicio -> [(sitio, stub)]
    by_stub = defaultdict(lambda: defaultdict(int))
    size_of = {}
    for site, stub in calls:
        f, sz = func_of(site)
        by_func[f].append((site, stub))
        by_stub[stub][f] += 1
        size_of[f] = sz

    print(f"# {len(calls)} llamadas a {len(by_stub)} imports desde ~{len(by_func)} funciones "
          f"(.text 0x{lo:X}-0x{hi:X}, límites de función aproximados)")

    if args.small is not None:
        print(f"\n# Funciones de <= 0x{args.small:X} bytes que llaman a imports (más pequeñas primero)")
        print("# nombre  dirección  tamaño   <- pegar en config/symbols.txt")
        small = sorted((f for f in by_func if size_of[f] <= args.small), key=lambda f: (size_of[f], f))
        for f in small:
            used = sorted({stubs[s][1] for _, s in by_func[f]})
            print(f"sub_{f:08X}  0x{f:X}  0x{size_of[f]:X}   # {', '.join(used)}")
        print(f"\n# {len(small)} funciones")
    else:
        for lib in libs:
            print(f"\n== {lib['name']} ==")
            for nid, addr in lib["funcs"]:
                callers = by_stub.get(addr, {})
                total = sum(callers.values())
                label = names.get(nid) or f"nid_{nid:08X}"
                if not total:
                    print(f"  {label}: sin llamadas directas")
                    continue
                top = sorted(callers.items(), key=lambda kv: (-kv[1], kv[0]))[:args.max_callers]
                lst = ", ".join(f"0x{f:X}" + (f"(x{n})" if n > 1 else "") for f, n in top)
                more = f" +{len(callers) - len(top)} más" if len(callers) > len(top) else ""
                print(f"  {label}: {total} llamadas, {len(callers)} funciones -> {lst}{more}")

    if args.csv:
        with open(args.csv, "w", encoding="utf-8") as f:
            f.write("funcion,tamano,import,libreria,llamada\n")
            for fn in sorted(by_func):
                for site, stub in by_func[fn]:
                    lib, name = stubs[stub]
                    f.write(f"0x{fn:X},0x{size_of[fn]:X},{name},{lib},0x{site:X}\n")
        print(f"\nCSV escrito en {args.csv}", file=sys.stderr)


if __name__ == "__main__":
    main()
