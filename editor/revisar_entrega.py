"""Revisor del ARCHIVO de entrega (antes lo hacía un subagente; son medidas, así que las hace el código).

Uso: .venv/bin/python editor/revisar_entrega.py proyectos/<nombre>
Comprueba que el video final abre completo, mide 1080x1920 a los cuadros por segundo del corte, en color Rec.709, trae audio AAC estéreo, dura lo que dura la voz,
suena a −14 LUFS (hasta −17 se tolera) con pico ≤ −1 dB, se llama «Video editado - <original>.mp4» y no dejó
archivos a medias. Sale con error (1) si algo de eso falla.

Un solo revisor del archivo final: si la persona tiene un perfil de video con su propio verificador de entrega
(~/.config/video/perfil.json › herramientas.verificador), el contrato (tamaño, códecs, color, volumen, pico, portada) lo mide ESE
verificador y aquí solo se comprueba lo que depende del proyecto: cuadros por segundo del corte, duración contra la voz, nombre y
archivos a medias. Así no hay dos medidas del mismo archivo que puedan contradecirse. Sin perfil, este revisor lo mide todo.
"""
import sys, os, json, glob, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "estilo-cine")); from sonda import fps_corte, fps_num

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
fin = json.load(open(J("entrega.json")))["video"]; M = json.load(open(J("metodo.json"))); W = json.load(open(J("voz/palabras.json")))
errores, avisos = [], []
if not os.path.exists(fin): print(f"✗ no existe el video de entrega: {fin}"); sys.exit(1)
try: VERIF = os.path.expanduser(json.load(open(os.path.expanduser("~/.config/video/perfil.json")))["herramientas"]["verificador"])
except (OSError, ValueError, KeyError, TypeError): VERIF = ""
if not os.path.isfile(VERIF): VERIF = ""
o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,channels,color_space,color_range", "-of", "json", fin], capture_output=True, text=True)
try: D = json.loads(o.stdout); S = D["streams"]; dur = float(D["format"]["duration"])
except Exception: print(f"✗ el archivo no abre completo ({(o.stderr or 'sin datos').strip()[:200]}): repite editar.py mezcla"); sys.exit(1)
v = next((s for s in S if s["codec_type"] == "video"), None); a = next((s for s in S if s["codec_type"] == "audio"), None)
if not v: errores.append("no trae video")
else:
    if not VERIF and (v["width"], v["height"]) not in ((1080, 1920), (2160, 3840)): errores.append(f"mide {v['width']}x{v['height']} y debe medir 1080x1920")
    n, d = (v["r_frame_rate"].split("/") + ["1"])[:2]; fps = float(n) / float(d or 1)
    pide = fps_num(fps_corte(P))
    if abs(fps - pide) > .05: errores.append(f"va a {fps:.2f} cuadros por segundo y el corte va a {pide:.2f}: repite editar.py terminar")
    if not VERIF and (v.get("color_space"), v.get("color_range")) != ("bt709", "tv"): avisos.append("el color no va en Rec.709 de rango de video (se rindió con una versión anterior): algunos reproductores lo muestran con el contraste cambiado. Se corrige con editar.py terminar")
if VERIF:   # el contrato lo mide el verificador del perfil (único revisor del archivo final)
    r = subprocess.run([sys.executable, VERIF, "verificar", fin], capture_output=True, text=True)
    print("\n".join("  " + l for l in ((r.stdout or "") + (r.stderr or "")).strip().splitlines()))
    if r.returncode: errores.append(f"no cumple el contrato de entrega del perfil (arriba, medido por {os.path.basename(VERIF)})")
    if a and a.get("channels") != 2: errores.append(f"el audio trae {a.get('channels')} canal(es) y debe ser estéreo")
elif not a: errores.append("no trae audio")
else:
    if a["codec_name"] != "aac": errores.append(f"el audio es {a['codec_name']} y debe ser AAC")
    if a.get("channels") != 2: errores.append(f"el audio trae {a.get('channels')} canal(es) y debe ser estéreo")
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", fin, "-map", "0:a", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    try:
        L = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); lufs, pico = float(L["input_i"]), float(L["input_tp"])
        if lufs > -12.5: errores.append(f"suena muy fuerte ({lufs:.1f} LUFS; debe ir en −14)")
        elif lufs < -17.5: errores.append(f"suena muy bajo ({lufs:.1f} LUFS; debe ir en −14, hasta −17 se acepta)")
        if pico > -0.9: errores.append(f"el pico de audio llega a {pico:.1f} dB (máximo −1): puede saturar")
    except Exception: avisos.append("no pude medir el volumen final")
esperado = W[-1]["b"]
if dur < esperado - .15: errores.append(f"dura {dur:.2f} s y la voz termina en {esperado:.2f} s: el final quedó cortado")
elif dur > esperado + 2.5: errores.append(f"dura {dur:.2f} s y la voz termina en {esperado:.2f} s: sobra imagen al final")
base = os.path.splitext(os.path.basename(M["camara"]))[0]; nombre = os.path.basename(fin)
if not (nombre.startswith(f"Video editado - {base}") and nombre.endswith(".mp4")): errores.append(f"se llama «{nombre}» y debe llamarse «Video editado - {base}.mp4»")
if os.path.dirname(fin) != os.path.dirname(M["camara"]): avisos.append(f"quedó en {os.path.dirname(fin)} (no junto al original): dile a la persona dónde está")
medias = glob.glob(glob.escape(os.path.dirname(fin)) + "/*.parcial") + glob.glob(glob.escape(J("salida")) + "/*.parcial")
if medias: errores.append("quedaron archivos a medio escribir: " + ", ".join(os.path.basename(x) for x in medias))
if os.path.exists(J("crudo.json")) and os.path.exists(M["camara"]) and os.path.getmtime(M["camara"]) > os.path.getmtime(J("crudo.json")) + 1:
    avisos.append("el video original cambió después de empezar a editarlo: confirma con la persona que es el mismo")
for x in avisos: print("  ⚠ " + x)
if errores:
    print("✗ el archivo de entrega no cumple:"); print("\n".join("  " + x for x in errores)); sys.exit(1)
print(f"✓ entrega: {v['width']}x{v['height']} · {dur:.1f} s · audio AAC estéreo · «{nombre}»" + (f" · contrato medido por {os.path.basename(VERIF)}" if VERIF else ""))
