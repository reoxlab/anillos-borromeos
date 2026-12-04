"""Mediciones de enlace y verificación de la malla."""


import numpy as np
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

from src.geometria import A, B, D, FASE, PHI, U, V, anillos


def punto(t):
    """Devuelve el punto de la primera elipse en el ángulo t, en radianes."""
    c, s = np.cos(PHI), np.sin(PHI)
    return np.array([U+c*A*np.cos(t)-s*B*np.sin(t),
                     V+s*A*np.cos(t)+c*B*np.sin(t), D])


def distancia_cuadrada(angulos):
    """Devuelve la separación al cuadrado de las elipses 1 y 2 en dos ángulos."""
    delta = punto(angulos[0]) - np.roll(punto(angulos[1]), 1)
    return delta @ delta


def distancia_minima():
    """Refina mínimos periódicos por pares y devuelve la distancia común."""
    n = 240
    a, b, _ = anillos(n)
    distancias = cdist(a, b, 'sqeuclidean')
    minimos = np.ones_like(distancias, dtype=bool)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        minimos &= distancias <= np.roll(distancias, (i, j), axis=(0, 1))
    soluciones = [minimize(distancia_cuadrada, ij*2*np.pi/n + FASE, method='BFGS')
                  for ij in np.argwhere(minimos)]
    return np.sqrt(min(solucion.fun for solucion in soluciones))


def gauss(a, b):
    """Integra el enlace de dos polilíneas cerradas mediante puntos medios."""
    da = np.roll(a, -1, axis=0)-a
    db = np.roll(b, -1, axis=0)-b
    delta = (a+da/2)[:, None, :] - (b+db/2)[None, :, :]
    cruz = np.cross(da[:, None, :], db[None, :, :])
    return (np.einsum('ijk,ijk->ij', delta, cruz) /
            np.linalg.norm(delta, axis=2)**3).sum() / (4*np.pi)


def magnus(palabra, i, j):
    """Devuelve el coeficiente de Xi Xj para letras (generador, signo), i distinto de j."""
    lineal = coeficiente = 0
    for generador, signo in palabra:
        if generador == j:
            coeficiente += lineal * signo
        if generador == i:
            lineal += signo
    return coeficiente


def milnor_discos():
    """Devuelve μ123, palabras de perforaciones y signo triple de los discos planos."""
    normales = np.roll(np.eye(3), -2, axis=0)
    centro_triple = np.linalg.solve(normales, np.full(3, D))
    centros = [np.roll([U, V, D], k) for k in range(3)]
    c, s = np.cos(PHI), np.sin(PHI)
    metrica = np.array([[c/A, s/A], [-s/B, c/B]])
    palabras = []
    r = anillos(768)
    for i, curva in enumerate(r):
        eventos = []
        for j, normal in enumerate(normales):
            if i == j:
                continue
            altura = curva @ normal - D
            siguiente = np.roll(altura, -1)
            for k in np.flatnonzero(altura * siguiente < 0):
                f = altura[k] / (altura[k]-siguiente[k])
                p = (1-f)*curva[k] + f*curva[(k+1) % len(curva)]
                local = np.roll(p-centros[j], -j)[:2]
                if np.linalg.norm(metrica @ local) < 1:
                    eventos.append((k+f, j, int(np.sign(siguiente[k]-altura[k]))))
        palabras.append([(j, signo) for _, j, signo in sorted(eventos)])
    dentro = all(np.linalg.norm(metrica @ np.roll(centro_triple-centro, -k)[:2]) < 1
                 for k, centro in enumerate(centros))
    triple = int(dentro) * round(np.linalg.det(normales))
    m = sum(magnus(palabras[k], (k+1) % 3, (k+2) % 3) for k in range(3))
    return m-triple, palabras, triple


def milnor_trenza():
    """Calcula μ123 de (σ1 σ2⁻¹)³ con etiquetas inferiores (2, 1, 3).

    Devuelve el coeficiente cuadrático de la tercera longitud y su palabra reducida.
    La permutación inicial fija el signo de la comparación con los discos.
    """
    posicion = [0, 1, 2]
    conjugadores = [[], [], []]
    for lugar, signo in [(0, 1), (1, -1)]*3:
        sobre, bajo = (posicion[lugar], posicion[lugar+1])[::signo]
        prefijo = conjugadores[sobre]
        inverso = [(letra, -exponente) for letra, exponente in reversed(prefijo)]
        conjugadores[bajo] = prefijo + [(sobre, signo)] + inverso + conjugadores[bajo]
        posicion[lugar], posicion[lugar+1] = posicion[lugar+1], posicion[lugar]
    palabra = []
    for letra, signo in conjugadores[2]:
        if letra == 2:
            continue
        generador = 1-letra
        if palabra and palabra[-1] == (generador, -signo):
            palabra.pop()
        else:
            palabra.append((generador, signo))
    return magnus(palabra, 0, 1), palabra


def aristas_orientadas(caras):
    """Agrupa las aristas de las caras por extremos, conservando sus orientaciones."""
    aristas = {}
    for a, b, c in caras:
        for u, v in ((a, b), (b, c), (c, a)):
            aristas.setdefault(tuple(sorted((u, v))), []).append((u, v))
    return aristas
