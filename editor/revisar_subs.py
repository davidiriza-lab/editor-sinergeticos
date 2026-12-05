"""REVISOR DE ORTOGRAFÍA Y NOMBRES: busca en los subtítulos lo que Whisper suele escribir mal y deja el texto completo para leerlo.

Uso: .venv/bin/python editor/revisar_subs.py proyectos/<nombre>
Lee voz/palabras.json (lo que van a leer los espectadores) y avisa de:
  · palabras con poca confianza de Whisper (p < 0.60): casi siempre son nombres propios, marcas o palabras en inglés mal escuchadas
  · palabras repetidas seguidas ("de de", "que que") que no son un tartamudeo del video
  · mayúscula a media frase (probable nombre mal escrito o inicio de frase partido por Whisper)
  · errores conocidos de Whisper en español de México (Cloud→Claude, cernio→Zernio, grock→Grok…) y nombres de config/kit.json que no se escribieron igual
  · números o símbolos sueltos, palabras de 1 letra raras, caracteres que no son español (alucinaciones)
Escribe proyectos/<nombre>/revision/subtitulos.txt (el texto completo tal como se leerá, para el revisor humano) y revision/subs.json.
Los avisos NO bloquean: se corrigen en config/kit.json › cambia (para todos los videos) o en metodo.json › cambia (solo este) y se vuelve a correr
`editar.py cortar` (o se escribe `palabra|como_se_ve` en escenas.json).
"""
import sys, os, json, re, unicodedata

P = os.path.abspath(sys.argv[1]); J = lambda f: os.path.join(P, f)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = json.load(open(os.path.join(RAIZ, "config", "kit.json"))) if os.path.exists(os.path.join(RAIZ, "config", "kit.json")) else {}
M = json.load(open(J("metodo.json"))); W = json.load(open(J("voz/palabras.json")))
norm = lambda s: re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn"))
NOMBRES = list(dict.fromkeys(KIT.get("nombres", []) + M.get("nombres", [])))
CONOCIDOS = {  # lo que Whisper escribe mal con frecuencia → lo correcto
    "cloud": "Claude", "claud": "Claude", "clode": "Claude", "claudio": "Claude", "carlos": "Claude (¿?)", "cernio": "Zernio", "zernie": "Zernio",
    "grock": "Grok", "grog": "Grok", "brok": "Grok", "inmarca": "mi marca", 
    "chat gpt": "ChatGPT", "chatgpt": "ChatGPT", "capcut": "CapCut", "intagram": "Instagram", "instagran": "Instagram", "tiktok": "TikTok",
}
avisos, conf_baja = [], []
for k, w in enumerate(W):
    t = w["t"]; n = norm(t)
    if "p" in w and w["p"] < .60 and len(n) >= 3: conf_baja.append((k, t, w["a"], w["p"]))
    if n in CONOCIDOS: avisos.append(f"palabra {k} @ {w['a']:.2f} s: «{t}» suele ser «{CONOCIDOS[n]}» (config/kit.json › cambia)")
    if k and norm(W[k - 1]["t"]) == n and len(n) <= 4 and n not in ("ya", "no", "si", "muy", "mas") and w["a"] - W[k - 1]["b"] < .5: avisos.append(f"palabras {k - 1}-{k} @ {W[k - 1]['a']:.2f} s: «{W[k - 1]['t']} {t}» repetida")
    if k and t[:1].isupper() and not re.search(r"[.?!¿¡:]$", W[k - 1]["t"]) and w["a"] - W[k - 1]["b"] < .25 and t[:1].isalpha() and n not in ("dios", "internet", "google", "mexico", "mx") and not any(norm(x) == n or n in norm(x) for x in NOMBRES) and len(n) > 3:
        avisos.append(f"palabra {k} @ {w['a']:.2f} s: «{t}» con mayúscula a media frase ¿nombre propio mal escrito o frase partida?")
    if re.search(r"[^\w\s.,;:¿?¡!\"'()\-áéíóúüñÁÉÍÓÚÜÑ%$@#/+*&]", t): avisos.append(f"palabra {k} @ {w['a']:.2f} s: «{t}» trae un símbolo raro")
    if len(n) == 1 and n not in ("a", "y", "o", "u", "e") and not n.isdigit(): avisos.append(f"palabra {k} @ {w['a']:.2f} s: «{t}» suelta de una letra")
for nom in NOMBRES:   # un nombre propio de config/kit.json debe aparecer escrito igual cada vez
    base = norm(nom.split()[0])
    for k, w in enumerate(W):
        if len(norm(w["t"])) >= 4 and norm(w["t"]) != base and len(base) >= 4 and (norm(w["t"]) in base or base in norm(w["t"]) or __import__("difflib").SequenceMatcher(None, norm(w["t"]), base).ratio() > .8) and w["t"].strip(".,;:?!¿¡") != nom.split()[0]:
            avisos.append(f"palabra {k} @ {w['a']:.2f} s: «{w['t']}» parece «{nom}» escrito distinto")
for k, t, a, p in conf_baja[:20]: avisos.append(f"palabra {k} @ {a:.2f} s: «{t}» con poca confianza de Whisper ({p:.2f}): confírmala oyendo ese momento")

# texto completo como lo leerán (un renglón por frase: corta en pausas > 0.5 s o en signos)
lineas, cur, t0 = [], [], None
for k, w in enumerate(W):
    if t0 is None: t0 = w["a"]
    cur.append(w["t"])
    if k == len(W) - 1 or W[k + 1]["a"] - w["b"] > .5 or re.search(r"[.?!]$", w["t"]): lineas.append(f"{t0:6.2f}  {' '.join(cur)}"); cur, t0 = [], None
os.makedirs(J("revision"), exist_ok=True); open(J("revision/subtitulos.txt"), "w").write("\n".join(lineas) + "\n")
json.dump({"avisos": avisos}, open(J("revision/subs.json"), "w"), ensure_ascii=False, indent=1)
print(f"REVISOR DE ORTOGRAFÍA · {len(W)} palabras · texto completo en revision/subtitulos.txt")
for a in avisos[:40]: print("  ⚠", a)
print("✓ sin avisos de ortografía" if not avisos else f"  → {len(avisos)} aviso(s): léelos con el texto completo y corrige lo que sea un error real")
