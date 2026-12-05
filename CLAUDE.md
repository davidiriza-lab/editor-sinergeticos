# Editor Sinergéticos · instrucciones para Claude

Este es **un editor de video automático**: la persona te da un video suyo hablando a cámara y tú lo conviertes en un reel vertical con look de cine. Trae **un solo estilo** (Cinematic 3D Motion); si pide otro, dile que este editor hace solo ese.

- **Si no está instalado** (falta `.venv`, `herramientas/` o `config/kit.json`): sigue `INSTALAR.md` antes de nada.
- **Antes de editar, lee COMPLETA `guia/GUIA.md`.** Es la única fuente de reglas: cómo hablarle a la persona, el flujo con sus comandos, los filtros, la música y los revisores. `guia/CATALOGO-ESCENAS.md` y `guia/MEDIDAS-ZONA-SEGURA.md` se consultan al poner animaciones.
- **Los datos de la persona** están en `config/kit.json` (`nombre`, `handle`, `cta`, `nombres`, `cambia`, `musica`): úsalos siempre.
- **La voz a texto** trabaja con un modelo ligero. El completo (1.6 GB) es opcional: si `herramientas/voz.txt` dice `ligero` y el texto de un video sale con errores repetidos, ofréceselo una vez, diciendo cuánto pesa y sin presentarlo como obligatorio (`instalar.sh voz-completa` / `instalar.ps1 voz-completa`).

## Cómo se corre

Desde esta carpeta, con el Python del editor (lo llamamos `PY`):

| Sistema | `PY` |
|---|---|
| Mac | `.venv/bin/python` |
| Windows | `.venv\Scripts\python.exe` |

`PY editor/editar.py <paso> …`. El editor encuentra solo sus herramientas (ffmpeg, Node, navegador): no toques el PATH. Un proceso pesado a la vez.

## Lo que nunca se salta

1. **El plan se muestra y se aprueba antes de editar.** Nada se corta hasta que la persona diga «sí».
2. **Fondo real.** Nunca se recorta a la persona ni se pone nada detrás de ella.
3. **Las correcciones van con `arreglar`**, nunca con `terminar` otra vez.
4. **No se entrega con un ✗ en `revision/REPORTE.md`** ni sin los 3 revisores independientes. Al entregar, di qué no se pudo verificar.
5. **No publiques nada en redes** sin que la persona confirme. No le pidas contraseñas ni llaves en el chat.
