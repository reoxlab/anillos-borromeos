# SPEC — anillos-borromeos v1.1.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `anillos-borromeos` v1.0.0 a v1.1.0. La v1.0.0 NO cumple
el esqueleto maestro (guía de marca §2.3): no hay logo v2 ni cabecera
«REOX LAB», no hay pregunta de gancho en 0–3 s, la pastilla de
herramienta está en la franja inferior (y≈1730) en vez de bajo la
cabecera, no hay fragmento de código a mitad del vídeo, no hay
veredicto separado a 36–42 s y la tarjeta final es sobre fondo NEGRO
(no vino), con «Suscríbete» sin ¡! y @reoxlab en blanco. La geometría,
la superficie de Seifert y los números medidos NO cambian. El texto de
publicación se conserva tal cual (`docs/texto-publicacion.md` en el
repo; `~/workspace/reoxlab/anillos-borromeos-texto-publicacion.md`).
**Agendado vie 1 ene 2027 19:00 CST.** FB y YouTube ya están
programados EN PLATAFORMA con la v1.0.0 (FB reel 4234575756846968,
YT Short LB1IN_bOcfA) y CONSERVAN la v1.0.0; solo se actualiza el cron
de IG/Threads.

Repo: `/home/rixuko/anillos-borromeos` (rama `dev`, remoto `origin`
Gitea `fpena/anillos-borromeos`). Geometría y render: Python + VTK
(offscreen con Mesa). Música CC BY 3.0: `assets/heroic-age.mp3`
(ya en el repo; media −19,0 dB, máx −2,5 dB en la v1.0.0 — NO
renormalizar, el nivel ya está en objetivo ≈ −20 dB). Logo v2:
`/home/rixuko/logo-v2.png`.

## PROHIBIDO re-calcular la topología

La geometría y la superficie YA están construidas y verificadas
(`src/geometria.py`, `src/topologia.py`, `docs/modelo.md`). **NO se
vuelve a correr la búsqueda de parámetros (`src/busqueda.py`) ni se
recalcula la superficie.** El re-render es SOLO un re-corte del vídeo
a partir de la misma geometría y los mismos números medidos. Si el
render necesita regenerar la malla, lo hace desde los parámetros ya
verificados en `docs/modelo.md`, sin cambiarlos.

## Entrega

- Vídeo: `video/anillos-borromeos-v110-9x16.mp4`, **45,0 s exactos**,
  1080×1920, 30 fps, h264, **con pista de audio real** (música CC BY
  3.0, sin voz genérica, sin narración). (`video/` está en
  `.gitignore`: el vídeo NO se commitea; el commit lleva solo código,
  tests y docs.)
- Español en pantalla, **Montserrat** (la serif del título de la
  v1.0.0 se sustituye por Montserrat según la guía de marca),
  **una cifra por plano**.
- Sin leyenda de crédito al autor original en el vídeo (la v1.0.0 no
  la lleva y la v1.1.0 tampoco).
- Toda función nueva o tocada lleva comentario/docstring en español.
- Tests en verde (pytest del proyecto, desde la raíz).
- Commit en `dev` + push a `origin/dev`. Informe con HEAD, tests,
  md5 del vídeo y números medidos.

## Esqueleto maestro (45 s, guía §2.3)

Capas fijas: logo v2 (gráfico, no solo texto) en cabecera desde el
fotograma 0 junto a `REOX LAB`; pastilla «Geometría y render ·
Python + VTK» bajo la cabecera (y ≈ 130–200), nunca en la franja
inferior; simulación a cuadro completo 9:16; música CC BY 3.0; zonas
seguras libres.

1. **0–3 s — Gancho:** los anillos y la superficie YA girando desde
   el fotograma 0, con la pregunta en grande encima (1 línea):
   «¿Qué pasa si quitas un anillo?». Cero código. Nada de portada
   estática ni de título sin pregunta.
2. **3–10 s — Referencia:** los tres anillos enlazados en conjunto;
   se señala que ningún par está enlazado por sí solo (enlace por
   pares = 0).
3. **10–20 s — Cambio:** la superficie se desvanece y solo quedan
   los tres anillos girando.
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real (la construcción de las
   elipses congruentes por rotación de 120° alrededor de (1,1,1) o
   el cálculo del invariante triple), letra grande. El archivo
   completo queda en el repo y enlazado en la descripción.
5. **24–36 s — Contraste:** la superficie vuelve y sigue la
   rotación; se muestran las cifras medidas: χ = −3, género 1,
   3 fronteras.
6. **36–42 s — Veredicto:** se responde la pregunta inicial con el
   número MEDIDO: «Quita uno y los otros dos se liberan» —
   invariante triple de Milnor **μ̄₁₂₃ = −1**.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E`, «¡Suscríbete!» en dorado, lema «Ciencia y tecnología
   sin humo» en blanco, `@reoxlab` en dorado. Solo al final.

## Números (NO cambian; verificados en la v1.0.0)

| Magnitud | Valor |
|---|---:|
| Distancia mínima entre ejes de anillos | 0,527385948 (los tres pares) |
| Enlace de Gauss por pares | ≈ 0 (−1,41×10⁻¹⁶, 0, −1,41×10⁻¹⁶) |
| Invariante triple de Milnor μ̄₁₂₃ | **−1** |
| Característica de Euler χ | **−3** (género 1, 3 fronteras) |
| Malla de la superficie | 7 443 vértices, 21 618 aristas, 14 172 triángulos |
| Hausdorff frontera–anillos | 0 |

## Qué quitar respecto a v1.0.0

- El título sin pregunta y sin cabecera (ahora gancho con pregunta
  + logo v2 + «REOX LAB» desde t=0).
- La pastilla de herramienta en la franja inferior (ahora bajo la
  cabecera).
- La tarjeta final sobre fondo negro (ahora el diseño vino único).
- «Suscríbete» sin ¡! y @reoxlab en blanco (ahora «¡Suscríbete!»
  dorado y @reoxlab dorado).
- La tipografía serif del título (ahora Montserrat en todo el vídeo).

## Render

Reutilizar `src/render.py` adaptando duraciones y escenas al
esqueleto de arriba (la geometría no cambia). Entorno: crear el venv
del proyecto (`.venv`, `pip install -r requirements.txt`: numpy,
scipy, Pillow, vtk==9.5.2, pytest). OJO: SAL-9000 es ARM64 y el venv
de render de SAL-9000 (`/home/rixuko/venvs/reoxlab-render`) NO tiene
vtk; si `vtk==9.5.2` no tiene wheel para ARM, usar el paquete del
sistema (p. ej. `python3-vtk9`) y documentarlo en `docs/modelo.md`
sin cambiar la versión del render. Render offscreen con Mesa
(como en la v1.0.0). Añadir/actualizar tests: duración 45,0 s;
1080×1920; 30 fps; pista de audio presente; primer fotograma con
simulación en movimiento (no portada); tarjeta final solo en los
últimos 3 s; logo v2 presente en cabecera.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente
  (AAC; media ≈ −19 dB, sin recorte).
- Fotogramas leídos: t≈0 (gancho en movimiento + pregunta), t≈22
  (núcleo técnico), t≈39 (veredicto), t≈43,5 (tarjeta vino).
- `md5sum` del vídeo anotado en el informe.
- `git status` limpio tras el push; HEAD = origin/dev
  (verificar con `git ls-remote origin dev`; NO usar `git log`).
- Crons (SOLO tras verificar): actualizar SOLO el cron de IG/Threads
  (`publish-anillos-borromeos-ig-threads`, 1 ene 2027 19:00) a la
  v1.1.0. FB/YT ya programados en plataforma conservan la v1.0.0.
