#!/usr/bin/env bash
# Prepara un entorno Ubuntu normal para tools/p3p.py.
# El toolchain pspdev (psp-gcc, psp-objdump) NO se instala aquí: corre en su propio Docker.
set -e
SUDO=""
if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then SUDO="sudo"; fi

$SUDO apt-get update
$SUDO apt-get install -y --no-install-recommends build-essential git xxd python3 python3-pip

python3 -m pip install --break-system-packages pyelftools tomli 2>/dev/null \
  || python3 -m pip install pyelftools tomli

echo "Entorno listo. 'info' y las pruebas funcionan aquí;"
echo "'asm', 'check' y 'status' necesitan psp-gcc/psp-objdump (Docker de pspdev aparte)."
if command -v psp-objdump >/dev/null 2>&1; then
  echo "psp-objdump encontrado en el PATH."
else
  echo "psp-objdump no está en el PATH (esperado en este entorno)."
fi
