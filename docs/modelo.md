# Modelo geométrico y render

## Elipses en tres planos

La primera curva se define en el plano z = d mediante la ecuación (1).

```text
r₁(t) = (u + A cos(t) cos(φ) − B sin(t) sin(φ),
         v + A cos(t) sin(φ) + B sin(t) cos(φ), d).        (1)
```

Donde t es el parámetro angular, (u, v, d) es el centro de la elipse, A y B son sus semiejes y φ es su giro dentro del plano. Se aplica la permutación (x, y, z) ↦ (z, x, y), que representa la rotación positiva de 120° alrededor de (1,1,1). Al aplicarla dos veces se obtiene la tercera curva.

Se fija B = 1 como escala adimensional y d = 0 mediante una traslación común en la dirección (1,1,1). Con semilla 521 se ensayan 20 000 valores de los cuatro parámetros restantes. Se filtran candidatos cuyos cortes axiales tienen extremos estrictamente anidados y contienen el origen, con dos cruces por par en la proyección. Se maximiza la separación muestreada con 180 puntos por elipse.

Los parámetros redondeados y validados son (A, B, d, u, v, φ) = (2,5, 1, 0, −1,2, −0,44, 0,22 rad). El candidato anterior al redondeo se recupera con `python3 -m src.busqueda`. La separación continua se estima refinando, con BFGS, los mínimos locales detectados en una cuadrícula angular periódica de 240 × 240.

## Construcción de la lámina

Se proyectan las tres polilíneas de 240 vértices sobre el plano perpendicular a (1,1,1), con base ortonormal (1, −1, 0)/√2 y (1, 1, −2)/√6. Se localizan seis cruces transversales mediante la intersección de segmentos y se interpola la altura de cada rama. Se conservan los puntos tridimensionales alrededor de cada cruce para recuperar la frontera original.

Se corta cada rama cerca de su cruce y se une la entrada de una rama con la salida de la otra, siguiendo su orientación. Se obtienen tres círculos de Seifert anidados. Cada uno se tapa mediante coronas trianguladas que descienden a planos escalonados y terminan en un abanico alrededor de un vértice central. En cada cruce se conecta una banda de media vuelta, que sigue las dos ramas a alturas distintas y recupera los segmentos retirados.

Se dan veinte pasos de suavizado laplaciano con factor 0,25. Los 720 vértices de frontera se mantienen fijos y coinciden con los vértices de las polilíneas. Se comprueba que las aristas interiores tienen dos incidencias de orientación opuesta, que cada enlace local de vértice es un ciclo o un camino según corresponda y que la malla es conexa. Se buscan intersecciones entre triángulos sin vértices comunes mediante cajas envolventes y la prueba de contacto de VTK.

Con tres discos y seis bandas se espera χ = 3 − 6 = −3. En la malla se obtiene 7443 − 21618 + 14172 = −3 a partir de vértices, aristas y caras. Al sustituir este valor y las tres componentes de frontera en χ = 2 − 2g − b, donde g es el género y b el número de componentes de frontera, se obtiene g = 1.

## Enlace por pares

Se evalúa la integral de Gauss por cuadratura de puntos medios sobre cada par de segmentos, con 512 y 1024 muestras por elipse. Para certificar el entero de referencia se suman los signos de los cruces entre componentes y se divide entre dos. En cada par hay un cruce de cada signo, por lo tanto el entero de referencia es cero.

Con 1024 muestras se obtienen −1,41357985843 × 10⁻¹⁶, 0 y −1,41357985843 × 10⁻¹⁶ para los pares (1,2), (1,3) y (2,3). Se exige una desviación menor que 0,02 respecto del entero de referencia y entre ambas resoluciones, con |lk| < 0,05. La separación mínima común es 0,527385948 y la tolerancia de congruencia es 10⁻¹². La cota de Hausdorff es 0 con tolerancia de 10⁻¹², pues los segmentos de frontera tienen los mismos extremos en el mismo orden. Se certifica que la separación es positiva restando de la separación entre muestras una cota para el desplazamiento hasta el punto más cercano de cada elipse. Al acotar la rapidez angular por el semieje mayor se obtiene el límite inferior común 0,462239906.

## Enlace triple

Se toman como superficies de Seifert auxiliares los discos elípticos planos. Se registra el orden y el signo de las perforaciones de cada anillo con los otros dos discos, según [Mellor y Melvin (1)]. La ecuación (2) combina el término de las perforaciones con el conteo firmado de puntos triples.

```text
μ̄₁₂₃ = ε₁₂(w₃) + ε₂₃(w₁) + ε₃₁(w₂) − t₁₂₃.           (2)
```

Donde wᵢ es la palabra de perforaciones del anillo i, εⱼₖ es el coeficiente de XⱼXₖ en la expansión de Magnus y t₁₂₃ es la suma de los signos de las intersecciones triples de los discos. Puesto que los números de enlace por pares son cero, la ecuación se evalúa en los enteros.

El anillo 1 perfora dos veces el disco 2, con signos −1 y +1. Se obtiene el mismo patrón al permutar cíclicamente los índices. Las palabras se reducen a la identidad, de modo que los tres coeficientes se anulan. Los discos contienen el origen, donde se cruzan sus planos, y las normales ordenadas (+z, +x, +y) tienen determinante +1. Por lo tanto se obtiene μ̄₁₂₃ = −1.

Como verificación independiente se recorre la trenza (σ₁σ₂⁻¹)³, donde σᵢ intercambia las hebras en las posiciones i e i+1 con cruce positivo. Se transportan los meridianos por conjugación en cada paso. Con las posiciones etiquetadas (2,1,3), la tercera longitud se reduce a x₁⁻¹x₂x₁x₂⁻¹, donde xᵢ es el meridiano del componente i. Al sustituir xᵢ ↦ 1 + Xᵢ y xᵢ⁻¹ ↦ 1 − Xᵢ + Xᵢ² y retener términos hasta grado dos se obtiene 1 − X₁X₂ + X₂X₁, con coeficiente −1 para X₁X₂.

## Render en Magi y re-corte v1.1.0 en SAL-9000

En la v1.0.0 (Magi) se verificó la instalación de Blender, PyVista, VTK, POV-Ray y Numba antes de programar la animación (VTK 9.5.2 y Numba 0.68.1). Se eligió VTK para renderizar fuera de pantalla mediante EGL sobre Mesa. La escena usa sombreado de Phong con coeficientes especular 1, difuso 0,33 y exponente especular 70 para la lámina. Las normales por vértice se interpolan sobre los triángulos.

En la v1.1.0 (re-corte al esqueleto maestro en SAL-9000, arquitectura ARM64) la geometría, la malla y los números medidos permanecen sin cambios. Como `vtk==9.5.2` no dispone de wheel en PyPI para ARM64, el entorno `.venv` se crea con `--system-site-packages` apoyándose en el paquete del sistema `python3-vtk9` (`9.5.2+dfsg4-3ubuntu1`), manteniendo la misma versión 9.5.2 de VTK y el renderizado offscreen sobre Mesa.

Se renderizan 1350 cuadros de 1080 × 1920 a 30 fps (45,0 s exactos). La cámara ortográfica describe una órbita de 30 s con elevación variable y distancia fija, ya en movimiento desde el fotograma 0. La imagen de la escena se desplaza 144 píxeles hacia arriba para equilibrar la cabecera fija (logo v2 + «REOX LAB» y pastilla «Geometría y render · Python + VTK» en la parte superior) y las tarjetas inferiores sobre zona segura libre. La lámina se retira suavemente entre 10,0 y 11,4 s, permanece oculta durante el cambio y el núcleo técnico (fragmento fijo de 6 líneas reales de `src/geometria.py` entre 20 y 24 s), vuelve entre 24,0 y 25,4 s para el contraste (`χ = −3`, `género 1`, `3 fronteras`) y el veredicto (`μ̄₁₂₃ = −1`), y cierra con la tarjeta final única sobre fondo vino `#80001E` entre 42,0 y 45,0 s. Se añade la tipografía Montserrat con Pillow y se codifica el MP4 con FFmpeg usando `assets/heroic-age.mp3` al mismo nivel de la v1.0.0 (≈ −19 dB, sin renormalizar).

## Referencia

1. Blake Mellor y Paul Melvin (2003). *A geometric interpretation of Milnor’s triple linking numbers*. Algebraic & Geometric Topology, 3, 557–568. [Artículo](https://pmelvin.blogs.brynmawr.edu/files/2021/09/2003MelvinMellor.pdf).
