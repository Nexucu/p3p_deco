#!/usr/bin/env python3
"""make_nids.py - convierte los XML de PSPLibDoc en un archivo "NID nombre".

Uso:
  git clone --depth 1 https://github.com/artart78/PSPLibDoc /tmp/PSPLibDoc
  python3 tools/make_nids.py /tmp/PSPLibDoc --out nids.txt
  python3 tools/imports.py baserom/EBOOT.BIN --nids nids.txt --csv docs/imports.csv

Recorre todos los .xml bajo el directorio dado (carpetas en orden alfabético; los
firmwares más nuevos pisan a los viejos) y busca elementos FUNCTION con hijos
NID y NAME. Descarta nombres vacíos o genéricos del tipo "algo_1A2B3C4D".
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

GENERIC = re.compile(r"^.*_[0-9A-Fa-f]{8}$")


def text(el, tag):
    for child in el:
        if child.tag.upper() == tag:
            return (child.text or "").strip()
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="carpeta del repo PSPLibDoc (o la de un firmware)")
    ap.add_argument("--out", default="nids.txt")
    args = ap.parse_args()

    files = sorted(Path(args.root).rglob("*.xml"))
    if not files:
        raise SystemExit("No encontré ningún .xml bajo esa carpeta.")
    names, nfunc, nbad = {}, 0, 0
    for f in files:
        try:
            tree = ET.parse(f)
        except ET.ParseError:
            nbad += 1
            continue
        for el in tree.iter():
            if el.tag.upper() != "FUNCTION":
                continue
            nfunc += 1
            nid, name = text(el, "NID"), text(el, "NAME")
            if not nid or not name or GENERIC.match(name):
                continue
            try:
                names[int(nid, 16)] = name
            except ValueError:
                pass
    if not nfunc:
        raise SystemExit("Hay XML pero ningún elemento FUNCTION con NID/NAME: "
                         "el esquema es distinto; revisa un archivo a mano.")
    with open(args.out, "w", encoding="utf-8") as out:
        for nid in sorted(names):
            out.write(f"0x{nid:08X} {names[nid]}\n")
    print(f"{len(files)} XML ({nbad} ilegibles), {nfunc} funciones vistas, "
          f"{len(names)} NIDs con nombre -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
