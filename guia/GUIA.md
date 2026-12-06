# Guía para Claude · Editor Sinergéticos

> Léela COMPLETA antes de editar un video. Explica qué hace este editor, cómo se usa paso a paso y todas las reglas
> aprendidas editando cientos de reels (cada una nació de un error real). Rutas relativas a la carpeta del editor.

## Qué es
Reel **vertical 1080×1920** de marca personal con look de cine: la persona habla a cámara **con su fondo real** y un filtro de
piel muy sutil; el texto aparece **palabra por palabra** con la voz (línea chica + palabra gigante, siempre **encima** de la persona); entre frases entran **escenas gráficas hechas con código** (logos 3D, teléfonos, chat de IA dentro del celular, hoja de
guion, tarjetas, chips con palomita, embudo, contador…) que ilustran lo que dice. Encima: textura de película (grano fino, leve
separación RGB, viñeta), transiciones rápidas, **música siempre por debajo de la voz**, efectos de sonido en los golpes y un **CTA**.
Ritmo: algo cambia cada 1–3 s, nunca más de 0.3 s quieto.

Ese look es el aspecto `cine` (Cinematic 3D Motion, el original). El editor trae **seis aspectos**: cambian la letra, los colores y cómo se pinta la palabra clave; el flujo, las animaciones y las reglas de esta guía son los mismos en los seis. **Cuál usar y cómo elegirlo con la persona: `guia/ESTILOS.md`** (léela antes del plan).

## Lo que NUNCA se hace (la persona lo pidió así)
1. **Nunca quitar el fondo a la persona ni recortar su silueta** para meter algo «detrás de ella» (logos, objetos, íconos, imágenes, copias suyas, texto gigante). Se ve raro y «frito»: el borde del recorte y el halo delatan el truco. **El fondo siempre es el real.** Lo que quieras mostrar va **encima** (tarjetas, chips, números, letreros) por debajo de la barbilla, o en una escena aparte a pantalla completa; nunca detrás. `armar.py` rechaza `"detras"`, `fondos`, `lluvia` y `clones`.
2. **Nunca un filtro exagerado.** El filtro de piel es **tenue**: que casi no se note. Las ojeras se **difuminan un poco, nunca se borran** (cuando se quitaron del todo, se veía raro). Máximo `fuerza` 0.5 y `ojeras` 0.5; `editar.py` no deja pasar de ahí y el revisor de piel lo comprueba.
3. **Nunca cambiar el color de la piel** (sin corrección de color), ni mover o agrandar a la persona a mano. El encuadre lo decide el editor (ver «Cámara» abajo): solo sigue la cara cuando hace falta y nunca la acerca más de lo necesario.
4. **Nunca texto sobre la cara**, ni elementos fuera de la zona segura.

## Cómo hablar con la persona (público sin conocimientos técnicos, 25+ años)
Quien te escribe NO es técnico. Habla como una persona amable y clara, no como programador.
- **Palabras simples.** Nunca digas ni le pidas «token», «API», «MCP», «servidor», «repositorio», «render», «codec», «LUFS», «frame»… Di lo mismo en normal: «una llave de acceso», «una conexión», «un conector», «armar el video», «el volumen». Si algo técnico es indispensable, **hazlo tú** y explícalo en **una línea** («ya dejé la conexión lista»).
- **Nada técnico a su cargo.** No le pidas que abra la Terminal, edite archivos, instale programas ni conecte servicios. Si algo exige una cuenta o clave (música de pago, imágenes con IA), ofrécele primero la alternativa que **no** la necesita y pregúntale si de verdad la quiere.
- **Opciones, no tecnicismos.** Cuando haya varias formas de hacer algo, dale **2 o 3 opciones con nombre simple y para qué sirve cada una** y recomienda una («Te recomiendo la 2 porque se ve más limpia»). Una pregunta a la vez, con respuestas fáciles («¿sobrio o llamativo?»).
- **Cuando te pida ideas de animación**, ofrécele del menú de abajo en sus palabras, con 2–3 propuestas concretas para SU video («en el minuto 0:20 donde dices tu resultado, puede subir un número»).
- **Explica qué sigue y cuánto tarda** («ahorita estoy armando el video, son unos 3 minutos; puedes seguir usando tu compu»). Si algo sale mal, dilo sin culpar y arréglalo: «Encontré un detalle y ya lo corregí».
- Cuando termines, dile en dos líneas qué hiciste, dónde quedó el video y qué revisaste.

### Menú de animaciones en palabras simples (úsalo para ofrecer ideas)
| Se lo dices así | Qué es | Peso para la compu |
|---|---|---|
| «Palomitas que se juntan» | `chips`: lista de logros con palomita | ligero |
| «Tarjeta de invitación con flecha» | `invita` + `flecha`: clase en vivo y botón de abajo | ligero |
| «Número que sube» | `cuenta` / `contador`: 0 → 100 % | ligero |
| «Hoja que se va llenando» | `hoja` | ligero |
| «Pregunta de Instagram» | `pregunta`: sticker de pregunta | ligero |
| «Letrero que se escribe» | `tecleo`: frase letra por letra | ligero |
| «Lista de herramientas / ponentes» | `lista`: columna con nombre y logo | ligero |
| «Frases que se tachan» | `tachados`: errores o excusas que se rayan uno por uno | ligero |
| «Dos mensajes, uno bueno y uno malo» | `comparacion`: se escriben solos y llevan candado | ligero |
| «Un dibujo que lo explica» | `explica`: pastel, barras, personitas, cifras, suma, red de contactos, engranes o chat | ligero |
| «Título arriba» | `titulares`: titular que sube y se subraya, o se tacha | ligero |
| «Tu nombre y quién eres» | `rotulo`: nombre y cargo de quien habla | ligero |
| «Comenta la palabra…» | `cta`: notificación de mensaje | ligero |
| «Pasos que bajan» | `embudo` · `orden` · `versus` | ligero |
| «Chat de inteligencia artificial» | `interfaz` `chatia` (y otras herramientas emuladas) | medio |
| «Toma del evento» | `toma`: video de apoyo a pantalla completa | medio |
| «Celular con redes e IA» | `redesIA` | medio |
| «Logos y objetos 3D» | `logos`, `icono3d`, `moneda`, `ojo`, `telefonos`, `laptop`… | **pesado** |
Las animaciones **ligeras y medias** se ven muy bien y son rápidas: úsalas por defecto. Las 3D pesadas solo cuando aportan de verdad (una por video, máximo dos).

## La ruta más práctica: rápido para la compu y con muy buena estética
Elige SIEMPRE la forma más sencilla que cumpla el resultado. Que la compu no se alente **no** significa que se vea peor: la calidad está en el cuidado, no en el peso.
1. **Todo con lo que ya trae el editor.** Las animaciones están hechas en código dentro del paquete: no necesitan internet, claves ni programas aparte. No conectes servicios externos si el catálogo ya resuelve la idea.
2. **Un proceso pesado a la vez, con prioridad baja.** `editar.py` ya corre con prioridad baja para que la persona pueda seguir usando su compu; no lances dos renders ni dos transcripciones a la vez. Avísale: «puedes seguir usando tu compu normal».
3. **Calidad suficiente, no extrema.** El video se entrega en **1080 × 1920** (el estándar de Instagram). Si el crudo viene en 4K, el editor saca solo una copia ligera para trabajar. No subas FPS ni resolución «por si acaso». El editor trabaja a los cuadros por segundo de la cámara (30 se queda en 30; 60 baja a 30) y entrega en color Rec.709, que es como lo leen los celulares: no los cambies a mano (`"fps"` en `metodo.json` solo si la persona lo pide).
4. **Prueba barato, arma caro una sola vez.** Primero `editar.py fotos` (unos cuadros), corrige, y **solo entonces** el video completo. Nunca renderices el video entero para probar un cambio de color.
5. **Animaciones con medida.** Pocas piezas bien puestas valen más que muchas: máximo 1–2 elementos animados a la vez, una animación por idea que ella dice, mucho espacio libre. Las 3D pesadas, con moderación.
6. **Estética cuidada (lo que SÍ se nota):** un solo aspecto en todo el video (su paleta y su letra; no se mezclan) · texto grande y legible con buen contraste · movimiento suave (entrar y salir con calma, nada brusco) · todo dentro de la zona segura y alineado · sin elementos pegados al borde · textos cortos (máx. 2 líneas) · transiciones pocas y limpias · la persona siempre es lo principal.
7. **Cuánto tarda:** en una Mac con chip Apple, un reel de 1 minuto se arma en unos 2–3 minutos; las animaciones 3D lo alargan. **En Windows tarda varias veces más** (no usa el chip de Apple): avísalo desde el inicio. Mide el primer video y dile a la persona el tiempo real.
8. **Si la compu va lenta:** cierra otros programas pesados, usa menos animaciones 3D, y pásale el trabajo largo para cuando no la use.
9. **Ruta corta para ideas de animación:** si te pide algo que no está en el menú, no construyas nada nuevo de golpe: combina piezas del catálogo (por ejemplo `tecleo` + `chips` + `cuenta`); solo crea una escena nueva si de verdad no hay otra forma y se lo explicas.

## El editor automático (un comando por paso)
Desde la carpeta del editor, con su Python (`PY`): `.venv/bin/python` en Mac, `.venv\Scripts\python.exe` en Windows. Se corre como `PY editor/editar.py <paso> …`. Cada video vive en `proyectos/<nombre>/`.

| Paso | Comando | Qué hace |
|---|---|---|
| 1 | `editar.py nuevo <video> [nombre]` | Transcribe el crudo, **transcribe cada frase por separado** y marca retomas, voces ajenas y ruidos. Escribe `crudo.txt` y propone tramos en `metodo.json` |
| 1b | `editar.py tomas <nombre> <carpeta>` | **Si hay tomas del evento (celular):** las analiza CUADRO POR CUADRO (cortes internos, pantalla dividida, desenfoque, oscuridad, temblor) y arma hojas de contacto que tú abres y miras |
| 1c | `editar.py cuadros <nombre> <id\|crudo> <desde> <hasta> [paso]` | Cuadros densos de un tramo (hasta 24 por segundo) para ver cada fotograma de una toma o del testimonio |
| 2 | *(tú, con la persona)* | Revisas `crudo.txt`, eliges la **última toma completa** de cada frase (`editar.py ver <nombre> <desde> <hasta>` muestra las palabras con tiempo) y muestras el PLAN |
| 3 | `editar.py cortar <nombre>` | Si el crudo es **4K vertical**, primero saca **una sola vez** una copia ligera en 1080 (con el chip de video en Mac) y todo lo demás lee esa copia: volver a cortar tarda segundos. Corta, pasa HDR a color normal y corre los **filtros de corte** (abajo). Deja `voz/palabras.json`, `voz/palabras.txt` y, la primera vez, `escenas.json` con los subtítulos YA coherentes con la voz |
| 3b | `editar.py estilos <nombre> [segundo]` | **Para elegir el aspecto viendo:** el mismo cuadro de SU video en los seis aspectos, en una hoja (`salida/estilos.jpg`). Ábrela, enséñasela y anota el elegido en `escenas.json` (`"estilo"`). Si ya tiene uno en `config/kit.json`, sáltate este paso |
| 4 | *(tú)* | Añades las animaciones a `escenas.json` (`CATALOGO-ESCENAS.md`) y marcas la **palabra clave** de los textos que la tengan (línea con `^`). Si volviste a cortar y quieres empezarlo de cero: `editar.py base <nombre>` (borra las animaciones que tuviera) |
| 5 | `editar.py fotos <nombre> 3,12.5,40` | Cuadros de prueba (PNG) de cortes, escenas y CTA; mírelos antes del render. Si cambiaste `escenas.json`, salen ya con lo nuevo |
| 6 | `editar.py terminar <nombre>` | **Solo la primera vez.** Piel + máscara → arma → render (guardado en **bloques de 2 s**) → audio y música → **7 revisiones automáticas** → evidencia para los **3 revisores independientes** |
| 7 | `editar.py arreglar <nombre> 5.8-6.4,17.5-17.7` | **Cada corrección.** Rehace SOLO los bloques de 2 s de esos segundos (y los que cambiaron aunque no los nombres: el editor compara escenas, cortes y código), revisa **primero esos bloques y luego el video completo** (lo que no cambió ya estaba leído) y prepara **un solo** revisor de la corrección. Unos 30–60 s en vez de rehacer todo. Si cambiaste tramos, corre antes `cortar`: `arreglar` detecta desde dónde se recorrió el video y rehace solo de ahí al final |
| 8 | `editar.py revisores <nombre>` | Si solo quieres regenerar la evidencia y las instrucciones de los revisores independientes |

El editor encuentra solo sus herramientas (`herramientas/`: ffmpeg, Node y el navegador), sin que toques el PATH. Los pasos sueltos (`preparar`, `armar`, `render`, `mezcla`, `revisar`) existen por si
hay que repetir uno.

**Cuando la persona ya aprobó el video:** `editar.py limpiar <nombre>` borra lo que se regenera solo (cuadros, máscaras, bloques del render); un proyecto pasa de cientos de MB a unos cuantos. El corte, las escenas, la revisión y los videos se quedan, y si después pide un cambio, `terminar` lo vuelve a preparar.

## Antes de empezar (siempre)
1. Pregunta **una sola vez**: **música** (carpeta `musica/` con canciones; si no hay, sale sin música), **duración máxima**, nombres propios
   (se guardan en `config/kit.json › nombres` para que Whisper los escriba bien) y **la palabra del CTA** ("comenta INFO").
   El **aspecto** no se pregunta aquí con una lista: lo propones tú en el plan y se elige viendo (`ESTILOS.md`).
2. `editar.py nuevo` y **lee TODO `crudo.txt`**. Cada línea es una frase con su volumen en dB y marcas:
   - `retoma_de_N`: la frase se repite después (la persona repitió la toma). Casi siempre quieres la ÚLTIMA.
   - `repite_adentro`: la misma frase está dos o tres veces DENTRO de un mismo bloque. Whisper de corrido junta las repeticiones:
     usa `editar.py ver` para encontrar dónde empieza la última y corta desde ahí.
   - `voz_baja` / `dictado`: otra persona (un director que dicta la línea fuera de cuadro, un invitado). **Nunca** uses esos tramos.
   - `ruido`: no hay palabras (golpe, respiración, silla).
   - Al final puede venir **PALABRAS GRABADAS MUY BAJAS**: una palabra que casi no se oye (suele ser la última, porque la persona baja la voz o ya va a
     parar la grabación). **Díselo a la persona en ese momento**, con la palabra y el segundo: si dice «la mezcla la sube sola», pregúntale si lo dejas así
     o si regraba el final; si dice «conviene regrabar», pídele que regrabe esa frase. Para la próxima: terminar la frase con la misma voz y esperar un
     segundo antes de tocar el celular.
3. **Guarda la escaleta aprobada** en `proyectos/<nombre>/ESCALETA.md` (la lee el revisor de contenido). Muestra la **ESCALETA** tal cual y no edites nada hasta que diga "sí". Empieza con: "Esto es lo que voy a hacer con tu video, paso
   a paso. Revísalo y dime si algo está mal antes de que lo arme." Tabla `# · tiempo · qué dice · qué se ve · animación · texto en
   pantalla`, las retomas que se quitan, y una lista de **posibles errores** (palabras que podrían quedar cortadas, música con
   derechos, nombres propios dudosos). Corrige fila por fila.

## Filtros que ya hace `editar.py cortar` (no los apagues)
1. **Pedazo sin palabras** (ruido, respiración, golpe que se coló) → se quita partiendo el tramo.
2. **Pedazo de menos de 0.6 s con palabras** → el tramo va `"entero"` (una sola pieza). Evita las "tomas de medio segundo" que se ven
   como un salto raro.
3. **Voz de otra persona** (6 dB más baja que el resto) → aviso con el tiempo exacto.
4. **Silencios > 0.45 s** dentro del corte → aviso.
5. **Palabra cortada o perdida:** compara lo que se oye en el corte contra lo que decía el crudo en esos tramos y avisa de cada
   diferencia (cola de una sílaba que quedó fuera, palabra comida por un corte).
6. **Frase repetida en el corte** (una retoma que se coló) → aviso.
7. **Nombres propios y correcciones:** `config/kit.json › cambia` y `metodo.json › cambia` (`{"cernio": "Zernio"}`) arreglan lo que Whisper
   escucha mal en los subtítulos; añade ahí cada error nuevo para que no vuelva a pasar.

**Cada aviso (⚠) se resuelve antes de seguir:** ajusta los tiempos del tramo en `metodo.json` y repite `cortar`. Un corte limpio no
tiene avisos. Después de cortar, **vuelve a leer `voz/palabras.txt`**: debe leerse como el guion completo, sin frases dobles.

## Reglas del corte (de errores reales)
- **Arranca justo cuando empieza a hablar y termina justo cuando acaba.** Sin cuadros muertos al inicio ni al final.
- **El final de un tramo se respeta aunque quede poco después de la última palabra** (la cola de la sílaba): Whisper marca el final
  antes de lo real y se come la última letra. Dale ~0.1–0.15 s.
- Una escena **nunca arranca 0.1–0.3 s antes o después de un corte**: se cuela un pedacito de la otra toma. `armar.py` la pega al corte solo.
- **Pausas ≤ 0.35 s** (ritmo apretado de reel). Si la persona habla despacio o es un testimonio y los cortes se sienten como saltos, pon `"pausa": 0.6` en `metodo.json` y repite `cortar`: se conservan sus pausas naturales y solo se quitan los silencios largos. Voz pareja entre cortes. El final cae justo cuando termina de hablar (sin cuadro congelado).
- Si el crudo es **HDR** (iPhone/DJI en HLG), `cortar` lo pasa a SDR solo. **Sin corrección de color ni velo claro** encima: se veía lavado.
- Una persona que **dicta la línea fuera de cámara** suena ~10 dB más bajo y con la boca quieta: es dictado, nunca parte del video.

## Cuando la toma ya viene en otra proporción
`nuevo` detecta horizontal / 3:4 y propone `recorte.vf` (crop a 9:16 centrado). Mira `crudo.jpg`: si la persona queda cortada, mueve el `0.5`
del `crop=…:(iw-ih*9/16)*0.5:0` (0 = izquierda, 1 = derecha).

## MODO TESTIMONIO: el testimonio a cámara + las tomas del evento
Cuando la persona se graba dando **su testimonio** de lo que vivió en un programa o evento, y además pasa **tomas que grabó con su celular durante el evento**. Tu trabajo es armar un reel donde ella sale con títulos y animaciones bonitos, abre con **su mejor parte**, sin relleno, y con las tomas del evento como apoyo donde ilustran lo que dice.

### 1 · Entiende TODO el material antes de decidir nada
1. **El testimonio.** `editar.py nuevo` y lee `crudo.txt` completo. Mira las marcas (retoma, relleno, voz_baja, ruido) y la lista **POSIBLES GANCHOS** (una sugerencia por heurística: tú decides con el sentido). Para ver su cara y su energía en un momento (mirada a cámara, sonrisa, gesto) usa `editar.py cuadros <n> crudo <desde> <hasta> 0.25` y **mira esos cuadros**.
2. **Las tomas del evento.** `editar.py tomas <n> <carpeta>`. Luego **abre TODAS las hojas de contacto de CADA toma** (cada una con la herramienta de imágenes), sin saltarte ninguna: un cuadro cada 0.5 s con su tiempo. Marco rojo = problema, verde = mejor ventana, barra roja = corte interno de la toma. Si dudas de un momento exacto (dónde entrar o salir), `editar.py cuadros <n> <id> <desde> <hasta> 0.1` y mira cada fotograma. **No uses una toma que no hayas visto completa.**
3. En `tomas/tomas.json` escribe de cada toma: `descripcion` (qué se ve: lugar, personas, acción), `uso` (en qué parte del testimonio ilustra) y `evitar` (qué tramo o problema). Léelas todas antes de armar el plan.

### 2 · El plan (se muestra y se aprueba antes de editar)
Una tabla con: `# · tiempo en el testimonio · qué dice · persona o TOMA (id + rango) · título/animación · texto`. Debe decir explícitamente: **el gancho elegido y por qué** (frase, tiempos), **el relleno que se quita**, **dónde entra cada toma y por qué** y **dónde vuelve la cara**. Guárdalo como `ESCALETA.md`. No edites hasta que la persona diga «sí».

### 3 · Estructura del reel
| Parte | Qué lleva |
|---|---|
| **0–3 s · GANCHO** | La MEJOR frase del testimonio, completa y entendible sin contexto, a cámara (resultado, emoción, algo específico, una cifra). Nunca abras con saludo, con «hola, soy…» ni con una toma de apoyo |
| **3–5 s · TÍTULO** | Nombre de la persona y el nombre del programa o evento con animación bonita (texto grande, `tecleo`, chips) |
| **Cuerpo** | El hilo en orden: qué esperaba · qué vivió · qué aprendió o cambió · a quién se lo recomienda. Las tomas del evento entran cuando nombra algo que se puede ver |
| **Cierre** | Recomendación y llamado a la acción **dicho por la persona a cámara** (`cta`), nunca sobre una toma |

**Relleno que se quita:** muletillas (eh, este, o sea, pues), repeticiones, dudas («¿cómo se dice?»), explicaciones largas que no aportan, frases sin conclusión, agradecimientos largos, tiempos muertos. **Se conserva:** emoción, datos concretos, anécdotas, nombres y cifras que ella dijo. Si quitar algo rompe el sentido, se queda.
**El gancho sube al inicio:** en `metodo.json › tramos` pon primero el tramo del gancho y después el resto en orden: `[[gancho_ini, gancho_fin], [ini, fin], …]` (el motor respeta el orden). **Quita la frase del gancho de su lugar original** (si dejas las dos, el espectador la oye repetida), salvo que de verdad fluya mejor mantenerla; si la repites a propósito, dilo en el plan.

### 4 · Tomas de apoyo (escena `visual: "toma"`)
```json
{"visual": "toma", "toma": {"id": "ponente-1", "ini": 3.2}, "trans": "flash",
 "grupos": [{"y": 0.76, "lineas": ["-conocí gente", "increíble"]}]}
```
- La toma cubre **lo que se dice mientras se ve**: su duración es la de los textos de la escena. `ini` = segundo de la toma donde empieza (pon uno que `tomas.json` marque como tramo útil). Campos opcionales: `"modo": "cover"` (llena el cuadro, por defecto) o `"fit"` (horizontal sobre fondo borroso), `"cx": 0.5` (qué parte de una toma horizontal se queda: 0 izquierda, 1 derecha), `"region": "arriba|abajo|izquierda|derecha"` (usar una sola mitad de una pantalla dividida), `"zoom"`, `"empuje"`.
- **`armar.py` te protege:** rechaza una toma de menos de 0.9 s, que pase de su duración, que cruce un corte interno de la toma (parpadeo), que sea pantalla dividida sin `region`, que abra el video o que no exista; avisa si está borrosa/oscura/movida o dura más de 7 s.
- **Reglas:** 1.2–3 s cada una · mínimo 0.9 s (**una toma de medio segundo se siente como un error**) · no dos seguidas del mismo clip · menos del 55 % del video (que la persona se vea la mayor parte) · entran donde nombra lo que se ve (el lugar, los ponentes, la gente, el networking) · **una toma tapa los saltos de corte** del testimonio: úsalas justo donde hay un corte · la cara vuelve en lo emotivo y en el cierre · sin datos privados, menores de edad ni logos ajenos · el audio del evento NO se usa: se oye solo la voz de la persona · el texto va encima con velo y sombra, nunca sobre una cara de la toma.
- **Si una toma es pantalla dividida** (dos tomas apiladas): no la uses completa; usa una mitad con `region` (se amplía ×2, solo si se ve nítida) o descártala.
- **HDR de iPhone:** se pasa a color normal solo (si no, se ven lavadas).

### Si NO hay tomas del evento: lo ilustras con animaciones
Si la persona no trae tomas (o solo 1–2 cortas), **no le pidas más ni lo dejes sin ilustrar**. Pregúntale una vez, en simple: «¿Tienes tomas del evento? Si no, no hay problema: te lo hago con animaciones bonitas». Después arma el reel así:
- **La persona es el 100 % del video**, con su fondo real, y las animaciones del catálogo van encima **cada 3–5 s**, una por idea que ella dice. Ofrécele 2–3 estilos en palabras simples y recomienda uno («¿lo quieres sobrio con palomitas y números, o más llamativo con tarjetas y letreros?»).
- Recetas que funcionan sin tomas (todas ligeras y rápidas):
  - **Lo que se llevó:** `chips` con palomita («🤝 Networking», «📈 Estrategia», «💡 Ideas»).
  - **Una cifra o resultado que dijo:** `cuenta` (número que sube) o `contador`.
  - **Ponentes o herramientas que nombró:** `lista` con sus nombres.
  - **El nombre del programa y el lugar:** `tecleo` (letrero que se escribe) o texto grande arriba.
  - **Un cambio o antes/después:** `versus`, `orden` o `embudo`.
  - **Una pregunta que se hizo:** `pregunta` (sticker de Instagram).
  - **El cierre:** `cta` («comenta PALABRA») o `invita` + `flecha`.
- Una o dos escenas 3D como máximo (por ejemplo `logos` al nombrar redes o herramientas), solo si aportan. Evita saturar: **una animación a la vez**, mucho espacio y movimiento suave.
- Si más adelante la persona consigue tomas, puedes sustituir animaciones por tomas sin rehacer el video (`escenas.json` es solo un cambio de `visual`).
- **Los revisores lo comprueban:** la revisión de ritmo avisa si hay pocas animaciones para la duración y el revisor de contenido, que cada una ilustre lo que se dice.

### 5 · Títulos y animaciones bonitos
La persona sale con su fondo real; ponle: título al inicio (texto grande arriba, `y` 0.16–0.2) · `chips` con palomita para lo que se llevó («🤝 Networking», «📈 Estrategia», «💡 Ideas») · `cuenta` para cifras que dijo · `lista` si nombra herramientas o ponentes · `invita` + `flecha` o `cta` («comenta PALABRA») al cierre. Consulta `CATALOGO-ESCENAS.md` y respeta `MEDIDAS-ZONA-SEGURA.md`. Cada animación ilustra algo que ella dijo en ese segundo; no inventes cifras ni nombres.

### 6 · Ver fotograma por fotograma
Mira los cuadros que haga falta para **entender** cada toma y cada momento (no los mismos para todo: pocos en una toma estática, muchos donde hay acción o donde vas a cortar). Antes del render: `editar.py fotos` de los cortes, las entradas y salidas de cada toma y el título. Después del render: la revisión cuadro por cuadro y los 3 revisores (el de texto, ritmo y contenido comprueba el gancho, el relleno y que cada toma ilustre lo que se dice).

## El filtro de piel (TENUE: que casi no se note)
Valores aprobados (`config/kit.json › piel`): `fuerza 0.45 · suave 0.8 · color 0 · ojeras 0.4`. **Tope: `fuerza` y `ojeras` nunca pasan de 0.5** (`editar.py preparar` lo limita solo).
- **Suavizado leve, nunca «plástico».** Subir la fuerza se ve «demasiado filtro». Si la persona pide más, explícale que se ve raro y ofrécele lo máximo permitido.
- **Ojeras: difuminar un poco, jamás borrar.** Con 0.9 desaparecían del todo y se veía raro («las ojeras literal se fueron»). Con 0.4 se aclaran poquito y quedan naturales. El revisor de piel **bloquea** si el contraste de las ojeras baja de 35 % (se borraron).
- **Sin corrección de color** (`color 0`): la piel no se ve pálida, verde ni naranja. Si la toma es muy cálida, `colorbalance` hacia azul.
- **Fondo real.** No recortar a la persona ni cambiarle el fondo (ver «Lo que NUNCA se hace»).

## Música y sonido
- **Una canción distinta por video**, de la carpeta `musica/` (o la que indique la persona). Si no tiene, **pregúntale**; sin música sale solo voz y efectos.
- Se oye **desde el segundo 0** (sin intro suave), medida contra la voz real: −23 dB mientras habla, −12 dB en pausas. **Nunca tapa la voz.**
- **Voz sin comprimir ni reductor de ruido** (suena natural, solo EQ suave). **Voz pareja:** si una palabra se dijo mucho más bajo que el resto (suele ser la última de la frase: la persona baja la voz o aleja el celular) la mezcla la sube sola y lo avisa («voz pareja: subí «…» +10 dB»); sin eso casi no se oía y el video sonaba a audio cortado. Se apaga con `"nivelar": false` en `escenas.json`. Las uniones del corte llevan un fundido de 10 ms. El video final sale a **−14 LUFS**; si la voz trae picos, un limitador los contiene para llegar sin saturar.
- Efectos: whoosh en transiciones (sin pisar la última sílaba), tic en chips, golpe en `golpe`, tecleo y "listo" en interfaces. Nunca dos encimados.
- Solo música que la persona tenga derecho a usar. **No bajes canciones de internet.**

## Zona segura de Instagram y medidas
Zona segura = **`x` 42–900, `y` 262–1540** (lienzo 1080 × 1920); nada a la derecha de `x` 900 desde `y` 700. `estilo-cine/zona_segura.png` y `zona-segura.svg` la dibujan. La flecha del CTA va hacia el botón **de abajo**.
**Las medidas exactas de cada pieza (texto, tarjetas, chips, flecha, sticker, logos e inserts propios) están en `guia/MEDIDAS-ZONA-SEGURA.md`: léelo completo antes de colocar nada.**

## Antes de entregar (obligatorio): los revisores
Un video no se entrega porque «se vea bien»: se entrega cuando **todos los revisores dicen que está limpio**. Hay dos capas.

### Capa 1 · Revisiones automáticas (`editar.py revisar`, ya corre dentro de `terminar`)
| Revisor | Qué comprueba | Bloquea |
|---|---|---|
| **Cuadro por cuadro** (`revision/revisar_final.py`) | Lee TODOS los fotogramas con visión: texto sobre una cara, texto fuera de zona segura, cuadros negros, **destellos de un solo cuadro** (una toma que se coló), imagen congelada, audio que satura, volumen | sí |
| **Texto sobre la cara** (`editor/revisar_texto.py`) | Que NUESTROS subtítulos no queden sobre la cara ni fuera de la zona segura, cuadro por cuadro | sí |
| **Audio final** (`editor/revisar_audio.py`) | Oye el video terminado: palabras comidas en cada corte, texto vs audio (≥ 88 %), silencio al inicio/final, música que tapa la voz | sí |
| **Ortografía y nombres** (`editor/revisar_subs.py`) | Palabras con poca confianza, errores típicos de Whisper (Cloud→Claude…), mayúsculas raras, repetidas; deja `revision/subtitulos.txt` | aviso |
| **Ritmo y animaciones** (`editor/revisar_ritmo.py`) | Arranque ≤ 0.3 s, nada quieto > 3.5 s, tomas < 0.6 s, demasiadas transiciones, textos que no se leen, video plano sin animaciones, duración máxima | sí (lo grave) |
| **Piel y color** (`editor/revisar_piel.py`) | Piel no «plástica» (nitidez ≥ 55 %), color sin correrse, ojeras difuminadas y no borradas; deja `revision/piel_comparacion.jpg` | sí (textura/color) |
| **Archivo de entrega** (`editor/revisar_entrega.py`) | Que el archivo final abre, mide 1080 × 1920 a 24 cuadros por segundo, trae audio estéreo al volumen correcto, dura lo que la voz y se llama `Video editado - <original>.mp4` | sí |
Todo queda en `proyectos/<n>/revision/REPORTE.md`. **Cada ✗ y cada ⚠ se resuelve o se explica** (un aviso puede ser un falso positivo: demuéstralo mirando ese cuadro u oyendo ese momento). Después de arreglar, corre `editar.py arreglar <nombre> <segundos>` (nunca `terminar` otra vez): el reporte muestra **1) los bloques corregidos** y **2) el resto del video**; si sale un error en otro bloque, arréglalo igual, solo ese bloque.

### Capa 2 · Revisores independientes (subagentes)
`editar.py revisores <nombre>` (ya corre dentro de `terminar`) deja en `proyectos/<n>/revision/revisores/` **3 archivos con la tarea de cada revisor** y en
`revision/evidencia/` las hojas que necesitan (cortes antes/después, inicio y final, escenas, texto, comparación de piel):
`01-imagen` · `02-cortes-y-audio` · `03-texto-ritmo-y-contenido`. Lee `00-COMO-USARLOS.md`.
1. **Lanza los 3 como subagentes independientes al mismo tiempo** (herramienta Agent). A cada uno solo dile: «Lee y sigue TODAS las instrucciones de `<ruta>`». **No les cuentes lo que opinas del video** ni lo que arreglaste: su valor es que miran sin sesgo. Si no puedes lanzar subagentes, haz tú cada revisión en una pasada separada, como si fueras otra persona.
2. Cada uno responde `VEREDICTO: APROBADO` o `CON HALLAZGOS` con tiempo exacto, qué ve o escucha y cómo arreglarlo. **Cada hallazgo es un error hasta que lo desmientas con evidencia.**
3. Arregla con `editar.py arreglar <nombre> <segundos>` (solo los bloques con error). **No vuelvas a lanzar los 3**: `arreglar` prepara `04-correccion.md` para **un solo** revisor que mira cuadro a cuadro los bloques rehechos y sus orillas. Repite hasta que diga `APROBADO` (máximo 3 rondas).
4. Entrega SOLO cuando los 3 (primera vuelta) y el revisor de la corrección digan `APROBADO` y `REPORTE.md` esté sin errores. A la persona dile qué corrigieron los revisores y **qué no se pudo verificar**.

### Revisión tuya que no se delega
- Mira tú mismo 5–6 cuadros de prueba (`editar.py fotos`) antes del render completo y las hojas de contacto después (marco rojo = problema).
- **Transcribe el audio FINAL por tramos** (con música Whisper inventa si va de corrido): `revisar_audio.py` ya lo hace; léelo.
- El video se guarda como `Video editado - <nombre>.mp4` junto al original. Si ya existe uno que no salió de este proyecto (una edición anterior de la persona), **no se toca**: el nuevo sale como `… (2).mp4`.

## Cámara: movimiento y encuadre (lo hace `armar` solo)

`preparar` mide dónde están los ojos en cada cuadro. Con eso `armar` hace tres cosas sin que las pidas:

- **La cámara se acerca hacia la barbilla.** Cuando hay acercamiento, la cara crece hacia arriba y no baja sobre el subtítulo.
- **Cámara viva.** Cada escena de la persona trae un movimiento distinto: acercamiento lento, entrada ya cerca (se siente como otro tiro) o abierta. Una toma quieta con solo subtítulos se ve plana. Por eso conviene **una escena por frase**. Se apaga con `"camara": "quieta"` junto a `"escenas"`; un `"empuje"` escrito en la escena manda sobre el automático. Para rematar una palabra fuerte: `"golpe": t`.
- **Encuadre.** Si la persona se mueve en el cuadro (celular en la mano) o su barbilla baja tanto que el subtítulo no cabe, la cámara la sigue y la deja en el mismo punto; `armar` avisa cuando lo enciende. `"encuadre": false` lo apaga, `true` lo fuerza y `{"zoom": 1.08, "barbilla": 0.58}` lo ajusta. En una escena con `titulares` la cara baja sola para dejarle sitio al título: ahí el subtítulo va en un renglón (`y` 0.8).

## Lo que más se corrige (revísalo antes de enseñar el video)
- **El texto nunca se sale de su caja**, burbuja, tarjeta o celular. En miniatura no se nota: míralo en un cuadro a tamaño completo (`editar.py fotos`).
- **Subtítulos que se alcanzan a leer:** frases, no pedazos sueltos; ninguno menos de 0.9 s en pantalla.
- **Nunca una tarjeta quieta varios segundos:** si algo se queda más de 3–4 s (una fecha, el cierre), que algo se siga moviendo.
- **Animaciones que explican, no que adornan:** grandes, con varias partes y un momento clave justo en la palabra que se oye. Lo concreto se dibuja reconocible (una persona, un chat, una gráfica); lo abstracto, solo para ideas.
- **Un momento fuerte por video:** el pantallazo o la infografía más grande va en la frase que más importa, con su efecto de sonido. Si todo va al mismo paso, el video se siente plano.
- **Varios videos de la misma campaña no se editan idénticos:** cambia el color de acento, las piezas y dónde cae el momento fuerte.
- **Sin letra en contorno (`~`)** salvo que la persona la pida.

## Evita
- Inventar cifras, datos o pantallas de apps que no existen.
- Entregar sin la revisión final.
- Editar antes de que la persona diga "sí" al plan.
- Generar **videos** con IA (son caros): solo imágenes, y animadas con código.
- Publicar en redes sin que la persona confirme.
