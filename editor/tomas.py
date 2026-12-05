"""TOMAS DE APOYO (b-roll del evento): analiza cada toma CUADRO POR CUADRO y la deja lista para que Claude la VEA y decida dónde usarla.

Uso (desde la raíz del sistema; casi siempre vía editar.py):
  .venv/bin/python editor/editar.py tomas <proyecto> <carpeta o archivos…>     analiza todas las tomas y arma las hojas de contacto
  .venv/bin/python editor/editar.py cuadros <proyecto> <id|crudo> <desde> <hasta> [paso]   cuadros densos de un tramo (paso por defecto 0.25 s, mínimo 1/24)

Qué hace con cada toma (celular, cámara; vertical u horizontal; HDR se pasa a color normal):
  1. Lee TODOS los cuadros (12 por segundo para movimiento y cortes; 2 por segundo en color para nitidez, caras y hojas de contacto).
  2. CORTES INTERNOS: un salto brusco dentro de la toma (otra toma pegada, pantalla dividida, parpadeo). Una toma de apoyo NUNCA debe cruzar uno.
  3. DESENFOQUE, OSCURIDAD, SOBREEXPOSICIÓN y MOVIMIENTO fuerte (temblor, paneo rápido) por tramo.
  4. TRAMOS ÚTILES: los pedazos continuos de ≥ 1.0 s, nítidos y bien expuestos, con su mejor ventana de 2 s.
  5. HOJAS DE CONTACTO (proyectos/<p>/tomas/<id>/hoja_NN.jpg): un cuadro cada 0.5 s con su tiempo; marco ROJO = problema, VERDE = mejor ventana,
     barra roja entre cuadros = corte interno. Claude abre TODAS las hojas con la herramienta de imágenes y escribe qué ve en tomas.json.
  6. tomas.json (descripcion, uso, evitar) y CATALOGO.md con todo. Lo que Claude ya escribió se conserva si se vuelve a correr.
"""
import sys, os, json, re, subprocess, shutil, glob
import numpy as np, cv2

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = (".mov", ".mp4", ".m4v", ".mkv", ".avi", ".webm", ".MOV", ".MP4")
CW, CH = 216, 384          # celda de la hoja de contacto (9:16)


def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,color_transfer,nb_frames:stream_side_data=rotation:format=duration",
                        "-of", "json", f], capture_output=True, text=True).stdout
    j = json.loads(o or "{}"); s = (j.get("streams") or [{}])[0]; w, h = s.get("width", 0), s.get("height", 0)
    rot = next((abs(int(d.get("rotation", 0))) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    if rot in (90, 270): w, h = h, w
    n, d = (s.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
    return {"w": w, "h": h, "fps": round(float(n) / max(float(d), 1), 2), "dur": round(float(j.get("format", {}).get("duration", 0) or 0), 2),
            "hdr": s.get("color_transfer") in ("arib-std-b67", "smpte2084"), "audio": bool(a)}


def a_sdr(src, dst):
    """HDR (iPhone en HLG) → color normal, igual que el corte del testimonio (si no, las tomas se ven lavadas)."""
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(([os.path.join(RAIZ, 'plataforma', 'mac', 'bin', 'sdr')] if sys.platform == 'darwin' else [sys.executable, os.path.join(RAIZ, 'plataforma', 'sdr.py')]) + [src, dst], check=True); return dst


def flujo(f, fps, ancho, alto=None, gris=False):
    """Cuadros de un video por ffmpeg como arreglos numpy (de uno en uno, sin cargar todo en memoria)."""
    vf = f"fps={fps},scale={ancho}:{alto if alto else -2}" + (",format=gray" if gris else ",format=bgr24")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", vf, "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    return p


def leer(p, ancho, alto, canales):
    n = ancho * alto * canales
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((alto, ancho, canales) if canales > 1 else (alto, ancho))
    p.stdout.close(); p.wait()


def dims(f, ancho):
    i = probe(f); return ancho, max(2, int(round(ancho * i["h"] / max(i["w"], 1) / 2)) * 2)


def costura(g):
    """¿Hay una costura recta (pantalla dividida) cerca del centro? Devuelve ('h'|'v', posición 0–1) o None.
    La costura es una línea donde el contenido cambia de golpe a lo ancho de TODO el cuadro y que es mucho más fuerte que cualquier otra."""
    g = g.astype(np.float32); h, w = g.shape; res = None
    for eje, M in (("h", g), ("v", g.T)):
        d = np.abs(np.diff(M, axis=0)).mean(axis=1); n = len(d); i0, i1 = int(n * .40), int(n * .60)
        if i1 <= i0: continue
        r = i0 + int(np.argmax(d[i0:i1])); ref = float(np.median(d)) + 1.0
        # la costura debe sobresalir de sus vecinos y que arriba y abajo se parezcan poco en toda la línea
        if d[r] > 7 * ref and d[r] > 14 and d[r] > 2.2 * max(d[max(0, r - 3):r].max(initial=0), d[r + 1:r + 4].max(initial=0)):
            res = (eje, round((r + 1) / n, 3)); break
    return res


def analizar_toma(src, carpeta, id_):
    info = probe(src); fuente = src
    if info["hdr"]: fuente = a_sdr(src, os.path.join(carpeta, "sdr.mov")); print(f"  HDR → color normal ({id_})", flush=True)
    os.makedirs(carpeta, exist_ok=True)
    # ---- pasada A: 12 cuadros/s en gris chiquito → movimiento, brillo y cortes internos ----
    aw, ah = dims(fuente, 108); d12, luz12 = [], []; prev = None
    for fr in leer(flujo(fuente, 12, aw, ah, True), aw, ah, 1):
        luz12.append(float(fr.mean()))
        if prev is not None: d12.append(float(np.abs(fr.astype(np.int16) - prev.astype(np.int16)).mean()))
        prev = fr
    d12 = np.array(d12 or [0.0]); cortes = []
    for i in range(len(d12)):
        vec = [d12[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(d12)]
        if d12[i] > 20 and vec and d12[i] > 3 * max(vec) and d12[i] > 5 * np.median(d12): cortes.append(round((i + 1) / 12, 2))
    # ---- pasada B: 2 cuadros/s en color → hojas de contacto, nitidez, caras ----
    bw, bh = CW, max(2, int(round(CW * info["h"] / max(info["w"], 1) / 2)) * 2); mini, nitidez, caras, brillo, splits = [], [], [], [], []
    haar = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
    for fr in leer(flujo(fuente, 2, bw, bh), bw, bh, 3):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); mini.append(fr.copy()); nitidez.append(float(cv2.Laplacian(g, cv2.CV_64F).var())); brillo.append(float(g.mean()))
        caras.append(len(haar.detectMultiScale(g, 1.2, 5, minSize=(bw // 9, bw // 9))) > 0)
        splits.append(costura(g))
    n = len(mini); med_n = float(np.median(nitidez)) if nitidez else 0
    malos = []; pos = [x for x in splits if x]; dividida = [False] * n; tipo_div = None
    if pos and len(pos) >= max(2, .3 * n):    # costura en el mismo lugar (±3 %) en buena parte de la toma = pantalla dividida
        eje, p0 = max(set(pos), key=pos.count); tipo_div = {"eje": "horizontal (arriba/abajo)" if eje == "h" else "vertical (izquierda/derecha)", "posicion": p0}
        dividida = [bool(x) and x[0] == eje and abs(x[1] - p0) <= .03 for x in splits]
        for k in range(n):   # ya sabemos dónde está la costura: en los demás cuadros basta con que ahí haya un salto claro
            if dividida[k]: continue
            g = cv2.cvtColor(mini[k], cv2.COLOR_BGR2GRAY).astype(np.float32); M = g if eje == "h" else g.T
            d = np.abs(np.diff(M, axis=0)).mean(axis=1); r = int(round(p0 * len(d))) - 1; v = d[max(0, r - 2):r + 3].max()
            dividida[k] = bool(v > 3 * (float(np.median(d)) + 1) and v > 7)
    for k in range(n):
        m = []
        if dividida[k]: m.append("dividida")
        if nitidez[k] < max(18, .4 * med_n): m.append("borroso")
        if brillo[k] < 35: m.append("oscuro")
        if brillo[k] > 225: m.append("quemado")
        mov = float(np.mean(d12[int(k * 6):int(k * 6) + 6])) if len(d12) > k * 6 else 0
        if mov > 18: m.append("movido")
        malos.append(m)
    # ---- tramos útiles: pedazos entre cortes internos, sin cuadros malos seguidos ----
    lim = [0.0] + cortes + [info["dur"]]; segs = []
    for a, b in zip(lim, lim[1:]):
        ks = [k for k in range(n) if a - .01 <= k / 2 < b - .01]
        if not ks: continue
        i0 = ks[0]; i1 = ks[0]; hechos = []
        for k in ks + [None]:
            if k is not None and not malos[k]: i1 = k; continue
            if i1 >= i0 and not malos[i0]: hechos.append((i0, i1))
            i0 = (k + 1) if k is not None else i0; i1 = i0
        for i0, i1 in hechos:
            t0, t1 = max(a, i0 / 2), min(b, i1 / 2 + .5)
            if t1 - t0 >= 1.0:
                ns = float(np.median(nitidez[i0:i1 + 1])); mv = float(np.median(d12[int(t0 * 12):int(t1 * 12)])) if len(d12) > int(t0 * 12) else 0
                segs.append({"ini": round(t0, 2), "fin": round(t1, 2), "dur": round(t1 - t0, 2), "nitidez": round(ns), "movimiento": "quieto" if mv < 2.5 else "estable" if mv < 7 else "moderado" if mv < 14 else "muy movido",
                             "personas": bool(np.mean(caras[i0:i1 + 1]) > .4)})
    mejor = None
    if segs:
        def pun(s): return s["nitidez"] / max(med_n, 1) - {"quieto": 0, "estable": 0, "moderado": .3, "muy movido": .8}[s["movimiento"]] + min(s["dur"], 4) * .05
        b = max(segs, key=pun); d = min(2.0, b["dur"]); c = (b["ini"] + b["fin"]) / 2; mejor = [round(max(b["ini"], c - d / 2), 2), round(min(b["fin"], c + d / 2), 2)]
    # ---- hojas de contacto ----
    paso_hoja = 24; hojas = []
    marco = lambda im, col: cv2.copyMakeBorder(im, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=col)
    celdas = []
    for k, fr in enumerate(mini):
        t = k / 2; cel = np.zeros((CH, CW, 3), np.uint8); y0 = (CH - fr.shape[0]) // 2; cel[y0:y0 + fr.shape[0], :fr.shape[1]] = fr[:CH]
        col = (0, 0, 220) if malos[k] else ((0, 190, 0) if mejor and mejor[0] - .01 <= t <= mejor[1] else (90, 90, 90))
        cel = cv2.copyMakeBorder(cel, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=col)
        cv2.putText(cel, f"{t:.1f}s", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, .75, (0, 255, 255), 2)
        if malos[k]: cv2.putText(cel, "/".join(malos[k]), (10, CH - 8), cv2.FONT_HERSHEY_SIMPLEX, .6, (80, 80, 255), 2)
        if any(t < c <= t + .5 for c in cortes): cel[:, -8:] = (0, 0, 255)            # corte interno justo después de este cuadro
        celdas.append(cel)
    for h0 in range(0, len(celdas), paso_hoja):
        lote = celdas[h0:h0 + paso_hoja]
        while len(lote) % 8: lote.append(np.zeros_like(celdas[0]))
        hoja = np.vstack([np.hstack(lote[i:i + 8]) for i in range(0, len(lote), 8)]); f = os.path.join(carpeta, f"hoja_{h0 // paso_hoja + 1:02d}.jpg"); cv2.imwrite(f, hoja); hojas.append(f)
    return {"id": id_, "archivo": src, "fuente": fuente, **info, "cortes_internos": cortes, "tramos_utiles": segs, "mejor_ventana": mejor, "hojas": hojas,
            "malos": [{"t": k / 2, "problemas": m} for k, m in enumerate(malos) if m], "personas": bool(np.mean(caras) > .4) if caras else False, "nitidez_mediana": round(med_n), "pantalla_dividida": tipo_div,
            "cuadros_divididos": [k / 2 for k, x in enumerate(dividida) if x]}


def tomas(P, rutas):
    D = os.path.join(P, "tomas"); os.makedirs(D, exist_ok=True); archivos = []
    for r in rutas:
        r = os.path.expanduser(r)
        if os.path.isdir(r): archivos += sorted(os.path.join(r, f) for f in os.listdir(r) if f.endswith(EXT) and not f.startswith("."))
        elif os.path.exists(r): archivos.append(r)
        else: sys.exit(f"✗ no existe {r}")
    if not archivos: sys.exit("✗ no encontré videos")
    jp = os.path.join(D, "tomas.json"); viejo = {t["id"]: t for t in json.load(open(jp))} if os.path.exists(jp) else {}
    out, usados = [], set()
    for k, a in enumerate(archivos, 1):
        base = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(a))[0].lower()).strip("-")[:24] or f"toma{k}"
        id_ = base if base not in usados else f"{base}-{k}"; usados.add(id_)
        print(f"▸ [{k}/{len(archivos)}] {os.path.basename(a)}", flush=True)
        t = analizar_toma(a, os.path.join(D, id_), id_)
        for c in ("descripcion", "uso", "evitar"): t[c] = viejo.get(id_, {}).get(c, "")
        print(f"   {t['w']}x{t['h']} · {t['dur']} s · {len(t['cortes_internos'])} cortes internos · {len(t['tramos_utiles'])} tramos útiles · mejor ventana {t['mejor_ventana']} · {len(t['hojas'])} hoja(s)", flush=True)
        out.append(t)
    json.dump(out, open(jp, "w"), ensure_ascii=False, indent=1)
    L = ["# Catálogo de tomas de apoyo\n", f"{len(out)} tomas. **Claude: abre TODAS las hojas de contacto de cada toma con la herramienta de imágenes (Read) y escribe qué ves en `tomas.json` → `descripcion`, `uso` y `evitar` antes de elegir.**\n",
         "Marco rojo = problema (borroso, oscuro, quemado, movido) · verde = mejor ventana · barra roja = corte interno. Para ver más de cerca un tramo: `editar.py cuadros <proyecto> <id> <desde> <hasta> 0.1`.\n"]
    for t in out:
        L += [f"## {t['id']} — {t['dur']} s, {t['w']}×{t['h']}{' (HDR→SDR)' if t['hdr'] else ''}", f"- Archivo: `{t['archivo']}`", f"- Personas visibles: {'sí' if t['personas'] else 'no'} · nitidez mediana {t['nitidez_mediana']}",
              (f"- **⚠ PANTALLA DIVIDIDA {t['pantalla_dividida']['eje']} (costura en {t['pantalla_dividida']['posicion'] * 100:.0f} %) en {len(t['cuadros_divididos'])} de {int(t['dur'] * 2)} cuadros: no la uses completa; usa UNA mitad con `\"region\": \"arriba|abajo|izquierda|derecha\"` (se amplía ×2: solo si se ve nítida) o descártala.**" if t.get("pantalla_dividida") else "- Pantalla dividida: no"),
              f"- **Cortes internos (NO cruzar):** {', '.join(str(c) + ' s' for c in t['cortes_internos']) or 'ninguno'}",
              f"- **Tramos útiles:** " + (" · ".join(f"{s['ini']}–{s['fin']} s ({s['movimiento']}{', personas' if s['personas'] else ''})" for s in t["tramos_utiles"]) or "ninguno ≥ 1 s (toma no usable)"),
              f"- Mejor ventana sugerida: {t['mejor_ventana']}", f"- Hojas: " + ", ".join(os.path.relpath(h, P) for h in t["hojas"]), f"- Descripción / uso / evitar: _(lo escribe Claude tras ver las hojas)_\n"]
    open(os.path.join(D, "CATALOGO.md"), "w").write("\n".join(L))
    print(f"\n✓ {len(out)} tomas analizadas → proyectos/{os.path.basename(P)}/tomas/ (CATALOGO.md, tomas.json y hojas de contacto)")
    print("  Siguiente: abre las hojas de cada toma (todas), escribe qué ves en tomas.json y elige dónde va cada una en escenas.json (visual \"toma\").")


def cuadros(P, id_, desde, hasta, paso=.25):
    desde, hasta, paso = float(desde), float(hasta), max(1 / 24, float(paso))
    if id_ == "crudo": src = json.load(open(os.path.join(P, "metodo.json")))["camara"]; info = probe(src)
    else:
        T = {t["id"]: t for t in json.load(open(os.path.join(P, "tomas", "tomas.json")))}
        if id_ not in T: sys.exit(f"✗ no existe la toma {id_}: {', '.join(T)}")
        src = T[id_]["fuente"]
    ts = list(np.arange(desde, hasta + 1e-6, paso)); out = os.path.join(P, "tomas", "_zoom"); os.makedirs(out, exist_ok=True); celdas = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={CW}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        fr = cv2.imdecode(np.frombuffer(r, np.uint8), 1) if r else np.zeros((CH, CW, 3), np.uint8)
        cel = np.zeros((CH, CW, 3), np.uint8); y0 = (CH - fr.shape[0]) // 2; cel[max(0, y0):max(0, y0) + min(fr.shape[0], CH), :fr.shape[1]] = fr[:CH]
        cv2.putText(cel, f"{t:.2f}s", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, .75, (0, 255, 255), 2); celdas.append(cv2.copyMakeBorder(cel, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(80, 80, 80)))
    fs = []
    for h0 in range(0, len(celdas), 32):
        lote = celdas[h0:h0 + 32]
        while len(lote) % 8: lote.append(np.zeros_like(celdas[0]))
        f = os.path.join(out, f"{id_}_{desde:g}-{hasta:g}_{h0 // 32 + 1:02d}.jpg"); cv2.imwrite(f, np.vstack([np.hstack(lote[i:i + 8]) for i in range(0, len(lote), 8)])); fs.append(f)
    print(f"✓ {len(ts)} cuadros de {id_} entre {desde:g} y {hasta:g} s (uno cada {paso:.2f} s):"); [print("  ", os.path.relpath(f, P)) for f in fs]
