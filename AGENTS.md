# Instrucciones para agentes (Nemotron, Claude, etc.)

Este proyecto decompila **Persona 3 Portable** (PSP, MIPS Allegrex) a C que, compilado con el
compilador original, reproduce el binario. Léelo entero antes de tocar nada, y luego
`docs/WORKFLOW.md`.

## La regla que importa

**Una función cuenta solo si es código C en un `.c` y `tools/p3p.py check <fn>` dice `COINCIDE`.**

Copiar el desensamblado a un `.s`, usar `asm()`/`__asm__`, `.word`, `.incbin` o incluir
ensamblador "coincide" siempre, pero no decompila nada. La herramienta lo rechaza
(`RECHAZADO`) y esas funciones **no cuentan**. No intentes esquivarlo. Si una función no se
deja decompilar, no la fuerces: déjala en `DIFF` y documenta por qué.

## Prohibido sin permiso explícito de una persona

- Modificar `tools/p3p.py`, `tests/`, `R_MASKS` o la lógica de comparación.
- Cambiar `[toolchain]` de `config.toml` para que algo coincida. Si pruebas flags, dilo y
  deja constancia de qué flags dieron qué resultado.
- Subir `EBOOT.BIN`, ISOs, assets o cualquier parte del juego (ver `.gitignore`).
- Marcar el compilador como "validado" por una sola función ni por ensamblar a mano.

## Cómo ejecutar

Los comandos van dentro del contenedor con pspdev:

```
docker run --rm -v /workspaces/p3p_deco:/workspace pspdev-python \
  python3 /workspace/tools/p3p.py <info|asm|check|status> [args]
```

- `asm <fn|0xADDR> [--size N]` desensambla el original.
- `check <fn>` compila `src/*.c` y compara contra el EBOOT.
- `status` resume todas. El número que vale es el de "(C compilado)".

## Flujo por función

1. Registra la función en `config/symbols.txt`: nombre, dirección, tamaño, archivo `.c`.
   - El tamaño llega hasta el `jr ra` **y su delay slot** inclusive. Si cuentas de menos, la
     última instrucción no se compara; si cuentas de más, te llevas código de la siguiente
     función.
   - Mira la función anterior: si no termina en `jr ra` ni en un salto, esta es su
     continuación y los límites están mal.
2. `asm` → escribe el C → `check`.
3. Si hay diferencias, léelas. Una sola palabra distinta en un `beq`/`bne` suele ser una
   instrucción en el lado equivocado del `if`; un tamaño distinto suele ser un `nop` de
   delay slot o un `move` de más.
4. Cuando diga `COINCIDE`, haz commit (uno por función o lote pequeño).

## Compilador y flags

- Los flags tienen que existir para MIPS. Antes de añadir uno: `psp-gcc --help=target`.
  Flags de x86 (por ejemplo `-mpreferred-stack-boundary`) no sirven aquí.
- El compilador se confirma cuando **varias funciones distintas** coinciden con los mismos
  flags, no con una.
- Empieza por funciones hoja pequeñas (5-15 instrucciones). Los stubs de import
  (`jr ra` + `syscall`) son casi triviales: no demuestran nada sobre el compilador.

## Estilo

- Nombres `sub_XXXXXXXX` hasta que entiendas la función. No inventes nombres ni
  comportamiento: si algo no está claro, escríbelo en `NOTES.md`.
- Tipos y structs compartidos van en `include/`.
- Código sin `asm`, sin trucos de registros (`register ... asm("v1")` también se rechaza). Si
  una función parece necesitar algo así, para y pregunta.

## Cómo informar

Al terminar, reporta solo lo que `status` muestre como `OK` con archivos `.c`. Incluye también
lo que **no** coincide y lo que está rechazado. Sin resúmenes optimistas: una tabla honesta
(función, archivo `.c`, estado según `check`) vale más que un "12/12".

Si te atascas, para y deja escrito en `NOTES.md` qué probaste. No conviertas el problema en
ensamblador.
