# Editor Sinergéticos · arranque del instalador en Windows 10/11 (en Mac es instalar.sh). El trabajo lo hace instalar.py.
#   powershell -ExecutionPolicy Bypass -File instalar.ps1             instala todo DENTRO de esta carpeta (sin permisos de administrador)
#   powershell -ExecutionPolicy Bypass -File instalar.ps1 verificar   revisa la instalación y arma el video de prueba
$ErrorActionPreference = 'Stop'
$KIT = Split-Path -Parent $MyInvocation.MyCommand.Path
$HB = Join-Path $KIT 'herramientas'; $BIN = Join-Path $HB 'bin'
New-Item -ItemType Directory -Force -Path $BIN | Out-Null
$uv = Join-Path $BIN 'uv.exe'
if (-not (Test-Path $uv)) {
  # uv: trae Python 3.12 e instala los paquetes, todo dentro de herramientas\
  try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $env:UV_UNMANAGED_INSTALL = $BIN
    Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression | Out-Null
  } catch { Write-Host "No pude preparar el instalador ($_). Revisa el internet y repite."; exit 1 }
}
$env:UV_PYTHON_INSTALL_DIR = Join-Path $HB 'python'
$env:PYTHONUTF8 = '1'
& $uv run -q --no-project --python 3.12 (Join-Path $KIT 'instalar.py') @args
exit $LASTEXITCODE
