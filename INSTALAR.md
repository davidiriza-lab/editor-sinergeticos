# Instalar el Editor Sinergéticos · instrucciones para Claude

Vas a instalar un editor de video en la compu de una persona que **no es técnica**. Háblale simple («estoy bajando las herramientas, son unos minutos»), avísale antes de cada ventana de permiso («te va a salir una ventana, elige Permitir») y no le pidas que abra la Terminal ni que edite archivos. Todo se instala **dentro de la carpeta del editor**: no hace falta contraseña de administrador.

## 1. Revisa la compu

| | Mac | Windows |
|---|---|---|
| Equipo | Chip Apple: `uname -m` da `arm64` | 64 bits (Intel o AMD) |
| Sistema | macOS 13 o más nuevo: `sw_vers -productVersion` | Windows 10 u 11 |
| Disco | 6 GB libres | 6 GB libres |
| Navegador | Chrome; si falta, el instalador baja uno propio | Chrome o Edge (Edge ya viene) |

Si no cumple (Mac con Intel, Windows de 32 bits), dilo claro y detente. En Windows **no** hace falta Ubuntu ni WSL.

## 2. Baja el editor

Si la persona ya tiene la carpeta (le pasaron un zip y lo descomprimió; adentro está `instalar.py`), usa esa y salta al paso 3.

**Mac**
```
mkdir -p ~/editor-sinergeticos && curl -L https://github.com/davidiriza-lab/editor-sinergeticos/archive/refs/heads/main.tar.gz | tar -xz --strip-components 1 -C ~/editor-sinergeticos
```

**Windows** (PowerShell). Si la carpeta de usuario tiene acentos, «ñ» u otros símbolos, usa `C:\editor-sinergeticos` en vez de `$env:USERPROFILE\editor-sinergeticos`.
```
$d = "$env:USERPROFILE\editor-sinergeticos"; New-Item -ItemType Directory -Force $d | Out-Null
curl.exe -L https://github.com/davidiriza-lab/editor-sinergeticos/archive/refs/heads/main.tar.gz -o "$env:TEMP\editor-sinergeticos.tar.gz"
tar -xzf "$env:TEMP\editor-sinergeticos.tar.gz" --strip-components 1 -C $d
```

Para **actualizar** se corre lo mismo encima: no toca `config/`, `proyectos/` ni `musica/`. Después repite el paso 3.

## 3. Instala

Desde la carpeta del editor:

- **Mac:** `sh instalar.sh`
- **Windows:** `powershell -ExecutionPolicy Bypass -File instalar.ps1`

Tarda de 5 a 10 minutos y baja cerca de 1 GB (la mitad es el modelo ligero que transcribe la voz). Córrelo **en segundo plano** y avísale a la persona que puede seguir usando su compu. Hace 7 pasos y cada uno termina con ✓. Si se corta el internet, córrelo otra vez: sigue donde se quedó. Si un paso marca ✗, lee el mensaje: dice qué hacer.

## 4. Configura: sus datos y la voz

### Sus datos

Pregúntale **en un solo mensaje**, con palabras simples, y con sus respuestas crea `config/kit.json`:

```json
{
  "nombre": "Nombre Apellido",
  "handle": "@su_usuario",
  "idioma": "es",
  "cta": "INFO",
  "nombres": ["Nombres propios y marcas que suele decir"],
  "cambia": {},
  "musica": "",
  "duracion_max": 60,
  "piel": {"fuerza": 0.45, "suave": 0.8, "color": 0, "ojeras": 0.4}
}
```

- `cta`: la palabra que quiere que le comenten al final («comenta INFO»).
- `nombres`: ayudan a que el texto escriba bien su nombre, su marca y los nombres que repite.
- `cambia`: correcciones de palabras que se oyen mal (`{"cernio": "Zernio"}`); se va llenando con el uso.
- `musica`: una carpeta o un archivo con canciones que tenga derecho a usar. Vacío = usa la carpeta `musica/` del editor; si no hay canciones, el video sale sin música.
- `piel`: déjalo así. Es el filtro aprobado (muy sutil).
- **No preguntes aquí por el aspecto de sus videos.** Se elige con su primer video, viéndolo (`guia/ESTILOS.md`); cuando lo elija, se guarda aquí como `"estilo"` y, si tiene color de marca, `"acento": "#rrggbb"`.

### La voz completa (se ofrece, no se impone)

El editor ya quedó listo para trabajar: trae un modelo ligero que pasa la voz a texto. Existe uno más completo que pesa **1.6 GB** y hace que el texto salga más exacto (nombres propios, gente que habla rápido o con ruido de fondo). Ofréceselo a la persona en este momento, con palabras simples y diciéndole cuánto pesa. Por ejemplo:

> «Tu editor ya está listo para usarse. Si quieres, puedo bajar además la versión completa de la voz a texto: pesa 1.6 GB y hace que el texto de tus videos salga más exacto. Si es tu primera vez, te recomiendo probar primero con un video y bajarla después si te gusta cómo queda. ¿La bajo ahora o lo dejamos para después?»

- **No la presentes como obligatoria ni como requisito:** el editor trabaja sin ella.
- **Si es su primera vez, recomiéndale probar primero** con un video y decidir después.
- Si dice que sí: `sh instalar.sh voz-completa` en Mac, `powershell -ExecutionPolicy Bypass -File instalar.ps1 voz-completa` en Windows, en segundo plano. Desde ese momento el editor la usa solo.
- Si dice que no o que después: sigue con el paso 5. Puede pedirla cuando quiera («baja la voz completa»).

## 5. Prueba

- **Mac:** `sh instalar.sh verificar`
- **Windows:** `powershell -ExecutionPolicy Bypass -File instalar.ps1 verificar`

Revisa cada pieza y arma el video de prueba (`proyectos/demo/salida/cine_codigo.mp4`, cerca de un minuto). Cada ✗ trae a la derecha cómo arreglarlo. Cuando diga «Todo funciona», enséñale el video de prueba a la persona.

## 6. Cierra

El instalador ya dejó la skill `editor-sinergeticos` en `~/.claude/skills/`, con la ruta del editor: cualquier conversación nueva sabe editar. Si avisó que existe la skill anterior (`cinematic-3d-motion`, del paquete viejo), pregúntale a la persona si la borras para que no choquen. Dile a la persona, en dos líneas:

- que ya quedó instalado y dónde está la carpeta;
- cómo se usa: «Edita este video con el Editor Sinergéticos» y la ruta (o arrastrar el video al chat);
- que si quiere música, ponga sus canciones en la carpeta `musica/` del editor;
- si no bajó la voz completa, que puede pedirla cuando quiera.

Para editar, lee `CLAUDE.md` y `guia/GUIA.md` completa.
