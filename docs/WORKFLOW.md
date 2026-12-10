# Flujo de trabajo

## 1. Identificar el compilador (lo más importante)

Sin el compilador y los flags correctos no habrá coincidencias byte a byte.

1. Elige 5-10 funciones **hoja** pequeñas (sin llamadas), idealmente de libc/SDK (`strlen`, `memcpy`, matemáticas simples), porque se parecen a código fuente conocido.
2. Ensámblalas con `python3 tools/p3p.py asm <dirección> --size <bytes>`.
3. Escribe el C equivalente y prueba combinaciones de flags en `config.toml`:
   - nivel de optimización: `-O1`, `-O2`, `-Os`
   - `-G0` / `-G8` (acceso GP)
   - `-fno-pic`, `-mno-explicit-relocs`, `-fno-delayed-branch` (según lo que veas en el prólogo/epílogo y los saltos)
4. Revisa señales en el ensamblador: uso de `$gp`, rellenado de delay slots, cómo se arma el prólogo (`addiu $sp`) y cómo se ordenan las cargas/stores.
5. Cuando varias funciones distintas coincidan con el mismo juego de flags, ese es tu compilador. Anota la versión de `psp-gcc` y los flags en `config.toml`.

Si ninguna combinación coincide con ninguna función, prueba otra versión de GCC antes de seguir. Es lo que atasca a casi todos los proyectos.

## 2. Registrar funciones

Añade cada función a `config/symbols.txt` con nombre, dirección, tamaño y archivo. Empieza por:

1. libc/SDK (se pueden contrastar con código público)
2. funciones hoja pequeñas del juego
3. el resto, de menos a más llamadas

## 3. Bucle con IA (por función)

1. `python3 tools/p3p.py asm <fn>` → copia el ensamblador.
2. Dale a Claude el ensamblador y el contexto (prompt abajo).
3. Pega el C en `src/<archivo>.c`.
4. `python3 tools/p3p.py check <fn>` → si hay diferencias, devuélvele la salida completa.
5. Repite hasta `COINCIDE`. Para diferencias de orden de registros o de instrucciones, prueba `decomp-permuter`.

### Prompt base

```
Estoy decompilando Persona 3 Portable (PSP, MIPS Allegrex, GCC). Te paso el
ensamblador de una función. Escribe C que, compilado con:
  psp-gcc <CFLAGS DE config.toml>
produzca exactamente estas instrucciones.

Reglas:
- Usa solo tipos y funciones declarados en include/ (te los pego abajo).
- No inventes comportamiento: si algo no está claro, dímelo en vez de adivinar.
- Nombra variables según su uso solo cuando estés seguro.
- Entrega el archivo completo, listo para guardar.

Ensamblador:
<PEGAR>

Cabeceras actuales:
<PEGAR include/*.h>

Salida de `check` del último intento (si hay):
<PEGAR>
```

### Cuándo funciona y cuándo no

- Bien: funciones pequeñas y medianas, ajustar orden de variables/expresiones, nombrar estructuras.
- Mal: funciones muy grandes de una sola vez, VFPU, y sobre todo suponer que un C "que se ve bien" es correcto. La única prueba es que `check` diga `COINCIDE`.

## 4. Estructuras y nombres

Cuando entiendas un struct, pásalo a `include/`. Hazlo pronto: arregla muchas diferencias de offsets en funciones posteriores.

## 5. Legal

Solo código y herramientas en el repo. Nunca el EBOOT, ISOs ni assets.
