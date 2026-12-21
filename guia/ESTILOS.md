# Estilos: cómo se decide el aspecto de un video

> Para Claude. **Es referencia, no el punto de partida.** El look de cada video se decide para lo que dice ese video (`GUIA.md` › «Cómo se decide el look»). Abre esta guía cuando la persona pida uno de los seis aspectos, ya tenga uno guardado en `config/kit.json`, quiera verlos (`editar.py estilos`) o elija esa dirección entre las opciones. Aquí está todo lo que antes eran «61 formatos», con cada cosa en un solo lugar. Si la persona tiene una bitácora de gusto, lo que ahí aprobó gana sobre las recomendaciones de estilo de esta guía.

Cuando se va por un aspecto del editor, el video se decide con **tres preguntas, en este orden**. Cada una tiene pocas respuestas y ninguna se pisa con otra:

1. **¿Qué material hay?** → el tipo de video.
2. **¿Cómo se quiere sentir?** → el aspecto (uno de 6).
3. **¿Qué dice la persona en cada frase?** → las animaciones (`CATALOGO-ESCENAS.md`).

Los 61 formatos viejos mezclaban esas tres cosas: el mismo aspecto contaba como formato nuevo cada vez que cambiaba la envoltura (por ejemplo, diez eran «grabar una laptop con el video adentro»). Al final de esta guía está la tabla de a dónde fue cada uno.

Los nombres en `código` son piezas o comandos del editor. Qué hace cada pieza está en `CATALOGO-ESCENAS.md`; qué hace cada comando, en `GUIA.md`.

## 1. Qué material hay → tipo de video

| Material | Tipo de video | Qué haces |
|---|---|---|
| Un video de la persona hablando a cámara | **Reel a cámara** | Flujo de `GUIA.md` |
| Su testimonio a cámara (cuenta lo que vivió en un programa o evento) + tomas que grabó ahí | **Testimonio** | `GUIA.md` › Modo testimonio |
| Su testimonio a cámara, sin tomas | **Testimonio** | Igual: se ilustra con animaciones (`GUIA.md` › Si NO hay tomas del evento) |
| Video a cámara + una grabación de pantalla | **Reel a cámara** | Se edita el video a cámara. La grabación de pantalla no se mete: la herramienta se enseña dibujada con `interfaz` |
| Dos personas a cámara (entrevista, podcast) | **No está probado** | El editor está hecho para una persona. Dilo antes; si aun así quiere probar, va por el flujo de reel a cámara y revisas con más cuidado dónde cae el texto |
| Solo voz, solo grabación de pantalla o nada grabado | **Este editor no lo hace** | Dilo claro: aquí siempre sale la persona. No lo improvises con escenas sueltas |

## 2. Cómo se quiere sentir → aspecto

Un aspecto es **una tipografía, una paleta y una manera de pintar la palabra clave**, iguales en todo el video. Se ven así (`guia/estilos.jpg`):

![Los seis aspectos](estilos.jpg)

Cada columna es un aspecto. Fila de arriba: el texto sobre fondo oscuro, que es como se ve encima de la persona. Fila de en medio: sobre el fondo claro del aspecto (escenas sin persona). Fila de abajo: un pantallazo del color de acento.

| `estilo` | Se siente | Úsalo cuando | Palabra clave (`^`) | No lo uses si |
|---|---|---|---|---|
| `cine` | Película: sobrio, con grano y luz cálida | Marca personal, reflexiones, testimonios, la persona cuenta algo suyo. Es el original de Saúl y el aspecto por defecto | Dorada | — |
| `editorial` | Revista: elegante, tranquilo, caro | Autoridad, consultoría, servicios de precio alto, explicar un programa con calma | Letra de imprenta inclinada, naranja, subrayada a mano | El video es rápido o gracioso |
| `calido` | Cercano: una persona platicándote | Consejos y tutoriales que solo se platican, público que no es técnico | Letra de imprenta inclinada, amarilla | Quiere verse corporativo o de lujo |
| `impacto` | Fuerte: titulares en mayúsculas que pegan | Ganchos, opiniones duras, anuncios, «deja de hacer X» | Sobre una barra verde neón inclinada | El tema es delicado (duelo, salud, dinero perdido). En un testimonio, solo si la persona lo pide |
| `color` | Alegre y claro: fondo de un solo color | Listas, beneficios, promociones, negocio local. Sobre la persona se ve la barra; el fondo de color sale en las escenas sin persona y en los pantallazos | Sobre una barra del color de la marca | La persona no tiene un color de marca y no quiere amarillo |
| `tecnico` | Preciso: cuadrícula de libreta y letra de máquina | Herramientas, IA, pasos dentro de una herramienta, datos, comparaciones | Azul con subrayado recto | El tema es emocional, o el público no usa herramientas (le va a parecer frío) |

### Si dos encajan

| Dudas entre | Se decide así |
|---|---|
| `calido` y `tecnico` (un tutorial, pasos de una herramienta) | Por quién lo ve. Gente que ya usa herramientas (marketing, emprendedores digitales, programadores): `tecnico`. Público general que apenas empieza: `calido` |
| `cine` y `calido` (una historia) | Habla de sí misma o es un testimonio: `cine`. Le da un consejo al que mira: `calido` |
| `color` y `calido` (pasos o listas que no son de una herramienta) | `color` si tiene color de marca; si no, `calido` |
| `editorial` y `calido` (consejos de una experta) | Vende algo caro o quiere verse experta: `editorial`. Quiere verse cercana: `calido` |
| `editorial` y `color` (una oferta) | Precio alto, se vende con calma: `editorial`. Promoción, precio accesible, negocio local: `color` |
| `impacto` y cualquier otro | `impacto` solo si la frase con la que abre es un golpe («deja de…», «nadie te dice…») **y** el tema no es delicado. Si dudas, el otro |
| Sigue el empate | `cine` |

### Cómo se lo propones

- **Si la persona nombró un aspecto, ese**, sin enseñarle la hoja. Si cae en su columna «No lo uses si», úsalo igual y dile el riesgo en una línea, una sola vez; ella decide. Si pidió un «Editor N», tradúcelo con la tabla del final y trátalo igual.
- **Si ya tiene uno guardado** en `config/kit.json`, ese, sin preguntar. Excepción: si el tema de este video cae en «No lo uses si» de su aspecto, propón cambiarlo **solo en este video** (en `escenas.json`; el kit no se toca).
- **Si es su primer video y quiere ver los aspectos del editor** (no hay `estilo` en el kit): recomienda uno con las dos tablas, corre `editar.py estilos <nombre>` y enséñale la hoja `proyectos/<nombre>/salida/estilos.jpg`: el mismo cuadro de su video en los seis aspectos, cada uno con su nombre. Ábrela con la herramienta de imágenes y dile: «Yo usaría el Editorial porque… ¿Cuál te gusta más?».
- **Nunca le leas la lista de seis** ni le pidas elegir por descripción: elige viendo su propio video.
- **Un solo aspecto por video**; no se mezclan.
- Lo que elija en su primer video guárdalo en `config/kit.json` (`"estilo"` y, si tiene, `"acento"`) para que los siguientes salgan igual. Un cambio para un solo video no toca el kit, salvo que diga que ese es su estilo nuevo.

### Cómo se aplica

En `proyectos/<nombre>/escenas.json`, junto a `"escenas"`:

```json
{ "estilo": "editorial", "acento": "#1f6feb", "escenas": [ … ] }
```

- `estilo`: uno de la tabla. Sin él, se usa el de `config/kit.json`; si tampoco hay, `cine`.
- `handle` (opcional): la firma de este video, como `"@cuenta"`. Sin él se usa la de `config/kit.json`. Sirve cuando se edita para otra cuenta (un cliente) sin tocar el kit.
- `acento` (opcional): el color de la marca de la persona, como `#rrggbb`. Cambia el color de la palabra clave y, en `color`, también el fondo. Pregunta «¿tienes un color de marca?»; si no sabe el código, pídele su logo y saca el color de ahí. **Si no tiene color de marca, no inventes uno:** cada aspecto ya trae el suyo. Si su color es muy oscuro o muy claro, el editor lo acerca lo justo para que se lea; compruébalo en la hoja de `editar.py estilos`.
- **Palabra clave:** la línea que empieza con `^`. Cada aspecto la pinta a su manera, así que tú solo decides **cuál es** la palabra que importa en cada texto. Una por texto, la que carga el sentido: en `["-deja de perder tiempo", "^publicando"]` la primera es la línea chica (`-`) y la segunda la palabra clave. Si todas son clave, ninguna lo es: úsala en uno de cada dos o tres textos.
- **Pantallazo** (`"visual": "fondo"`): el fondo del aspecto a pantalla completa con solo el texto, para **la frase más fuerte** entre dos tomas de la persona. `"color": "acento"` lo pinta del color de acento. De 0.9 a 4 s, uno o dos por video, nunca para abrir.
- **Cambiar de aspecto** es cambiar solo el campo `estilo`: las escenas no se tocan. Decídelo con `editar.py estilos` y `editar.py fotos` (cuadros de prueba, segundos) **antes** de `editar.py terminar` (el video completo, minutos). Si el video ya está hecho, `editar.py arreglar <nombre>` lo rehace completo, porque cambia todo lo que se ve, y tarda lo mismo que la primera vez. Díselo antes.

**Opciones extra de un aspecto propio** (`config/estilos.json`): `"acento": {"degradado": ["#a8e8ff", "#50C0F0", "#9C1F7F"]}` pinta la palabra clave con un degradado vertical en vez de un color (`"degradadoClaro"`: el que usa sobre fondo claro, p. ej. la mesa blanca); `"centrado": true` centra cada línea sobre la otra (línea chica arriba, palabra grande abajo, como en los testimonios con la palabra en el pecho). Fuentes libres incluidas para esto: Anton (condensada alta), Jost y Caveat Brush (nota a mano).

Los seis aspectos están definidos en `estilo-cine/estilos.json` (no lo edites: se reemplaza al actualizar el editor).

## 3. Qué dice en cada frase → animaciones

Las piezas son las mismas en los seis aspectos y se eligen por **lo que la persona está diciendo en ese segundo**. Las piezas propias del editor (`chips`, `lista`, `tarjetas`, `cuenta`, `contador`, `versus`, `orden`, `embudo`, `invita`, `crono`, `tecleo`, `datos`, `tachados`, `comparacion`, `explica`, `titulares`, `rotulo`) toman solas la letra y el color del aspecto. Las que imitan una herramienta real (`interfaz`, chats, celular, comentario de Instagram) se ven como la herramienta, en cualquier aspecto:

| Lo que dice | Pieza |
|---|---|
| Una cifra o un resultado | `cuenta` (número que sube, encima de la persona), `contador` (0 a 100 % a pantalla completa) |
| Varias cosas que logró o que incluye | `chips`, `lista`, `tarjetas` |
| Un antes y después, una comparación | `versus`, `orden`, `comparacion` (dos mensajes) |
| Errores, excusas, lo que ya no se hace | `tachados` |
| Una idea que se entiende mejor dibujada (mercado, ventas, clientes, contactos, un sistema) | `explica` |
| De dónde sale un dato | `datos` |
| La creencia que va a desmentir, o el título del video | `titulares` |
| Quién habla (testimonio, entrevista) | `rotulo` |
| Un proceso o un camino | `embudo`, `tarjetas` |
| Nombra una herramienta o una red social | `interfaz`, `logos`, `icono3d`, `herramienta` |
| Le escribe a una IA o enseña un chat | `interfaz` `chatia`, `celularIA`, `prompt` |
| Enseña algo «en la computadora» | `laptop`, `vscode` |
| La frase más fuerte del video | Pantallazo (`fondo`) |
| Algo que pasó en un evento y hay toma | `toma` |
| El cierre | `cta`, `invita` |

El menú completo, con cómo decírselo a la persona en palabras simples, está en `GUIA.md`; los campos de cada pieza, en `CATALOGO-ESCENAS.md`.

## Qué pasó con cada formato viejo

Los 61 eran Editor 1 a 50, Dani Pro y diez variantes «N · pantalla» (lo que se veía dentro de la laptop filmada del Editor N). Si alguien pide un «Editor N» o describe uno, busca su número aquí.

**Un número puede salir en dos filas:** una dice a qué aspecto fue y otra qué parte ya no se hace. Lee las dos y dile las dos cosas («el Editor 26 hoy es el aspecto técnico; las flechas sobre la grabación de pantalla ya no van»).

Cada formato era una de tres cosas: un **aspecto** (hoy es uno de los seis), una **animación** (ya está en el catálogo) o una **envoltura** (otra forma de grabar o de acomodar la pantalla, que este editor no usa).

| Formato viejo | Qué era en realidad | Hoy |
|---|---|---|
| Showreel Cinemático (49) · Montaje Relámpago (35) · Vidrio sobre Toma Real (19) | El aspecto de cine, con más o menos tomas | `cine`; con tomas de apoyo, modo testimonio |
| Testimonio rojo (10) | Testimonio con una palabra gigante encima y tomas emotivas al cierre | Modo testimonio con `cine`. Solo si pide justo esa letra gigante, `impacto` |
| Tarjetas Anthropic (16) · Póster de revista (23) · Documento Cinético (1 · pantalla) | Letra de imprenta con una palabra inclinada | `editorial` + `tarjetas`, `cuenta`, pantallazos |
| Acento Amarillo (11, 33) · subtítulos de Escritorio 3D (21) | Palabra clave amarilla inclinada | `calido` |
| Brutalista Neón (36) · Podcast Verde (44) · Tipografía Roja (5) | Titulares en mayúsculas y pantallas de un color | `impacto` (con `acento` rojo o verde) + pantallazos |
| Lienzo Amarillo (15 · pantalla) · Tarjetas Coral con Cifras (25 · pantalla) · Pasos Numerados (27) · Duelo de Pantallas (43) | Fondo de un solo color con tinta negra | `color` (con `acento` del color pedido) + `orden`, `versus`, `cuenta` |
| Tutorial con Flechas (4, 26, 28) · Pizarra (Dani Pro) · UI Minimal (20, 24, 50) · Interfaz en Órbita (13 · pantalla) · Demo con Terminal (29 · pantalla) | Cuadrícula y piezas de interfaz | `tecnico` + `interfaz`, `vscode`, `prompt`, `napkin` |
| Persona con Tarjetas (17 · pantalla) | La persona con piezas encima | Cualquier aspecto + `chips`, `lista`, `cuenta` |
| Pantalla Filmada (1, 13, 15, 17, 25, 29, 30, 31, 32, 40) | **Envoltura:** grabar una laptop con el video adentro. Diez veces la misma idea | No es un estilo y no se hace. La escena `laptop` sirve para enseñar una pantalla un momento, no para meter ahí el video de la persona |
| Split Explicador (7, 9, 12, 45, 48) | **Envoltura:** pantalla partida, gráfico arriba y persona chica abajo | No se hace: la persona va a pantalla completa. El gráfico entra como escena completa o como pieza encima |
| Selfie + Pantalla (37) | **Envoltura:** grabar con el celular apuntando al monitor | No es edición: es otra manera de grabar |
| Flechas y recuadros de Tutorial con Flechas (4, 26, 28) | Marcar clics sobre una grabación de pantalla | Este editor no edita grabaciones de pantalla. La herramienta se enseña dibujada con `interfaz` |
| Raw vs Editado (6) | Enseñar el antes y el después de editar | No se hace: pide dos versiones del mismo video |
| Recorte en Collage (18, 39) · letras en arco y silueta de Tipografía Roja (5) | Quitarle el fondo a la persona | **Nunca:** aquí el fondo siempre es el real (`GUIA.md`) |
| Blanco y negro de Podcast Verde (44) | Persona sin color | **Nunca:** la persona siempre va a color |
| Comercial de Producto (8, 34, 47) · Comercial de Marca (30, 31, 32 · pantalla) · Keynote (40 · pantalla) · Bola de Luz (46) · Franja Cinemascope (14, 22) | Videos animados sin persona | Este editor no los hace (tipo de video, pregunta 1) |
| Mundo Voxel (2, 38) · Mascota en Marfil (3) · mesa de Escritorio 3D (21) · Pósters con imágenes de IA (41, 42) | Personajes 3D o imágenes generadas | Este editor no los hace: no trae personajes ni genera imágenes |

## Cuando piden algo que no está

1. **Otro aspecto** (otra letra, otro fondo, otros colores): crea `config/estilos.json` con el mismo formato que `estilo-cine/estilos.json`, copia ahí **completo** el aspecto más parecido, ponle **otro nombre** y cambia solo lo que pidió (`titulo`, `chico` y `acento` son la letra del texto; `pieza`, la de las piezas). Cópialo entero: lo que falte sale de `cine`, no del que copiaste. Después enséñale `editar.py estilos`, donde ya aparece el suyo.
2. **Otra animación:** primero combina piezas del catálogo (`GUIA.md`, regla «Ruta corta para ideas de animación»). Una escena nueva en el motor solo si no hay otra forma, y se lo explicas antes porque tarda.
3. **Otro tipo de video o una envoltura** (sin persona, pantalla partida, laptop filmada, personajes): di que este editor no lo hace y ofrece lo que la tabla da en su lugar. No imites la envoltura con escenas sueltas: sale peor que un reel a cámara bien hecho.
