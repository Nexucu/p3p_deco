# P3P decomp

Esqueleto para decompilar **Persona 3 Portable** (PSP) a C que, compilado con el compilador original, reproduzca el binario byte a byte.

> Este repo **no** incluye el juego ni sus assets. Cada persona aporta su propio `EBOOT.BIN` desencriptado en `baserom/`.

## Qué hay

| Ruta | Para qué |
|---|---|
| `config.toml` | Rutas, hash del EBOOT, flags del compilador (hay hipótesis por confirmar) |
| `config/symbols.txt` | Lista de funciones: nombre, dirección, tamaño, archivo fuente |
| `tools/p3p.py` | `info`, `asm`, `check`, `status` |
| `src/` | Tu código C, un archivo por unidad |
| `include/` | Cabeceras compartidas |
| `docs/WORKFLOW.md` | Cómo identificar el compilador y el bucle con IA |
| `tests/` | Pruebas de la lógica de comparación |
| `.devcontainer/` | Entorno Codespaces (Ubuntu + Python); el toolchain pspdev va en su Docker aparte |

## Puesta en marcha (Codespaces)

1. Abre el repo en un Codespace (Ubuntu 24.04 con Python). El toolchain pspdev **no** viene incluido: ejecútalo por separado con la imagen `ghcr.io/pspdev/pspdev` y úsalo para `asm`, `check` y `status`.
2. Vuelca el `EBOOT.BIN` **desencriptado** desde PPSSPP y cópialo a `baserom/EBOOT.BIN`.
3. `python3 tools/p3p.py info` → copia el SHA-1 a `config.toml`.
4. Sigue `docs/WORKFLOW.md`.

## Comandos

```
python3 tools/p3p.py info                 # segmentos y hash
python3 tools/p3p.py asm sub_00001234     # ensamblador de una función
python3 tools/p3p.py asm 0x1234 --size 0x40
python3 tools/p3p.py check sub_00001234   # compila src/*.c y compara
python3 tools/p3p.py status               # cuántas coinciden
python3 tests/test_p3p.py                 # pruebas
```

## Cómo funciona la comparación

`check` compila el `.c` con `psp-gcc`, extrae los bytes de la función del `.o` y los compara con los del EBOOT. Los campos que el linker rellena (destinos de `jal`, mitades `%hi/%lo` de direcciones) se **enmascaran** usando las relocaciones del `.o`, porque ahí siempre difieren. El resto debe ser idéntico.

## Limitaciones conocidas

- **No está probado contra un EBOOT real ni contra `psp-gcc`.** La lógica de comparación sí tiene pruebas con datos sintéticos. Es probable que haya que retocar `objdump_arch` y los `cflags`.
- Saltos a otras funciones `static` del mismo archivo no generan relocación y pueden aparecer como diferencias falsas; compara con la función declarada no-`static` mientras tanto.
- Las instrucciones VFPU solo se leen bien con el `psp-objdump` de pspdev.
- Si el EBOOT trae varios módulos PRX o overlays, cada uno necesitará su propio `eboot`/`symbols`.
