"""Reproduce la búsqueda numérica que precedió a la elección de parámetros."""

import numpy as np
from scipy.spatial.distance import cdist

from src.geometria import anillos, cruces


def intervalos(a, u, v, phi):
    """Devuelve los intervalos del disco elíptico sobre x e y, o None si falta uno."""
    c, s = np.cos(phi), np.sin(phi)
    metrica = np.array([[c/a, s/a], [-s, c]])
    centro = metrica @ np.array([u, v])
    resultado = []
    for direccion in metrica.T:
        cuadratico = direccion @ direccion
        lineal = direccion @ centro
        discriminante = lineal**2 + cuadratico*(1-centro @ centro)
        if discriminante <= 0:
            return None
        raiz = np.sqrt(discriminante)
        resultado.append((np.array([lineal-raiz, lineal+raiz])/cuadratico).tolist())
    return resultado


def buscar(ensayos=20_000, semilla=521):
    """Devuelve el candidato con mayor separación discreta y dos cruces por par.

    Se fija B = 1 como escala y d = 0 por traslación simultánea de los planos.
    Se filtra por inclusión de los intervalos axiales y se muestrea cada elipse
    con 180 vértices. Devuelve parámetros y separación discreta.
    """
    rng = np.random.default_rng(semilla)
    mejor, separacion = None, 0.
    for _ in range(ensayos):
        a = rng.uniform(1.3, 4)
        u, v = rng.uniform(-1.9, 1.9, 2)
        phi = rng.uniform(-.65, .65)
        cortes = intervalos(a, u, v, phi)
        if cortes is None:
            continue
        (xmin, xmax), (ymin, ymax) = cortes
        if not xmin < ymin < 0 < ymax < xmax:
            continue
        parametros = (a, 1., 0., u, v, phi)
        curvas = anillos(180, parametros)
        if len(cruces(curvas, ((0, 1),))) != 2:
            continue
        distancia = cdist(curvas[0], curvas[1]).min()
        if distancia > separacion:
            mejor, separacion = parametros, distancia
    return mejor, separacion


if __name__ == "__main__":
    print(buscar())
