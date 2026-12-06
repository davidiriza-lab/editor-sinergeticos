"""Prepara un proyecto ya cortado para el motor cine: cuadros + máscaras de persona + filtro de piel.

Uso: .venv/bin/python estilo-cine/preparar.py proyectos/<n> [--sin-piel] [--fuerza 0.75 --color 1 --suave 1 --ojeras 0.8]
Lee corte/cam.mov (1080x1920, a los cuadros por segundo de la cámara) y escribe:
  cuadros/%05d.jpg      cuadros originales
  mascaras/%05d.jpg     silueta de la persona (Vision de macOS, 540x960; se rellenan las que falten al final)
  cuadros_pro/%05d.jpg  con suavizado de piel + corrección de color (piel.py)
Después: transcribir.py → escaleta → cine.json → render.mjs. Si persona.n en cine.json no coincide, usa el número que imprime.
"""
import sys, os, glob, shutil, subprocess
from sonda import filtro_jpg

args = sys.argv[1:]
if not args: sys.exit(__doc__)
proy = args[0]
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _vision(n):   # Mac: Vision de Apple (plataforma/mac/bin) · Windows/Linux: la misma herramienta en Python (plataforma/<n>.py)
    return [os.path.join(RAIZ, 'plataforma', 'mac', 'bin', n)] if sys.platform == 'darwin' else [sys.executable, os.path.join(RAIZ, 'plataforma', n + '.py')]
cam = os.path.join(proy, 'corte', 'cam.mov')
if not os.path.exists(cam): sys.exit(f'✗ no existe {cam}')

for d in ['cuadros', 'mascaras', 'cuadros_pro']: shutil.rmtree(os.path.join(proy, d), ignore_errors=True)
os.makedirs(os.path.join(proy, 'cuadros')); os.makedirs(os.path.join(proy, 'mascaras'))
print('1/3 cuadros…', flush=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cam, '-vf', filtro_jpg(cam), '-q:v', '2', os.path.join(proy, 'cuadros', '%05d.jpg')], check=True)   # color exacto de la cámara
print('2/3 silueta de la persona…', flush=True)
p = subprocess.Popen(_vision('segmentar') + [cam, '540', '960'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', '540x960', '-i', '-',
                os.path.join(proy, 'mascaras', '%05d.jpg')], stdin=p.stdout, check=True)
n = len(glob.glob(os.path.join(proy, 'cuadros', '*.jpg'))); m = len(glob.glob(os.path.join(proy, 'mascaras', '*.jpg')))
for i in range(m + 1, n + 1):  # Vision a veces entrega 1–3 cuadros menos al final: se repite la última máscara
    shutil.copy(os.path.join(proy, 'mascaras', f'{m:05d}.jpg'), os.path.join(proy, 'mascaras', f'{i:05d}.jpg'))
if '--sin-piel' in args:
    shutil.copytree(os.path.join(proy, 'cuadros'), os.path.join(proy, 'cuadros_pro'))
else:
    print('3/3 filtro de piel…', flush=True)
    extra = [a for k in ('--fuerza', '--color', '--suave', '--ojeras') if k in args for a in (k, args[args.index(k) + 1])]
    if '--ojeras' in args:  # ojos de cada cuadro con Vision → ojos.txt (piel.py aclara la zona de abajo)
        with open(os.path.join(proy, 'ojos.txt'), 'w') as fo:
            subprocess.run(_vision('ojos') + [os.path.join(proy, 'cuadros')], stdout=fo, stderr=subprocess.DEVNULL, check=True)
    subprocess.run([sys.executable, os.path.join(RAIZ, 'estilo-cine', 'piel.py'), proy, *extra], check=True)
print(f'✓ {n} cuadros listos (persona.n = {n})')
