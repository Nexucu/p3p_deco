#!/usr/bin/env python3
"""imports.py - lista los imports (libstub) de un PRX de PSP desencriptado.

Uso:
  python3 tools/imports.py baserom/EBOOT.BIN
  python3 tools/imports.py baserom/EBOOT.BIN --nids nids.txt --csv docs/imports.csv

Para cada librería importada muestra sus NIDs y la dirección del stub que el
juego llama (relativa al módulo y, entre paréntesis, la de ejecución).
--nids es un archivo opcional con líneas "NID nombre" (NID en hex, '#' comenta)
para traducir los NIDs a nombres de función.
"""
import argparse
import struct
import sys
from pathlib import Path

SHT_PRXRELOC = 0x700000A0
R_MIPS_32 = 2


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def cstr(b, o):
    end = b.index(b"\0", o)
    return bytes(b[o:end]).decode("ascii", "replace")


def load_image(d):
    """Mapea los segmentos PT_LOAD y aplica las relocalizaciones R_MIPS_32."""
    if d[:4] != b"\x7fELF":
        raise SystemExit("No es un ELF (¿sigue encriptado?).")
    phoff = u32(d, 0x1C)
    phentsize, phnum = struct.unpack_from("<HH", d, 0x2A)
    phdrs = []
    for i in range(phnum):
        t, off, vaddr, paddr, filesz, memsz = struct.unpack_from("<6I", d, phoff + i * phentsize)
        phdrs.append(dict(type=t, off=off, vaddr=vaddr, paddr=paddr, filesz=filesz, memsz=memsz))
    segs = [p for p in phdrs if p["type"] == 1]
    if not segs:
        raise SystemExit("No hay segmentos PT_LOAD.")
    img = bytearray(max(s["vaddr"] + s["memsz"] for s in segs))
    for s in segs:
        img[s["vaddr"]:s["vaddr"] + s["filesz"]] = d[s["off"]:s["off"] + s["filesz"]]

    shoff = u32(d, 0x20)
    shentsize, shnum = struct.unpack_from("<HH", d, 0x2E)
    nrel = 0
    for i in range(shnum):
        o = shoff + i * shentsize
        if u32(d, o + 4) != SHT_PRXRELOC:
            continue
        sh_off, sh_size = u32(d, o + 0x10), u32(d, o + 0x14)
        for r in range(sh_off, sh_off + sh_size, 8):
            r_off, r_info = u32(d, r), u32(d, r + 4)
            if (r_info & 0xFF) != R_MIPS_32:
                continue
            oseg, vseg = (r_info >> 8) & 0xFF, (r_info >> 16) & 0xFF
            addr = segs[oseg]["vaddr"] + r_off
            struct.pack_into("<I", img, addr, (u32(img, addr) + segs[vseg]["vaddr"]) & 0xFFFFFFFF)
            nrel += 1
    if nrel == 0:
        print("AVISO: no se aplicó ninguna relocalización R_MIPS_32; "
              "los punteros pueden salir mal.", file=sys.stderr)
    return d, img, phdrs, segs


def module_info(d, img, phdrs, segs):
    mi_file = phdrs[0]["paddr"] & 0x7FFFFFFF
    seg = next((s for s in segs if s["off"] <= mi_file < s["off"] + s["filesz"]), None)
    if seg is None:
        raise SystemExit("No encuentro sceModuleInfo dentro de ningún segmento.")
    mi = mi_file - seg["off"] + seg["vaddr"]
    return dict(name=cstr(img, mi + 4), gp=u32(img, mi + 0x20),
                stub_top=u32(img, mi + 0x2C), stub_end=u32(img, mi + 0x30))


def parse_imports(img, stub_top, stub_end):
    libs, pos = [], stub_top
    while pos + 20 <= stub_end:
        name_ptr = u32(img, pos)
        version, attr = u16(img, pos + 4), u16(img, pos + 6)
        ent_len, var_count, func_count = img[pos + 8], img[pos + 9], u16(img, pos + 10)
        nids, funcs = u32(img, pos + 12), u32(img, pos + 16)
        funcs_list = [(u32(img, nids + 4 * i), funcs + 8 * i) for i in range(func_count)]
        libs.append(dict(name=cstr(img, name_ptr) if name_ptr else "?", version=version,
                         attr=attr, var_count=var_count, funcs=funcs_list))
        pos += max(ent_len * 4, 20)
    return libs


def load_nids(path):
    names = {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.split("#", 1)[0].strip()
        parts = line.split(None, 1)
        if len(parts) == 2:
            try:
                names[int(parts[0], 16)] = parts[1].strip()
            except ValueError:
                pass
    return names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eboot")
    ap.add_argument("--base", type=lambda x: int(x, 0), default=0x08804000,
                    help="base de carga para mostrar direcciones de ejecución (def. 0x08804000)")
    ap.add_argument("--nids", help="archivo 'NID nombre' para resolver nombres")
    ap.add_argument("--csv", help="escribe también un CSV: libreria,nid,nombre,stub,stub_runtime")
    args = ap.parse_args()

    d, img, phdrs, segs = load_image(Path(args.eboot).read_bytes())
    info = module_info(d, img, phdrs, segs)
    libs = parse_imports(img, info["stub_top"], info["stub_end"])
    names = load_nids(args.nids) if args.nids else {}

    print(f"# módulo '{info['name']}'  stubs 0x{info['stub_top']:X}-0x{info['stub_end']:X}  "
          f"{len(libs)} librerías, {sum(len(l['funcs']) for l in libs)} funciones importadas")
    rows = []
    for lib in libs:
        print(f"\n== {lib['name']} v{lib['version'] >> 8}.{lib['version'] & 0xFF} "
              f"({len(lib['funcs'])} funciones, {lib['var_count']} variables) ==")
        for nid, stub in lib["funcs"]:
            name = names.get(nid, "")
            print(f"  0x{nid:08X}  stub=0x{stub:08X} (0x{args.base + stub:08X})  {name}")
            rows.append((lib["name"], nid, name, stub, args.base + stub))
    if args.csv:
        with open(args.csv, "w", encoding="utf-8") as f:
            f.write("libreria,nid,nombre,stub,stub_runtime\n")
            for lib, nid, name, stub, rt in rows:
                f.write(f"{lib},0x{nid:08X},{name},0x{stub:08X},0x{rt:08X}\n")
        print(f"\nCSV escrito en {args.csv}")


if __name__ == "__main__":
    main()
