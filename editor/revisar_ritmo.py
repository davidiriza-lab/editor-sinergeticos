"""REVISOR DE RITMO Y ANIMACIONES: que el video no se sienta muerto, ni cansado, ni con tomas de medio segundo.

Uso: .venv/bin/python editor/revisar_ritmo.py proyectos/<nombre>
Lee cine.json, voz/palabras.json y corte/mapa.json y comprueba:
  1. Arranque: la primera palabra en los primeros 0.30 s (sin cuadros muertos al inicio).
  2. Tiempo sin cambio: nunca más de 3.5 s seguidos sin que cambie algo en pantalla (texto nuevo, animación, escena, corte).
  3. Transiciones: demasiadas cansan (máx. 1 transición cada 5 s); y las escenas con `trans` seguidas sin aire.
  4. Tomas muy cortas: ninguna toma de cámara de menos de 0.6 s y ninguna escena de menos de 1.2 s.
  5. Textos: ninguno en pantalla menos de 0.45 s (no se lee) ni más de 5 s (se queda pegado).
  6. Variedad: un video de más de 25 s con CERO animaciones (solo subtítulos) se siente plano: avisa.
  7. Duración: contra `duracion_max` de config/kit.json o de metodo.json, si la persona la pidió.
Los avisos NO bloquean; los errores (arranque, tomas de medio segundo, cuadros muertos) sí.
"""
import sys, os, json

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
C = json.load(open(J("cine.json"))); W = json.load(open(J("voz/palabras.json"))); M = json.load(open(J("metodo.json")))
piezas = json.load(open(J("corte/mapa.json")))["piezas"]; DUR = sum(b - a for a, b in piezas)
errores, avisos = [], []
ANIM = ("chips", "invita", "hoja", "notifs", "orden", "embudo", "versus", "pregunta", "crono", "cta", "dm", "pixel", "sello", "cuenta", "apps", "lista", "tecleo",
        "lluvia", "nb1", "nb2", "prompt5", "fondos", "clones", "vscode", "napkin", "ui", "tel", "ventanas", "empuje", "golpe")
iw, ev, trans, grupos, escs = 0, [0.0], [], [], []
for k, e in enumerate(C["escenas"]):
    gs = []
    for gp in e["grupos"]:
        n = sum(len(l.lstrip("-*~^").split()) for l in gp["lineas"]); ws = W[iw:iw + n]; iw += n
        if ws: gs.append((ws[0]["a"], ws[-1]["b"], gp)); ev.append(ws[0]["a"])
    a = (e.get("inicio") if e.get("inicio") is not None else (gs[0][0] if gs else None)); fin = gs[-1][1] if gs else None
    if a is not None: ev.append(a); escs.append((k, a, fin, e))
    if k and e.get("trans"): trans.append((k, a))
    for kk in ANIM:
        v = e.get(kk)
        if isinstance(v, dict):
            for x in ("en", "escribe", "impulsar", "tacha", "swap", "llena", "flecha", "guion", "ideas", "negocio"):
                if isinstance(v.get(x), (int, float)): ev.append(v[x])
            for it in v.get("items", []) + v.get("pasos", []):
                if isinstance(it, dict) and "en" in it: ev.append(it["en"])
        elif kk == "golpe" and isinstance(v, (int, float)): ev.append(v)
    grupos += [(a_, b_, e) for a_, b_, _ in gs for _ in [0]]
    for a_, b_, gp in gs:
        d = b_ - a_
        if d < .45: avisos.append(f"escena {k}: un texto dura {d:.2f} s en pantalla (no se alcanza a leer): júntalo con el siguiente")
        if d > 5.0: avisos.append(f"escena {k}: un texto se queda {d:.1f} s en pantalla: pártelo para que cambie")
cortes = []; t = 0
for a, b in piezas[:-1]: t += b - a; cortes.append(t)
ev += cortes; ev.append(DUR); ev = sorted(x for x in set(round(x, 2) for x in ev) if 0 <= x <= DUR)

if W[0]["a"] > .30: errores.append(f"arranque: la primera palabra sale a los {W[0]['a']:.2f} s (máx. 0.30): recorta el inicio del primer tramo")
for a, b in zip(ev, ev[1:]):
    if b - a > 3.5: avisos.append(f"{a:.1f}–{b:.1f} s: {b - a:.1f} s sin que cambie nada en pantalla (máx. 3.5): añade una animación, parte el texto o mete un cambio de escena")
muertos = sum(max(0, (b - a) - 3.0) for a, b in zip(ev, ev[1:]))
if muertos > .05 * DUR: errores.append(f"cuadros muertos: {muertos:.1f} s ({muertos / DUR * 100:.0f} %) con la pantalla quieta más de 3 s (máx. 5 % del video)")
if len(trans) > max(1, DUR / 5): avisos.append(f"{len(trans)} transiciones en {DUR:.0f} s (máx. 1 cada 5 s): quita las que no aportan (Saúl: «demasiadas transiciones»)")
for (k1, a1), (k2, a2) in zip(trans, trans[1:]):
    if a1 is not None and a2 is not None and a2 - a1 < 1.5: avisos.append(f"escenas {k1} y {k2}: dos transiciones en {a2 - a1:.1f} s")
for k, a, f, e in escs:
    if f is not None and f - a < 1.2 and k < len(C["escenas"]) - 1: avisos.append(f"escena {k} ({a:.1f} s): dura solo {f - a:.1f} s; júntala con la siguiente")
dc = [b - a for a, b in piezas]
for k, d in enumerate(dc):
    if d < .6: errores.append(f"toma {k} del corte: dura {d:.2f} s (mínimo 0.6): marca ese tramo como «entero» en metodo.json y repite `cortar`")
n_anim = sum(1 for e in C["escenas"] if any(k in e for k in ANIM) or e.get("visual") != "persona")
if DUR > 25 and n_anim == 0: avisos.append(f"el video dura {DUR:.0f} s y no tiene ninguna animación (solo subtítulos): se siente plano. Añade chips, tarjetas, logos o una escena gráfica donde la persona nombra algo")
# ---- tomas de apoyo (b-roll del evento) ----
tm = [(k, a, f, e) for k, a, f, e in escs if e.get("visual") == "toma"]
for k, a, f, e in tm:
    d = (f if f is not None else DUR) - a
    if d < .9: errores.append(f"escena {k} ({a:.1f} s): toma de apoyo de solo {d:.2f} s (mínimo 0.9): las tomas de medio segundo se sienten como un error")
    elif d > 6.5: avisos.append(f"escena {k} ({a:.1f} s): toma de apoyo de {d:.1f} s: parte el texto en dos tomas distintas")
ids = [e["toma"]["id"] for k, a, f, e in tm if isinstance(e.get("toma"), dict)]
for x, y in zip(ids, ids[1:]):
    if x == y: avisos.append(f"dos tomas de apoyo seguidas de «{x}»: usa otra toma o junta las dos")
if tm and tm[0][0] == 0: errores.append("el video abre con una toma de apoyo: debe abrir con la persona (el gancho)")
if tm and tm[-1][0] == len(C["escenas"]) - 1: avisos.append("el video cierra con una toma de apoyo: el llamado a la acción debe decirlo la persona a cámara")
ocup = sum(((f if f is not None else DUR) - a) for k, a, f, e in tm)
if tm and ocup > .55 * DUR: avisos.append(f"las tomas de apoyo ocupan {ocup / DUR * 100:.0f} % del video (máx. 55 %): que la persona se vea más")
if tm and len(tm) < 2 and DUR > 40: avisos.append("solo 1 toma de apoyo en un video largo: reparte más tomas del evento donde la persona nombra lo que se ve")
if not tm and DUR > 30 and n_anim < DUR / 10:   # sin tomas del evento, el video se ilustra con animaciones: una cada ~8–10 s como mínimo
    avisos.append(f"solo {n_anim} animación(es) en {DUR:.0f} s y sin tomas de apoyo: añade más (una cada 8–10 s) donde la persona nombra algo: chips, número que sube, lista, letrero…")
mx = KIT.get("duracion_max") or M.get("duracion_max")
if mx and DUR > mx + 1: errores.append(f"dura {DUR:.0f} s y la persona pidió máximo {mx} s: quita tramos")
json.dump({"errores": errores, "avisos": avisos, "duracion": round(DUR, 1), "transiciones": len(trans), "animaciones": n_anim}, open(J("revision/ritmo.json"), "w"), ensure_ascii=False, indent=1)
print(f"REVISOR DE RITMO · {DUR:.1f} s · {len(C['escenas'])} escenas · {len(trans)} transiciones · {n_anim} con animación · {len(piezas)} tomas")
for x in avisos: print("  ⚠", x)
for x in errores: print("  ✗", x)
if errores: sys.exit(1)
print("✓ ritmo sano: sin cuadros muertos, sin tomas de medio segundo, transiciones medidas")
