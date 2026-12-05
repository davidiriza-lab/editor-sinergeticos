# Medidas y zona segura

Lienzo del video: **1080 × 1920** (9:16), coordenadas en píxeles, `y` crece hacia abajo. Medido en un iPhone con la interfaz de Instagram Reels (archivo `estilo-cine/zona_segura.json`; dibujo: `zona-segura.svg` y `estilo-cine/zona_segura.png`). **Todo lo que importa (texto, logos, inserts, tarjetas, flechas) va dentro de la zona segura.**

## Lo que tapa Instagram (no pongas nada importante ahí)
| Zona | Medidas | Qué hay |
|---|---|---|
| Arriba | `y` 0–262 | Hora, batería, pestañas Reels / Amigos |
| Abajo | `y` 1540–1920 | Usuario + Seguir, descripción, «No me interesa / Me interesa», barra |
| Botones de la derecha | `x` 900–1080 desde `y` 700 | Me gusta, comentar, compartir, enviar, guardar |
| Márgenes laterales | 42 px a cada lado | El borde del teléfono recorta |

**Zona segura = `x` 42–900 y `y` 262–1540.** Arriba de `y` 700 sí puedes usar hasta `x` 1038; de `y` 700 hacia abajo, nada a la derecha de `x` 900. El motor usa estas constantes: arriba 270, abajo 1530, derecha 890, lado 50, botones desde 700.

## Dónde va cada pieza
| Pieza | Posición y tamaño |
|---|---|
| **Texto abajo** (subtítulos normales) | `y` = 0.66–0.78 de la altura (centro 1267–1498); línea chica arriba y palabra gigante abajo. Con ropa oscura va blanco con sombra y velo |
| **Texto arriba** | `y` = 0.16–0.20 (centro 307–384). Úsalo cuando hay una animación abajo. Sube lo justo para no tapar el cabello |
| **Headline fijo** (titular quieto de 3–5 s) | Centro en `y` 960; baja debajo de la barbilla si choca con la cara |
| **Línea BAJO** | `y` 1070: todo lo que se pone **encima de la persona** (tarjetas, chips, hoja, embudo, versus) empieza debajo de la barbilla. Su cara baja hasta `y` ≈ 1030 al inclinarse: verifica con `bin/caras` / la revisión |
| **Tarjeta «invita»** (clase en vivo) | `x` 60–880 (ancho 820, alto 176), arriba en `y` 284–460 |
| **Chips con palomita** | Centro `x` 470 (mitad de la zona segura), desde `y` 1070, un chip cada 112 px, alto 92 |
| **Botón / flecha del CTA** | Ancho 600, alto 92, centrado en `x` 470, `y` 1420–1512; la flecha apunta hacia el botón **de abajo** de la publicación |
| **Sticker «pregunta»** | Ancho 860 (centrado), centro en `y` ≈ 1230 (se puede subir con `"y"`) |
| **Cronómetro** | Panel 760 × 200, centrado en `x` 470, `y` 1300 |
| **Hoja en blanco** | 460 × 420, centrada, desde `y` 1070 |
| **Embudo** | Hasta 800 px de ancho, desde `y` 1060, alto 100 por paso |
| **Lista de herramientas** | Título arriba, columna a la derecha con `x` < 890 |
| **Sello + logo** (`sello`) | `x`, `y` en fracción del lienzo; logo de 250 px y sello de ~370 × 116 debajo. Ejemplo: `x 0.5, y 0.45` |
| **Número que cuenta** (`cuenta`) | `x`, `y` en fracción; tamaño `tam` 230 por defecto |
| **Logos 3D** (`logos`) | Los coloca el motor al centro; no se mueven a mano |
| **Celular / interfaz emulada a pantalla completa** | Ocupa todo el lienzo; tu cara siempre visible y sin `cortes` dentro de la interfaz |

## Tus propios logos, imágenes e inserts
- **Nunca detrás de la persona:** no le quites el fondo ni recortes su silueta para poner un logo o un insert atrás; va encima (debajo de la barbilla) o en una escena aparte.
- **Formato:** PNG con fondo transparente (logos) o JPG/PNG de **1080 × 1920** (fondos a pantalla completa).
- **Tamaño:** un logo o insert de **hasta 700 px de ancho** y centrado dentro de `x` 42–900, **a la altura del pecho** (`y` 400–1000 de lienzo), nunca encima de la cara. Si es más ancho, escálalo; si es un fondo completo, deja lo importante dentro de la zona segura.
- **Insert de un clip o captura de otra persona:** úsalo tal cual (escena `clip`), centrado, con margen de 42 px, sin cortarlo a media oración; pide a la persona el recorte exacto.
- **Interfaz de una herramienta:** siempre emulada en código a pantalla completa con interacción, no como tarjeta pequeña encima.
- **Nada a la derecha de `x` 900 desde `y` 700**, nada debajo de `y` 1540 y nada arriba de `y` 262, aunque «quepa».
- Cómo comprobarlo: `editar.py fotos <nombre> t1,t2,…` y compara con `estilo-cine/zona_segura.png`; la revisión final y `revisar_texto.py` marcan el texto que invade las zonas.
