# Catálogo de escenas y animaciones

Sale del motor (`estilo-cine/cine.js`). Si escribes mal un campo o una opción, `armar` se detiene y te dice cuál («¿quisiste decir…?»): nada se ignora en silencio. En `escenas.json` cada escena es un objeto: `{"visual": "<nombre>", "tema": "claro|oscuro", "trans": "whip|glitch|flash|zoom|drop|pan", "grupos": […], …}` más los campos de la escena o de las capas que quieras sobre ella. Los tiempos (`en`, `fin`, `escribe`…) son **segundos del video final**; sácalos de `voz/palabras.txt`.

**Texto de cada escena** (`grupos › lineas`): cada línea empieza con un signo que dice cómo se pinta. Sin signo = línea grande · `-` línea chica · `^` **palabra clave** (cada aspecto la pinta a su manera: `ESTILOS.md`) · `*` marcatextos · `~` solo contorno. `"palabra|se ve"` cambia cómo se escribe una palabra y `"palabra|"` la oculta. En un grupo, `"tam": 1.2` agranda ese texto.

**Aspecto de todo el video:** `"estilo"` y `"acento"` junto a `"escenas"` (ver `ESTILOS.md`).

## 1. Escenas (`visual`)

| `visual` | Qué es | Campos que lee |
|---|---|---|
| `fondo` | PANTALLAZO: el fondo del aspecto a pantalla completa y solo el texto de la escena, más grande y al centro (pon `y` solo si lo quieres en otra altura). Para la frase más fuerte, entre dos tomas de la persona. `"color": "acento"` lo pinta del color de la marca; `"color": "#rrggbb"`, de otro. De 0.9 a 4 s; uno o dos por video; no abre el video. | `color`, `tema` |
| `fluido` | Un solo mundo 3D con cámara que nunca se detiene, física de caída/rebote y desenfoque de movimiento (torres, contador, etiquetas). | `fluido` |
| `logos` | Logos de redes/herramientas que aparecen (Instagram, TikTok, YouTube…) y se acomodan; opcional `link` y notificación. | `grupoIni`, `items`, `link`, `logo`, `notif`, `tins` |
| `silueta` | Silueta de la persona que nadie ve («y nadie te ve»); imagen de apoyo `hf`. | `hf` |
| `ojo` | Ojo gigante («no es el algoritmo»); imagen de apoyo `hf`. | `hf` |
| `telefonos` | Varios teléfonos con feed idéntico («igual que otros mil») y uno que se resalta («lo distinto detiene el dedo»). | `hf`, `parte`, `resaltar` |
| `moneda` | Moneda 3D que gira («…vende»). | `hf` |
| `persona` | La persona a cámara con su fondo real y el texto palabra por palabra. Base de casi todo el video; admite las capas de la sección 2. | `cta`, `fondo`, `ventanas` |
| `prompt` | Barra de prompt de una IA escribiéndose. | — |
| `tripie` | Cámara en tripié («todo el contenido que tú grabas»). | — |
| `laptop` | Laptop con una pantalla (`img` + 4 esquinas) («puede quedar listo para publicar en menos de un día»). | `checks`, `img` |
| `censurados` | Íconos de programas con el logo pixelado que se desintegran (`desintegrar`). | `desintegrar` |
| `guion` | Hoja de guion escrita por IA con un sello ✗. | `sello` |
| `clip` | Clip de otra persona: tarjeta + fondo desenfocado + credencial. Usa el recorte exacto que dio la persona. | `clip` |
| `contador` | Contador 0 → 100 %. | `lleno` |
| `tarjetas` | Tres tarjetas que se encienden una por una (p. ej. guiones / videos / publica). | `tarjetas` |
| `chat` | Chat con una IA: prompt genérico → «no puedo». | `chat` |
| `herramienta` | Presentación de una herramienta: fondo oscuro, chispas naranjas y su ícono brillando (`logo`, `nombre`, `num`). | `herramienta` |
| `vscode` | Editor de código con Claude Code en la terminal. | `vscode` |
| `napkin` | Napkin: un texto que se convierte en diagrama. | `napkin` |
| `interfaz` | Interfaz emulada de una herramienta a pantalla completa (ver sección 3). | `ui` |
| `icono3d` | Ícono 3D de una herramienta: el bloque sube, se enciende en naranja y gira poquito. | `icono3d` |
| `redesIA` | Celular con el feed al centro (redes) y, unidos con líneas de luz, la IA, la pauta y la automatización. | `red` |
| `toma` | TOMA DE APOYO (b-roll del evento): video a pantalla completa con zoom lento; el texto va encima con velo. Campos: `toma: {id, ini, modo, cx, region, zoom}` (ver «Modo testimonio» en la guía). | `toma` |
| `celularIA` | CELULAR LIMPIO (sin rastrear la mano): un teléfono estable al centro, con el chat de IA corriendo en su pantalla al ritmo de la voz; de fondo, la persona desenfocada y oscura (se sigue sintiendo que es ella). escena = { visual:'celularIA', tema:'oscuro', tel:{ | `tel` |

## 2. Capas que se ponen ENCIMA de una escena `persona` (o de cualquier escena)

Se escriben dentro de la escena: `{"visual": "persona", "chips": {…}, "grupos": […]}`. Varias capas a la vez están bien si no se tapan entre sí.

| Capa | Formato | Para qué |
|---|---|---|
| `pixel` | `{ en, fin, lineas:["CLAUDE","CODE"], y? }` | LETRERO PIXELEADO "CLAUDE CODE" (como el banner de la terminal) |
| `chips` | `{ items:[{en, icono, texto}], junta, fin, y? }` | CHIPS CON PALOMITA (uno por palabra: efectos, imágenes, música…), se juntan al final |
| `crono` | `{ en, fin, texto }` | CRONÓMETRO "< 1 hora" (panel blanco abajo) |
| `sello` | `{ logo, en, fin, texto, x, y }   (x, y en fracción del lienzo)` | LOGO DE CLAUDE + SELLO ROJO ("SIN TRABAJO") |
| `cuenta` | `{ en, dura, fin, de, a, x, y, tam, unidad?, colorUnidad?, pasos?:[{en, v}] }` | NÚMERO QUE CUENTA (p. ej. 0 → 100%). `unidad` cambia el «%» («años», «kg» o vacío); `pasos` salta entre las cifras exactas que dice la persona (55 → 56 → 60) con un golpe de escala, sin panel |
| `apps` | `{ en, tacha, fin, x, y }` | PROGRAMAS DE EDICIÓN PIXELEADOS QUE SE TACHAN Y SE DESINTEGRAN |
| `herramienta` | `{ logo, nombre, num }` | ---------- escena: presentación de una herramienta (fondo oscuro, chispas naranjas, ícono brillando) ---------- |
| `icono3d` | `{ nombre, logos: [{ n, en }] }` | el bloque sube desde abajo apagado, se enciende en naranja y queda |
| `lista` | `{ titulo, en, fin, items: [[nombre, logo], ...], paso }` | título amarillo arriba, columna a la derecha |
| `pregunta` | `{ en, fin, texto, y }` | sticker de "pregunta" de Instagram (barra oscura con ⤵︎ + caja blanca) |
| `tecleo` | `{ en, lineas: ['chica', 'grande'], vel, fin }` | frase que se escribe letra por letra (sin voz) |
| `lluvia` | `{ en, fin, logos: [...] }` | ⛔ NO USAR: recorta a la persona para poner algo detrás (el editor lo rechaza). logos que caen detrás de ti |
| `nb1` | `{ en, fin, preguntas: [t, t, t] }  → video entra a NotebookLM y salen preguntas` | — |
| `nb2` | `{ en, video, pdf, podcast, fin } → video y PDF entran, sale "Podcast" con onda` | — |
| `prompt5` | `{ en, fin, texto } → barra de prompt escribiéndose (arriba)` | — |
| `fondos` | `[{en, tipo}] → tu fondo cambia detrás de ti (recorte con la máscara)` | ⛔ NO USAR: recorta a la persona para poner algo detrás (el editor lo rechaza). |
| `clones` | `{ en, fin } → dos copias tuyas a los lados con escaneo "AVATAR IA"` | ⛔ NO USAR: recorta a la persona para poner algo detrás (el editor lo rechaza). |
| `vscode` | `{ escribe, banner, pestanas: [t, t] }` | ---------- escena: editor de código (VS Code) con Claude Code en la terminal ---------- |
| `napkin` | `{ convierte }` | ---------- escena: Napkin (texto que se convierte en diagrama) ---------- |
| `invita` | `{ en, fin, flecha?, dia, hora, titulo, sub }` | tarjeta de la clase en vivo arriba + flecha al botón de abajo |
| `notifs` | `{ impulsar, monto, items:[{en, icono, texto}], cero, fin }` | impulsar publicación → solo likes y "info" → 0 ventas |
| `orden` | `{ en, tacha, swap, luz2, fin, uno, dos }` | "el anuncio no es el primer paso": las tarjetas cambian de lugar |
| `embudo` | `{ pasos:[{en, texto, icono}], fin }` | contenido → audiencia → anuncios → ventas |
| `versus` | `{ en, b, fin, a, bTexto }` | "tu experiencia vale más que saber usar una aplicación" |
| `hoja` | `{ en, llena, fin }` | hoja en blanco que se llena sola |
| `icono` | `{ en, fin, logo, nombre }` | ---- presentación de herramienta como capa (no pantalla completa): ícono que salta con destello ---- |
| `red` | `{ redes, ia, pauta, auto }` | segundos absolutos en que aparece cada parte (cuando la persona la nombra) |
| `datos` | `{ en, fin, texto, x?, y? }` | CHIP DE DATO arriba a la izquierda: la fuente o la cifra que sostiene lo que dice («Estudio 2025 · 1,200 personas») |
| `tachados` | `{ en, fin, estilo?, items:[{t, en, tacha?}], tacha?, y?, paso?, claro? }` | FRASES QUE SE TACHAN una por una con una raya del color de acento (errores, excusas, lo que ya no). `estilo`: `linea` (letra suelta, por defecto), `sello` (sellos inclinados) o `lista` (tarjeta clara que crece). `tacha` de la capa las raya todas en cascada; `tacha` de un renglón, solo ese. `claro: true` = letra oscura para pared clara |
| `comparacion` | `{ en, fin, y?, items:[{texto, en, lado, cierra?, abre?, nota?}] }` | DOS MENSAJES que se escriben solos (`lado`: `izq` o `der`): el malo se apaga con candado cerrado (`cierra`) y el bueno queda con candado abierto (`abre`). `nota` cambia el texto junto al candado |
| `explica` | `{ tipo, en, fin, titulo?, … }` | INFOGRAFÍA GRANDE: la toma se desenfoca detrás de un panel y encima va el dibujo que explica la frase (ver «Infografías» abajo). Los subtítulos siguen encima; todo el dibujo termina antes de y 1230 |
| `titulares` | `[{ t, en, fin?, y?, size?, tacha?, anim?, claro? }]` | TITULAR ARRIBA de la persona, un renglón por elemento. `anim: "mascara"` sube palabra por palabra y se subraya con el acento; `tacha` lo raya (la creencia que se desmiente). Con `"veloArriba": {}` en la escena se oscurece suave la parte de arriba para que se lea |
| `rotulo` | `{ en, fin, nombre, sub?, y? }` | RÓTULO de quien habla: nombre subrayado con el acento y debajo quién es. Para testimonios y entrevistas, la primera vez que aparece la persona |
| `mesa` | `{ en, fin, fondo, objetos:[{img, en, x, y, w, rot?, desde?}], nota?:{t, sub?, en, y?, tam?, color?}, notas?:[{t, en, x, y, tam?, rot?, color?, tacha?}], trazos?:[{tipo: circulo\|flecha\|subraya\|tacha\|linea, en, x, y, w?, h?, x2?, y2?, dur?}], quieta? }` | CORTE A UNA MESA vista desde arriba: tapa la toma; la cámara se desliza hacia el objeto que acaba de caer y los objetos se mecen apenas (`quieta: true` lo apaga). `notas`: cifras escritas a mano junto a cada objeto (`tacha`: segundo en que se rayan, para corregir 170 → 180); `trazos`: círculo, flecha, subrayado o raya a mano en el color de acento (dos `linea` cruzadas = una X que tacha el objeto); cada objeto (imagen sobre verde de pantalla #00FF00, se recorta sola al cargar) cae en su palabra con su sombra y la `nota` se escribe a mano (Caveat Brush; `y` 470 por defecto, dentro de la zona segura de arriba aun con el zoom de la mesa). Las imágenes se declaran en `"imagenes": {nombre: ruta}` de escenas.json (ruta relativa al proyecto). Para lo concreto que dice la persona (una cifra en un aparato, comida, un objeto, una lista escrita a mano); hasta tres por video. Fondo: mesa BLANCA con un poco de relieve (David, 12-dic-2026: «en lugar de ese fondo de cartón»); sobre la mesa la viñeta se apaga y la palabra clave usa `acento.degradadoClaro`. El subtítulo de esa escena va chico y abajo (`tam` 0.7, `velo: false`, `y` 0.8) |

**Infografías (`explica › tipo`).** Úsalas cuando la frase es una idea que se entiende mejor dibujada; dos o tres por video, de 2 a 4 s. Los números y etiquetas salen de lo que la persona dijo.

| `tipo` | Campos | Qué dibuja |
|---|---|---|
| `pastel` | `come, de?, a?, yo?, otro?` | Tu parte del pastel se encoge en el segundo `come` (de 0.55 a 0.12 si no dices otra cosa) |
| `barras` | `valores:[0–1…], etiquetas:[…], umbral?` | Barras que suben; las que pasan el umbral (0.5) van en el color de acento |
| `personas` | `grupos:[{en, n?, etiqueta, chico?}]` | Uno o dos grupos de personitas que aparecen con su etiqueta |
| `contador` | `pasos:[{en, v, nota?}]` | Cifras que cambian en su palabra: `"$1"` → `"$10"`, con una nota debajo |
| `suma` | `pasos:[t1…t5], simbolos?, nota?` | Una cuenta que se arma símbolo por símbolo (`1 + 1 = 3` si no dices otra): cada uno entra en su segundo y el resultado estalla con una onda. `simbolos: ["2", "×", "5", "=", "10"]` la cambia |
| `red` | `n?, centro?, apaga?:[t0, t1]` | Tú al centro y tus contactos alrededor; con `apaga` se van apagando uno por uno |
| `engranes` | `etiquetas?:[a, b, c]` | Tres engranes que encajan y giran (un sistema que trabaja solo) |
| `chat` | `app?, mensajes:[{de, t, en}]` | Conversación grande (`de`: `cliente`, `yo` o `ia`); la IA «escribe» antes de responder |

Extras de la escena `persona`: ⛔ `"detras"` (texto detrás de la cabeza) NO se usa: recorta a la persona y el editor lo rechaza · `"foco": [x, y]` y `"empuje": {z, en, fin}` (acercamiento a un punto) · `"ventanas"` · `"cta": {"en": t, "texto": "INFO"}` (comenta PALABRA con notificación de DM) · `"golpe": t` (golpe visual y de sonido) · `"sello"`, `"inicio": t` (la escena arranca en un corte).

## 3. Interfaces de herramientas emuladas (escena `interfaz` a pantalla completa, o capa `ui` sobre la persona)

Cuando la persona **nombra una herramienta**, enséñala emulada en código con interacción (escribir, clic, generar), a pantalla completa, y no pongas `cortes` dentro. `{"visual": "interfaz", "ui": {"tipo": "…", "en": t, "fin": t, …}}`

| `tipo` | Tiempos y campos |
|---|---|
| `higgsfield` | `en, fin,escribe, referencia, generar, listos:[t,t,t,t]` |
| `notebooklm` | `en, fin,youtube, pregunta, respuesta, pdf, audio` |
| `claudecode` | `en, fin,claude, pedido, respuesta, codex` |
| `napkin` | `en, fin,selecciona, rayo, diagrama` |
| `heygen` | `en, fin,sube, creando, listo` |
| `elevenlabs` | `en, fin,escribe, generar` |
| `chatia` | `en, fin,negocio, ideas, pide, guion, mensaje1, ideasLista[5], mensaje2, guionTexto[], anuncio` |

## 4. Configuración de todo el video (`cine.json` raíz; `armar.py` la rellena sola salvo lo que pongas en `escenas.json`)

- `cfg.bio` = `{ entra, sale, brillo?, cuenta, nombre, stats:[[n,etiqueta]x3], lineas:[{texto, en, fila, hasta?, link?}] }` — TARJETA DE PERFIL FIJA ARRIBA: la bio de IG se va llenando renglón por renglón
- `cfg.anillos` = `[{ en, estas, num, cre, fin, de, pct, oro? }]  (tiempos de la voz)` — "¡FELICIDADES!" + ANILLO CON PORCENTAJE (panel abajo, sobre el pecho)
- `cfg.titular` = `{ lineas:[...], sale, y?, logo? }` — TITULAR ARRIBA DE LA LAPTOP ("100% IA / HECHO POR ✳Claude") — se va cuando arranca el video
- `cfg.top5` = `{ veces: [[a, b], ...], slots: [{en, logo}] }` — 
- `cortesFx: false` en `escenas.json` apaga el zoom/efecto en cada corte (menos transiciones).
- `"suave": true` (en `escenas.json` o en `config/kit.json`): las transiciones solo barren y enfocan; sin parpadeo, destello ni corte a negro. Para marcas sobrias, testimonios y quien se marea con los efectos.
- `"dicha": true` (igual): la palabra que se está diciendo se pinta del color de acento mientras suena.
- `logos`: mapa `{ "nombre": "ruta/logo.png" }` para las escenas `logos`/`icono3d` (en `estilo-cine/logos/` vienen instagram, tiktok, youtube, facebook, whatsapp, claude, openai, google, googlegemini y anthropic).
- Las escenas con imágenes generadas con IA (Higgsfield, **solo imágenes**) van como `"hf"` / `"img"`; nunca videos.
