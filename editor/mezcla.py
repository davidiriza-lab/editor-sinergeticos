"""Audio final y entrega: voz limpia (sin aplastarla) + música SIEMPRE por debajo de la voz + efectos de sonido.

Uso: .venv/bin/python editor/mezcla.py proyectos/<nombre>
- voz: corte/cam.mov con limpieza suave (sin compresor ni reductor de ruido: se oye natural); la palabra dicha muy por debajo del resto se sube (nivela)
- música: config/kit.json "musica" (archivo o carpeta) o escenas.json "musica"; se escucha desde el segundo 0 y se mide contra
  la voz real: −23 dB mientras habla, −12 dB en las pausas. Sin música configurada, sale solo voz + efectos.
- efectos: whoosh en cada cambio de escena con transición (sin pisar la última sílaba), tic en chips/notificaciones,
  golpe en "golpe", tecleo y "listo" en interfaces, "listo" + flecha en la invitación
- volumen final −14 LUFS (con limitador si la voz trae picos) → "Video editado - <original>.mp4" junto al video original
"""
import sys, os, json, subprocess, shutil, hashlib
import numpy as np

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
SFX = os.path.join(RAIZ, "estilo-cine", "sfx")
run = lambda *a, **k: subprocess.run(*a, check=True, **k)
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
C = json.load(open(J("cine.json"))); W = json.load(open(J("voz/palabras.json"))); M = json.load(open(J("metodo.json")))
spec = json.load(open(J("escenas.json"))) if os.path.exists(J("escenas.json")) else {}
VID = os.path.join(P, C["salida"]); DUR = dur(VID); SR = 48000
orig = M["camara"]; base = os.path.splitext(os.path.basename(orig))[0]
SALIDA = os.path.join(os.path.dirname(orig), f"Video editado - {base}.mp4")
if not os.access(os.path.dirname(orig), os.W_OK): SALIDA = J(f"salida/Video editado - {base}.mp4")
# nunca encima un video que no salió de ESTE proyecto (p. ej. una edición anterior de la persona): usa «(2)», «(3)»…
_previo = json.load(open(J("entrega.json"))).get("video") if os.path.exists(J("entrega.json")) else None
_k, _s = 2, SALIDA
while os.path.exists(_s) and _s != _previo: _s = SALIDA[:-4] + f" ({_k}).mp4"; _k += 1
if _s != SALIDA: print(f"  ya había un «{os.path.basename(SALIDA)}» que no es de este proyecto: no se toca; este sale como «{os.path.basename(_s)}»")
SALIDA = _s

# ---------- música ----------
mus = spec.get("musica") or KIT.get("musica") or (os.path.join(RAIZ, "musica") if os.path.isdir(os.path.join(RAIZ, "musica")) else None)
if mus:
    mus = os.path.expanduser(mus)
    if not os.path.isabs(mus) and not os.path.exists(mus) and os.path.exists(os.path.join(RAIZ, mus)): mus = os.path.join(RAIZ, mus)   # «musica/cancion1.wav» se busca en la carpeta del sistema
    if os.path.isdir(mus):   # carpeta: una canción distinta por video (elegida por el nombre del proyecto)
        cs = sorted(f for f in os.listdir(mus) if f.lower().endswith((".mp3", ".wav", ".m4a", ".aac", ".mp4", ".flac")))
        vistos = {}
        for f in cs: vistos.setdefault(os.path.splitext(f)[0], f) if not f.lower().endswith(".wav") else vistos.__setitem__(os.path.splitext(f)[0], f)   # una canción creada aquí existe en .wav y .mp3: cuenta una vez
        cs = sorted(vistos.values())
        mus = os.path.join(mus, cs[int(hashlib.md5(base.encode()).hexdigest(), 16) % len(cs)]) if cs else None
    if mus and not os.path.exists(mus): print(f"⚠ no encuentro la música {mus}: sale sin música"); mus = None

# ---------- efectos a partir de las escenas ----------
fx, i = [], 0
fin_antes = lambda t: max([w["b"] for w in W if w["b"] <= t + .05] or [0])
for k, e in enumerate(C["escenas"]):
    ini = W[i]["a"] if i < len(W) else DUR
    if k and e.get("trans"): fx.append([max(ini - .22, fin_antes(ini) + .03), "whoosh_rapido.mp3", .2])
    i += sum(len(l.lstrip("-*~^").split()) for gp in e["grupos"] for l in gp["lineas"])
    for it in (e.get("chips") or {}).get("items", []): fx.append([it["en"], "tic.mp3", .32])
    N = e.get("notifs") or {}
    if "impulsar" in N: fx.append([N["impulsar"] + .35, "tic.mp3", .4])
    for it in N.get("items", []): fx.append([it["en"], "tic.mp3", .32])
    if "cero" in N: fx.append([N["cero"], "boom.mp3", .3])
    O = e.get("orden") or {}
    if "tacha" in O: fx.append([O["tacha"], "glitch_corto.mp3", .2])
    if "swap" in O: fx.append([O["swap"], "whoosh_grave.mp3", .25])
    if "luz2" in O: fx.append([O["luz2"], "listo.mp3", .25])
    for p in (e.get("embudo") or {}).get("pasos", []): fx.append([p["en"], "tic.mp3", .32])
    V = e.get("versus") or {}
    if V: fx += [[V["en"], "boom.mp3", .22], [V["b"], "tic.mp3", .3]]
    if e.get("hoja"): fx.append([e["hoja"]["llena"], "teclear.mp3", .3])
    if e.get("pregunta"): fx.append([e["pregunta"]["en"], "tic.mp3", .3])
    if e.get("cta"): fx.append([e["cta"]["en"], "listo.mp3", .3])
    if e.get("invita"):
        I = e["invita"]; fx.append([I["en"], "listo.mp3", .3])
        if I.get("flecha"): fx.append([I["flecha"], "rec.mp3", .35])
    if e.get("visual") == "interfaz":
        U = e["ui"]
        for c, s in (("negocio", "teclear.mp3"), ("ideas", "listo.mp3"), ("pide", "teclear.mp3"), ("guion", "listo.mp3")):
            if U.get(c) is not None: fx.append([U[c], s, .28])
    if e.get("golpe") is not None: fx.append([e["golpe"], "boom.mp3", .25])
fx = sorted(f for f in fx if 0 <= f[0] < DUR - .3 and os.path.exists(os.path.join(SFX, f[1])))
fx = [f for j, f in enumerate(fx) if not any(abs(f[0] - g[0]) < .12 for g in fx[:j])]   # nunca dos efectos encimados


def pcm(path, sr=SR, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def nivela():
    """Voz pareja: sube la palabra que se dijo muy por debajo del resto (suele ser la última de la frase, al bajar la voz o alejar el celular).
    Quedaba 15–20 dB abajo, casi no se oía y el video sonaba a audio cortado. Solo toca la palabra que está más de 12 dB bajo lo normal: la deja
    a 5 dB (máx. +12 dB) y nunca por encima del nivel normal. No es un compresor: el resto de la voz queda igual.
    Devuelve el audio corregido, o None si ninguna palabra lo necesitó. Se apaga con escenas.json › "nivelar": false."""
    v = pcm(J("corte/cam.mov")); h = SR // 100; n = len(v) // h
    if spec.get("nivelar", KIT.get("nivelar", True)) is False or n < 50 or len(W) < 4: return None
    p = (v[:n * h].mean(axis=1).reshape(-1, h) ** 2).mean(axis=1); e = 10 * np.log10(p + 1e-12)   # nivel cada 10 ms
    e3 = 10 * np.log10(np.convolve(p, np.ones(3) / 3, "same") + 1e-12); piso = np.percentile(e, 10)
    tr = [(max(0, int(w["a"] * 100)), min(n, int((W[k + 1]["a"] if k + 1 < len(W) else n / 100) * 100))) for k, w in enumerate(W)]   # cada palabra, hasta que empieza la siguiente
    niv = np.array([np.percentile(e[i:j], 90) if j - i >= 2 else np.nan for i, j in tr]); ref = np.nanmedian(niv)
    g = np.zeros(n); subidas = []
    for (i, j), w, nv in zip(tr, W, niv):
        if j - i >= 2 and ref - nv > 12 and e3[i:j].max() > piso + 12:   # muy baja, pero con sonido de verdad (no un silencio que Whisper tomó por palabra)
            d = min(12., ref - nv - 5); i = max(0, i - 5)
            cerca = np.max([np.roll(e3, k)[i:j] for k in range(-3, 4)], axis=0)   # el hueco entre sílabas sube menos de la mitad: así no sube el ruido de fondo con la palabra
            g[i:j] = np.maximum(g[i:j], np.minimum(d * np.clip((cerca - piso - 4) / 8, .4, 1), np.maximum(0, ref + 3 - e3[i:j]))); subidas.append(f"«{w['t'].strip(' .,;:!?¿¡')}» +{d:.0f} dB")
    if not subidas: return None
    g = np.convolve(g, np.ones(5) / 5, "same")   # sube y baja en 50 ms, sin escalón
    v *= (10 ** (np.interp(np.arange(len(v)) / h, np.arange(n) + .5, g) / 20))[:, None].astype(np.float32)
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", J("_voz.wav")], input=v.tobytes())
    print(f"  voz pareja: subí {', '.join(subidas)} (se dijo mucho más bajo que el resto)")
    return J("_voz.wav")


ains = ["-i", nivela() or J("corte/cam.mov")]
VOZ_FX = "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,highshelf=f=9000:g=1.5"
afc = f"[0:a]aresample={SR},aformat=channel_layouts=stereo,{VOZ_FX},apad=whole_dur={DUR:.3f}[voz]"; mix = "[voz]"
if mus:
    m = pcm(mus); rms = np.sqrt((m[:len(m) // SR * SR, 0].reshape(-1, SR) ** 2).mean(axis=1))
    desde = float(np.where(rms >= .7 * np.median(rms))[0][0]) if len(rms) else 0   # sin intro suave: desde que la canción ya suena
    m = m[int(desde * SR):]
    if len(m) < DUR * SR: m = np.concatenate([m] * (int(DUR * SR // max(len(m), 1)) + 1))
    m = m[:int(DUR * SR)]
    vz = pcm(J("corte/cam.mov"), 16000, 1)[:, 0]; h = 160
    e = np.array([20 * np.log10(np.sqrt((vz[k:k + h] ** 2).mean()) + 1e-9) for k in range(0, len(vz) - h, h)])
    voz = e > max(np.percentile(e, 15) + 12, -44)
    v_db = 20 * np.log10(np.sqrt(np.mean(10 ** (e[voz] / 10))) + 1e-9)
    m_db = 20 * np.log10(np.sqrt((m[len(m) // 4:3 * len(m) // 4] ** 2).mean()) + 1e-9)
    VOL, DUCK = 10 ** ((v_db - 12 - m_db) / 20), 10 ** ((-23 + 12) / 20)
    g = np.ones(len(m), np.float32)
    for k in np.where(voz)[0]: g[max(0, int((k * .01 - .12) * SR)):int((k * .01 + .25) * SR)] = DUCK
    q = int(.3 * SR); g = np.convolve(g, np.ones(q) / q, mode="same"); t = np.arange(len(m)) / SR
    fin_voz = W[-1]["b"]; g *= np.clip(t / .05, 0, 1) * np.clip((DUR - t) / max(.3, DUR - fin_voz), 0, 1)
    m *= (g * VOL)[:, None]
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", J("_musica.wav")], input=m.astype(np.float32).tobytes())
    ains += ["-i", J("_musica.wav")]; afc += ";[1:a]anull[mus]"; mix += "[mus]"
for ts, f, vol in fx:
    j = len(ains) // 2
    ains += ["-i", os.path.join(SFX, f)]
    afc += f";[{j}:a]aresample={SR},aformat=channel_layouts=stereo,volume={vol},adelay={round(ts * 1000)}:all=1[s{j}]"; mix += f"[s{j}]"
afc += f";{mix}amix=inputs={mix.count('[')}:normalize=0:duration=first,atrim=0:{DUR:.3f}[pre]"


def medir(L):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *ains, "-filter_complex", afc + f";[pre]loudnorm=I={L}:TP=-1.5:LRA=11:print_format=json[a]",
                        "-map", "[a]", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(o[o.rindex("{"):o.rindex("}") + 1])


L = -14; mj = medir(L)
if float(mj["input_tp"]) + (L - float(mj["input_i"])) > -1.5:
    # la voz trae picos que no dejan llegar a −14 solo subiendo el volumen: ganancia fija + limitador (antes se entregaba más bajo, hasta −17).
    # No es un control automático: el ruido de las pausas no sube. Se mide el resultado y se corrige una vez lo que el limitador le quitó.
    g_ = L - float(mj["input_i"]); lim = lambda g: f"volume={g:.2f}dB,alimiter=limit=0.794:level=false:latency=true,aresample={SR}"
    o_ = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *ains, "-filter_complex", afc + f";[pre]{lim(g_)},loudnorm=print_format=json[a]", "-map", "[a]", "-f", "null", "-"], capture_output=True, text=True).stderr
    g_ += max(0, min(2, L - float(json.loads(o_[o_.rindex("{"):o_.rindex("}") + 1])["input_i"]))); ln = lim(g_)
else:
    ln = (f"loudnorm=I={L}:TP=-1.5:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
          f"measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true,aresample={SR}")
final = J("salida/final.mp4")
run(["ffmpeg", "-v", "error", "-y", *ains, "-i", VID, "-filter_complex", afc + f";[pre]{ln}[a]", "-map", f"{len(ains) // 2}:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", final])
if os.path.exists(J("_voz.wav")): os.remove(J("_voz.wav"))
# copia completa antes de que aparezca con su nombre (si alguien lo abre mientras se copia, no queda roto)
parcial = SALIDA + ".parcial"; shutil.copyfile(final, parcial); assert os.path.getsize(parcial) == os.path.getsize(final); os.replace(parcial, SALIDA)
json.dump({"video": SALIDA}, open(J("entrega.json"), "w"), ensure_ascii=False)
print(f"✓ {len(fx)} efectos · {'música: ' + os.path.basename(mus) if mus else 'sin música'} · {L} LUFS · entregado: {SALIDA}")
