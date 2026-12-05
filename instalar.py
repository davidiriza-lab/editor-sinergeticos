"""Instalador del Editor Sinergéticos: el mismo para Mac (chip Apple) y Windows 10/11. Todo queda DENTRO de esta carpeta
(herramientas/ y .venv/): no pide contraseña de administrador ni instala programas en el sistema.

No se corre directo. Se lanza con:   Mac:      ./instalar.sh [verificar | voz-completa]
                                     Windows:  powershell -ExecutionPolicy Bypass -File instalar.ps1 [verificar | voz-completa]
  (sin nada)    instala lo que falte, con el modelo de voz LIGERO (≈480 MB); se puede repetir si se cortó el internet
  verificar     revisa la instalación y arma el video de prueba (proyectos/demo)
  voz-completa  baja el modelo de voz COMPLETO (≈1.6 GB, opcional) y deja al editor usándolo
  --sin-modelo  no baja ahora ningún modelo de voz: el ligero se baja solo la primera vez que transcribas
"""
import os, sys, json, re, shutil, platform, subprocess, tarfile, zipfile, urllib.request

RAIZ = os.path.dirname(os.path.abspath(__file__)); os.chdir(RAIZ)
HB = os.path.join(RAIZ, "herramientas"); BIN = os.path.join(HB, "bin"); os.makedirs(BIN, exist_ok=True)
WIN, MAC = sys.platform == "win32", sys.platform == "darwin"
EXE = ".exe" if WIN else ""
PYV = os.path.join(RAIZ, ".venv", "Scripts", "python.exe") if WIN else os.path.join(RAIZ, ".venv", "bin", "python")
UV = os.path.join(BIN, "uv" + EXE)
NODE = os.path.join(HB, "node", "node.exe") if WIN else os.path.join(HB, "node", "bin", "node")
NPM = os.path.join(HB, "node", "node_modules" if WIN else os.path.join("lib", "node_modules"), "npm", "bin", "npm-cli.js")
ARGS = sys.argv[1:]
os.environ["PATH"] = os.pathsep.join([BIN, os.path.dirname(NODE), os.environ.get("PATH", "")])
os.environ["UV_PYTHON_INSTALL_DIR"] = os.path.join(HB, "python"); os.environ["PYTHONUTF8"] = "1"
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
if WIN: os.system("")   # activa los colores en la consola de Windows
ok = lambda t: print(f"\033[32m✓\033[0m {t}", flush=True)
paso = lambda t: print(f"\n\033[36m▸ {t}\033[0m", flush=True)
aviso = lambda t: print(f"\033[33m⚠ {t}\033[0m", flush=True)
def alto(t): print(f"\033[31m✗ {t}\033[0m", flush=True); sys.exit(1)
def sale(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **k)


def baja(url, destino):
    """Descarga con reintento; escribe primero a .parte para no dejar un archivo a medias."""
    for intento in (1, 2, 3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "editor-sinergeticos"}), timeout=60) as r, open(destino + ".parte", "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            os.replace(destino + ".parte", destino); return destino
        except Exception as e:
            if intento == 3: alto(f"no pude descargar {url} ({e}). Revisa el internet y vuelve a correr el instalador: sigue donde se quedó.")


def texto(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "editor-sinergeticos"}), timeout=30) as r: return r.read().decode()


def saca(archivo, destino, quitar_raiz=False, solo=None):
    """Descomprime zip / tar.gz / tar.xz. quitar_raiz: sin la carpeta de arriba. solo: nombres de archivo que se quieren (se dejan sueltos en destino)."""
    os.makedirs(destino, exist_ok=True); base = os.path.realpath(destino)
    es_zip = archivo.endswith(".zip"); A = zipfile.ZipFile(archivo) if es_zip else tarfile.open(archivo)
    for m in (A.infolist() if es_zip else A.getmembers()):
        nombre = m.filename if es_zip else m.name
        if (m.is_dir() if es_zip else not (m.isfile() or m.issym())): continue
        rel = os.path.basename(nombre) if solo else ("/".join(nombre.split("/")[1:]) if quitar_raiz else nombre)
        if not rel or (solo and os.path.basename(nombre) not in solo): continue
        out = os.path.realpath(os.path.join(base, rel))
        if not out.startswith(base + os.sep): continue   # nunca escribir fuera de la carpeta
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not es_zip and m.issym():
            if os.path.lexists(out): os.remove(out)
            os.symlink(m.linkname, out); continue
        with (A.open(m) if es_zip else A.extractfile(m)) as src, open(out, "wb") as f: shutil.copyfileobj(src, f, 1 << 20)
        modo = (m.external_attr >> 16) if es_zip else m.mode
        if not WIN and modo & 0o111: os.chmod(out, 0o755)
    A.close()


def navegador():
    if MAC: c = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    elif WIN:
        pf = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
        c = [os.path.join(p, r) for r in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe") for p in pf if p]
    else: c = ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/local/bin/chromium"]
    guardado = os.path.join(HB, "chrome.txt")
    if os.path.exists(guardado): c.insert(0, open(guardado, encoding="utf-8").read().strip())
    return next((x for x in c if x and os.path.exists(x)), None)


def revisa_equipo():
    if MAC:
        if platform.machine() != "arm64": alto("Esta Mac no tiene chip Apple (M1, M2, M3…): este editor necesita uno.")
        if int(platform.mac_ver()[0].split(".")[0] or 0) < 13: alto("Hace falta macOS 13 o más nuevo.")
        sale(["xattr", "-dr", "com.apple.quarantine", RAIZ])
    if WIN:
        if any(ord(ch) > 127 for ch in RAIZ): alto(f"La carpeta del editor tiene acentos o «ñ» ({RAIZ}) y en Windows eso rompe la lectura de imágenes. Muévela a una ruta simple, por ejemplo C:\\editor-sinergeticos, y repite.")
        if platform.machine().upper() not in ("AMD64", "X86_64"): aviso(f"Procesador {platform.machine()}: el editor está hecho para Windows de 64 bits (Intel o AMD). En otros puede fallar.")
    libre = shutil.disk_usage(RAIZ).free / 1e9
    if libre < 6: aviso(f"Quedan {libre:.0f} GB libres en el disco: se recomiendan 8 o más.")


VOZ = os.path.join(HB, "voz.txt")   # «ligero» o «completo»: lo lee plataforma/voz.py para saber con cuál transcribir
PESO = {False: "≈480 MB", True: "≈1.6 GB"}


def voz_elegida():
    try: return "completo" if open(VOZ, encoding="utf-8").read().strip() == "completo" else "ligero"
    except OSError: return "ligero"


def baja_voz(completa):
    """Baja el modelo de voz a texto (Whisper) y anota cuál usa el editor. El ligero basta para editar; el completo escribe mejor."""
    nombre = "completo" if completa else "ligero"
    print(f"   bajando el modelo de voz {nombre} ({PESO[completa]}, solo la primera vez)…", flush=True)
    if MAC: cod = f"from huggingface_hub import snapshot_download as d; d('mlx-community/whisper-{'large-v3-turbo' if completa else 'small-mlx'}')"
    else: cod = f"from faster_whisper import WhisperModel as W; W('{'large-v3-turbo' if completa else 'small'}', device='cpu', compute_type='int8')"
    r = sale([PYV, "-c", cod])
    if r.returncode:
        aviso("no se pudo bajar ahora (revisa el internet)" + ("; el editor sigue con el modelo ligero" if completa else "; se baja solo la primera vez que transcribas"))
        return False
    open(VOZ, "w", encoding="utf-8").write(nombre + "\n"); ok(f"modelo de voz {nombre} listo")
    return True


def voz_completa():
    if not os.path.exists(PYV): alto("primero instala el editor (corre el instalador sin nada)")
    if baja_voz(True): print("\n\033[32mListo.\033[0m Desde ahora el editor transcribe con el modelo completo.")
    else: sys.exit(1)


def instala():
    revisa_equipo()
    D = os.path.join(HB, "descargas"); os.makedirs(D, exist_ok=True)

    paso("1/7 ffmpeg (video y audio)")
    if not (os.path.exists(os.path.join(BIN, "ffmpeg" + EXE)) and os.path.exists(os.path.join(BIN, "ffprobe" + EXE))):
        if MAC:
            for p in ("ffmpeg", "ffprobe"): saca(baja(f"https://ffmpeg.martin-riedl.de/redirect/latest/macos/arm64/release/{p}.zip", os.path.join(D, p + ".zip")), BIN, solo=[p])
        else:   # compilación estática de BtbN (versión 7: el editor usa opciones que la 6 no trae)
            A = "win64" if WIN else ("linux64" if platform.machine() in ("x86_64", "AMD64") else "linuxarm64"); ext = "zip" if WIN else "tar.xz"
            nombre = f"ffmpeg-master-latest-{A}-gpl.{ext}"
            try:
                ns = [a["name"] for a in json.loads(texto("https://api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest"))["assets"]]
                ns = sorted((n for n in ns if re.fullmatch(rf"ffmpeg-n\d+\.\d+-latest-{A}-gpl-\d+\.\d+\.{re.escape(ext)}", n)), key=lambda n: [int(x) for x in re.findall(r"\d+", n)[:2]])
                if ns: nombre = ns[-1]
            except Exception: pass
            saca(baja(f"https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/{nombre}", os.path.join(D, "ffmpeg." + ext)), BIN, solo=["ffmpeg" + EXE, "ffprobe" + EXE])
        if not WIN:
            for p in ("ffmpeg", "ffprobe"): os.chmod(os.path.join(BIN, p), 0o755)
        if MAC: sale(["xattr", "-dr", "com.apple.quarantine", BIN])
    v = sale(["ffmpeg", "-version"]).stdout.split("\n")[0]
    if not re.search(r"version n?(\d+)", v) and "version" not in v: alto("ffmpeg no arranca. Si un antivirus lo bloqueó, permite la carpeta del editor y repite.")
    ok(" ".join(v.split()[:3]))

    paso("2/7 Node (motor que arma el video)")
    if not os.path.exists(NODE):
        np_ = "darwin-arm64.tar.gz" if MAC else "win-x64.zip" if WIN else ("linux-x64.tar.gz" if platform.machine() in ("x86_64", "AMD64") else "linux-arm64.tar.gz")
        m = re.search(rf"node-v[0-9.]+-{re.escape(np_)}", texto("https://nodejs.org/dist/latest-v22.x/SHASUMS256.txt"))
        if not m: alto("no encontré la descarga de Node. Repite en unos minutos.")
        saca(baja(f"https://nodejs.org/dist/latest-v22.x/{m.group(0)}", os.path.join(D, "node." + ("zip" if WIN else "tar.gz"))), os.path.join(HB, "node"), quitar_raiz=True)
    ok("node " + sale([NODE, "-v"]).stdout.strip())
    if not os.path.isdir(os.path.join("motor", "node_modules", "puppeteer-core")):
        r = sale([NODE, NPM, "install", "--no-audit", "--no-fund"], cwd=os.path.join(RAIZ, "motor"))
        if r.returncode: alto("no se pudo instalar el motor de render:\n" + (r.stderr or r.stdout)[-800:])
    ok("motor de render")

    paso("3/7 Python y voz a texto (transcribe en tu compu, sin internet)")
    if not os.path.exists(PYV) or sale([PYV, "-c", "pass"]).returncode:   # falta, o la carpeta del editor se movió y el entorno quedó apuntando a la ruta vieja
        r = sale([UV, "venv", "-q", "--clear", "--python", "3.12", ".venv"])
        if r.returncode: alto("no se pudo crear el entorno de Python:\n" + r.stderr[-800:])
    # mlx-whisper declara PyTorch (≈600 MB) pero solo lo usa para convertir modelos, no para transcribir: no se instala
    sin = os.path.join(HB, "sin.txt"); open(sin, "w", encoding="utf-8").write("torch\n")
    base = [UV, "pip", "install", "-q", "--python", PYV, "-r", "requirements.txt"]
    r = sale(base + ["--excludes", sin])
    if r.returncode: r = sale(base)
    if r.returncode: alto("no se pudieron instalar los paquetes de Python:\n" + r.stderr[-1200:])
    if not MAC:   # mlx_whisper solo existe en Mac: aquí responde un módulo con la misma interfaz (plataforma/python)
        sp = sale([PYV, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"]).stdout.strip()
        open(os.path.join(sp, "cinematic-plataforma.pth"), "w", encoding="utf-8").write(os.path.join(RAIZ, "plataforma", "python") + "\n")
    prueba = "import mlx_whisper, cv2, numpy" + ("" if MAC else ", faster_whisper, mediapipe, rapidocr_onnxruntime; assert cv2.__version__.startswith('4.')")
    r = sale([PYV, "-c", prueba])
    if r.returncode: alto("los paquetes de Python no cargan:\n" + r.stderr[-1200:])
    ok("paquetes de Python listos")
    if "--sin-modelo" in ARGS: aviso("el modelo de voz se baja la primera vez que transcribas")
    else: baja_voz(completa=voz_elegida() == "completo")   # la primera vez, el ligero; el completo es opcional (voz-completa)

    paso("4/7 Navegador para armar el video")
    c = navegador()
    if not c and MAC:   # sin Chrome instalado: uno propio dentro de herramientas/
        r = sale([NODE, os.path.join(os.path.dirname(NPM), "npx-cli.js"), "-y", "@puppeteer/browsers", "install", "chrome@stable", "--path", os.path.join(HB, "chrome")])
        m = re.search(r"chrome@\S+ (.+)", r.stdout or ""); c = m.group(1).strip() if m and os.path.exists(m.group(1).strip()) else None
    if not c: alto("no encontré Google Chrome" + (" ni Microsoft Edge" if WIN else "") + ". Instala Google Chrome (google.com/chrome) y repite el instalador.")
    open(os.path.join(HB, "chrome.txt"), "w", encoding="utf-8").write(c); ok(os.path.basename(c))

    paso("5/7 Herramientas de visión (silueta, ojos, color HDR, lectura cuadro por cuadro)")
    if MAC:
        for f in os.listdir(os.path.join("plataforma", "mac", "bin")): os.chmod(os.path.join("plataforma", "mac", "bin", f), 0o755)
        sale(["xattr", "-dr", "com.apple.quarantine", os.path.join(RAIZ, "plataforma")]); ok("Vision de Apple (ya viene en tu Mac)")
    else:
        r = sale([PYV, "-c", "import sys; sys.path.insert(0, 'plataforma'); import comun; [comun.modelo(n) for n in comun.URL]"])
        ok("modelos de visión (≈25 MB)") if not r.returncode else aviso("los modelos de visión se bajan solos la primera vez")

    paso("6/7 Efectos de sonido (se generan aquí mismo, libres de derechos)")
    r = sale([PYV, os.path.join("audio", "efectos_basicos.py")])
    ok("estilo-cine/sfx") if not r.returncode else alto("no se pudieron generar los efectos:\n" + r.stderr[-600:])

    paso("7/7 Skill de Claude (para que cualquier conversación nueva sepa editar)")
    skills = os.environ.get("SKILLS_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "skills")
    sk = os.path.join(skills, "editor-sinergeticos"); os.makedirs(sk, exist_ok=True)
    nota = f"\n> Carpeta del editor: `{RAIZ}` (las rutas de esta skill son relativas a esa carpeta). Python del editor: `{PYV}`.\n"
    open(os.path.join(sk, "SKILL.md"), "w", encoding="utf-8").write(open(os.path.join("skill", "SKILL.md"), encoding="utf-8").read() + nota); ok("skill en " + sk)
    if os.path.isdir(os.path.join(skills, "cinematic-3d-motion")): aviso("también existe la skill anterior (cinematic-3d-motion, del paquete viejo): conviene borrarla para que no choquen")
    shutil.rmtree(D, ignore_errors=True)   # las descargas ya se descomprimieron
    ok("config/kit.json") if os.path.exists(os.path.join("config", "kit.json")) else aviso("falta config/kit.json: Claude, créalo con los datos de la persona (INSTALAR.md, paso 4)")
    print("\n\033[32mListo.\033[0m Sigue con la prueba:  " + ("powershell -ExecutionPolicy Bypass -File instalar.ps1 verificar" if WIN else "./instalar.sh verificar"))


def verifica():
    mal = []
    def chk(titulo, bien, arreglo="repite el instalador"):
        print(f"\033[32m✓\033[0m {titulo}" if bien else f"\033[31m✗\033[0m {titulo}  →  {arreglo}", flush=True)
        if not bien: mal.append(titulo)
    v = sale(["ffmpeg", "-version"]).stdout if shutil.which("ffmpeg") else ""
    chk("ffmpeg", bool(v) and bool(shutil.which("ffprobe")))
    chk("Node", os.path.exists(NODE) and sale([NODE, "-v"]).returncode == 0)
    c = navegador(); chk("Navegador", bool(c), "instala Google Chrome y repite el instalador")
    prueba = "import mlx_whisper, cv2, numpy" + ("" if MAC else "; import sys; sys.path.insert(0, 'plataforma'); import comun, rapidocr_onnxruntime; comun.Persona(False); comun.Caras()")
    chk("Python, voz a texto y visión", os.path.exists(PYV) and sale([PYV, "-c", prueba]).returncode == 0)
    print(f"  modelo de voz: {voz_elegida()}" + ("" if voz_elegida() == "completo" else "  (el completo es opcional: ≈1.6 GB, se baja con «voz-completa»)"), flush=True)
    chk("Motor de render", os.path.isdir(os.path.join("motor", "node_modules", "puppeteer-core")))
    chk("Efectos de sonido", os.path.exists(os.path.join("estilo-cine", "sfx", "whoosh_rapido.mp3")))
    chk("Tus datos", os.path.exists(os.path.join("config", "kit.json")), "Claude: crea config/kit.json (INSTALAR.md, paso 4)")
    if "--sin-render" in ARGS or any(m != "Tus datos" for m in mal): sys.exit(1 if mal else 0)
    print("\n\033[36mVideo de prueba (proyectos/demo, cerca de 1 minuto)…\033[0m", flush=True)
    r = subprocess.run([NODE, os.path.join("estilo-cine", "render.mjs"), os.path.join("proyectos", "demo")], env={**os.environ, "CHROME": c})
    out = os.path.join(RAIZ, "proyectos", "demo", "salida", "cine_codigo.mp4")
    if r.returncode or not os.path.exists(out): alto("el video de prueba no se pudo armar (lee el error de arriba)")
    print(f"\033[32m✓ Todo funciona:\033[0m {out}"); sys.exit(1 if mal else 0)


if __name__ == "__main__":
    if not os.path.exists(UV): alto("lanza el instalador con ./instalar.sh (Mac) o instalar.ps1 (Windows): ellos preparan lo necesario")
    verifica() if "verificar" in ARGS else voz_completa() if "voz-completa" in ARGS else instala()
