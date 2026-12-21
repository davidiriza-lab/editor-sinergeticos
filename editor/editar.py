"""Editor Sinergéticos (estilo Cinematic 3D Motion) · editor automático: video de una persona hablando a cámara → reel vertical 1080x1920 con piel
suave, subtítulos palabra por palabra, animaciones, música bajo la voz y revisión cuadro por cuadro.

Uso (desde la raíz del sistema):  .venv/bin/python editor/editar.py <paso> ...
  nuevo <video> [nombre]     transcribe el crudo, marca retomas / voces ajenas / ruidos y propone los tramos → proyectos/<nombre>/
  base <nombre>              REHACE proyectos/<nombre>/escenas.json desde la voz del corte (borra las animaciones que ya tuviera)
  tomas <nombre> <carpeta|videos…>  analiza las TOMAS DE APOYO del evento cuadro por cuadro y arma sus hojas de contacto (Claude las mira todas)
  cuadros <nombre> <id|crudo> <desde> <hasta> [paso]   cuadros densos de un tramo de una toma o del crudo (para ver cada fotograma)
  ver <nombre> <desde> <hasta>  palabras del crudo con su tiempo (para elegir la última toma dentro de una frase repetida)
  cortar <nombre>            corta con metodo.json["tramos"], corre los FILTROS DE CORTE, transcribe el resultado y, si aún no existe,
                             deja escenas.json con los subtítulos ya cuadrados con la voz (lo mismo que `base`)
  preparar <nombre>          cuadros + máscara de la persona + filtro de piel (suave, ojeras solo difuminadas)
  armar <nombre>             escenas.json → cine.json y revisa que cada línea de texto coincida con la voz
  fotos <nombre> t1 t2 …     cuadros de prueba (PNG) para mirarlos antes del render
  estilos <nombre> [segundo] el MISMO cuadro del video en cada aspecto (cine, editorial, cálido, impacto, color, técnico), en una sola
                             hoja → proyectos/<nombre>/salida/estilos.jpg (para que la persona elija viendo su propio video)
  render <nombre>            render del video (sin audio)
  mezcla <nombre>            voz limpia + música bajo la voz + efectos → "Video editado - <original>.mp4" junto al original
  revisar <nombre>           las MEDIDAS automáticas: cuadro por cuadro (imagen, destellos), texto sobre la cara, audio final, ortografía, ritmo,
                             piel y archivo de entrega → proyectos/<nombre>/revision/REPORTE.md
  revisores <nombre>         prepara la revisión, UN REVISOR POR SENTIDO: la evidencia (hojas, cortes, escenas, caras) y las instrucciones del
                             revisor de IMAGEN (un subagente de Claude) y el encargo de OÍDO (para un modelo que escucha el video)
  terminar <nombre>          preparar (si falta) + armar + render + mezcla + revisar + revisores (la PRIMERA vez: guarda el video en bloques de 2 s)
  arreglar <nombre> [a-b,c-d | desde t]   CORRECCIONES: rehace y revisa SOLO los bloques de 2 s que tocan esos segundos del video final
                             (sin tramos: detecta solo si cambió el corte y rehace desde ahí). Primero revisa los bloques corregidos, luego
                             el video completo (lo que no cambió ya estaba leído). Nunca uses `terminar` para corregir.
  limpiar <nombre>           cuando la persona ya aprobó el video: borra lo que se regenera solo (cuadros, máscaras, bloques del render).
                             Un proyecto de un minuto pasa de cientos de MB a unos cuantos; el corte, las escenas y los videos se quedan.
"""
import sys, os, subprocess
if sys.platform == "win32" and not sys.flags.utf8_mode:   # Windows: todo en UTF-8 (acentos y símbolos); los pasos que lanza este programa lo heredan
    os.environ["PYTHONUTF8"] = "1"; sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
import json, re, glob, shutil, unicodedata, difflib, tempfile, wave
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try: os.nice(int(os.environ.get("EDITOR_PRIORIDAD", "8")))   # prioridad baja: la persona sigue usando su compu mientras se transcribe y se arma el video (EDITOR_PRIORIDAD=0 para apagarlo)
except (AttributeError, OSError, ValueError):
    try:   # Windows no tiene nice(): prioridad «por debajo de lo normal» (la heredan ffmpeg, el navegador y los demás pasos)
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
PY = sys.executable
sys.path.insert(0, os.path.join(RAIZ, "plataforma")); from voz import modelo as modelo_voz   # ligero o completo, según lo instalado
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
HB = os.path.join(RAIZ, "herramientas")   # ffmpeg, Node y la ruta del navegador que dejó el instalador (igual en Mac y en Windows)
os.environ["PATH"] = os.pathsep.join([os.path.join(HB, "bin"), os.path.join(HB, "node", "bin"), os.path.join(HB, "node"), os.path.dirname(PY), os.environ.get("PATH", "")])
if os.path.exists(os.path.join(HB, "chrome.txt")): os.environ.setdefault("CHROME", open(os.path.join(HB, "chrome.txt")).read().strip())
run =lambda *a, **k: subprocess.run(*a, check=True, cwd=RAIZ, **k)


def proyecto(nombre):
    P = os.path.join(RAIZ, "proyectos", nombre)
    if not os.path.isdir(P): sys.exit(f"✗ no existe el proyecto {nombre} (primero: editar.py nuevo <video>)")
    return P


def ffprobe(f, campos):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", campos, "-of", "json", f], capture_output=True, text=True).stdout
    return json.loads(o or "{}")


def duracion(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
    return float(o) if o and o != "N/A" else 0.0


def audio(f, sr=16000, ss=0, t=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f] + (["-t", str(t)] if t else []) + ["-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-9) if len(x) else -120.0


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ ]+", " ", t).split()


def whisper(wav, prompt=None):
    import mlx_whisper  # en Windows/Linux es el reemplazo de plataforma/ (faster-whisper con la misma interfaz)
    return mlx_whisper.transcribe(wav, path_or_hf_repo=modelo_voz(),
                                  language=KIT.get("idioma", "es"), word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt)


# nombres que Whisper casi siempre escribe mal en español («Cloud» por Claude): van siempre en la pista de transcripción y se corrigen solos
NOMBRES_BASE = ["Claude", "Claude Code", "ChatGPT", "Instagram", "TikTok", "YouTube", "CapCut", "WhatsApp"]
CAMBIA_BASE = {"cloud": "Claude", "claud": "Claude", "clode": "Claude", "cloude": "Claude", "clawd": "Claude", "chatgpt": "ChatGPT", "capcat": "CapCut", "tiktok": "TikTok"}
NO_ANTES = {"google", "amazon", "aws", "microsoft", "oracle", "icloud"}   # «Google Cloud» sí es la nube


def prompt_nombres(P):
    m = json.load(open(os.path.join(P, "metodo.json")))
    n = list(dict.fromkeys(NOMBRES_BASE + KIT.get("nombres", []) + m.get("nombres", [])))
    return ", ".join(n) if n else None


# ------------------------------------------------------------------ nuevo
def nuevo(video, nombre=None):
    video = os.path.abspath(os.path.expanduser(video))
    if not os.path.exists(video): sys.exit(f"✗ no encuentro {video}")
    nombre = nombre or re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(video))[0].lower()).strip("-")
    P = os.path.join(RAIZ, "proyectos", nombre); os.makedirs(os.path.join(P, "corte"), exist_ok=True)
    info = ffprobe(video, "stream=width,height,color_transfer:stream_side_data=rotation")["streams"][0]
    w, h = info["width"], info["height"]
    rot = next((abs(int(d.get("rotation", 0))) for d in info.get("side_data_list", []) if "rotation" in d), 0)
    if rot in (90, 270): w, h = h, w
    if w / h > .6:  # horizontal o 3:4 → recorte a 9:16 centrado (cx se ajusta mirando crudo.jpg: 0 = izquierda, 1 = derecha)
        recorte = {"vertical": True, "cx": .5, "vf": "crop=ih*9/16:ih:(iw-ih*9/16)*0.5:0,scale=1080:1920"}
    else:
        recorte = {"vertical": True} if abs(w / h - 9 / 16) < .02 else {"vertical": True, "vf": f"crop=iw:iw*16/9:0:(ih-iw*16/9)/2,scale=1080:1920"}
    hdr = info.get("color_transfer") in ("arib-std-b67", "smpte2084")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(min(3, duracion(video) / 2)), "-i", video, "-frames:v", "1", "-vf", "scale=-2:720",
                    os.path.join(P, "crudo.jpg")], check=True)
    print(f"▸ {os.path.basename(video)} · {w}x{h}{' · HDR (se pasa a color normal al cortar)' if hdr else ''} · {duracion(video):.1f} s", flush=True)

    # 1) transcripción completa con tiempos por palabra (la usa el corte para no cortar palabras)
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    nombres = ", ".join(dict.fromkeys(NOMBRES_BASE + KIT.get("nombres", [])))
    print("▸ transcribiendo el crudo…", flush=True)
    r = whisper(wav, nombres)
    words = [{"w": x["word"].strip(), "s": round(x["start"], 3), "e": round(x["end"], 3)} for s in r["segments"] for x in s.get("words", [])]
    json.dump(words, open(os.path.join(P, "corte", "words.json"), "w"), ensure_ascii=False)

    # 2) regiones de voz por energía, cada una transcrita sola (Whisper de corrido junta las frases repetidas)
    x = np.frombuffer(wave.open(wav).readframes(10 ** 10), np.int16).astype(np.float64) / 32768; hop = 1600
    e = np.array([db(x[i:i + hop]) for i in range(0, len(x) - hop, hop)])
    voz, R, i = e > np.percentile(e, 90) - 24, [], 0
    while i < len(voz):
        if voz[i]:
            j = fin = i
            while j < len(voz) and (voz[j] or j - fin < 5):
                if voz[j]: fin = j
                j += 1
            if fin - i >= 2: R.append([i / 10, (fin + 1) / 10])
            i = j
        else: i += 1
    print(f"▸ {len(R)} frases: transcribiendo cada una por separado…", flush=True)
    F = []
    for a, b in R:
        seg = np.concatenate([np.zeros(5000), x[int(a * 16000):int(b * 16000)], np.zeros(5000)])
        t = os.path.join(tmp, "t.wav"); wv = wave.open(t, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(16000)
        wv.writeframes((seg * 32767).astype(np.int16).tobytes()); wv.close()
        txt = whisper(t, nombres)["text"].strip()
        F.append({"a": a, "b": b, "db": round(float(np.percentile(e[int(a * 10):int(b * 10)], 90)), 1), "texto": txt})
    # 3) marcas: retomas (la frase se repite después), voz baja (otra persona / dictado), ruido sin palabras
    ref = np.median([f["db"] for f in F if len(norm(f["texto"])) >= 3] or [0])
    for k, f in enumerate(F):
        f["marcas"] = []; nk = norm(f["texto"])
        if len(nk) == 0 or (len(nk) <= 1 and f["b"] - f["a"] < 1): f["marcas"].append("ruido"); continue
        if f["db"] < ref - 5: f["marcas"].append("voz_baja")
        for j in range(k + 1, min(k + 8, len(F))):
            nj = norm(F[j]["texto"])
            if not nj: continue
            parecido = difflib.SequenceMatcher(None, nk, nj[:len(nk) + 3]).ratio()
            if parecido > .6 or (len(nk) >= 3 and nk[:3] == nj[:3]):
                f["marcas"].append(f"retoma_de_{j}"); break
        rep = [i for i in range(len(nk) - 3) if " ".join(nk[i:i + 4]) in " ".join(nk[i + 4:])]
        if rep: f["marcas"].append("repite_adentro")
        if "voz_baja" in f["marcas"] and any(m.startswith("retoma") for m in f["marcas"]): f["marcas"].append("dictado")
    # 3b) relleno (muletillas) y candidatos a GANCHO: el testimonio abre con su mejor parte y luego sigue el flujo normal
    MUL = {"eh", "este", "pues", "bueno", "osea", "digamos", "verdad", "mmm", "em", "eee", "mm", "ajá", "aja"}
    for f in F:
        nk = norm(f["texto"]); ms = [x for x in nk if x in MUL] + (["osea"] if "o sea" in " ".join(nk).replace("  ", " ") else [])
        if not f["marcas"] and nk and (len(ms) / max(1, len(nk)) >= .22 and len(nk) >= 4 or len(nk) <= 2): f["marcas"].append("relleno")
    FUERTE = {"nunca", "siempre", "increible", "cambio", "primera", "aprendi", "descubri", "sorprendio", "mejor", "gracias", "transformo", "resultado", "resultados", "dinero", "ventas",
              "clientes", "miedo", "decidi", "impresionante", "wow", "imposible", "error", "secreto", "vida", "negocio", "crecer", "inversion", "valio", "recomiendo", "experiencia"}
    CONTEXTO = {"y", "pero", "entonces", "porque", "eso", "esto", "ello", "tambien", "ademas", "asi"}
    cand = []
    for k, f in enumerate(F):
        nk = norm(f["texto"]); d = f["b"] - f["a"]
        if f["marcas"] or not 5 <= len(nk) <= 30 or not 2.5 <= d <= 10: continue
        sc = 2 * min(3, sum(1 for x in nk if x in FUERTE)) + (2 if re.search(r"\d", f["texto"]) else 0) + (1 if "?" in f["texto"] else 0) + max(0, min(2, (f["db"] - ref) / 2)) + (1 if re.search(r"[.!?]$", f["texto"].strip()) else 0)
        if nk[0] in CONTEXTO: sc -= 2
        if k == 0: sc += .5
        cand.append((round(sc, 1), k))
    ganchos = sorted(cand, reverse=True)[:5]
    json.dump(F, open(os.path.join(P, "crudo.json"), "w"), ensure_ascii=False, indent=1)
    # 3c) palabras que se grabaron muy bajas (en las frases buenas): avisar AHORA, que todavía se puede regrabar
    sys.path.insert(0, os.path.join(RAIZ, "estilo-cine")); from sonda import nivel_palabras
    bajas = [(w, d) for w, d in zip(words, nivel_palabras(x, 16000, [(w["s"], w["e"]) for w in words])["falta"]) if d and any(not f["marcas"] and f["a"] - .3 <= w["s"] <= f["b"] + .3 for f in F)] if len(words) >= 4 else []
    # propuesta de tramos: las frases buenas (la última toma de cada una, sin voces ajenas ni ruidos), unidas si van seguidas
    buenas = [f for f in F if not f["marcas"]]
    tramos = []
    for f in buenas:
        a, b = round(max(0, f["a"] - .05), 2), round(f["b"] + .05, 2)
        if tramos and a - tramos[-1][1] < .6 and F.index(f) == F.index(prev) + 1: tramos[-1][1] = b
        else: tramos.append([a, b])
        prev = f
    M = {"camara": video, "recorte": recorte, "tramos": tramos, "nombres": [], "cambia": {}}
    mp = os.path.join(P, "metodo.json")
    if os.path.exists(mp):  # no pisar lo que ya se ajustó a mano
        viejo = json.load(open(mp)); M = {**M, **{k: v for k, v in viejo.items() if k in ("nombres", "cambia", "recorte")}}
    json.dump(M, open(mp, "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(P, "crudo.txt"), "w") as fo:
        for k, f in enumerate(F):
            fo.write(f"#{k:<3} {f['a']:7.2f}–{f['b']:7.2f}  [{f['db']:5.1f} dB]  {f['texto']}" + (f"   ⚠ {' '.join(f['marcas'])}" if f["marcas"] else "") + "\n")
        if ganchos:
            fo.write("\nPOSIBLES GANCHOS (heurística: palabras de resultado/emoción, cifras, volumen; tú decides con el oído y el sentido):\n")
            for sc, k in ganchos: fo.write(f"  #{k:<3} puntaje {sc:>4}  {F[k]['a']:.2f}–{F[k]['b']:.2f}  {F[k]['texto']}\n")
        if bajas:
            fo.write("\nPALABRAS GRABADAS MUY BAJAS (casi no se oyen; suele ser la última de la frase, al bajar la voz o alejar el celular). DÍSELO a la persona antes de editar:\n")
            for w, d in bajas:
                fo.write(f"  {w['s']:7.2f} s  «{w['w'].strip(' .,;:!?¿¡')}»  {d:.0f} dB bajo lo normal → " + ("la mezcla la sube sola; queda un poco más suave y con más ruido de fondo\n" if d <= 17 else "ni subiéndola queda bien: conviene regrabar esa frase\n"))
    print(open(os.path.join(P, "crudo.txt")).read())
    print(f"✓ proyectos/{nombre}: crudo.txt (frases), metodo.json con {len(tramos)} tramos propuestos, crudo.jpg (encuadre)")
    print("  Siguiente: revisa los tramos (última toma completa de cada frase, nada de voz_baja/dictado/ruido) → editar.py cortar", nombre)


def base(nombre):
    """escenas.json mínimo y SIEMPRE coherente con la voz: una escena por idea (pausa > 0.55 s o ~12 palabras), textos de 2 líneas
    (la 1.ª chica, la 2.ª gigante), abajo (y .76) para no tapar la cara. Claude le añade luego animaciones, chips, logos, CTA…"""
    P = proyecto(nombre); W = json.load(open(os.path.join(P, "voz", "palabras.json")))
    grupos, g = [], []
    for k, w in enumerate(W):
        g.append(k)
        fin = k == len(W) - 1 or W[k + 1]["a"] - w["b"] > .3 or len(g) >= 5 or (w["t"].endswith((".", "?", "!")) and len(g) >= 2)
        if fin: grupos.append(g); g = []
    k = 0   # un texto que dura menos de 0.6 s en pantalla no se alcanza a leer: se junta con el siguiente (máx. 7 palabras)
    while k < len(grupos) - 1:
        if W[grupos[k][-1]]["b"] - W[grupos[k][0]]["a"] < .6 and len(grupos[k]) + len(grupos[k + 1]) <= 7: grupos[k] += grupos.pop(k + 1)
        else: k += 1
    if len(grupos) > 1 and W[grupos[-1][-1]]["b"] - W[grupos[-1][0]]["a"] < .6: grupos[-1] = grupos[-2] + grupos.pop()   # (grupos[-2] += grupos.pop() escribía en la casilla equivocada y duplicaba la última frase)
    k = 0   # una palabra sola («Y», «El», «Todo») no se lee como idea y sale gigante: se pega a la siguiente (o a la anterior si es la última)
    while k < len(grupos):
        if len(grupos[k]) == 1 and len(grupos) > 1:
            if k + 1 < len(grupos): grupos[k + 1] = grupos[k] + grupos[k + 1]; grupos.pop(k); continue
            grupos[k - 1] += grupos.pop(k); break
        k += 1
    out = []
    for gi in grupos:
        t = [W[k]["t"] for k in gi]
        if len(t) == 1: lin = [t[0]]
        else:
            m = max(1, len(t) // 2); lin = ["-" + " ".join(t[:m]), " ".join(t[m:])]
        out.append({"y": .76, "lineas": lin})
    escenas, cur, n = [], [], 0
    for k, gp in enumerate(out):
        cur.append(gp); n += len(grupos[k])
        sig = grupos[k + 1][0] if k + 1 < len(grupos) else None
        if sig is None or n >= 12 or W[sig]["a"] - W[grupos[k][-1]]["b"] > .55:
            escenas.append({"visual": "persona", "tema": "claro", "grupos": cur}); cur, n = [], 0
    ej = os.path.join(P, "escenas.json"); antes = json.load(open(ej)) if os.path.exists(ej) else {}
    json.dump({**{k: antes[k] for k in ("estilo", "acento") if antes.get(k)}, "escenas": escenas}, open(ej, "w"), ensure_ascii=False, indent=1)   # el aspecto elegido se conserva
    print(f"✓ proyectos/{nombre}/escenas.json · {len(escenas)} escenas · {len(out)} textos · {len(W)} palabras. Añade animaciones (guia/GUIA.md), prueba con editar.py fotos y corre editar.py terminar {nombre}")


def ver(nombre, a, b):
    P = proyecto(nombre); a, b = float(a), float(b)
    for w in json.load(open(os.path.join(P, "corte", "words.json"))):
        if w["e"] > a and w["s"] < b: print(f"{w['s']:7.2f}–{w['e']:6.2f}  {w['w']}")


# ------------------------------------------------------------------ cortar + filtros
def palabras_en(words, a, b):
    return [w for w in words if w["e"] > a + .04 and w["s"] < b - .04]


def cortar(nombre):
    P = proyecto(nombre); mp = os.path.join(P, "metodo.json"); M = json.load(open(mp))
    if not M.get("tramos"): sys.exit("✗ metodo.json no tiene tramos")
    words = json.load(open(os.path.join(P, "corte", "words.json")))
    for vuelta in range(3):
        run([PY, "estilo-cine/metodo_corte.py", P])
        piezas = json.load(open(os.path.join(P, "corte", "mapa.json")))["piezas"]
        cambio = False; nuevos = []
        for tr in M["tramos"]:
            dentro = [p for p in piezas if p[0] >= tr[0] - .2 and p[1] <= tr[1] + .2]
            # FILTRO 1: pedazo sin palabras (ruido, respiración, golpe) → se quita partiendo el tramo
            ruido = [p for p in dentro if not palabras_en(words, *p)]
            # FILTRO 2: pedazo de menos de 0.6 s con palabras → el tramo va de una sola pieza (nada de tomas de medio segundo)
            corto = [p for p in dentro if p[1] - p[0] < .6 and palabras_en(words, *p)]
            if ruido:
                cambio = True; a = tr[0]
                for p in ruido:
                    if p[0] - a > .3: nuevos.append([round(a, 3), round(p[0], 3)])
                    a = p[1]
                if tr[1] - a > .3: nuevos.append([round(a, 3), round(tr[1], 3)])
                print(f"  filtro: quito {len(ruido)} pedazo(s) sin palabras en {tr[0]:.2f}–{tr[1]:.2f}")
                continue
            if corto and "entero" not in tr:
                cambio = True; tr = list(tr) + ["entero"]; print(f"  filtro: {tr[0]:.2f}–{tr[1]:.2f} va entero (tenía un pedazo de {corto[0][1] - corto[0][0]:.2f} s)")
            nuevos.append(tr)
        if not cambio: break
        M["tramos"] = nuevos; json.dump(M, open(mp, "w"), ensure_ascii=False, indent=1)
    piezas = json.load(open(os.path.join(P, "corte", "mapa.json")))["piezas"]
    avisos = []
    # FILTRO 3: voz de otra persona — un pedazo bastante más bajo que el resto
    cam = os.path.join(P, "corte", "cam.mov"); x = audio(cam); t = 0; niveles = []
    for a, b in piezas:
        d = b - a; niveles.append((t, t + d, db(x[int(t * 16000):int((t + d) * 16000)]))); t += d
    med = np.median([n for _, _, n in niveles])
    for a, b, n in niveles:
        if n < med - 6: avisos.append(f"voz baja en {a:.2f}–{b:.2f} s del corte ({n - med:+.0f} dB): ¿otra persona o fuera de cuadro? Revisa crudo.txt")
    # FILTRO 4: silencios dentro del corte (> 0.45 s, o lo que se pidió conservar con metodo.json › pausa)
    largo = max(.45, float(M.get("pausa", .32)) + .1)
    hop = 160; e = np.array([db(x[i:i + hop]) for i in range(0, len(x) - hop, hop)]); umbral = np.percentile(e, 90) - 28; i = 0
    while i < len(e):
        if e[i] < umbral:
            j = i
            while j < len(e) and e[j] < umbral: j += 1
            if (j - i) * .01 > largo and i > 20 and j < len(e) - 20: avisos.append(f"silencio de {(j - i) * .01:.2f} s en {i * .01:.2f} s del corte")
            i = j
        else: i += 1
    # transcripción del corte (subtítulos) + correcciones de nombres
    pr = prompt_nombres(P)
    run([PY, "estilo-cine/transcribir.py", P] + (["--prompt", pr] if pr else []), stdout=subprocess.DEVNULL)
    vp = os.path.join(P, "voz", "palabras.json"); W = json.load(open(vp))
    cambia = {**CAMBIA_BASE, **{k.lower(): v for k, v in KIT.get("cambia", {}).items()}, **{k.lower(): v for k, v in M.get("cambia", {}).items()}}
    for k, w in enumerate(W):
        base = re.sub(r"[^\wáéíóúñü]", "", w["t"].lower())
        if base in cambia and not (k and re.sub(r"[^\wáéíóúñü]", "", W[k - 1]["t"].lower()) in NO_ANTES):
            w["t"] = re.sub(re.escape(re.sub(r'[^\wáéíóúñü]', '', w["t"])), cambia[base], w["t"], flags=re.I)
    json.dump(W, open(vp, "w"), ensure_ascii=False, indent=1)
    # FILTRO 5: palabras perdidas o cortadas — lo que se oye en el corte contra lo que decía el crudo en esos tramos
    esperado = [cambia.get(re.sub(r"[^\wáéíóúñü]", "", w["w"].lower()), w["w"]) for p in piezas for w in words if p[0] - .02 <= (w["s"] + w["e"]) / 2 <= p[1] + .02]
    A, B = norm(" ".join(esperado)), norm(" ".join(w["t"] for w in W))
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op in ("delete", "replace") and i2 - i1 <= 4: avisos.append(f"posible palabra cortada o perdida: «{' '.join(A[i1:i2])}» → «{' '.join(B[j1:j2])}»")
    # FILTRO 6: frase repetida en el corte (una retoma que se coló)
    vistos = {}
    for k in range(len(B) - 4):
        g = " ".join(B[k:k + 5])
        if g in vistos and k - vistos[g] > 5: avisos.append(f"se repite «{g}»: ¿retoma que se coló? (palabras {vistos[g]} y {k})"); break
        vistos.setdefault(g, k)
    print(f"\n✓ corte: {len(piezas)} pedazos · {sum(b - a for a, b in piezas):.1f} s · {len(W)} palabras → voz/palabras.json")
    print("\n".join("  ⚠ " + a for a in avisos) if avisos else "  ✓ filtros de corte sin avisos")
    with open(os.path.join(P, "voz", "palabras.txt"), "w") as fo:
        fo.write(" ".join(f"{i}:{w['t']}@{w['a']:.2f}" for i, w in enumerate(W)) + "\n")
    print(f"  Texto con tiempos: proyectos/{nombre}/voz/palabras.txt")
    ej = os.path.join(P, "escenas.json")
    if not os.path.exists(ej): globals()["base"](nombre)   # dentro de cortar, `base` es una variable local
    else:   # ya hay escenas con animaciones: no se pisan; armar.py avisa si el texto dejó de cuadrar con la voz
        print(f"  escenas.json ya existe y se respeta. Si el corte cambió palabras, ajusta sus textos (o rehazlo desde cero con: editar.py base {nombre})")


# ------------------------------------------------------------------ preparar
def preparar(nombre):
    P = proyecto(nombre); piel = KIT.get("piel", {})
    f, o = float(piel.get("fuerza", .45)), float(piel.get("ojeras", .4))
    if f > .5 or o > .5: print(f"  ⚠ el filtro de piel se limita a lo tenue: fuerza {min(f, .5)} y ojeras {min(o, .5)} (pediste {f} y {o}); más se ve exagerado y raro")
    run([PY, "estilo-cine/preparar.py", P, "--fuerza", str(min(f, .5)), "--suave", str(piel.get("suave", .8)),
         "--color", str(piel.get("color", 0)), "--ojeras", str(min(o, .5))])


# ------------------------------------------------------------------ armar
def armar(nombre):
    P = proyecto(nombre)
    run([PY, "editor/armar.py", P])


def fotos(nombre, tiempos):
    P = proyecto(nombre)
    cj, ej = os.path.join(P, "cine.json"), os.path.join(P, "escenas.json")
    if not os.path.exists(cj) or os.path.getmtime(ej) > os.path.getmtime(cj): armar(nombre)   # si cambiaste escenas.json, las fotos salen de lo nuevo
    run(["node", "estilo-cine/render.mjs", P, "--stills", ",".join(tiempos)])


def estilos(nombre, seg=None):
    """El mismo cuadro del video en cada aspecto, en una sola hoja: la persona elige viendo SU video, no una descripción."""
    P = proyecto(nombre)
    if not glob.glob(os.path.join(P, "cuadros_pro", "*.jpg")): preparar(nombre)
    armar(nombre)
    C = json.load(open(os.path.join(P, "cine.json"))); W = json.load(open(os.path.join(P, "voz", "palabras.json")))
    if seg is None:   # el texto de dos líneas que más tiempo se queda completo en pantalla (para verlo entero, no a medio entrar)
        iw, mejor = 0, (0, W[min(3, len(W) - 1)]["a"] + .3)
        for e in C["escenas"]:
            for gp in e["grupos"]:
                n = sum(len(l.lstrip("-*~^").split()) for l in gp["lineas"])
                if n and len(gp["lineas"]) > 1 and e.get("visual") == "persona":
                    ult = W[iw + n - 1]["a"]; quieto = (W[iw + n]["a"] if iw + n < len(W) else W[-1]["b"] + .4) - ult
                    if quieto > mejor[0]: mejor = (quieto, ult + min(.4, quieto * .6))
                iw += n
        seg = mejor[1]
    seg = float(seg); ES = {}
    for f in (os.path.join(RAIZ, "estilo-cine", "estilos.json"), os.path.join(RAIZ, "config", "estilos.json")):   # los de fábrica y los propios de la persona
        if os.path.exists(f): ES.update(json.load(open(f, encoding="utf-8")))
    nombres = [k for k in ES if not k.startswith("_")]
    fotos_ = []
    for k in nombres:
        run(["node", "estilo-cine/render.mjs", P, "--estilo", k, "--etiqueta", ES[k].get("nombre", k), "--muestra", "--stills", f"{seg:.2f}"])
        fotos_.append(os.path.join(P, "salida", f"codigo_{k}_{seg:.2f}.png"))
    col = 3; hoja = os.path.join(P, "salida", "estilos.jpg")
    filtro = "".join(f"[{i}]scale=540:960[v{i}];" for i in range(len(fotos_))) + "".join(f"[v{i}]" for i in range(len(fotos_))) + \
        f"xstack=inputs={len(fotos_)}:layout=" + "|".join(f"{(i % col) * 540}_{(i // col) * 960}" for i in range(len(fotos_))) + ":fill=black"
    run(["ffmpeg", "-v", "error", "-y"] + [x for f in fotos_ for x in ("-i", f)] + ["-filter_complex", filtro, "-frames:v", "1", "-q:v", "3", hoja])
    for f in fotos_: os.remove(f)
    print(f"✓ {hoja}\n  El segundo {seg:.2f} del video en cada aspecto: " + " · ".join(ES[k].get('nombre', k) for k in nombres) +
          f".\n  Ábrela, enséñasela a la persona y pon el que elija en proyectos/{nombre}/escenas.json: \"estilo\": \"<nombre en minúsculas, sin acento>\"")


BLQ = lambda P: os.path.join(P, "salida", "_bloques_redes")


def render(nombre, rehacer=None):
    P = proyecto(nombre); C = json.load(open(os.path.join(P, "cine.json")))
    n = len(glob.glob(os.path.join(P, "cuadros_pro", "*.jpg")))
    if not n or n != C["persona"]["n"]: sys.exit("✗ faltan cuadros: corre editar.py preparar y luego armar")
    run(["node", "estilo-cine/render.mjs", P, "--bloques"] + (rehacer or []))
    out = os.path.join(P, C["salida"])
    for f in ("voz/palabras.json", "cine.json"): shutil.copyfile(os.path.join(P, f), os.path.join(BLQ(P), os.path.basename(f)))   # para saber después qué cambió
    open(os.path.join(BLQ(P), "codigo.txt"), "w").write(huella_codigo())
    if duracion(out) < duracion(os.path.join(P, "corte", "cam.mov")) - .5: sys.exit(f"✗ el render quedó incompleto: {out}")


def mezcla(nombre):
    P = proyecto(nombre); run([PY, "editor/mezcla.py", P])


def rangos_rehechos(P):
    f = os.path.join(BLQ(P), "rehechos.json")
    if not os.path.exists(f): return None
    R = json.load(open(f)); return None if R.get("completo") else R["rangos"]


def leer_bloques(P, fin, rangos):
    """Vuelve a leer con Vision (cara + texto real) SOLO los cuadros de los bloques rehechos y los pega en revision/_fotogramas.json.
    Lo que no cambió ya estaba leído: así revisar el video completo después de una corrección tarda segundos, no minutos."""
    FJ = os.path.join(P, "revision", "_fotogramas.json"); FB = [os.path.join(RAIZ, 'plataforma', 'mac', 'bin', 'fotogramas')] if sys.platform == 'darwin' else [sys.executable, os.path.join(RAIZ, 'plataforma', 'fotogramas.py')]
    if not rangos or not os.path.exists(FJ) or not os.path.exists(FB[-1]):
        if os.path.exists(FJ): os.remove(FJ)   # sin datos previos: revisar_final lee todo el video
        return
    D = json.load(open(FJ)); fps = D["fps"]; FR = D["f"]; tmp = tempfile.mkdtemp()
    for a, b in rangos:
        i0, i1 = int(round(a * fps)), min(len(FR), int(round(b * fps)))
        if i1 <= i0: continue
        seg, sj = os.path.join(tmp, "seg.mp4"), os.path.join(tmp, "seg.json")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fin, "-ss", f"{i0 / fps:.4f}", "-frames:v", str(i1 - i0), "-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", seg], check=True)
        subprocess.run(FB + [seg, sj], check=True, capture_output=True)
        for k, fr in enumerate(json.load(open(sj))["f"][:i1 - i0]):
            fr["i"] = i0 + k; fr["t"] = round((i0 + k) / fps, 3); FR[i0 + k] = fr
    json.dump(D, open(FJ, "w")); shutil.rmtree(tmp, ignore_errors=True)   # escrito DESPUÉS del video: revisar_final lo reutiliza
    print(f"  releí {sum(min(len(FR), round(b * fps)) - round(a * fps) for a, b in rangos)} cuadros de los bloques corregidos (el resto ya estaba leído)")


def revisar(nombre, rangos=None):
    """Corre las medidas automáticas, una tras otra, y escribe revision/REPORTE.md. Devuelve 1 si alguna encuentra un error.
    Con `rangos` (una corrección): muestra primero lo que encontró en los bloques corregidos y después en el resto del video."""
    P = proyecto(nombre); fin = json.load(open(os.path.join(P, "entrega.json")))["video"]
    pasos = [("Cuadro por cuadro (imagen, destellos, audio, zona segura)", [PY, "revision/revisar_final.py", os.path.join(P, "revision"), fin]),
             ("Texto sobre la cara y zona segura", [PY, "editor/revisar_texto.py", P]),
             ("Audio final (palabras comidas, texto vs audio, música)", [PY, "editor/revisar_audio.py", P]),
             ("Ortografía y nombres", [PY, "editor/revisar_subs.py", P]),
             ("Ritmo y animaciones", [PY, "editor/revisar_ritmo.py", P]),
             ("Piel y color", [PY, "editor/revisar_piel.py", P]),
             ("Archivo de entrega (contrato: tamaño, cuadros por segundo, audio, volumen, nombre)", [PY, "editor/revisar_entrega.py", P])]
    res, buf = [], ["# Reporte de revisión automática\n", f"Video: `{fin}`\n"]
    # el audio solo cambia si cambió el corte o la mezcla: si es idéntico al de la vuelta anterior, su revisión (la más lenta) se reutiliza
    huella = subprocess.run(["ffmpeg", "-v", "error", "-i", fin, "-map", "0:a", "-f", "md5", "-"], capture_output=True, text=True).stdout.strip()
    CA = os.path.join(P, "revision", "_audio_previo.json"); previo = json.load(open(CA)) if os.path.exists(CA) else {}
    lineas = []
    for titulo, cmd in pasos:
        print(f"\n━━ {titulo} ━━", flush=True)
        if titulo.startswith("Audio final") and huella and previo.get("huella") == huella:
            r = subprocess.CompletedProcess(cmd, previo["codigo"], previo["salida"] + "  (audio idéntico al de la vuelta anterior: se reutiliza su revisión)\n", "")
        else:
            r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
            if titulo.startswith("Audio final"): json.dump({"huella": huella, "codigo": r.returncode, "salida": r.stdout}, open(CA, "w"), ensure_ascii=False)
        if r.returncode: lineas += [l.strip() for l in (r.stdout or "").splitlines() if re.search(r"\d+\.\d+\s*s", l) and not l.strip().startswith("⚠")]
        out = (r.stdout or "") + ("\n" + r.stderr[-1500:] if r.returncode and r.stderr else "")
        print(r.stdout, end=""); 
        if r.returncode and r.stderr: print(r.stderr[-1500:])
        res.append(r.returncode); buf += [f"## {'✓' if not r.returncode else '✗'} {titulo}\n", "```", "\n".join(l for l in out.splitlines() if not l.startswith("INFO") and "fotogramas…" not in l)[-3000:], "```\n"]
    malos = [p[0] for p, c in zip(pasos, res) if c]
    if rangos:   # primero los bloques corregidos, después el resto
        def en_bloques(l):
            ts = [tuple(map(float, m)) for m in re.findall(r"(\d+\.\d+)\s*[–-]\s*(\d+\.\d+)\s*s", l)] or [(float(x), float(x)) for x in re.findall(r"(\d+\.\d+)\s*s", l)]
            return any(x <= b + .05 and y >= a - .05 for x, y in ts for a, b in rangos)
        dentro, fuera = [l for l in lineas if en_bloques(l)], [l for l in lineas if not en_bloques(l)]
        txt = ", ".join(f"{a:.1f}–{b:.1f} s" for a, b in rangos)
        print(f"\n━━ 1) BLOQUES CORREGIDOS ({txt}) ━━\n" + ("\n".join("  ✗ " + l for l in dentro) if dentro else "  ✓ sin errores"))
        print("━━ 2) RESTO DEL VIDEO ━━\n" + ("\n".join("  ✗ " + l for l in fuera) + "\n  → arréglalo con `editar.py arreglar " + nombre + " <tramo>` (solo ese bloque)" if fuera else "  ✓ sin errores"))
        buf.insert(2, f"**Ronda de corrección** · bloques rehechos: {txt} · errores en esos bloques: {len(dentro)} · en el resto: {len(fuera)}\n")
    buf.append("## Resultado\n" + ("Todos los revisores automáticos pasaron." if not malos else "**Con errores:** " + "; ".join(malos)))
    open(os.path.join(P, "revision", "REPORTE.md"), "w").write("\n".join(buf))
    print(f"\n{'✓ Todos los revisores automáticos pasaron' if not malos else '✗ Con errores: ' + '; '.join(malos)}. Reporte: proyectos/{nombre}/revision/REPORTE.md")
    print(f"Hojas de contacto: proyectos/{nombre}/revision/revision_final/ (marco rojo = problema). Siguiente: editar.py revisores {nombre}")
    return 1 if malos else 0


def piso_usuario():
    """El «Piso de calidad» de la bitácora de gusto de la persona, si tiene una: lo que ya corrigió más de una vez. La ruta sale de
    config/kit.json › "bitacora" o del perfil de video (~/.config/video/perfil.json › herramientas.bitacora_de_gusto). Sin bitácora, cadena vacía."""
    ruta = KIT.get("bitacora")
    if not ruta:
        try: ruta = json.load(open(os.path.expanduser("~/.config/video/perfil.json")))["herramientas"]["bitacora_de_gusto"]
        except (OSError, ValueError, KeyError, TypeError): return ""
    try: lineas = open(os.path.expanduser(ruta), encoding="utf-8").read().splitlines()
    except OSError: return ""
    ini = next((i for i, l in enumerate(lineas) if re.match(r"##\s+piso de calidad", l, re.I)), None)
    if ini is None: return ""
    fin = next((i for i in range(ini + 1, len(lineas)) if lineas[i].startswith("## ")), len(lineas))
    return "\n".join(lineas[ini + 1:fin]).strip()


def revisores(nombre, rangos=None):
    """Un revisor por sentido, en proyectos/<nombre>/revision/revisores/: 01-imagen.md (un subagente de Claude que mira la evidencia) y
    02-oido.md (el encargo para un modelo que escucha el video). El archivo de entrega ya lo midió `revisar`.
    En una ronda de corrección (`rangos`): UN solo revisor que mira cuadro a cuadro los bloques rehechos y sus orillas."""
    import cv2
    P = proyecto(nombre); R = os.path.join(P, "revision"); E = os.path.join(R, "evidencia"); D = os.path.join(R, "revisores"); os.makedirs(E, exist_ok=True); os.makedirs(D, exist_ok=True)
    fin = json.load(open(os.path.join(P, "entrega.json")))["video"]; C = json.load(open(os.path.join(P, "cine.json"))); W = json.load(open(os.path.join(P, "voz", "palabras.json")))
    piezas = json.load(open(os.path.join(P, "corte", "mapa.json")))["piezas"]; dur = duracion(fin); cap = cv2.VideoCapture(fin)

    def cuadro(t, ancho=270):
        cap.set(cv2.CAP_PROP_POS_MSEC, max(0, min(dur - .05, t)) * 1000); ok, im = cap.read()
        if not ok: im = np.zeros((480, 270, 3), np.uint8)
        im = cv2.resize(im, (ancho, int(im.shape[0] * ancho / im.shape[1]))); cv2.putText(im, f"{t:.2f}s", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2); return im

    def hoja(nombre_f, tiempos, por_fila=6, ancho=270):
        ims = [cuadro(t, ancho) for t in tiempos]
        while len(ims) % por_fila: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(E, nombre_f), np.vstack([np.hstack(ims[i:i + por_fila]) for i in range(0, len(ims), por_fila)])); return os.path.join(E, nombre_f)
    cortes, t = [], 0.0
    for a, b in piezas[:-1]: t += b - a; cortes.append(t)
    iw, ini_esc, mid = 0, [], []
    for e in C["escenas"]:
        n = sum(len(l.lstrip("-*~^").split()) for gp in e["grupos"] for l in gp["lineas"]); ws = W[iw:iw + n]; iw += n
        if ws: ini_esc.append(ws[0]["a"] + .3); mid.append((ws[0]["a"] + ws[-1]["b"]) / 2)
    if rangos:
        ts = sorted({round(x, 2) for a, b in rangos for x in np.arange(max(0, a - .4), min(dur, b + .4), .1)})
        if len(ts) > 96: ts = ts[::int(np.ceil(len(ts) / 96))]
        hb = hoja("bloques_corregidos.jpg", ts, 8, 200); txt = ", ".join(f"{a:.1f}–{b:.1f} s" for a, b in rangos)
        open(os.path.join(D, "04-correccion.md"), "w").write(
            f"# Revisor de la corrección\n\nEres un revisor independiente. Claude corrigió un video y rehízo SOLO estos tramos: **{txt}**. Nadie te dice qué opina el editor.\n\n"
            f"## Evidencia (ábrela y mírala de verdad)\n- `{hb}` (un cuadro cada 0.1 s de cada tramo, con medio segundo de orilla antes y después)\n- `{os.path.join(R, 'REPORTE.md')}` (lo que encontraron los revisores automáticos)\n"
            f"- `{os.path.join(P, 'escenas.json')}` y `{os.path.join(P, 'voz', 'palabras.txt')}`\n\n## Qué revisas\n1. Que el error que se corrigió ya no está (lee la sección «Ronda de corrección» del reporte).\n"
            "2. Que en esos tramos no apareció nada nuevo: texto sobre la cara, texto fuera de la zona segura, animación cortada, cuadro negro o un salto.\n"
            "3. Que las ORILLAS de cada tramo se ven continuas: el cuadro de antes y el de después del bloque no brincan (color, posición, animación).\n"
            "4. Que el resto del video no tiene errores nuevos según el REPORTE.\n\nResponde `APROBADO` o la lista de problemas con su segundo exacto.\n")
        open(os.path.join(D, "00-COMO-USARLOS.md"), "w").write(
            f"# Ronda de corrección ({txt})\n\nLanza **un solo** subagente independiente con: `Lee y sigue TODAS las instrucciones de {os.path.join(D, '04-correccion.md')}.`\n"
            "El revisor de imagen ya miró el video completo en la primera vuelta; en una corrección no se vuelve a lanzar. Si cambió el corte, el oído escucha solo esos segundos (02-oido.md).\n"
            f"Si encuentra algo, arréglalo con `editar.py arreglar {nombre} <segundos>` (solo ese bloque) y lanza otra vez este mismo revisor. Entrega cuando diga `APROBADO` y REPORTE.md no tenga errores.\n")
        cap.release(); print(f"✓ ronda de corrección: 1 revisor en proyectos/{nombre}/revision/revisores/04-correccion.md (hoja de los bloques: {hb})"); return
    ev = {"inicio_y_final": hoja("inicio_y_final.jpg", [.05, .3, .8, dur - 1.2, dur - .6, dur - .1], 6),
          "escenas": hoja("escenas.jpg", sorted(set(ini_esc + mid))[:60], 6),
          "texto": hoja("texto.jpg", [(w["a"] + w["b"]) / 2 for w in W[::max(1, len(W) // 24)]][:24], 6)}
    ims = []
    for c in cortes[:30]: ims.append(np.vstack([cuadro(c - .1), cuadro(c + .1)]))
    if ims:
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(E, "cortes.jpg"), np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])); ev["cortes"] = os.path.join(E, "cortes.jpg")
    ev["piel"] = os.path.join(R, "piel_comparacion.jpg")
    rutas = {"video": fin, "reporte": os.path.join(R, "REPORTE.md"), "subtitulos": os.path.join(R, "subtitulos.txt"), "escenas": os.path.join(P, "escenas.json"),
             "hojas": os.path.join(R, "revision_final"), "palabras": os.path.join(P, "voz", "palabras.txt"), "crudo": os.path.join(P, "crudo.txt"), "metodo": os.path.join(P, "metodo.json"),
             "guia": os.path.join(RAIZ, "guia", "GUIA.md"), "escaleta": os.path.join(P, "ESCALETA.md"),
             "tomas_catalogo": os.path.join(P, "tomas", "CATALOGO.md") if os.path.exists(os.path.join(P, "tomas", "CATALOGO.md")) else ""}
    from roles import ROLES, FORMATO, OIDO
    piso = piso_usuario()
    claves = {"ev_" + k: v for k, v in ev.items()}
    claves.update(rutas)
    for viejo in ("02-cortes-y-audio.md", "03-texto-ritmo-y-contenido.md"):   # de cuando eran 3 revisores: que no se lancen por error
        if os.path.exists(os.path.join(D, viejo)): os.remove(os.path.join(D, viejo))
    for k, (rol, archivos, lista) in ROLES.items():
        a = "\n".join(f"- `{claves[x]}`" for x in archivos if claves.get(x) and os.path.exists(claves[x]))
        propio = ("\n\n## Piso de calidad de esta persona\nEs lo que ya corrigió más de una vez. Compruébalo punto por punto, es lo primero. Los puntos que son de oído "
                  "(palabras cortadas, frases a medias, silencios) no te tocan.\n\n" + piso) if piso else ""
        open(os.path.join(D, k + ".md"), "w").write(f"# {rol}\n\nEres el **{rol}** de un video que Claude acaba de editar con el Editor Sinergéticos. Trabajas solo y de forma independiente: nadie te dijo qué piensa el editor del video, "
            f"y tu trabajo es encontrar lo que se le escapó.\n\n## Evidencia (lee TODO esto; las imágenes ábrelas y míralas de verdad)\n{a}\n\n## Qué revisas\n" + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(lista)) + propio + FORMATO + "\n")
    open(os.path.join(D, "02-oido.md"), "w").write(OIDO.format(reporte=rutas["reporte"], video=fin, nombre=nombre, uniones=", ".join(f"{c:.1f}" for c in cortes) or "(no hay uniones: es una sola toma)",
        piso=(" Además, esta persona ya corrigió esto más de una vez; comprueba lo que sea de oído: " + " ".join(piso.split())) if piso else ""))
    open(os.path.join(D, "00-COMO-USARLOS.md"), "w").write("# Cómo se revisa este video: un revisor por sentido\n\n"
        "1. **Imagen.** Lanza `01-imagen.md` como **un** subagente independiente (herramienta Agent) con este prompt: `Lee y sigue TODAS las instrucciones de <ruta del archivo>.` No le cuentes lo que opinas del video ni qué arreglaste: su valor es que mire sin sesgo. "
        "Si tu instalación ya tiene un agente que critica videos, dale esta carpeta para que use esta evidencia: es el mismo revisor, no uno más. Si no puedes lanzar subagentes, haz tú la revisión en una pasada separada, como si fueras otra persona y sin mirar tus notas.\n"
        "2. **Oído.** `02-oido.md` es el encargo para un modelo que escucha el video (un subagente de Claude no oye). Si no tienes uno, vale la sección «Audio final» de REPORTE.md.\n"
        "3. **Archivo.** Ya lo midió el paso «Archivo de entrega» de REPORTE.md: no se repite.\n"
        "4. Junta los hallazgos en una sola lista. Cada uno es un error hasta que lo desmientas con evidencia (mira el cuadro o comprueba el momento exacto).\n"
        "5. Arregla (cambia escenas.json / metodo.json / config/kit.json; si cambiaste tramos, `editar.py cortar`) y corre **`editar.py arreglar <nombre> <segundos con error>`**: rehace y revisa SOLO esos bloques de 2 s y después el video completo en segundos. **No** vuelvas a correr `terminar`: en las correcciones va un solo revisor (te lo prepara `arreglar`).\n"
        "6. Entrega SOLO cuando el revisor de imagen diga `APROBADO`, el oído no tenga hallazgos confirmados y `REPORTE.md` no tenga errores. A la persona dile qué se corrigió y qué no se pudo verificar.\n")
    print(f"✓ evidencia en proyectos/{nombre}/revision/evidencia/ · revisor de imagen y encargo de oído en proyectos/{nombre}/revision/revisores/ (lee 00-COMO-USARLOS.md)")


def huella_codigo():
    import hashlib; h = hashlib.md5()
    for f in sorted(glob.glob(os.path.join(RAIZ, "estilo-cine", "*.js")) + glob.glob(os.path.join(RAIZ, "estilo-cine", "*.mjs")) + [os.path.join(RAIZ, "estilo-cine", x) for x in ("cine.html", "estilos.json")] + glob.glob(os.path.join(RAIZ, "config", "estilos.json"))): h.update(open(f, "rb").read())
    return h.hexdigest()


def escenas_cambiadas(P):
    """Compara cine.json de la vuelta anterior con el nuevo y devuelve los tramos del video donde cambió algo que se ve
    (una animación: de su primer a su último tiempo; texto, tipo de escena o transición: toda la escena)."""
    viejo = os.path.join(BLQ(P), "cine.json")
    if not os.path.exists(viejo): return []
    A, B = json.load(open(viejo)), json.load(open(os.path.join(P, "cine.json"))); W = json.load(open(os.path.join(P, "voz", "palabras.json")))
    dur = W[-1]["b"] + 2
    if {k: v for k, v in A.items() if k not in ("escenas", "salida")} != {k: v for k, v in B.items() if k not in ("escenas", "salida")}: return [[0, dur]]
    def inicios(C):
        out, iw = [], 0
        for k, e in enumerate(C["escenas"]):
            out.append(e.get("inicio") if e.get("inicio") is not None else (0 if k == 0 else (W[iw]["a"] if iw < len(W) else dur)))
            iw += sum(len(l.lstrip("-*~^").split()) for gp in e["grupos"] for l in gp["lineas"])
        return out + [dur]
    NO = {"y", "x", "tam", "vel", "escala", "zoom", "cx", "cy", "ancho", "alto", "vol", "dura", "paso", "n", "num", "monto", "lleno", "de", "a", "por_fila"}
    def tiempos(v, k=""):   # números que son segundos del video (no posiciones, tamaños ni velocidades)
        if isinstance(v, (int, float)) and not isinstance(v, bool): return [v] if k not in NO and 0 <= v <= dur else []
        if isinstance(v, dict): return [x for kk, y in v.items() for x in tiempos(y, kk)]
        if isinstance(v, list): return [x for y in v for x in tiempos(y, k)]
        return []
    sa, sb, R = inicios(A), inicios(B), []
    for i in range(max(len(A["escenas"]), len(B["escenas"]))):
        ea = A["escenas"][i] if i < len(A["escenas"]) else None; eb = B["escenas"][i] if i < len(B["escenas"]) else None
        if ea == eb: continue
        esc = [min(sa[min(i, len(sa) - 2)], sb[min(i, len(sb) - 2)]), max(sa[min(i + 1, len(sa) - 1)], sb[min(i + 1, len(sb) - 1)])]
        if ea is None or eb is None: R.append(esc); continue
        for k in set(ea) | set(eb):
            if ea.get(k) == eb.get(k): continue
            ts = tiempos(ea.get(k)) + tiempos(eb.get(k))
            R.append([max(0, min(ts) - .4), max(ts) + .6] if isinstance(ea.get(k, eb.get(k)), dict) and ts and k != "grupos" else esc)
    return R


def arreglar(nombre, spec=()):
    """Corrección por bloques: armar → render SOLO de los bloques de 2 s afectados → mezcla → releer esos cuadros → revisar (bloques primero,
    luego el video completo) → evidencia para UN revisor de la corrección. Si cambió el corte (tramos o palabras), rehace desde ahí."""
    P = proyecto(nombre); M = os.path.join(BLQ(P), "bloques.json")
    if not os.path.exists(M): print("  (este video aún no tiene bloques guardados: va completo una vez)"); return terminar(nombre)
    s = " ".join(spec).strip(); args = []
    if s.startswith("desde"): args = ["--rehacer-desde", s.split()[1]]
    elif s: args = ["--rehacer", s.replace(" ", "")]
    n1, n2 = len(glob.glob(os.path.join(P, "cuadros", "*.jpg"))), len(glob.glob(os.path.join(P, "cuadros_pro", "*.jpg")))
    if not n1 or n1 != n2 or os.path.getmtime(os.path.join(P, "corte", "cam.mov")) > os.path.getmtime(os.path.join(P, "cuadros_pro")): preparar(nombre)
    armar(nombre)
    viejo, nuevo_ = os.path.join(BLQ(P), "palabras.json"), os.path.join(P, "voz", "palabras.json")
    if os.path.exists(viejo):   # ¿cambió el corte? todo lo que viene después se recorrió: se rehace desde la primera palabra distinta
        A, B = json.load(open(viejo)), json.load(open(nuevo_))
        k = next((i for i, (x, y) in enumerate(zip(A, B)) if x["t"] != y["t"] or abs(x["a"] - y["a"]) > .02 or abs(x["b"] - y["b"]) > .02), None)
        if k is None and len(A) != len(B): k = min(len(A), len(B))
        if k is not None:
            t0 = max(0, min(A[k]["a"] if k < len(A) else 1e9, B[k]["a"] if k < len(B) else 1e9) - .3)
            print(f"  el corte cambió en {t0:.1f} s: se rehace desde ahí hasta el final (lo de antes se queda)")
            if "--rehacer-desde" in args: args[1] = str(min(float(args[1]), t0))
            else: args += ["--rehacer-desde", f"{t0:.2f}"]
    hc = os.path.join(BLQ(P), "codigo.txt")
    if os.path.exists(hc) and open(hc).read() != huella_codigo() and not args:
        print("  cambió el código de las animaciones (estilo-cine/) y no dijiste qué segundos: se rehace todo una vez"); args = ["--rehacer-desde", "0"]
    rangos_auto = escenas_cambiadas(P)
    if rangos_auto:
        print("  cambió lo que se ve en: " + ", ".join(f"{a:.1f}–{b:.1f} s" for a, b in rangos_auto) + " (se rehace aunque no lo hayas pedido)")
        if "--rehacer" in args: i = args.index("--rehacer"); args[i + 1] += "," + ",".join(f"{a:.2f}-{b:.2f}" for a, b in rangos_auto)
        else: args += ["--rehacer", ",".join(f"{a:.2f}-{b:.2f}" for a, b in rangos_auto)]
    if not args: sys.exit("✗ dime qué segundos rehacer: editar.py arreglar <nombre> 5.8-6.4,17.5-17.7  (o «desde 33»)")
    render(nombre, args); mezcla(nombre)
    fin = json.load(open(os.path.join(P, "entrega.json")))["video"]; R = rangos_rehechos(P)
    leer_bloques(P, fin, R); r = revisar(nombre, R); revisores(nombre, R); sys.exit(r)


def terminar(nombre):
    P = proyecto(nombre)
    n1, n2 = len(glob.glob(os.path.join(P, "cuadros", "*.jpg"))), len(glob.glob(os.path.join(P, "cuadros_pro", "*.jpg")))
    if not n1 or n1 != n2 or os.path.getmtime(os.path.join(P, "corte", "cam.mov")) > os.path.getmtime(os.path.join(P, "cuadros_pro")): preparar(nombre)
    armar(nombre); render(nombre); mezcla(nombre)
    FJ = os.path.join(P, "revision", "_fotogramas.json")
    if os.path.exists(FJ): os.remove(FJ)   # video nuevo completo: se lee todo
    r = revisar(nombre); revisores(nombre); sys.exit(r)


# ------------------------------------------------------------------ limpiar
def limpiar(nombre):
    """Borra lo que se regenera solo (cuadros, máscaras, bloques del render, cuadros de las tomas de apoyo). Se quedan el corte, la voz,
    escenas.json, metodo.json, la revisión y los videos. Si después hay que corregir algo, `terminar` lo vuelve a preparar."""
    P = proyecto(nombre); libre = 0
    for D in [os.path.join(P, d) for d in ("cuadros", "cuadros_pro", "mascaras", os.path.join("tomas", "_frames"))] + glob.glob(os.path.join(P, "salida", "_bloques_*")):
        if os.path.isdir(D):
            libre += sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(D) for f in fs); shutil.rmtree(D)
    print(f"✓ proyectos/{nombre}: {libre / 1e6:.0f} MB liberados. Quedan el corte, la voz, las escenas, la revisión y los videos." if libre else f"✓ proyectos/{nombre} ya estaba limpio")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("nuevo", "base", "tomas", "cuadros", "ver", "cortar", "preparar", "armar", "fotos", "estilos", "render", "mezcla", "revisar", "revisores", "terminar", "arreglar", "limpiar"): sys.exit(__doc__)
    if a[0] == "arreglar": arreglar(a[1], a[2:])
    elif a[0] == "nuevo": nuevo(*a[1:3])
    elif a[0] == "fotos": fotos(a[1], a[2:])
    elif a[0] == "estilos": estilos(*a[1:3])
    elif a[0] == "ver": ver(*a[1:4])
    elif a[0] == "tomas": import tomas as TM; TM.tomas(proyecto(a[1]), a[2:])
    elif a[0] == "cuadros": import tomas as TM; TM.cuadros(proyecto(a[1]), *a[2:6])
    elif a[0] == "base": base(a[1])
    else: globals()[a[0]](a[1])
