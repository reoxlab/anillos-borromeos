# Superficie de Borromeo · Reox Lab

Los anillos borromeos forman un enlace de tres componentes. Al retirar cualquiera de ellas, las dos restantes se pueden separar. Se construyen tres elipses congruentes en planos perpendiculares y se usa el algoritmo de Seifert para obtener una lámina orientable que tiene exactamente esas tres curvas discretizadas como frontera.

## Reproducción en Magi

Se requiere Python 3, FFmpeg con `libx264` y las fuentes P052 y Lato. En Ubuntu las fuentes se proporcionan en `fonts-urw-base35` y `fonts-lato`. El render usa el contexto fuera de pantalla de VTK y admite Mesa por software.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
nice -n 19 python3 -m src.busqueda
nice -n 19 python3 -m src.render --salida video/anillos-borromeos-v010-9x16.mp4
nice -n 19 pytest -q
```

El MP4 tiene formato vertical de 1080 × 1920, a 30 fotogramas por segundo y 45 s de duración. Para generar una imagen se añade `--muestra 2` y se indica una salida PNG. Las pruebas se ejecutan desde la raíz. Si falta el MP4, pytest genera una copia temporal para inspeccionarla con FFmpeg y FFprobe.

## Resultados topológicos

La distancia mínima numérica entre ejes de anillos es 0,527385948 en los tres pares, en la escala adimensional del modelo. Con 1024 muestras por elipse, la integral de Gauss da −1,41 × 10⁻¹⁶, 0 y −1,41 × 10⁻¹⁶ para los pares (1,2), (1,3) y (2,3). El número entero de enlace obtenido por los cruces proyectados es cero en los tres casos.

Se obtiene μ̄₁₂₃ = −1 con el orden y orientación fijados en el modelo. La malla tiene 7443 vértices, 21618 aristas, 14172 triángulos y tres componentes de frontera, con χ = −3 y género 1. La cota de Hausdorff entre las fronteras discretas y las polilíneas es 0. Se documentan la construcción, las tolerancias y el cálculo con la trenza en [Modelo geométrico y render](docs/modelo.md).

## Música

«Heroic Age», de Kevin MacLeod (Incompetech, ISRC USUAN1100848). Se reutiliza el archivo de Reox Lab y se ajustan el nivel y los fundidos de un extracto. El vídeo conserva el crédito de la edición histórica bajo CC BY 3.0. [Licencia CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.es) · [Crédito de la edición histórica](https://www.youtube.com/watch?v=kRGPOTkQpus) · [Ficha de la pista](https://www.incompetech.com/music/royalty-free/index.html?isrc=USUAN1100848).

## Grafo del código

```bash
nice -n 19 graphify extract . --code-only
nice -n 19 graphify cluster-only . --no-label
```

Se conserva `graphify-out/` como salida local. El etiquetado de comunidades queda pendiente.
