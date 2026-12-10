#!/usr/bin/env bash
# Instala Python y las dependencias de tools/p3p.py sobre la imagen pspdev.
set -e
SUDO=""
if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then SUDO="sudo"; fi
if command -v apt-get >/dev/null 2>&1; then
  $SUDO apt-get update && $SUDO apt-get install -y python3 python3-pip git
elif command -v apk >/dev/null 2>&1; then
  $SUDO apk add --no-cache python3 py3-pip git
fi
python3 -m pip install --break-system-packages pyelftools tomli 2>/dev/null || python3 -m pip install pyelftools tomli
echo "Comprobando toolchain:"
export PATH="$PATH:/usr/local/pspdev/bin"
command -v psp-gcc && psp-gcc --version | head -1 || echo "psp-gcc no está en el PATH (suele estar en /usr/local/pspdev/bin)"
