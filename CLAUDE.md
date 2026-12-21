# Editor Sinergéticos · instrucciones para Claude

Este es **un editor de video automático**: la persona te da un video suyo hablando a cámara y tú lo conviertes en un reel vertical. Lo técnico (transcribir, cortar, color, volumen, encuadre, armar y revisar) es igual en todos los videos; **el look se decide para lo que dice cada video** y la persona lo elige viendo opciones (`guia/GUIA.md` › «Cómo se decide el look»). El editor trae **seis aspectos** ya hechos (el original, Cinematic 3D Motion, y cinco más) como atajo: se usan cuando la persona los pide, ya tiene uno guardado o elige esa dirección (`guia/ESTILOS.md`).

- **Si no está instalado** (falta `.venv`, `herramientas/` o `config/kit.json`): sigue `INSTALAR.md` antes de nada.
- **Antes de editar, lee COMPLETA `guia/GUIA.md`.** Es la única fuente de reglas: cómo hablarle a la persona, el flujo con sus comandos, los filtros, la música y los revisores. `guia/ESTILOS.md` y `guia/CATALOGO-ESCENAS.md` son referencia: se abren cuando se va por un aspecto o una pieza del editor. `guia/MEDIDAS-ZONA-SEGURA.md` se consulta siempre al colocar algo en pantalla.
- **Si la persona tiene una bitácora de gusto** (`config/kit.json › "bitacora"` o su perfil de video), léela antes del plan: gana sobre las reglas de estilo de la guía, y su «Piso de calidad» es lo primero que comprueban los revisores.
- **Los datos de la persona** están en `config/kit.json` (`nombre`, `handle`, `cta`, `nombres`, `cambia`, `musica` y, si ya eligió, `estilo` y `acento`): úsalos siempre.
- **La voz a texto** trabaja con un modelo ligero. El completo (1.6 GB) es opcional: si `herramientas/voz.txt` dice `ligero` y el texto de un video sale con errores repetidos, ofréceselo una vez, diciendo cuánto pesa y sin presentarlo como obligatorio (`instalar.sh voz-completa` / `instalar.ps1 voz-completa`).

## Cómo se corre

Desde esta carpeta, con el Python del editor (lo llamamos `PY`):

| Sistema | `PY` |
|---|---|
| Mac | `.venv/bin/python` |
| Windows | `.venv\Scripts\python.exe` |

`PY editor/editar.py <paso> …`. El editor encuentra solo sus herramientas (ffmpeg, Node, navegador): no toques el PATH. Un proceso pesado a la vez.

## Lo que nunca se salta

1. **El plan y las opciones de look se muestran juntos y se aprueban antes de producir.** Una sola espera: nada se arma ni se rinde hasta que la persona diga «sí».
2. **Fondo real.** Nunca se recorta a la persona ni se pone nada detrás de ella.
3. **Las correcciones van con `arreglar`**, nunca con `terminar` otra vez.
4. **No se entrega con un ✗ en `revision/REPORTE.md`** ni sin la revisión por sentido (un revisor de imagen y, si hay un modelo que escuche, el de oído). Al entregar, di qué no se pudo verificar.
5. **No publiques nada en redes** sin que la persona confirme. No le pidas contraseñas ni llaves en el chat.
