"""Lo que el corte, los cuadros y el armado necesitan saber de un video: sus cuadros por segundo y su color.

Regla: los cuadros por segundo no se escriben a mano. El corte los lee de la cámara (fps_de), los guarda en corte/mapa.json
y todo lo demás los toma de ahí (fps_corte).
"""
import json
import os
import subprocess
from fractions import Fraction

NORMALES = [Fraction(24000, 1001), Fraction(24), Fraction(25), Fraction(30000, 1001), Fraction(30)]


def sonda(f):
    """Datos del primer video del archivo (dict de ffprobe; vacío si no tiene video)."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams', '-of', 'json', f], capture_output=True, text=True).stdout
    return (json.loads(r or '{}').get('streams') or [{}])[0]


def fps_de(f, si_no='24000/1001'):
    """Cuadros por segundo con los que se edita un video: los de su cámara, como fracción exacta («30000/1001»).
    Lo que pasa de 32 se baja a la mitad (60 → 30, 50 → 25): las redes reproducen a 30 y el render tardaría el doble."""
    s = sonda(f)
    for k in ('r_frame_rate', 'avg_frame_rate'):
        try: q = Fraction(s.get(k) or '0')
        except (ValueError, ZeroDivisionError): continue
        if not 10 <= q <= 240: continue
        while q > 32: q /= 2
        cerca = min(NORMALES, key=lambda n: abs(n - q))   # un celular con cuadros variables da valores raros (29.83): se toma el normal más cercano
        if abs(cerca - q) / q < .02: q = cerca
        return f'{q.numerator}/{q.denominator}'
    return si_no


def fps_num(txt):
    """«30000/1001» → 29.97…"""
    return float(Fraction(str(txt)))


def fps_corte(proy, si_no='24000/1001'):
    """Cuadros por segundo del corte de un proyecto (los proyectos cortados antes de guardarlos iban a 24000/1001)."""
    try: return str(json.load(open(os.path.join(proy, 'corte', 'mapa.json'))).get('fps') or si_no)
    except (OSError, ValueError): return si_no


_ZSCALE = None


def tiene_zscale():
    """zscale convierte color sin sesgo (el ffmpeg que baja el instalador lo trae). Sin él se usa swscale en modo preciso."""
    global _ZSCALE
    if _ZSCALE is None:
        _ZSCALE = ' zscale ' in subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    return _ZSCALE


def filtro_jpg(f):
    """Filtro de ffmpeg para sacar cuadros JPG con el color exacto del video.

    Un JPG siempre se lee como BT.601 de rango completo (así lo abre el navegador que dibuja el video). Sin este filtro ffmpeg
    guardaba los cuadros con la matriz del video (BT.709) y la piel salía con ~2 % menos rojo que en la cámara.
    El render hace el camino de regreso al codificar (VF_ENTREGA en render.mjs)."""
    s = sonda(f)
    m = s.get('color_space') or ''
    hd = max(int(s.get('width', 0)), int(s.get('height', 0))) >= 1280
    de = 'bt601' if m in ('bt470bg', 'smpte170m') else 'bt2020' if m.startswith('bt2020') else 'bt709' if (m == 'bt709' or hd) else 'bt601'
    completo = s.get('color_range') == 'pc' or str(s.get('pix_fmt', '')).startswith('yuvj')
    if tiene_zscale():
        zm = {'bt601': '470bg', 'bt709': '709', 'bt2020': '2020_ncl'}[de]
        return f"zscale=min={zm}:rin={'full' if completo else 'limited'}:m=470bg:r=full,format=yuvj420p"
    return f"scale=in_color_matrix={de}:in_range={'full' if completo else 'tv'}:out_color_matrix=bt601:out_range=full:flags=bicubic+accurate_rnd+full_chroma_int"
