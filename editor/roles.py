"""Los revisores independientes (los usa editar.py revisores): UNO POR SENTIDO.
Fueron 6 y después 3. El texto sobre la cara y los cortes se estaban revisando varias veces por caminos distintos y aun así se escapaban, así que
quedó uno de IMAGEN (un subagente que mira) y un encargo de OÍDO (para un modelo que escucha; un subagente de Claude no oye). Lo que es medida
(archivo de entrega, ritmo, ortografía, piel, texto sobre la cara cuadro por cuadro) lo hace el código en `editar.py revisar`.
El revisor de imagen no recibe la GUIA ni reglas de estilo: comprueba el piso de calidad y juzga como espectador. Si la persona tiene una bitácora
de gusto, `editar.py revisores` le añade su «Piso de calidad» (lo que ya corrigió más de una vez)."""
FORMATO = ("\n\n## Cómo respondes\nNo edites ni renombres NADA y no corras el render. Solo mira y reporta. Responde con:\n"
           "`VEREDICTO: APROBADO` o `VEREDICTO: CON HALLAZGOS`, y si hay hallazgos, una lista numerada: **[tiempo exacto en el video]** qué ves · por qué es un problema · cómo arreglarlo "
           "(el comando de editar.py o el campo de escenas.json / metodo.json / config/kit.json). Si algo no se pudo comprobar, dilo. No inventes problemas: si algo se ve bien, no lo menciones. "
           "No opines del estilo (letra, colores, cuántas animaciones lleva): eso ya lo eligió la persona. Los cortes de audio y las palabras cortadas no te tocan: tú no oyes.")
ROLES = {
 "01-imagen": ("Revisor de IMAGEN", ["ev_inicio_y_final", "ev_escenas", "ev_texto", "ev_cortes", "ev_piel", "hojas", "subtitulos", "crudo", "escaleta", "tomas_catalogo"],
   ["PISO · NADA SOBRE LA CARA. Mira `texto.jpg`, `escenas.jpg` y las hojas de contacto: ¿algún texto, cifra, gráfico o animación tapa la cara, la cabeza o las manos de la persona (también en las tomas de apoyo)?",
    "PISO · EL TEXTO NO SE SALE Y SE LEE. ¿Algún texto se sale de su caja, burbuja, tarjeta o celular, queda cortado por el borde o cae fuera de la zona segura de Instagram (arriba 262 px, abajo 380 px, derecha desde y 700)? ¿Se alcanza a leer por tamaño, contraste y tiempo en pantalla?",
    "PISO · LO QUE SE LEE ESTÁ BIEN ESCRITO. Lee `subtitulos.txt` COMPLETO como espectador: ortografía, acentos, signos ¿? ¡!, mayúsculas y palabras mal escuchadas. ¿Los nombres propios, marcas y herramientas están bien escritos e iguales cada vez?",
    "PISO · NADA ROTO. ¿Hay destellos, cuadros negros, una imagen congelada o una toma que se cuela entre dos iguales (marco rojo en las hojas)? Mira `cortes.jpg` (cada columna es un corte: arriba 0.1 s antes, abajo 0.1 s después): ¿la persona brinca de lugar, o aparece otra pose u otro plano que no debería estar? ¿La silueta de la persona se ve recortada, con borde o halo?",
    "PISO · LA PERSONA SE VE NATURAL. Mira `piel_comparacion.jpg` (arriba original, abajo filtrado): el filtro debe casi no notarse. ¿La piel se ve de plástico? ¿Las ojeras están borradas? ¿Cambió el color de la piel (verde, naranja, pálido)?",
    "PISO · NADA INVENTADO. ¿Hay en pantalla algo que la persona no dijo (cifras, promesas, nombres, precios, pantallas de apps que no existen)? Compáralo con `crudo.txt`. Si existe `ESCALETA.md`: ¿falta algo de lo que aprobó, o hay algo que no aprobó?",
    "TOMAS DE APOYO (si hay): ¿se ven nítidas, bien expuestas y estables? ¿Alguna es pantalla dividida o trae un parpadeo o un pedazo borroso? ¿Muestra algo que no debería (datos privados, menores de edad, logos de otras marcas)? Mira `tomas_catalogo` y sus hojas.",
    "ESPECTADOR · Ahora velo como alguien que va pasando videos con el pulgar. ¿El primer segundo te detiene (la persona ya habla, sin cuadro muerto)? ¿Entiendes de qué trata y qué te piden hacer solo con lo que se ve?",
    "ESPECTADOR · ¿En qué segundo te aburres? Señala los tramos donde llevas rato viendo lo mismo o una pantalla quieta, y di cuál es el más plano.",
    "ESPECTADOR · ¿Cada animación ilustra lo que se dice en ese momento y se ve terminada (nítida, alineada, con las imágenes y logos correctos), o alguna se ve chica, genérica o de adorno? ¿Hay un momento que recordarías?",
    "ESPECTADOR · ¿El último cuadro cierra bien (llamado a la acción visible, sin congelar)?"])}
OIDO = ("# Encargo de OÍDO (para un modelo que escucha el video)\n\n"
        "Este encargo es para un modelo que OYE video (por ejemplo Gemini). Un subagente de Claude no oye: no se lo des a uno. Él da el veredicto de cortes; `revisar_audio.py` "
        "no es un segundo veredicto, es la medida con la que se comprueba cada hallazgo. Si no tienes un modelo que oiga, vale la sección «Audio final» de `{reporte}` y a la persona "
        "se le dice que nadie escuchó el video.\n\n"
        "Video: `{video}`. Si pesa más de 100 MB, pásale una copia ligera: `ffmpeg -i \"{video}\" -vf scale=540:960 -crf 26 -c:a aac copia.mp4`.\n\n"
        "## Texto para el modelo\n\n"
        "> Escucha este video completo, como espectador. Es una persona hablando a cámara, editada con cortes. Las uniones entre tomas caen en estos segundos: {uniones}. "
        "Dime, con el segundo exacto: 1) palabras o sílabas cortadas al final o al inicio de una unión, y sílabas sueltas que sobran; 2) tartamudeos o arranques repetidos; "
        "3) frases que empiezan o terminan a media idea; 4) silencios largos, o momentos en que la música o un efecto tapa la voz. Si algo no lo puedes oír, dilo. "
        "No opines del estilo ni de la imagen.{piso}\n\n"
        "## Después\n\nCada hallazgo se comprueba antes de corregir (`editar.py ver {nombre} <desde> <hasta>` y la sección «Audio final» del reporte): un modelo que oye a veces marca "
        "faltas que no están. Si cambias el corte, vuelve a pasarle solo los segundos que cambiaron.\n")
