"""Revisa, fotograma por fotograma, que NUESTRO texto no quede encima de una cara ni fuera de la zona segura de Instagram.

Uso: .venv/bin/python editor/revisar_texto.py proyectos/<nombre>
Lee proyectos/<nombre>/revision/_fotogramas.json (lo escribe revision/revisar_final.py: cara y texto real de cada cuadro, con Vision)
y lo cruza con las palabras de cine.json: solo cuenta el texto que ES uno de nuestros subtítulos activos en ese momento (el texto de
la ropa o del fondo no cuenta) y no revisa los grupos "detras" (texto gigante detrás de la cabeza, a propósito).
Un choque cuenta si dura 3 cuadros seguidos (un cuadro suelto es ruido del OCR). Sale con código 1 si encuentra algo.
"""
import sys, os, json, re, unicodedata

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
norm = lambda s: re.sub(r"[^a-z0-9ñ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
C = json.load(open(J("cine.json"))); W = json.load(open(J("voz/palabras.json"))); FR = json.load(open(J("revision/_fotogramas.json")))["f"]

# palabras de nuestros subtítulos con su ventana de tiempo (las "detras" no se revisan)
act, iw = [], 0
for e in C["escenas"]:
    for gp in e["grupos"]:
        ws = []
        for l in gp["lineas"]:
            for tok in l.lstrip("-*~^").split():
                if iw < len(W): ws.append((norm(tok.split("|")[-1] if "|" in tok else tok), W[iw])); iw += 1
        if not ws or gp.get("detras"): continue
        a, b = ws[0][1]["a"], ws[-1][1]["b"] + .4
        act += [(a - .1, b, w) for w, _ in ws if len(w) >= 3]

tapada = [(e["explica"]["en"] + .2, e["explica"]["fin"]) for e in C["escenas"] if e.get("explica")]   # durante una infografía la persona queda detrás del panel: su cara no cuenta
malos = {}
for f in FR:
    t = f["t"]; vivas = {w for a, b, w in act if a <= t <= b}
    if not vivas: continue
    if any(a <= t <= b for a, b in tapada): f = {**f, "caras": []}
    subs = [x for x in f["texto"] if any(norm(x[0]) and (norm(x[0]) in w or w in norm(x[0])) and min(len(norm(x[0])), len(w)) >= 3 for w in vivas)]
    for c in f["caras"]:
        x0, y0, x1, y1 = c; hc, wc = y1 - y0, x1 - x0
        if hc < 60: continue
        cx0, cx1, cy0, cy1 = x0 - .1 * wc, x1 + .1 * wc, y0 - .2 * hc, y1 + .08 * hc
        for s in subs:
            if s[1] < cx1 and s[3] > cx0 and s[2] < cy1 and s[4] > cy0: malos.setdefault(("cara", norm(s[0])), []).append((f["i"], t))
    for s in subs:
        if s[2] < 200 or s[4] > 1620 or (s[3] > 990 and s[4] > 700): malos.setdefault(("zona", norm(s[0])), []).append((f["i"], t))

errores = []
for (tipo, w), fr in malos.items():
    racha = mejor = 1
    for (i0, _), (i1, _) in zip(fr, fr[1:]):
        racha = racha + 1 if i1 - i0 <= 2 else 1; mejor = max(mejor, racha)
    if mejor >= 3: errores.append(f"«{w}» {'encima de la cara' if tipo == 'cara' else 'fuera de la zona segura'} en {fr[0][1]:.2f}–{fr[-1][1]:.2f} s ({len(fr)} cuadros)")
if errores:
    print("✗ texto nuestro mal colocado:"); print("\n".join("  " + x for x in errores)); print("  → cambia la `y` de ese grupo en escenas.json (arriba 0.16–0.2 o abajo 0.66–0.78) y corre editar.py arreglar <nombre> <segundos> (solo esos bloques)")
    sys.exit(1)
print(f"✓ ningún subtítulo sobre la cara ni fuera de la zona segura ({len(FR)} cuadros comparados)")
