"""Elipses borromeas y construcción discreta de la superficie de Seifert."""

from dataclasses import dataclass

import numpy as np

A, B, D, U, V, PHI = 2.5, 1., 0., -1.2, -.44, .22
BASE = np.array([[1, -1, 0], [1, 1, -2], [1, 1, 1]]) / np.sqrt([[2], [6], [3]])
PARAMETROS = (A, B, D, U, V, PHI)
MUESTRAS = 240
FASE = .000532


@dataclass(frozen=True)
class Cruce:
    """Guarda los componentes, los parámetros y las alturas de un cruce."""

    componentes: tuple
    indices: tuple
    alturas: tuple


def anillos(n=MUESTRAS, parametros=PARAMETROS):
    """Muestrea las tres elipses (A, B, d, u, v, φ) con n puntos por anillo.

    Devuelve las polilíneas orientadas sin repetir el cierre. φ está en radianes.
    """
    a, b, d, u, v, phi = parametros
    t = np.arange(n) * (2 * np.pi / n) + FASE
    x, y = a * np.cos(t), b * np.sin(t)
    c, s = np.cos(phi), np.sin(phi)
    primero = np.column_stack((u + c*x - s*y, v + s*x + c*y, np.full(n, d)))
    return np.array([np.roll(primero, i, axis=1) for i in range(3)])


def determinante(a, b):
    """Calcula el producto exterior escalar de vectores planos a y b en lote."""
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def cruces(anillos_xyz, pares=((0, 1), (1, 2), (2, 0))):
    """Devuelve cruces transversales y alturas para los pares de polilíneas indicados."""
    proyectados = anillos_xyz @ BASE.T
    encontrados = []
    for i, j in pares:
        a, b = proyectados[i], proyectados[j]
        u = np.roll(a, -1, axis=0) - a
        v = np.roll(b, -1, axis=0) - b
        w = b[None, :, :2] - a[:, None, :2]
        divisor = determinante(u[:, None, :2], v[None, :, :2])
        with np.errstate(divide='ignore', invalid='ignore'):
            s = determinante(w, v[None, :, :2]) / divisor
            t = determinante(w, u[:, None, :2]) / divisor
        for k, l in np.argwhere((s >= 0) & (s < 1) & (t >= 0) & (t < 1)):
            encontrados.append(Cruce(
                (i, j), (k+s[k, l], l+t[k, l]),
                (a[k, 2]+s[k, l]*u[k, 2], b[l, 2]+t[k, l]*v[l, 2]),
            ))
    return encontrados


def suavizado_orientado(anillos_xyz, margen=2):
    """Devuelve los ciclos de Seifert y las ramas que se coserán en bandas.

    anillos_xyz contiene las polilíneas a suavizar. margen expresa cuántos
    índices se retiran a cada lado del segmento de cruce.
    """
    n = anillos_xyz.shape[1]
    sucesor = {i*n+k: i*n+(k+1) % n for i in range(3) for k in range(n)}
    bandas = []
    for cruce in cruces(anillos_xyz):
        inicio, fin = [], []
        for componente, indice in zip(cruce.componentes, cruce.indices):
            centro = int(np.floor(indice))
            inicio.append(componente*n + (centro-margen) % n)
            fin.append(componente*n + (centro+1+margen) % n)
        for a, b in zip(inicio, fin):
            nodo = sucesor[a]
            while nodo != b:
                nodo = sucesor.pop(nodo)
        sucesor[inicio[0]], sucesor[inicio[1]] = fin[1], fin[0]
        bandas.append(tuple(
            tuple(componente*n + k % n for k in range(a % n, a % n+2*margen+2))
            for componente, a in zip(cruce.componentes, inicio)
        ))
    ciclos = []
    while sucesor:
        inicial = nodo = next(iter(sucesor))
        ciclo = []
        while True:
            ciclo.append(nodo)
            nodo = sucesor.pop(nodo)
            if nodo == inicial:
                break
        ciclos.append(ciclo)
    return ciclos, bandas


def malla(anillos_xyz, iteraciones=20):
    """Tapa los ciclos con discos escalonados, cose bandas y alisa el interior.

    Recibe las polilíneas muestreadas y el número de pasos laplacianos.
    Devuelve vértices y caras orientadas. Los vértices iniciales son la frontera.
    """
    from scipy.sparse import coo_matrix, diags

    ciclos, bandas = suavizado_orientado(anillos_xyz)
    if (len(ciclos), len(bandas)) != (3, 6):
        raise ValueError("Se requieren tres ciclos de Seifert y seis bandas")
    frontera = anillos_xyz.reshape(-1, 3)
    vertices = list(frontera @ BASE.T)
    caras = []
    for ciclo, nivel in zip(sorted(ciclos, key=len, reverse=True), [-2.1, -1.85, -1.6]):
        exterior = np.asarray([vertices[i] for i in ciclo])
        anterior = ciclo
        for radio, interpolacion in [(.993, .22), (.986, .55), (.979, .85),
                                     (.972, 1), (.84, 1), (.70, 1),
                                     (.56, 1), (.42, 1), (.28, 1), (.14, 1)]:
            interior = exterior.copy()
            interior[:, :2] *= radio
            interior[:, 2] += interpolacion * (nivel - interior[:, 2])
            actual = list(range(len(vertices), len(vertices)+len(ciclo)))
            vertices.extend(interior)
            for i in range(len(ciclo)):
                j = (i+1) % len(ciclo)
                caras.extend([(anterior[i], anterior[j], actual[i]),
                              (anterior[j], actual[j], actual[i])])
            anterior = actual
        polo = len(vertices)
        vertices.append([0, 0, nivel])
        caras.extend((a, b, polo) for a, b in zip(anterior, anterior[1:]+anterior[:1]))

    for a, b in bandas:
        b = b[::-1]
        for i in range(len(a)-1):
            caras.extend([(a[i], a[i+1], b[i]), (a[i+1], b[i+1], b[i])])

    xyz = np.asarray(vertices) @ BASE
    xyz[:len(frontera)] = frontera
    triangulos = np.asarray(caras)
    aristas = np.vstack([triangulos[:, [0, 1]], triangulos[:, [1, 2]], triangulos[:, [2, 0]]])
    aristas = np.unique(np.vstack([aristas, aristas[:, ::-1]]), axis=0)
    adyacencia = coo_matrix((np.ones(len(aristas)), aristas.T), shape=(len(xyz), len(xyz))).tocsr()
    media = diags(1 / np.asarray(adyacencia.sum(axis=1)).ravel()) @ adyacencia
    for _ in range(iteraciones):
        promedio = media @ xyz
        xyz[len(frontera):] += .25 * (promedio[len(frontera):] - xyz[len(frontera):])
    return xyz, triangulos
