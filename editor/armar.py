"""escenas.json → cine.json del motor (estilo-cine/render.mjs), con las reglas del estilo y las revisiones de texto.

Uso: .venv/bin/python editor/armar.py proyectos/<nombre>
- Cada línea de texto consume, en orden, las palabras de voz/palabras.json ("oye|se_ve" cambia cómo se escribe; "oye|" la oculta).
  Si el texto no coincide con lo que se oye, se detiene y muestra dónde se desfasó.
- cortes = uniones reales del corte (corte/mapa.json): ahí el motor alterna un zoom leve para disimular el salto de toma.
- Una escena nunca arranca 0.1–0.3 s antes o después de un corte (se colaría un pedacito de la otra toma): se pega al corte.
- Nada encima de la cara: los textos van abajo (y 0.76) o arriba (y 0.16–0.2); chips y tarjetas debajo de la barbilla.
"""
import sys, os, json, glob, re, unicodedata, subprocess, math, shutil, difflib

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
spec = json.load(open(J("escenas.json"))); E = spec["escenas"]
# aspecto del video (guia/ESTILOS.md): el del video manda; si no trae, el de la persona (config/kit.json); si no, «cine»
ESTILOS = [k for f in (os.path.join(RAIZ, "estilo-cine", "estilos.json"), os.path.join(RAIZ, "config", "estilos.json")) if os.path.exists(f) for k in json.load(open(f, encoding="utf-8")) if not k.startswith("_")]
ESTILO = spec.get("estilo") or KIT.get("estilo") or "cine"; ACENTO = spec.get("acento") or KIT.get("acento")
if ESTILO not in ESTILOS: sys.exit(f"✗ el aspecto «{ESTILO}» no existe. Los que hay: {', '.join(ESTILOS)} (guia/ESTILOS.md)")
if ACENTO and not re.fullmatch(r"#[0-9a-fA-F]{6}", ACENTO): sys.exit(f"✗ «acento» debe ser un color como #ff5a1f (llegó «{ACENTO}»)")
W = json.load(open(J("voz/palabras.json")))
sys.path.insert(0, os.path.join(RAIZ, "estilo-cine")); from sonda import fps_corte, fps_num, filtro_jpg
FPS = fps_corte(P)   # los cuadros por segundo de la cámara (los guarda el corte)
mapa = json.load(open(J("corte/mapa.json")))["piezas"]; t, cortes = 0, []
for a, b in mapa[:-1]: t += b - a; cortes.append(round(t, 3))


def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]+", "", s)


# ---------- 0. nada detrás de la persona (regla de la persona: «sería medio raro y medio frito») ----------
bloq = []
for k, e in enumerate(E):
    for campo in ("fondos", "lluvia", "clones"):
        if e.get(campo): bloq.append(f"escena {k}: «{campo}» recorta a la persona para poner algo detrás de ella: no se usa. Pon lo que quieras mostrar ENCIMA (debajo de la barbilla) o en una escena aparte")
    if e.get("visual") == "persona" and (e.get("fondo") or e.get("fondoImg")): bloq.append(f"escena {k}: no se cambia el fondo de la persona: siempre es el fondo real")
    for gi, gp in enumerate(e.get("grupos", [])):
        if gp.get("detras") and not KIT.get("permitir_texto_detras"): bloq.append(f"escena {k} grupo {gi}: «detras» pone texto detrás de la cabeza recortando a la persona (se ve raro): quita `detras` y pon el texto arriba (y 0.16–0.2) o abajo")
if bloq:
    print("✗ cosas que NO se hacen (el fondo de la persona se queda tal cual):"); print("\n".join("  " + x for x in bloq)); sys.exit(1)

# ---------- 0b. claves que el motor no conoce: un nombre mal escrito ya no se pierde en silencio ----------
# La lista sale del propio código (motor, render y este archivo): clave nueva en el motor = clave válida aquí, sin esquema aparte.
_src = "".join(open(os.path.join(RAIZ, f), encoding="utf-8").read() for f in ("estilo-cine/cine.js", "estilo-cine/render.mjs", "editor/armar.py"))
NOMBRES = set(re.findall(r"[A-Za-z_$\u00C0-\u024F][\w$\u00C0-\u024F]*", _src)); TEXTOS = set(re.findall(r"""['"]([^'"\\\n]{1,40})['"]""", _src))
RAIZ_OK = {"escenas", "musica", "musica_bajo_voz_db", "suave", "dicha"} | set(re.findall(r'spec\.get\("(\w+)"', _src))
def _parecido(k, de):
    m = difflib.get_close_matches(k, de, 1, .72); return f" (¿quisiste decir «{m[0]}»?)" if m else ""
desc = [f"«{k}» no es un campo de escenas.json{_parecido(k, RAIZ_OK)}" for k in spec if k not in RAIZ_OK]
def _anda(o, ruta):
    if isinstance(o, list):
        for i, x in enumerate(o): _anda(x, f"{ruta}[{i}]")
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in NOMBRES: desc.append(f"{ruta}: el motor no conoce «{k}»{_parecido(k, NOMBRES)}")
            elif isinstance(v, str) and k in ("visual", "trans", "tema", "textoTema") and v not in TEXTOS: desc.append(f"{ruta}: «{v}» no es una opción de «{k}»{_parecido(v, TEXTOS)}")
            if k not in ("logos", "imagenes"): _anda(v, f"{ruta} › {k}")
for k, e in enumerate(E): _anda(e, f"escena {k}")
if desc:
    print("✗ escenas.json trae cosas que el editor no reconoce (se habrían ignorado sin avisar). El catálogo está en guia/CATALOGO-ESCENAS.md:"); print("\n".join("  " + x for x in desc[:12]))
    if len(desc) > 12: print(f"  (+{len(desc) - 12} más)")
    sys.exit(1)

# ---------- 1. el texto de cada línea contra la voz ----------
errores, iw = [], 0
for k, e in enumerate(E):
    e.setdefault("visual", "persona"); e.setdefault("tema", "claro"); e.setdefault("grupos", [])
    for gi, gp in enumerate(e["grupos"]):
        gp.setdefault("y", .76)
        ini = iw
        for l in gp["lineas"]:
            for tok in l.lstrip("-*~^").split():
                oye = tok.split("|")[0]
                if iw >= len(W): errores.append(f"escena {k} grupo {gi}: sobra «{tok}» (ya no hay más voz)"); continue
                if norm(oye.replace("_", "")) != norm(W[iw]["t"]) and norm(oye) not in norm(W[iw]["t"]) and norm(W[iw]["t"]) not in norm(oye):
                    errores.append(f"escena {k} grupo {gi}: escribiste «{oye}» pero se oye «{W[iw]['t']}» (palabra {iw} @ {W[iw]['a']:.2f} s)")
                iw += 1
        if ini < len(W) and iw - 1 < len(W) and iw > ini:
            d = W[iw - 1]["b"] - W[ini]["a"]
            if d < .45: print(f"  ⚠ escena {k} grupo {gi} dura {d:.2f} s en pantalla: júntalo con el siguiente para que se alcance a leer")
        if not .12 <= gp["y"] <= .8: errores.append(f"escena {k} grupo {gi}: y={gp['y']} fuera de la zona segura (usa 0.16–0.2 arriba o 0.66–0.78 abajo)")
if iw < len(W): errores.append(f"faltan {len(W) - iw} palabras al final: «{' '.join(w['t'] for w in W[iw:iw + 12])}…»")
if errores:
    print("✗ el texto de escenas.json no coincide con la voz (voz/palabras.txt tiene cada palabra con su número).")
    print("  Primer desfase (los siguientes son consecuencia de este):\n  " + errores[0])
    if len(errores) > 1: print(f"  (+{len(errores) - 1} más). Corrige ese punto o rehaz el texto con: editar.py base <nombre>")
    sys.exit(1)

# ---------- 2. reglas del estilo ----------
ui = [(e["ui"]["en"], e["ui"]["fin"] + .3) for e in E if e["visual"] == "interfaz"]
cortes = [c for c in cortes if not any(a <= c <= b for a, b in ui)]   # nunca un corte dentro de una interfaz
iw = 0
for k, e in enumerate(E):
    ini = W[min(iw, len(W) - 1)]["a"]; iw += sum(len(l.lstrip("-*~^").split()) for gp in e["grupos"] for l in gp["lineas"])
    cerca = [c for c in cortes if abs(c - ini) <= .3]
    if k and cerca and "inicio" not in e: e["inicio"] = round(min(cerca, key=lambda c: abs(c - ini)), 3)
    if e.get("chips"): e["chips"].setdefault("y", 1070 / 1920)
    if e.get("pregunta"): e["pregunta"].setdefault("y", 1230)
    if e["visual"] == "persona":   # letra blanca con sombra y velo oscuro detrás: se lee sobre cualquier fondo y ropa
        e.setdefault("textoTema", "oscuro")
        for gp in e["grupos"]: gp.setdefault("velo", True)
    if e.get("cta"): e["cta"].setdefault("texto", KIT.get("cta", "INFO"))

# ---------- 3. tomas de apoyo (b-roll del evento): se extraen a cuadros y se validan ----------
COLA = .45
TJ = J("tomas/tomas.json"); TOM = {t["id"]: t for t in json.load(open(TJ))} if os.path.exists(TJ) else {}
starts, iw = [], 0
for k, e in enumerate(E):
    a0 = W[min(iw, len(W) - 1)]["a"]; iw += sum(len(l.lstrip("-*~^").split()) for gp in e["grupos"] for l in gp["lineas"])
    starts.append(e["inicio"] if e.get("inicio") is not None else (0 if k == 0 else a0))
DURV = W[-1]["b"] + COLA; errT, avT = [], []
tomas_t = []
for k, e in enumerate(E):
    if e.get("visual") != "toma": continue
    T = e.get("toma") or {}; fin_k = starts[k + 1] if k + 1 < len(E) else DURV; dur = fin_k - starts[k]; tomas_t.append((starts[k], fin_k))
    if k == 0: errT.append(f"escena {k}: el video NO abre con una toma de apoyo: abre con la persona (el gancho) y la toma entra después")
    if T.get("id") not in TOM: errT.append(f"escena {k}: la toma «{T.get('id')}» no existe en tomas.json ({', '.join(TOM) or 'corre editar.py tomas'})"); continue
    X = TOM[T["id"]]; ini = float(T.get("ini", X.get("mejor_ventana", [0])[0] if X.get("mejor_ventana") else 0))
    if dur < .9: errT.append(f"escena {k} ({starts[k]:.2f} s): la toma dura solo {dur:.2f} s (mínimo 0.9): junta este texto con el anterior o el siguiente; las tomas de medio segundo se sienten como un error")
    if dur > 7: avT.append(f"escena {k}: la toma se queda {dur:.1f} s: parte la escena en dos tomas distintas para que no se estire")
    if ini + dur > X["dur"] + .05: errT.append(f"escena {k}: pides {dur:.2f} s desde {ini:.2f} s pero la toma «{X['id']}» dura {X['dur']} s: elige otro inicio o una toma más larga")
    cr = [c for c in X.get("cortes_internos", []) if ini - .05 < c < ini + dur + .05]
    if cr: errT.append(f"escena {k}: el tramo {ini:.2f}–{ini + dur:.2f} s de «{X['id']}» cruza un corte interno de la toma en {cr[0]} s (se vería como un parpadeo): empieza después o termina antes")
    reg = T.get("region")
    if X.get("pantalla_dividida") and not reg: errT.append(f"escena {k}: «{X['id']}» es pantalla dividida: usa \"region\": \"arriba|abajo|izquierda|derecha\" o elige otra toma")
    mal = [m for m in X.get("malos", []) if ini <= m["t"] < ini + dur and any(q in m["problemas"] for q in ("borroso", "oscuro", "quemado", "movido"))]
    if len(mal) > .5 * max(1, dur * 2): avT.append(f"escena {k}: más de la mitad de «{X['id']}» {ini:.1f}–{ini + dur:.1f} s está {'/'.join(sorted({q for m in mal for q in m['problemas']}))}: ¿hay un tramo mejor? (mira la hoja de contacto)")
    if errT and errT[-1].startswith(f"escena {k}"): continue
    modo = T.get("modo", "cover"); cx = float(T.get("cx", .5)); fps = FPS; cj = filtro_jpg(X["fuente"])
    crop = {"arriba": "crop=iw:ih/2:0:0,", "abajo": "crop=iw:ih/2:0:ih/2,", "izquierda": "crop=iw/2:ih:0:0,", "derecha": "crop=iw/2:ih:iw/2:0,"}.get(reg, "")
    nom = re.sub(r"[^A-Za-z0-9_.-]", "_", f"{X['id']}_{ini:g}_{dur:.2f}_{modo}_{reg or 'todo'}_{cx:g}_{round(fps_num(fps))}c"); D = J(f"tomas/_frames/{nom}"); esperado = math.ceil(dur * fps_num(fps)) + 1
    if len(glob.glob(D + "/*.jpg")) < esperado - 1:
        shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
        vf = (f"{crop}fps={fps},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{cx}:(ih-1920)/2,{cj}" if modo == "cover" else
              f"{crop}fps={fps},split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:6,eq=brightness=-0.12[f];[b]scale=1080:-2[p];[f][p]overlay=(W-w)/2:(H-h)/2,{cj}")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur + .15:.3f}", "-i", X["fuente"], "-filter_complex" if modo != "cover" else "-vf", vf, "-q:v", "3", D + "/%05d.jpg"], capture_output=True, text=True)
        if r.returncode: errT.append(f"escena {k}: no pude extraer la toma «{X['id']}»: {r.stderr[-200:]}"); continue
    e["toma"] = {**T, "id": X["id"], "dir": f"tomas/_frames/{nom}", "n": len(glob.glob(D + "/*.jpg"))}
    e["tema"] = "oscuro"; e["textoTema"] = "oscuro"
    for gp in e["grupos"]: gp.setdefault("velo", False)
# ---------- 3b. pantallazos (escena `fondo`: el fondo del aspecto y solo el texto) ----------
pant = [(k, starts[k], starts[k + 1] if k + 1 < len(E) else DURV) for k, e in enumerate(E) if e.get("visual") == "fondo"]
for k, a_, b_ in pant:
    if b_ - a_ < .9: errT.append(f"escena {k} ({a_:.2f} s): el pantallazo dura solo {b_ - a_:.2f} s (mínimo 0.9): júntalo con el texto de al lado")
    if b_ - a_ > 4: avT.append(f"escena {k}: el pantallazo se queda {b_ - a_:.1f} s solo con texto: pasa de 4 s y se siente quieto. Pártelo o regresa a la persona")
    if k == 0: avT.append("el video abre con un pantallazo: abre mejor con la persona (el gancho se dice a cámara)")
    if E[k].get("color") not in (None, "acento") and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(E[k]["color"])): errT.append(f"escena {k}: «color» del pantallazo es \"acento\" o un color como #ff5a1f")
    for gp in E[k]["grupos"]:   # solo hay texto: va más grande y al centro (la altura de subtítulo, 0.76, es la que deja el texto base)
        gp["velo"] = False; gp.setdefault("tam", 1.25)
        if gp["y"] == .76: gp["y"] = .5
if pant and sum(b_ - a_ for _, a_, b_ in pant) > .35 * DURV: avT.append(f"los pantallazos ocupan {sum(b_ - a_ for _, a_, b_ in pant) / DURV * 100:.0f} % del video: que la persona se vea la mayor parte del tiempo")
if avT: print("\n".join("  ⚠ " + x for x in avT))
if errT:
    print("✗ tomas de apoyo y pantallazos:"); print("\n".join("  " + x for x in errT)); sys.exit(1)
if tomas_t:   # una toma de apoyo tapa los saltos de corte de la persona: ahí no hay efecto de corte
    cortes = [c for c in cortes if not any(a_ - .05 <= c <= b_ + .05 for a_, b_ in tomas_t)]
    if tomas_t and sum(b_ - a_ for a_, b_ in tomas_t) > .6 * DURV: print(f"  ⚠ las tomas de apoyo ocupan {sum(b_ - a_ for a_, b_ in tomas_t) / DURV * 100:.0f} % del video: que la persona se vea la mayor parte del tiempo")

n = len(glob.glob(J("cuadros_pro/*.jpg"))) or len(glob.glob(J("cuadros/*.jpg")))
cfg = {
    "handle": spec.get("handle") or KIT.get("handle", "@tu_usuario"), "fps": FPS, "cola": .45, "voz": "corte/cam.mov",
    "salida": "salida/sin_audio.mp4",
    "persona": {"cuadros": "cuadros_pro", "mascaras": "mascaras", "crudos": "cuadros", "n": n, "fondo": "real", "bajar": 0, "zoomAlt": 1.05},
    "cortes": cortes, "cortesFx": spec.get("cortesFx", False), "marcas": {"impacto": -9, "tap": -9}, "sfx_auto": False, "sfx": [],
    "logos": spec.get("logos", {}), "imagenes": spec.get("imagenes", {}), "escenas": E,
}
# ---------- 4. la cara en cada cuadro → hacia dónde se acerca la cámara, encuadre y movimiento por frase ----------
# `preparar` ya midió los ojos de cada cuadro (ojos.txt). De ahí sale la barbilla, que el motor usa como punto de acercamiento:
# la cara crece hacia arriba y no baja sobre el subtítulo.
def _cara():
    f = J("ojos.txt")
    if not n or not os.path.exists(f): return None
    import numpy as np
    M = np.full((n, 3), np.nan)
    for l in open(f):
        p = l.split()
        if len(p) != 9 or not 1 <= int(p[0]) <= n: continue
        x0, x1, y0, y1, u0, u1, v0, v1 = map(float, p[1:]); d = math.hypot((u0 + u1 - x0 - x1) / 2, (v0 + v1 - y0 - y1) / 2)
        if d > 20: M[int(p[0]) - 1] = [(x0 + x1 + u0 + u1) / 4, (y0 + y1 + v0 + v1) / 4 + 2.3 * d, d]   # barbilla ≈ 2.3 veces la distancia entre ojos por debajo de ellos (medido contra el detector de caras)
    ok = ~np.isnan(M[:, 0])
    if ok.sum() < .6 * n: return None
    i = np.arange(n); M = np.column_stack([np.interp(i, i[ok], M[ok, c]) for c in range(3)])
    fq = fps_num(FPS); L = int(.8 * fq) | 1; h = np.hanning(L + 2)[1:-1]; h /= h.sum()   # se suaviza 0.8 s dentro de cada toma: sigue a la persona sin temblar
    bordes = [0] + [min(n, round(c * fq)) for c in cortes] + [n]
    for a, b in zip(bordes, bordes[1:]):
        if b - a > 2: M[a:b] = np.column_stack([np.convolve(np.pad(M[a:b, c], L // 2, mode="edge"), h, "valid") for c in range(3)])
    return M
CARA = _cara()
if CARA is not None:
    import numpy as np
    cfg["persona"]["cara"] = {k_: [round(float(v), 1) for v in CARA[:, c]] for c, k_ in enumerate(("cx", "cy", "d"))}
    # ENCUADRE: si la persona se mueve en el cuadro o su barbilla baja tanto que el subtítulo no cabe, la cámara la sigue (un poco más cerca,
    # para tener de dónde moverse) y la deja siempre en el mismo punto. "encuadre": true lo fuerza, false lo apaga, {"zoom", "barbilla"} lo ajusta.
    ENC = spec.get("encuadre", KIT.get("encuadre", "auto")); cyv = CARA[:, 1]
    baja, pasea = np.percentile(cyv, 90) > .62 * 1920, np.percentile(cyv, 95) - np.percentile(cyv, 5) > .05 * 1920
    if ENC is True or isinstance(ENC, dict) or (ENC == "auto" and (baja or pasea)):
        Q = ENC if isinstance(ENC, dict) else {}
        cfg["encuadre"] = {"zoom": float(Q.get("zoom", 1.08)), "d": round(float(np.median(CARA[:, 2])), 1), "y": round(float(Q.get("barbilla", min(np.median(cyv) / 1920, .58))) * 1920)}
        for e in E:   # con título arriba la cara va más abajo para dejarle sitio (ahí el subtítulo cabe en un solo renglón, y 0.8)
            if e["visual"] == "persona" and e.get("titulares") and "encuadre" not in e: e["encuadre"] = {"y": round(.70 * 1920)}
        print(f"  encuadre: la cámara sigue la cara ({'la barbilla bajaba hasta tapar el subtítulo' if baja else 'la persona se movía en el cuadro'}); barbilla en y {cfg['encuadre']['y'] / 1920:.2f}. Se apaga con \"encuadre\": false")
    # CÁMARA VIVA: cada escena de la persona trae un movimiento distinto (acercamiento lento · entra ya cerca, como otro tiro · abierta).
    # Una toma quieta con solo subtítulos se siente plana. "camara": "quieta" lo apaga; un `empuje` escrito a mano en la escena manda.
    if spec.get("camara", KIT.get("camara", "viva")) == "viva":
        i_ = 0
        for k, e in enumerate(E):
            if e["visual"] != "persona" or any(q in e for q in ("empuje", "foco", "sinZoom", "tel")): continue
            a_, b_ = starts[k], (starts[k + 1] if k + 1 < len(E) else DURV)
            if i_ % 3 == 0: e["empuje"] = {"z": .07, "en": round(a_, 3), "fin": round(min(b_, a_ + 4), 3)}
            elif i_ % 3 == 1: e["empuje"] = {"z": .1, "en": round(a_ - .11, 3), "fin": round(a_ + .11, 3)}
            i_ += 1
for _k in ("suave", "dicha"):   # sin efectos bruscos en las transiciones · la palabra que se dice, en color de acento (del video o de la persona)
    if spec.get(_k, KIT.get(_k)): cfg[_k] = True
if ESTILO != "cine": cfg["estilo"] = ESTILO
if ACENTO: cfg["acento"] = ACENTO
json.dump(cfg, open(J("cine.json"), "w"), ensure_ascii=False, indent=1)
print(f"✓ cine.json · aspecto «{ESTILO}»{' con acento ' + ACENTO if ACENTO else ''} · {len(E)} escenas · {len(W)} palabras cuadran con la voz · {len(cortes)} uniones de toma · {n} cuadros")
