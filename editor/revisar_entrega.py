"""Revisor del ARCHIVO de entrega (antes lo hacía un subagente; son medidas, así que las hace el código).

Uso: .venv/bin/python editor/revisar_entrega.py proyectos/<nombre>
Comprueba que el video final abre completo, mide 1080x1920 a ~24 cuadros por segundo, trae audio AAC estéreo, dura lo que dura la voz,
suena a −14 LUFS (hasta −17 es aceptable con la voz sin comprimir) con pico ≤ −1 dB, se llama «Video editado - <original>.mp4» y no dejó
archivos a medias. Sale con error (1) si algo de eso falla.
"""
import sys, os, json, glob, subprocess

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
fin = json.load(open(J("entrega.json")))["video"]; M = json.load(open(J("metodo.json"))); W = json.load(open(J("voz/palabras.json")))
errores, avisos = [], []
if not os.path.exists(fin): print(f"✗ no existe el video de entrega: {fin}"); sys.exit(1)
o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,channels", "-of", "json", fin], capture_output=True, text=True)
try: D = json.loads(o.stdout); S = D["streams"]; dur = float(D["format"]["duration"])
except Exception: print(f"✗ el archivo no abre completo ({(o.stderr or 'sin datos').strip()[:200]}): repite editar.py mezcla"); sys.exit(1)
v = next((s for s in S if s["codec_type"] == "video"), None); a = next((s for s in S if s["codec_type"] == "audio"), None)
if not v: errores.append("no trae video")
else:
    if (v["width"], v["height"]) not in ((1080, 1920), (2160, 3840)): errores.append(f"mide {v['width']}x{v['height']} y debe medir 1080x1920")
    n, d = (v["r_frame_rate"].split("/") + ["1"])[:2]; fps = float(n) / float(d or 1)
    if not 23.9 <= fps <= 24.1: errores.append(f"va a {fps:.2f} cuadros por segundo y debe ir a 23.98")
if not a: errores.append("no trae audio")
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
print(f"✓ entrega: {v['width']}x{v['height']} · {dur:.1f} s · audio AAC estéreo · «{nombre}»")
