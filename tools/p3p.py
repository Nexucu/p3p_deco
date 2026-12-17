#!/usr/bin/env python3
"""p3p.py - herramienta de apoyo para la decompilación de Persona 3 Portable (PSP).

Subcomandos:
  info              Verifica el EBOOT (desencriptado, hash) y lista sus segmentos.
  asm <fn|0xADDR>   Desensambla una función del original (usa psp-objdump).
  check <fn>        Compila src/<archivo>.c y compara la función contra el original.
  status            Ejecuta check sobre todas las funciones de config/symbols.txt.

Las direcciones son las del propio ELF (p_vaddr), no las de ejecución en PPSSPP.
"""
import argparse
import hashlib
import re
import shlex
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Tipos de relocación MIPS -> bits de la instrucción que NO se comparan
# (el linker los rellena, así que difieren entre el .o y el binario final).
R_MASKS = {
    2: 0xFFFFFFFF,   # R_MIPS_32
    4: 0x03FFFFFF,   # R_MIPS_26 (jal/j)
    5: 0x0000FFFF,   # R_MIPS_HI16
    6: 0x0000FFFF,   # R_MIPS_LO16
    7: 0x0000FFFF,   # R_MIPS_GPREL16
    9: 0x0000FFFF,   # R_MIPS_GOT16
    10: 0x0000FFFF,  # R_MIPS_PC16
    11: 0x0000FFFF,  # R_MIPS_CALL16
}


# ----------------------------------------------------------------- config
def load_config():
    try:
        import tomllib
    except ImportError:  # Python < 3.11
        import tomli as tomllib
    return tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))


def parse_symbols(path):
    syms = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 3:
            raise SystemExit(f"{path}:{n}: formato: nombre direccion tamaño [archivo.c]")
        syms.append({
            "name": parts[0],
            "addr": int(parts[1], 0),
            "size": int(parts[2], 0),
            "src": parts[3] if len(parts) > 3 else None,
        })
    return syms


# ------------------------------------------------------------------ eboot
def load_eboot(path):
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"No existe {p}. Copia tu EBOOT.BIN desencriptado ahí.")
    data = p.read_bytes()
    if data[:4] == b"~PSP":
        raise SystemExit("El EBOOT sigue encriptado (magic ~PSP). Vuélcalo desencriptado desde PPSSPP.")
    if data[:4] != b"\x7fELF":
        raise SystemExit("No parece un ELF/PRX válido.")
    return data


def read_segments(data):
    e_phoff, = struct.unpack_from("<I", data, 0x1C)
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x2A)
    segs = []
    for i in range(e_phnum):
        (p_type, p_offset, p_vaddr, _paddr,
         p_filesz, p_memsz, p_flags, _align) = struct.unpack_from("<8I", data, e_phoff + i * e_phentsize)
        if p_type == 1:  # PT_LOAD
            segs.append({"offset": p_offset, "vaddr": p_vaddr, "filesz": p_filesz,
                         "memsz": p_memsz, "flags": p_flags})
    return segs


def read_original(data, segs, vaddr, size):
    for s in segs:
        if s["vaddr"] <= vaddr and vaddr + size <= s["vaddr"] + s["filesz"]:
            off = s["offset"] + (vaddr - s["vaddr"])
            return data[off:off + size]
    raise SystemExit(f"La dirección 0x{vaddr:X} (+{size}) no está en ningún segmento del ELF.")


# ---------------------------------------------------------------- compare
def compare(orig, mine, relocs):
    """Compara dos funciones ignorando los campos que cubren relocaciones.

    relocs: lista de (offset_en_bytes_dentro_de_la_función, tipo_de_relocación).
    Devuelve (coincide, [líneas de reporte]).
    """
    if len(orig) != len(mine):
        return False, [f"tamaño distinto: original {len(orig)} bytes, tuyo {len(mine)} bytes"]
    if len(orig) % 4:
        return False, ["el tamaño no es múltiplo de 4"]
    n = len(orig) // 4
    masks = [0xFFFFFFFF] * n
    notes = []
    for off, typ in relocs:
        i = off // 4
        if not 0 <= i < n:
            continue
        m = R_MASKS.get(typ)
        if m is None:
            notes.append(f"aviso: relocación tipo {typ} desconocida en +0x{off:X}; se ignora la palabra completa")
            m = 0xFFFFFFFF
        masks[i] &= ~m & 0xFFFFFFFF
    diffs = []
    for i in range(n):
        a, = struct.unpack_from("<I", orig, i * 4)
        b, = struct.unpack_from("<I", mine, i * 4)
        if (a & masks[i]) != (b & masks[i]):
            diffs.append(f"  +0x{i*4:04X}: original {a:08X}  tuyo {b:08X}")
    return (not diffs), notes + diffs


def extract_function(obj_path, name):
    from elftools.elf.elffile import ELFFile
    with open(obj_path, "rb") as f:
        elf = ELFFile(f)
        symtab = elf.get_section_by_name(".symtab")
        sym = None
        for s in symtab.iter_symbols():
            if s.name == name and s["st_info"]["type"] == "STT_FUNC":
                sym = s
                break
        if sym is None:
            raise SystemExit(f"La función '{name}' no aparece (como STT_FUNC) en {obj_path}.")
        sec = elf.get_section(sym["st_shndx"])
        start, size = sym["st_value"], sym["st_size"]
        data = sec.data()[start:start + size]
        relocs = []
        for rname in (".rel" + sec.name, ".rela" + sec.name):
            rs = elf.get_section_by_name(rname)
            if rs is None:
                continue
            for r in rs.iter_relocations():
                off = r["r_offset"]
                if start <= off < start + size:
                    relocs.append((off - start, r["r_info_type"]))
    return data, relocs


# --------------------------------------------------------------- anti-trampa
# Una decompilación solo cuenta si es C compilado. Copiar el desensamblado a un
# .s (o meterlo en un asm() de un .c) "coincide" siempre, pero no decompila nada.
REJECTED = "rechazado"
_ASM_KEYWORD = re.compile(r"\b(__asm__|__asm|asm)\b")
_ASM_INCLUDE = re.compile(r'#\s*include\s*[<"][^>"]*\.(?:s|S|inc|bin|asm)[>"]')


_COMMENT_OR_STRING = re.compile(
    r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)


def _strip_comments_and_strings(text, keep_strings=False):
    """Quita comentarios (y, si no se pide lo contrario, cadenas) para evitar falsos positivos."""
    def repl(m):
        s = m.group(0)
        if keep_strings and s[0] in "\"'":
            return s
        return "\n" * s.count("\n") + " "
    return _COMMENT_OR_STRING.sub(repl, text)


def source_violations(path):
    """Devuelve la lista de motivos por los que `path` no cuenta como C decompilado."""
    path = Path(path)
    problems = []
    if path.suffix != ".c":
        problems.append(f"{path.name}: solo se aceptan archivos .c (no {path.suffix or 'sin extensión'})")
        return problems
    if not path.exists():
        return [f"No existe {path}"]
    raw = path.read_text(encoding="utf-8", errors="replace")
    clean = _strip_comments_and_strings(raw)
    with_strings = _strip_comments_and_strings(raw, keep_strings=True)
    m = _ASM_KEYWORD.search(clean)
    if m:
        line = clean.count("\n", 0, m.start()) + 1
        problems.append(f"{path.name}:{line}: ensamblador en línea ('{m.group(1)}')")
    m = _ASM_INCLUDE.search(with_strings)
    if m:
        line = with_strings.count("\n", 0, m.start()) + 1
        problems.append(f"{path.name}:{line}: #include de un archivo de ensamblador o binario")
    return problems


def compile_source(cfg, src):
    tc = cfg["toolchain"]
    out_dir = ROOT / "build"
    out_dir.mkdir(exist_ok=True)
    src_path = ROOT / src
    if not src_path.exists():
        raise SystemExit(f"No existe {src_path}")
    out = out_dir / (src_path.stem + ".o")
    cmd = [tc["prefix"] + "gcc", *shlex.split(tc["cflags"]),
           "-I", str(ROOT / "include"), "-c", str(src_path), "-o", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("Error de compilación:\n" + r.stderr)
    return out


def check_symbol(cfg, data, segs, sym):
    if not sym["src"]:
        return None, ["sin archivo fuente asignado"]
    problems = source_violations(ROOT / sym["src"])
    if problems:
        return REJECTED, ["no cuenta como decompilación:"] + ["  " + p for p in problems]
    obj = compile_source(cfg, sym["src"])
    mine, relocs = extract_function(obj, sym["name"])
    orig = read_original(data, segs, sym["addr"], sym["size"])
    return compare(orig, mine, relocs)


# --------------------------------------------------------------- comandos
def find_symbol(syms, key):
    for s in syms:
        if s["name"] == key:
            return s
    try:
        addr = int(key, 0)
    except ValueError:
        raise SystemExit(f"No encuentro '{key}' en config/symbols.txt")
    for s in syms:
        if s["addr"] == addr:
            return s
    return {"name": f"sub_{addr:08X}", "addr": addr, "size": 0, "src": None}


def cmd_info(cfg, _args):
    data = load_eboot(ROOT / cfg["rom"]["eboot"])
    sha1 = hashlib.sha1(data).hexdigest()
    print(f"EBOOT: {cfg['rom']['eboot']}  ({len(data)} bytes)")
    print(f"SHA-1: {sha1}")
    expected = cfg["rom"].get("sha1", "").strip().lower()
    if expected:
        print("Hash esperado:", "OK" if expected == sha1 else f"NO COINCIDE (esperado {expected})")
    else:
        print("Aún no hay hash en config.toml: copia el de arriba en [rom].sha1")
    for i, s in enumerate(read_segments(data)):
        print(f"segmento {i}: vaddr=0x{s['vaddr']:08X} offset=0x{s['offset']:X} "
              f"filesz=0x{s['filesz']:X} memsz=0x{s['memsz']:X} flags={s['flags']}")


def cmd_asm(cfg, args):
    data = load_eboot(ROOT / cfg["rom"]["eboot"])
    segs = read_segments(data)
    syms = parse_symbols(ROOT / cfg["rom"]["symbols"])
    sym = find_symbol(syms, args.target)
    size = args.size or sym["size"]
    if not size:
        raise SystemExit("Indica el tamaño con --size (la dirección no está en symbols.txt).")
    code = read_original(data, segs, sym["addr"], size)
    tc = cfg["toolchain"]
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    cmd = [tc["prefix"] + "objdump", "-D", "-b", "binary", "-m", tc["objdump_arch"], "-EL",
           f"--adjust-vma=0x{sym['addr']:X}", tmp_path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("objdump falló; revisa [toolchain].objdump_arch en config.toml "
                         f"(prueba `{tc['prefix']}objdump -i` para ver las arquitecturas).")
    print(f"# {sym['name']} @ 0x{sym['addr']:08X}, {size} bytes")
    print(r.stdout)


def cmd_check(cfg, args):
    data = load_eboot(ROOT / cfg["rom"]["eboot"])
    segs = read_segments(data)
    syms = parse_symbols(ROOT / cfg["rom"]["symbols"])
    sym = find_symbol(syms, args.name)
    ok, lines = check_symbol(cfg, data, segs, sym)
    label = "COINCIDE" if ok is True else ("RECHAZADO" if ok == REJECTED else "DIFERENCIAS")
    print(f"{sym['name']}: {label}")
    for ln in lines:
        print(ln)
    return 0 if ok is True else 1


def cmd_status(cfg, _args):
    data = load_eboot(ROOT / cfg["rom"]["eboot"])
    segs = read_segments(data)
    syms = parse_symbols(ROOT / cfg["rom"]["symbols"])
    done = total = rejected = 0
    for sym in syms:
        total += 1
        if not sym["src"]:
            print(f"  --      {sym['name']}")
            continue
        try:
            ok, lines = check_symbol(cfg, data, segs, sym)
        except SystemExit as e:
            print(f"  ERROR   {sym['name']}: {str(e).splitlines()[0]}")
            continue
        if ok == REJECTED:
            rejected += 1
            print(f"  RECHAZ  {sym['name']}: {lines[1].strip() if len(lines) > 1 else ''}")
            continue
        done += ok is True
        print(f"  {'OK   ' if ok is True else 'DIFF '}   {sym['name']}")
    print(f"\n{done}/{total} funciones coinciden (C compilado)")
    if rejected:
        print(f"{rejected} rechazadas por no ser C puro (ensamblador); no cuentan")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("info")
    p = sub.add_parser("asm")
    p.add_argument("target")
    p.add_argument("--size", type=lambda x: int(x, 0))
    p = sub.add_parser("check")
    p.add_argument("name")
    sub.add_parser("status")
    args = ap.parse_args()
    cfg = load_config()
    fn = {"info": cmd_info, "asm": cmd_asm, "check": cmd_check, "status": cmd_status}[args.cmd]
    sys.exit(fn(cfg, args) or 0)


if __name__ == "__main__":
    main()
