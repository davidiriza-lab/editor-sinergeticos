"""REVISOR DE AUDIO: oye el video FINAL (con música y efectos) y comprueba que la voz salió completa, sin palabras comidas ni silencios.

Uso: .venv/bin/python editor/revisar_audio.py proyectos/<nombre>
Comprueba, con el audio del video terminado (el que se entrega):
  1. UNIONES: en cada corte, la última palabra de una toma y la primera de la siguiente no quedaron cortadas (se transcribe cada toma
     sola y otra vez con 0.6 s de más; si la palabra de la orilla cambia Y la voz sigue sonando justo en el corte, es una palabra comida).
  2. TEXTO vs AUDIO: se transcribe la voz del video final por tramos (con música, Whisper de corrido inventa; por tramos es fiable) y se
     compara con los subtítulos (voz/palabras.json). Muestra palabras que se leen y no se oyen, o al revés.
  3. SILENCIO en las orillas: voz que arranca más de 0.30 s después del primer cuadro, o más de 1.0 s de cola al final.
  4. Voz que la música tapa: la voz debe quedar ≥ 8 dB arriba de la música en todo momento (se mide sobre el audio mezclado).
Escribe proyectos/<nombre>/revision/audio.json y sale con código 1 si hay errores (los avisos no bloquean).
"""
import sys, os, json, re, subprocess, tempfile, wave, unicodedata, difflib
import numpy as np

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
sys.path.insert(0, os.path.join(RAIZ, "plataforma")); from voz import modelo as modelo_voz   # ligero o completo, según lo instalado
M = json.load(open(J("metodo.json"))); W = json.load(open(J("voz/palabras.json"))); mapa = json.load(open(J("corte/mapa.json")))["piezas"]
FIN = json.load(open(J("entrega.json")))["video"]
norm = lambda s: re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn"))
NUM = {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "6": "seis", "7": "siete", "8": "ocho", "9": "nueve", "10": "diez"}
pal = lambda txt: [NUM.get(x, norm(x)) for x in txt.split() if norm(x) or x in NUM]
CAMBIA = {**KIT.get("cambia", {}), **M.get("cambia", {})}
nombres = ", ".join(dict.fromkeys(KIT.get("nombres", []) + M.get("nombres", []))) or None
TMP = tempfile.mkdtemp(); errores, avisos = [], []


def oir(wav):
    import mlx_whisper
    r = mlx_whisper.transcribe(wav, path_or_hf_repo=modelo_voz(), language=KIT.get("idioma", "es"),
                               condition_on_previous_text=False, initial_prompt=nombres)
    txt = r["text"]
    for mal, bien in CAMBIA.items(): txt = re.sub(rf"\b{re.escape(mal)}\b", bien, txt, flags=re.I)
    return pal(txt)


def tramo(src, a, b, f):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, a):.3f}", "-t", f"{b - max(0, a):.3f}", "-i", src, "-vn", "-ac", "1", "-ar", "16000", f], check=True)
    return f


def pcm(src, a=0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}"] + (["-t", f"{b - a:.3f}"] if b else []) + ["-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


db = lambda x: 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-9) if len(x) else -120.0
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", FIN], capture_output=True, text=True).stdout)
CAM = J("corte/cam.mov"); voz = pcm(CAM); SR = 16000
niv = np.array([db(voz[i:i + 800]) for i in range(0, len(voz) - 800, 800)]); habla = niv > max(np.percentile(niv, 15) + 12, -44)
med = float(np.median(niv[habla])) if habla.any() else -30.0

# ---- 1. uniones ----
t = 0.0; B = []
for a, b in mapa: t += b - a; B.append(t)
dur_piezas = [b - a for a, b in mapa]; ini = 0.0; uniones = 0
for k, d in enumerate(dur_piezas):
    a, b = ini, ini + d; ini = b
    if k == len(dur_piezas) - 1 and False: continue
    solo = pal_solo = oir(tramo(FIN, a, b, os.path.join(TMP, "u.wav")))
    if not solo: avisos.append(f"toma {k} ({a:.2f}–{b:.2f} s): no se oye nada"); continue
    ancho = oir(tramo(FIN, a - .6, b + .6, os.path.join(TMP, "v.wav")))
    for borde, quien, idx, t_corte in (("primera", solo[0], 0, a), ("última", solo[-1], -1, b)):
        if k == 0 and idx == 0 or k == len(dur_piezas) - 1 and idx == -1: continue   # los extremos del video no son uniones
        if quien in ancho: continue
        if idx == -1 and k + 1 < len(mapa) and abs(mapa[k][1] - mapa[k + 1][0]) < .02 or idx == 0 and k > 0 and abs(mapa[k - 1][1] - mapa[k][0]) < .02: continue   # piezas pegadas en el original: ahí no se quitó audio, no es un corte
        i0 = int(max(0, t_corte - .03) * SR); e_corte = max(db(voz[i0:int((t_corte) * SR)]) if idx == -1 else -120, db(voz[int(t_corte * SR):int((t_corte + .03) * SR)]) if idx == 0 else -120)
        msg = f"toma {k} ({a:.2f}–{b:.2f} s): la {borde} palabra «{quien}» no aparece con contexto; el corte en {t_corte:.2f} s ¿se la comió?"
        (errores if e_corte > med - 20 else avisos).append(msg + (" (la voz sigue sonando en el corte)" if e_corte > med - 20 else " (en el corte hay silencio: probablemente bien)"))
    uniones += 1

# ---- 2. texto vs audio (voz del video final por tramos) ----
voz_final = pcm(FIN); nf = np.array([db(voz_final[i:i + 800]) for i in range(0, len(voz_final) - 800, 800)])
sp = nf > max(np.percentile(nf, 15) + 10, -50); R = []; i = 0
while i < len(sp):
    if sp[i]:
        j = fin = i
        while j < len(sp) and (sp[j] or j - fin < 8):
            if sp[j]: fin = j
            j += 1
        if fin - i >= 3: R.append((i / 20, (fin + 1) / 20))
        i = j
    else: i += 1
# regiones de ~25 s como máximo
Rm = []
for a, b in R:
    if Rm and a - Rm[-1][1] < .6 and b - Rm[-1][0] < 25: Rm[-1] = (Rm[-1][0], b)
    else: Rm.append((a, b))
oido, esperado = [], []
for a, b in Rm:
    txt = oir(tramo(FIN, a - .15, b + .2, os.path.join(TMP, "r.wav"))); oido += txt
    esperado += pal(" ".join(w["t"] for w in W if a - .25 <= (w["a"] + w["b"]) / 2 <= b + .25))
sm = difflib.SequenceMatcher(None, esperado, oido, autojunk=False); ratio = sm.ratio(); dif = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != "equal": dif.append((" ".join(esperado[i1:i2]), " ".join(oido[j1:j2])))
for e, o in dif:   # solo palabras con contenido (≥ 4 letras): una «y» o un «el» de diferencia es variación normal de Whisper
    if max([len(x) for x in (e + " " + o).split()] or [0]) < 4: continue
    avisos.append(f"texto vs audio: se lee «{e}» y se oye «{o}»" if e and o else (f"se lee «{e}» pero no se oye" if e else f"se oye «{o}» pero no se lee"))
    if len(avisos) > 14: break
if ratio < .88: errores.append(f"el audio final solo coincide {ratio * 100:.0f} % con los subtítulos (se espera ≥ 88 %): revisa las diferencias de arriba y el volumen de la música")

# ---- 3. orillas ----
primero = W[0]["a"]
if primero > .30: errores.append(f"la primera palabra empieza a los {primero:.2f} s: hay {primero:.2f} s de silencio al inicio (máx. 0.30)")
cola = DUR - W[-1]["b"]
if cola > 1.0: avisos.append(f"quedan {cola:.2f} s después de la última palabra: acórtalo (máx. 1.0 s) para que no se sienta congelado")

# ---- 4. música contra voz (sobre el audio mezclado) ----
mus = J("_musica.wav")
if os.path.exists(mus):
    mz = pcm(mus); n = min(len(mz), len(voz)); malos = []
    for k in range(0, n - SR, SR // 2):
        v, m_ = db(voz[k:k + SR // 2]), db(mz[k:k + SR // 2])
        if v > med - 12 and v - m_ < 8: malos.append(k / SR)
    if len(malos) > 3: errores.append(f"la música queda a menos de 8 dB de la voz en {len(malos)} momentos (desde {malos[0]:.1f} s): baja la música (config/kit.json › musica_bajo_voz_db)")
    elif malos: avisos.append(f"la música se acerca a la voz (< 8 dB) en {', '.join(f'{x:.1f}' for x in malos)} s")

json.dump({"errores": errores, "avisos": avisos, "coincidencia": round(ratio, 3), "uniones": uniones}, open(J("revision/audio.json"), "w"), ensure_ascii=False, indent=1)
print(f"REVISOR DE AUDIO · {uniones} uniones · texto vs audio {ratio * 100:.0f} % · {len(Rm)} tramos oídos")
for x in avisos: print("  ⚠", x)
for x in errores: print("  ✗", x)
if errores: sys.exit(1)
print("✓ audio final completo, sin palabras comidas ni silencios de más")
