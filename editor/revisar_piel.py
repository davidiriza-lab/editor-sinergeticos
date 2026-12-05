"""REVISOR DE PIEL Y COLOR: que el filtro se note poco, la piel no quede "de plástico" y las ojeras estén difuminadas, no borradas.

Uso: .venv/bin/python editor/revisar_piel.py proyectos/<nombre>
Compara cuadros/ (original) contra cuadros_pro/ (con filtro) en 8 momentos del video, sobre la cara (revision/_fotogramas.json):
  1. TEXTURA: la nitidez de la piel (varianza del Laplaciano) no debe caer por debajo del 55 % del original → si no, «plástico».
  2. COLOR: la piel no se corre de tono (a*, b* de LAB) más de 6 unidades → si no, pálida, verde o naranja.
  3. OJERAS: el contraste entre la zona bajo los ojos y la mejilla debe BAJAR a entre 35 % y 95 % del original: si queda > 95 % no se
     ven cambios; si queda < 35 % se borraron y se ve raro (Saúl: «las ojeras literal se fueron»).
  4. BRILLO: el filtro no debe subir ni bajar el brillo medio de la cara más de 6 niveles.
Deja revision/piel_comparacion.jpg (original arriba, filtrado abajo, 8 caras) para que el revisor humano lo mire.
Los avisos son para el revisor humano; bloquean (código 1) la textura «de plástico», el color corrido y las ojeras BORRADAS.
"""
import sys, os, json, glob
import numpy as np, cv2

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
FJ = J("revision/_fotogramas.json")
if not os.path.exists(FJ): sys.exit("✗ falta revision/_fotogramas.json (lo escribe revision/revisar_final.py)")
FR = [f for f in json.load(open(FJ))["f"] if f["caras"]]
if not FR: print("REVISOR DE PIEL · no se detectó ninguna cara: nada que comparar"); sys.exit(0)
ojos = {}
if os.path.exists(J("ojos.txt")):
    for l in open(J("ojos.txt")):
        p = l.split()
        if len(p) >= 9: ojos[int(p[0])] = [float(x) for x in p[1:9]]
idx = np.linspace(0, len(FR) - 1, 8).astype(int); errores, avisos, tiras, R_tex, R_oj = [], [], [], [], []
for k in idx:
    f = FR[k]; i = f["i"] + 1; c = max(f["caras"], key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    a = cv2.imread(J(f"cuadros/{i:05d}.jpg")); b = cv2.imread(J(f"cuadros_pro/{i:05d}.jpg"))
    if a is None or b is None: continue
    x0, y0, x1, y1 = [int(v) for v in c]; w, h = x1 - x0, y1 - y0
    zx0, zx1, zy0, zy1 = max(0, x0 + int(.15 * w)), min(a.shape[1], x1 - int(.15 * w)), max(0, y0 + int(.25 * h)), min(a.shape[0], y1 - int(.1 * h))
    ra, rb = a[zy0:zy1, zx0:zx1], b[zy0:zy1, zx0:zx1]
    if ra.size == 0: continue
    lap = lambda r: cv2.Laplacian(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    R_tex.append(lap(rb) / max(lap(ra), 1e-6))
    la, lb = cv2.cvtColor(ra, cv2.COLOR_BGR2LAB).astype(float), cv2.cvtColor(rb, cv2.COLOR_BGR2LAB).astype(float)
    d_ab = float(np.hypot(la[..., 1].mean() - lb[..., 1].mean(), la[..., 2].mean() - lb[..., 2].mean())); d_l = float(abs(la[..., 0].mean() - lb[..., 0].mean()))
    if d_ab > 6: errores.append(f"color: la piel se corrió {d_ab:.1f} unidades de tono en {f['t']:.1f} s (máx. 6): sube `color` a 0 en config/kit.json › piel")
    if d_l > 6 * 255 / 100: avisos.append(f"brillo de la cara cambió {d_l:.0f} niveles en {f['t']:.1f} s")
    o = ojos.get(f["i"] + 1) or ojos.get(f["i"])
    if o:
        ew = max(o[1] - o[0], o[5] - o[4]) or 40
        def contraste(img):
            L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[..., 0].astype(float); cs = []
            for ix0, ix1, iy0, iy1 in ((o[0], o[1], o[2], o[3]), (o[4], o[5], o[6], o[7])):
                cx = int((ix0 + ix1) / 2); bajo = L[int(iy1 + .15 * ew):int(iy1 + .55 * ew), int(cx - .4 * ew):int(cx + .4 * ew)]; mej = L[int(iy1 + 1.1 * ew):int(iy1 + 1.5 * ew), int(cx - .4 * ew):int(cx + .4 * ew)]
                if bajo.size and mej.size: cs.append(abs(mej.mean() - bajo.mean()))
            return float(np.mean(cs)) if cs else None
        ca, cb = contraste(a), contraste(b)
        if ca and ca > 4 and cb is not None: R_oj.append(cb / ca)
    ch = 220; ta, tb = cv2.resize(a[max(0, y0 - int(.15 * h)):y1 + int(.1 * h), max(0, x0 - int(.1 * w)):x1 + int(.1 * w)], (ch, ch)), cv2.resize(b[max(0, y0 - int(.15 * h)):y1 + int(.1 * h), max(0, x0 - int(.1 * w)):x1 + int(.1 * w)], (ch, ch))
    tiras.append(np.vstack([ta, tb]))
if tiras: cv2.imwrite(J("revision/piel_comparacion.jpg"), np.hstack(tiras))
tex = float(np.median(R_tex)) if R_tex else 1.0; oj = float(np.median(R_oj)) if R_oj else None
if tex < .55: errores.append(f"textura: la piel conserva solo el {tex * 100:.0f} % de su nitidez (mín. 55 %): se ve de plástico. Baja `fuerza` en config/kit.json › piel y repite `preparar`")
if tex > .98: avisos.append("textura: el filtro casi no se nota (piel idéntica al original): ¿se aplicó? (`preparar` sin --sin-piel)")
if oj is not None:
    if oj < .35: errores.append(f"ojeras: el contraste bajó a {oj * 100:.0f} % (se borraron; mínimo 35 %): se ve raro. Baja `ojeras` en config/kit.json › piel (0.4 aprobado, tope 0.5) y repite `preparar`")
    elif oj > .95: avisos.append(f"ojeras: el contraste sigue en {oj * 100:.0f} % (no se difuminaron): si la persona tiene ojeras, sube `ojeras` poco a poco (máx. 0.5)")
json.dump({"errores": errores, "avisos": avisos, "textura": round(tex, 2), "ojeras": None if oj is None else round(oj, 2)}, open(J("revision/piel.json"), "w"), ensure_ascii=False, indent=1)
print(f"REVISOR DE PIEL · nitidez conservada {tex * 100:.0f} %" + (f" · ojeras al {oj * 100:.0f} %" if oj is not None else " · (sin datos de ojos)") + " · comparación en revision/piel_comparacion.jpg")
for x in avisos: print("  ⚠", x)
for x in errores: print("  ✗", x)
if errores: sys.exit(1)
print("✓ piel natural: filtro leve, sin plástico, color sin correrse")
