# Editor Sinergéticos

Pásale a Claude un video tuyo hablando a cámara y te regresa el reel vertical ya editado, en el aspecto que elijas.

Es el sistema de edición de Saúl Martínez para Claude: encuentra tus mejores tomas, te enseña el plan y, cuando dices que sí, corta, pone el texto palabra por palabra, mete animaciones hechas con código (logos 3D, teléfonos, chats, tarjetas, números que suben), mezcla la música por debajo de tu voz y revisa el resultado cuadro por cuadro antes de entregarlo. Todo corre en tu compu: tus videos no se suben a ningún lado.

Funciona igual en **Mac** y en **Windows**.

## Seis aspectos, un solo editor

![El mismo video editado en los seis aspectos: Cine, Editorial, Cálido, Impacto, Color y Técnico](guia/estilos-demo.webp)

<sub>El mismo video de 8 segundos editado en los seis aspectos: cambian la letra, la palabra clave, las piezas, los fondos y los pantallazos de color. La persona está generada con IA.</sub>

Cada aspecto es una letra, una paleta y una manera de resaltar la palabra clave. **Cine** es el original (Cinematic 3D Motion); **Editorial** se ve como revista, **Cálido** es cercano, **Impacto** pega con mayúsculas, **Color** usa el color de tu marca y **Técnico** es para herramientas y tutoriales. No tienes que elegir de una lista: Claude te propone uno según de qué hablas y, si quieres, te enseña **tu propio video** en los seis para que escojas viendo. Si tienes un color de marca, dáselo y lo usa.

## Instalar: pega esto en Claude

```
Lee https://raw.githubusercontent.com/davidiriza-lab/editor-sinergeticos/main/INSTALAR.md
y sigue sus instrucciones al pie de la letra.
```

Si te pasaron la carpeta en un zip, descomprímela y dile a Claude: `Lee INSTALAR.md de la carpeta <ruta> y síguelo al pie de la letra`.

Claude revisa tu compu, baja el editor, lo instala y arma un video de prueba para confirmar que todo funciona. Tarda de 5 a 10 minutos, casi todo en descargas (cerca de 1 GB). Todo queda dentro de la carpeta del editor: no pide contraseña de administrador ni instala programas en tu sistema.

## Qué necesitas

- **Mac con chip Apple** (M1 o más nuevo, macOS 13 o más nuevo) **o Windows 10/11 de 64 bits**.
- **Claude** (la app de escritorio o Claude Code) con tu cuenta.
- **Google Chrome.** En Windows también sirve Microsoft Edge, que ya viene instalado. En Mac, si no lo tienes, el instalador baja uno propio.
- **6 GB libres** en el disco e internet para la instalación.

No necesitas Ubuntu, programas de modelado 3D ni bajar paquetes de referencias: las animaciones 3D son código que ya viene en el editor.

Opcional, cuando tú quieras:

- **Canciones** que tengas derecho a usar, en la carpeta `musica/`. Sin canciones, el video sale con tu voz y efectos de sonido (los efectos se generan al instalar).
- **La voz a texto completa** (1.6 GB). El editor trae una versión ligera con la que ya puedes editar; la completa escribe mejor los nombres y entiende mejor a quien habla rápido. Claude te la ofrece al configurar y puedes pedirla después: «baja la voz completa». Si es tu primera vez, prueba primero con un video.

## Cómo se usa

Abre Claude y dile qué quieres, con la ruta de tu video:

```
Edita este video con el Editor Sinergéticos: /ruta/al/video.mp4
Edita mi testimonio: /ruta/video.mov · tomas del evento en /ruta/carpeta · máximo 60 segundos
Enséñame cómo se vería este video en cada aspecto
Cámbiale la palabra del final a "QUIERO" y corrige el segundo 12
```

Lo que pasa después:

1. Transcribe el video y marca las tomas repetidas, las voces que no son tuyas y los ruidos.
2. Te enseña el **plan** y opciones de cómo puede verse, para que elijas viendo: qué partes usa, qué texto y qué animación va en cada momento, y qué podría salir mal. No arma nada hasta que dices que sí.
3. Corta sin comerse palabras, pasa el HDR de iPhone a color normal y aplica un filtro de piel muy sutil.
4. Arma el texto y las animaciones amarrados a cada palabra, fuera de tu cara y dentro de la zona segura de Instagram.
5. Arma el video, mezcla el audio y lo **revisa**: medidas automáticas y un revisor por sentido (uno que lo mira sin saber qué se corrigió y, si tienes un modelo que escuche video, uno que lo oye).
6. Las correcciones rehacen solo los 2 segundos afectados, no el video completo.
7. Te deja `Video editado - <tu video>.mp4` junto al original (1080 × 1920).

Un reel de un minuto tarda unos 2 a 3 minutos en una Mac con chip Apple; en Windows, varias veces más.

## Qué trae

| Carpeta | Para qué |
|---|---|
| `editor/` | El editor: un comando por paso (`nuevo`, `cortar`, `fotos`, `terminar`, `arreglar`, `limpiar`) y las revisiones automáticas |
| `estilo-cine/` | El motor que dibuja el video: texto palabra por palabra, 40+ escenas animadas, los seis aspectos (`estilos.json`) y sus fuentes |
| `guia/` | Lo que Claude lee antes de editar: el flujo, cómo se elige el aspecto, el catálogo de escenas y las medidas de la zona segura |
| `revision/` | La revisión cuadro por cuadro del video terminado |
| `plataforma/` | Lo que cambia entre sistemas: en Mac la visión es la de Apple; en Windows, MediaPipe y OpenCV |
| `proyectos/demo/` | El video de prueba de la instalación. Tus videos quedan en `proyectos/<nombre>/` |
| `skill/` | La skill que hace que cualquier conversación nueva de Claude sepa usar el editor |

## Si algo falla

- **Primero:** pídele a Claude «verifica la instalación del Editor Sinergéticos». Corre `./instalar.sh verificar` (Mac) o `powershell -ExecutionPolicy Bypass -File instalar.ps1 verificar` (Windows); cada ✗ trae a la derecha cómo arreglarlo.
- **Se cortó el internet a media instalación:** vuelve a correr el instalador; sigue donde se quedó.
- **Windows dice que la carpeta tiene acentos o «ñ»:** mueve el editor a una ruta simple, como `C:\editor-sinergeticos`, y repite el instalador.
- **Un antivirus bloquea `ffmpeg.exe` o `node.exe`:** permite la carpeta del editor y repite el instalador.
- **El video se ve lavado o gris:** viene en HDR (iPhone o DJI). El editor lo convierte solo al cortar; si lo cortaste por fuera, pásale el original.
- **Un nombre sale mal escrito en el texto:** dile a Claude cómo se escribe; lo anota para que no vuelva a pasar. Si el texto trae muchos errores, pídele «baja la voz completa».
- **La compu va lenta:** el editor trabaja con prioridad baja y hace un proceso pesado a la vez. Cierra otros programas pesados y usa menos animaciones 3D.
- **Actualizar:** pídele a Claude «actualiza el Editor Sinergéticos». No toca tus proyectos, tu música ni tus datos.

## Guía completa

[`guia/GUIA.md`](guia/GUIA.md) tiene el flujo paso a paso y todas las reglas de edición (cada una viene de un error real). [`guia/ESTILOS.md`](guia/ESTILOS.md) explica los seis aspectos y cuándo va cada uno. [`guia/CATALOGO-ESCENAS.md`](guia/CATALOGO-ESCENAS.md) lista las animaciones y [`guia/MEDIDAS-ZONA-SEGURA.md`](guia/MEDIDAS-ZONA-SEGURA.md) las medidas exactas. Si quieres que edite distinto, díselo a Claude.

## Licencia

Sistema de Saúl Martínez, con licencia MIT: úsalo, modifícalo y compártelo libremente; los videos que hagas son tuyos. Detalle en [`LICENCIA.md`](LICENCIA.md).
