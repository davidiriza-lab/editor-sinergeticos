"""Los 3 revisores independientes (los usa editar.py revisores). Cada uno recibe solo su evidencia y sus preguntas.
Antes eran 6: se agruparon por el tipo de evidencia que miran (imágenes · audio y cortes · texto y plan) para no pagar seis lecturas del mismo
video, y la revisión del archivo de entrega (medidas con ffprobe) pasó a ser automática: editor/revisar_entrega.py."""
FORMATO = ("\n\n## Cómo respondes\nNo edites ni renombres NADA y no corras el render. Solo mira y reporta. Responde con:\n"
           "`VEREDICTO: APROBADO` o `VEREDICTO: CON HALLAZGOS`, y si hay hallazgos, una lista numerada: **[tiempo exacto en el video]** qué ves o oyes · por qué es un problema · cómo arreglarlo "
           "(el comando de editar.py o el campo de escenas.json / metodo.json / config/kit.json). Si algo no se pudo comprobar, dilo. No inventes problemas: si algo se ve bien, no lo menciones.")
ROLES = {
 "01-imagen": ("Revisor de IMAGEN", ["ev_inicio_y_final", "ev_escenas", "ev_texto", "ev_piel", "hojas", "tomas_catalogo"],
   ["Mira `piel_comparacion.jpg` (arriba original, abajo filtrado): el filtro de piel debe ser TENUE (casi no se nota). ¿La piel se ve natural o de plástico, más joven o lisa? ¿Las ojeras están difuminadas (no borradas, no intactas)? ¿El color de piel es el mismo, sin verde, naranja ni pálido?",
    "FONDO REAL. Mira `escenas.jpg` y las hojas de contacto: ¿hay algo detrás de la persona (logo, objeto, ícono, imagen, texto gigante) o su silueta se ve recortada con borde, halo o «pegada»? No debe haberlo: el fondo es el real y lo que ilustra va encima o en una escena aparte.",
    "¿Hay destellos, cuadros negros o una toma que se cuela entre dos iguales (marco rojo en las hojas)?",
    "¿Alguna animación tapa la cara, el cabello o las manos de la persona? ¿Algún elemento queda cortado por el borde o fuera de la zona segura de Instagram (arriba 262 px, abajo 380 px, derecha desde y 700)?",
    "¿Las animaciones se ven nítidas y bien alineadas, o chuecas, borrosas o con texto ilegible? ¿Las imágenes o logos son los correctos?",
    "Mira `texto.jpg`: ¿los subtítulos se leen completos? ¿Tapan la cara o el cabello? ¿El tamaño y el contraste se leen sobre la ropa y el fondo?",
    "¿El primer cuadro engancha (la persona ya habla, sin cuadro muerto)? ¿El último cuadro cierra bien (llamado a la acción visible, sin congelar)?",
    "TOMAS DE APOYO (si hay): ¿se ven nítidas, bien expuestas y estables? ¿Alguna es pantalla dividida, trae un parpadeo, un corte de la toma original o un pedazo borroso o movido? ¿Muestra algo que no debería (pantallas con datos privados, menores de edad, logos de otras marcas, personas incómodas)? Mira `tomas_catalogo` y sus hojas para ver la toma completa."]),
 "02-cortes-y-audio": ("Revisor de CORTES Y AUDIO", ["video", "palabras", "crudo", "metodo", "ev_cortes", "reporte"],
   ["Mira `cortes.jpg`: cada columna es un corte (arriba 0.1 s antes, abajo 0.1 s después). ¿Hay una toma que NO debería estar (otra persona, otra pose, un salto de plano raro, un pedazo de la toma anterior)?",
    "¿Algún corte cae a media palabra o media sílaba? Escucha el audio del video en cada corte del reporte (sección «Audio final») y confirma o descarta los avisos.",
    "¿Queda alguna retoma (frase repetida), algún dictado o voz de otra persona, algún ruido o respiración fuerte? Compara con `crudo.txt` y `palabras.txt`.",
    "¿Hay silencios largos (> 0.45 s) dentro del video o al inicio o al final? ¿Hay un cuadro congelado o negro al final?",
    "¿La voz suena pareja entre tomas (mismo volumen y tono)? ¿La música tapa la voz en algún momento?"]),
 "03-texto-ritmo-y-contenido": ("Revisor de TEXTO, RITMO Y CONTENIDO", ["escaleta", "subtitulos", "escenas", "ev_escenas", "crudo", "metodo", "reporte", "guia", "tomas_catalogo"],
   ["Lee `subtitulos.txt` COMPLETO como si fueras el espectador: ¿hay errores de ortografía, acentos, signos ¿? ¡!, mayúsculas o palabras mal escuchadas? ¿Los nombres propios, marcas y herramientas (el nombre de la persona, Claude, Instagram, CapCut…) están bien escritos e iguales cada vez? ¿Falta alguno en `config/kit.json › nombres`?",
    "¿Algún subtítulo dura tan poco que no se alcanza a leer (< 0.45 s) o se queda pegado demasiado (> 5 s)? ¿El llamado a la acción dice la palabra que eligió la persona?",
    "Compara el video con la ESCALETA que la persona aprobó (`ESCALETA.md`; si no existe, con `escenas.json`): ¿se hizo todo lo prometido, y nada que no se aprobó? ¿La duración respeta lo que pidió?",
    "¿El mensaje se entiende sin ver el crudo? ¿Falta una idea importante, o quedó una frase suelta sin contexto al cortar? ¿Tiene un buen arranque (primer segundo), un giro y un cierre con llamado a la acción?",
    "¿Hay algo que la persona no dijo (cifras, promesas, nombres, precios) puesto en pantalla? Todo dato en pantalla debe haber salido de su voz. Las animaciones no inventan cifras ni pantallas de apps que no existen.",
    "RITMO: ¿algo cambia en pantalla cada 1–3 s? Señala los tramos quietos o monótonos. ¿Hay demasiadas transiciones o alguna que no aporta? ¿Alguna cae encima de la última sílaba de una frase?",
    "¿Cada animación ilustra lo que la persona dice en ese momento y aparece justo cuando lo dice (ni antes ni después)? ¿Falta una donde nombra una herramienta o una cifra? Si NO hay tomas de apoyo, ¿se ilustra con animaciones del catálogo (una cada 3–5 s, una a la vez, suaves, sin saturar) y no queda plano?",
    "TOMAS DE APOYO (si hay): ninguna dura menos de 0.9 s, no hay dos iguales seguidas, el video abre y cierra con la persona, ocupan menos del 55 % del tiempo y entran donde la persona nombra lo que se ve. ¿Alguna está de más porque ese comentario necesita su cara?",
    "TESTIMONIO (si lo es): ¿abre con la MEJOR parte (un gancho claro, completo y entendible sin contexto) y después sigue el hilo (qué esperaba, qué vivió, qué cambió, recomendación y llamado a la acción)? ¿Se quitó el relleno (muletillas, repeticiones, explicaciones que no aportan) sin romper el sentido?",
    "IMPACTO: velo como alguien que va pasando videos con el pulgar. ¿Hay al menos un momento fuerte (un pantallazo, una infografía o una pieza grande) justo en la frase que más importa, o todo va al mismo paso? ¿Las animaciones explican lo que se dice o solo adornan? ¿Alguna se ve chica, genérica o quieta varios segundos? Di cuál es el tramo más plano y qué pieza del catálogo lo levantaría.",
    "¿Respeta las reglas de la GUIA (zona segura, nada sobre la cara, música bajo la voz y con derechos, pocas transiciones, solo imágenes de IA)? Cita la regla que se rompa."])}
