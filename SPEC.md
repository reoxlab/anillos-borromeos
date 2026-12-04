# SPEC — anillos-borromeos v1.0.0 (Reox Lab)

## 1. Objetivo y origen

Versión Reox Lab del reel de @philosophyofphys «Borromean surface»
(https://www.instagram.com/reel/DdT8D2Gh7mz/, 16,8 mil likes, verificado por
navegador 2026-12-04): tres anillos borromeos con la superficie plateada cuya
frontera son los tres anillos, rotando lento en 3D sobre fondo negro, ~28–30 s
en bucle, sin narración, música «Cornfield Chase» de Hans Zimmer CON DERECHOS
(no usar).

Concepto (teoría de nudos, enlace brunniano): los tres anillos están
enlazados en conjunto, pero ningún par está enlazado por sí solo; quitar
cualquiera de los tres libera a los otros dos.

## 2. Geometría real de los anillos (nada dibujado ni actuado)

Construcción requerida: TRES ELIPSES EN PLANOS MUTUAMENTE PERPENDICULARES,
congruentes entre sí por rotación de 120° alrededor del eje (1,1,1).

- Define UN anillo como una elipse en el plano z = d, con centro (u, v, d),
  semiejes A y B y ángulo de rotación φ dentro de su plano.
- Genera los otros dos anillos rotando ese anillo 120° y 240° alrededor del
  eje (1,1,1). Así los tres planos son z = d, x = d, y = d (permutados) y los
  tres anillos son congruentes por construcción.
- Busca numéricamente los parámetros (A, B, d, u, v, φ) que cumplan TODAS las
  condiciones de verificación de la sección 4. Si esa familia no admite
  solución, usa como alternativa el diagrama plano 3-veces simétrico con
  alturas z alternadas en los cruces (cada anillo pasa por encima de un vecino
  y por debajo del otro) y documenta el cambio en docs/modelo.md.
- Radio del tubo de cada anillo: entre 0,03 y 0,05 veces el tamaño
  característico del anillo (que el tubo se vea delgado como en el original).
- Colores de los anillos: azul, rojo y verde (como el original), brillantes,
  con reflejo especular.

## 3. La superficie de Borromeo (superficie de Seifert real)

- La superficie debe ser una superficie orientable real cuya frontera sean
  EXACTAMENTE los tres anillos.
- Construcción requerida: algoritmo de Seifert a partir del diagrama
  proyectado de los anillos (proyección sobre el plano perpendicular a
  (1,1,1), que es la vista 3-veces simétrica): detectar los cruces,
  suavizarlos según la orientación (círculos de Seifert), tapar cada círculo
  con un disco triangulado y unir los discos con bandas de media vuelta en
  cada cruce original. Después, suavizado laplaciano de la malla con la
  frontera fija para que se vea lisa, con pliegues en forma de silla de
  montar como en el original.
- Topología exigida: género 1 con 3 componentes de frontera, es decir
  característica de Euler χ = 2 − 2g − b = −3. (Un «pantalón» de género 0 NO
  existe para este enlace: el género mínimo de los anillos borromeos es 1.
  Si la construcción da χ ≠ −3, está mal y hay que corregirla, no ignorarla.)
- Aspecto: UNA sola lámina continua, lisa y metálica, gris claro/plateada,
  con reflejos especulares blancos muy marcados. Sin borde plateado propio:
  sus bordes son los tres anillos de colores.

## 4. Verificaciones topológicas (tests obligatorios, no opcionales)

Implementa en `tests/` con pytest:

1. `test_sin_auto_interseccion`: ningún anillo se corta a sí mismo; la
   distancia mínima entre cada par de anillos es > 0 (reportar el valor).
2. `test_enlace_por_pares`: número de enlace de Gauss entre cada par de
   anillos = 0 con tolerancia |lk| < 0,05 (integral de Gauss discretizada con
   suficientes muestras para que el error numérico sea < 0,02).
3. `test_enlace_triple`: invariante triple de Milnor μ̄₁₂₃ = ±1. Método:
   conteo de intersecciones con signo de una superficie de Seifert de un
   anillo con los otros dos (documentar el método en docs/modelo.md). Como
   evidencia secundaria, derivar el mismo valor de la palabra de trenza
   (σ1·σ2⁻¹)³ por expansión de Magnus.
4. `test_frontera_superficie`: las aristas de frontera de la malla de la
   superficie coinciden con las tres polilíneas de los anillos (distancia de
   Hausdorff < tolerancia declarada) y la malla es orientable y manifold.
5. `test_euler`: χ de la malla = −3 (género 1, 3 fronteras).
6. `test_congruencia`: los tres anillos se mapean entre sí por rotación de
   120° alrededor de (1,1,1) (dentro de tolerancia numérica).
7. Tests de render/vídeo: fotogramas 1080×1920, no negros, con presencia de
   los tres colores de anillo y de la superficie plateada; vídeo con la
   duración declarada.

Ningún test topológico puede quedar en `skip` ni con la tolerancia inflada
para que pase: si un número no sale, la geometría está mal y se corrige la
geometría.

## 5. Render y animación

- Antes de programar el render, comprueba qué hay instalado en Magi:
  Blender, PyVista/VTK, POV-Ray, numba. Orden de preferencia: Blender
  (Eevee) > PyVista/VTK > POV-Ray > rasterizador propio en NumPy con
  z-buffer y sombreado de Phong (con multiprocessing por fotograma) >
  matplotlib 3D (último recurso: su sombreado no da metal). Documenta la
  elección en docs/modelo.md.
- El metal plateado exige especular fuerte: en Phong, especular alto y
  difuso bajo; en Blender, material metálico con rugosidad baja.
- Vídeo vertical 9:16 (1080×1920), 30 fps, duración ~45 s (el original es un
  bucle de ~30 s; 45 s permite una vuelta y media de rotación lenta y da
  tiempo a la fase sin superficie y a la explicación en español).
- Animación: rotación 3D lenta y suave del conjunto (~una vuelta por 30 s),
  encuadre fijo, fondo completamente negro. Título arriba centrado, en blanco
  y tipografía serif: «Superficie de Borromeo» (en español, como todo el
  vídeo). Fases:
  a) 0–~12 s: conjunto completo girando (anillos + superficie).
  b) ~12–~20 s: la superficie se desvanece y solo quedan los tres anillos
     girando, con el texto en español: «Tres anillos enlazados… pero de dos
     en dos, no lo están».
  c) ~20–~38 s: la superficie vuelve y sigue la rotación; texto: «Quita uno
     y los otros dos se liberan».
  d) Cierre: tarjeta de suscripción corta, solo al final, con el lema
     «Ciencia y tecnología sin humo» y @reoxlab.
- Todo el texto en pantalla en español; unidades métricas (aquí no hay
  magnitudes físicas con unidades; no inventar ninguna).
- Música: «Heroic Age» de Kevin MacLeod, CC-BY 3.0 (la usada en otros vídeos
  Reox Lab; busca el archivo de audio ya usado en Magi o en el workspace; si
  no está, usa otra pista CC-BY documentada y anótala). Sin voz genérica.
- Crédito en pantalla con la herramienta usada (p. ej. «Geometría y render:
  Python + Blender» según lo que realmente se use).

## 6. Entregables (todos obligatorios)

- Código en `src/` (o estructura equivalente) con docstring en español en
  TODAS las funciones sin excepciones: qué hace, parámetros, qué devuelve y
  lo no obvio.
- `README.md` (qué es, cómo se reproduce, cómo se corre, números
  verificados) y `docs/modelo.md` (construcción geométrica, método de
  verificación topológica, elección del render, números medidos).
- `tests/` con pytest, todos en verde; `pytest` debe correrse desde la raíz
  del repo.
- Nota en Obsidian (baúl /home/reox/reoxlab/ReoxLab/Notas/, carpeta
  `Proyectos/anillos-borromeos/`): resumen, números y decisiones.
- Texto de publicación en `~/workspace/reoxlab/anillos-borromeos-texto-publicacion.md`
  (título, descripción y hashtags; NO publicar nada en redes).
- `graphify-out/` con `graphify extract . --code-only` +
  `graphify cluster-only . --no-label` (la llave Gemini está vacía, el
  etiquetado queda pendiente) y `graphify-out/` en `.gitignore`.
- Commit + push a `dev` (remoto `origin` ya configurado). Verificar con
  `git ls-remote origin dev` = HEAD local.
- Copia del vídeo en `~/workspace/reoxlab/anillos-borromeos-v010-9x16.mp4`.
- Actualizar el estado en `~/workspace/reoxlab/COLA.md`.

## 7. Reglas

- Trabajo como usuario rixuko en Magi, con `nice 19`, sin estorbar a la
  etapa F de la escudería ni al tuneo GAMG.
- Render e imágenes siempre en Magi, nunca en la VM.
- Todo en español y sistema métrico en lo producido para Reox Lab.
- Si el control de riesgo de ejecución detiene algo, no reintentarlo por
  cuenta propia: reportarlo como bloqueo.
- Al terminar, reportar: HEAD, md5 y duración del vídeo, números de enlace
  verificados (por pares y triple), χ de la superficie y resultado de los
  tests.
