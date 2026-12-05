#!/bin/sh
# Editor Sinergéticos · arranque del instalador en Mac (en Windows es instalar.ps1). El trabajo lo hace instalar.py.
#   ./instalar.sh             instala todo DENTRO de esta carpeta (sin contraseña; se puede repetir)
#   ./instalar.sh verificar   revisa la instalación y arma el video de prueba
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; HB="$KIT/herramientas"; mkdir -p "$HB/bin"
if [ ! -x "$HB/bin/uv" ]; then   # uv: trae Python 3.12 e instala los paquetes, todo dentro de herramientas/
  curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$HB/bin" sh >/dev/null 2>&1 \
    || { echo "✗ no pude preparar el instalador. Revisa el internet y repite."; exit 1; }
fi
export UV_PYTHON_INSTALL_DIR="$HB/python"
exec "$HB/bin/uv" run -q --no-project --python 3.12 "$KIT/instalar.py" "$@"
