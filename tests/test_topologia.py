"""Comprueba enlace, congruencia y topología de la lámina de Seifert."""

from collections import defaultdict
from itertools import combinations

import numpy as np
import pytest
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from vtk import vtkTriangle

from src.geometria import A, B, BASE, anillos, cruces, determinante, malla, suavizado_orientado
from src.topologia import aristas_orientadas, distancia_minima, gauss, milnor_discos, milnor_trenza

TOL_FRONTERA = 1e-12


@pytest.fixture(scope="module")
def superficie():
    """Genera una sola malla para las pruebas y devuelve curvas, vértices, caras y aristas."""
    curvas = anillos()
    v, f = malla(curvas)
    return curvas, v, f, aristas_orientadas(f)


def conexo(grafo):
    """Indica si todos los vértices del grafo de adyacencia son alcanzables."""
    pendientes = [next(iter(grafo))]
    vistos = set(pendientes)
    while pendientes:
        actual = pendientes.pop()
        nuevos = grafo[actual] - vistos
        vistos.update(nuevos)
        pendientes.extend(nuevos)
    return len(vistos) == len(grafo)


def test_sin_auto_interseccion():
    """Comprueba convexidad estricta de cada polígono y separación del enlace."""
    curvas = anillos()
    for i, curva in enumerate(curvas):
        local = np.roll(curva, -i, axis=1)
        lados = np.roll(local[:, :2], -1, axis=0)-local[:, :2]
        # Cada lado debe soportar al polígono completo por su lado izquierdo.
        orientacion = determinante(lados[:, None, :], local[None, :, :2]-local[:, None, :2])
        apartados = ~np.eye(len(curva), dtype=bool)
        apartados[np.arange(len(curva)), (np.arange(len(curva))+1) % len(curva)] = False
        assert (orientacion[apartados] > 0).all()
        assert np.ptp(local[:, 2]) == 0
    # Cada punto de una elipse dista a lo sumo A π/n de su muestra
    # angular más cercana. Se resta el error de ambas curvas.
    margen = 2*max(A, B)*np.pi/curvas.shape[1]
    cotas = [cdist(a, b).min() - margen for a, b in combinations(curvas, 2)]
    assert min(cotas) > 0
    distancia = distancia_minima()
    print(f"Distancia mínima común = {distancia:.12g}, cota inferior = {min(cotas):.12g}")
    assert distancia > 0


@pytest.mark.parametrize("i,j", list(combinations(range(3), 2)))
def test_enlace_por_pares(i, j):
    """Contrasta el enlace de Gauss con el entero certificado por el diagrama."""
    a, b = anillos(1024), anillos(512)
    valor = gauss(a[i], a[j])
    signos = []
    for cruce in cruces(anillos()):
        u, v = cruce.componentes
        if {u, v} != {i, j}:
            continue
        # Los índices del cruce corresponden al muestreo de detección.
        curvas = anillos() @ BASE.T
        k, l = map(int, cruce.indices)
        tangente_u = curvas[u, (k+1) % curvas.shape[1], :2]-curvas[u, k, :2]
        tangente_v = curvas[v, (l+1) % curvas.shape[1], :2]-curvas[v, l, :2]
        signos.append(np.sign(determinante(tangente_u, tangente_v) *
                              (cruce.alturas[0]-cruce.alturas[1])))
    assert len(signos) == 2
    referencia = sum(signos)/2
    print(f"lk({i+1},{j+1}) = {valor:.12g}")
    assert referencia == 0
    assert abs(valor) < .05
    assert abs(valor-referencia) < .02
    assert abs(valor-gauss(b[i], b[j])) < .02


def test_enlace_triple():
    """Contrasta el conteo geométrico firmado con el cálculo independiente en la trenza."""
    valor, palabras, triple = milnor_discos()
    trenza, palabra = milnor_trenza()
    print(f"μ123 = {valor}, perforaciones = {palabras}, triple = {triple}")
    print(f"μ123 de la trenza = {trenza}, longitud = {palabra}")
    assert all(len(w) == 2 and w[0][0] == w[1][0] and w[0][1] == -w[1][1] for w in palabras)
    assert valor == trenza and abs(valor) == 1


def test_frontera_superficie(superficie):
    """Valida frontera exacta, orientabilidad y enlaces de vértices de una 2-variedad."""
    curvas, v, caras, aristas = superficie
    assert all(len(inc) == 1 or (len(inc) == 2 and inc[0] == inc[1][::-1])
               for inc in aristas.values())
    abiertas = {a for a, inc in aristas.items() if len(inc) == 1}
    n = curvas.shape[1]
    previstas = {tuple(sorted((j*n+k, j*n+(k+1) % n)))
                 for j in range(3) for k in range(n)}
    assert abiertas == previstas
    # Con la misma conectividad, la cota de Hausdorff entre segmentos es la
    # desviación máxima entre los extremos, por interpolación lineal.
    distancia = np.linalg.norm(v[:3*n]-curvas.reshape(-1, 3), axis=1).max()
    print(f"Cota de Hausdorff = {distancia:.3g}")
    assert distancia < TOL_FRONTERA

    estrellas = [defaultdict(set) for _ in v]
    adyacencias = defaultdict(set)
    for a, b, c in caras:
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            estrellas[i][j].add(k)
            estrellas[i][k].add(j)
            adyacencias[i].update((j, k))
    assert conexo(adyacencias)
    for i, estrella in enumerate(estrellas):
        grados = [len(adyacentes) for adyacentes in estrella.values()]
        assert conexo(estrella)
        assert set(grados) <= {1, 2}
        assert grados.count(1) == (2 if i < 3*n else 0)


def test_superficie_sin_cruces(superficie):
    """Busca contactos entre triángulos sin vértices comunes con cajas y prueba VTK."""
    _, v, f, _ = superficie
    t = v[f]
    assert np.min(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1)) > 0
    inferior, superior = t.min(axis=1), t.max(axis=1)
    centro = (inferior+superior)/2
    radio = np.linalg.norm(superior-centro, axis=1)
    arbol = cKDTree(centro)
    for i, candidatos in enumerate(arbol.query_ball_point(centro, radio+radio.max())):
        j = np.asarray(candidatos)
        j = j[(j > i) & (superior[i] >= inferior[j]).all(axis=1)
              & (superior[j] >= inferior[i]).all(axis=1)]
        j = j[~(f[i, :, None] == f[j, None, :]).any(axis=(1, 2))]
        for k in j:
            assert not vtkTriangle.TrianglesIntersect(*t[i], *t[k]), (i, k)


def test_euler(superficie):
    """Comprueba los conteos del algoritmo de Seifert y el género con tres fronteras."""
    curvas, v, f, aristas = superficie
    ciclos, bandas = suavizado_orientado(curvas)
    chi = len(v)-len(aristas)+len(f)
    print(f"V = {len(v)}, E = {len(aristas)}, F = {len(f)}, χ = {chi}")
    assert (len(ciclos), len(bandas)) == (3, 6)
    assert chi == -3
    assert (2-3-chi)//2 == 1


def test_congruencia():
    """Aplica la matriz de Rodrigues a cada anillo y contrasta sus muestras correspondientes."""
    eje = np.ones(3)/np.sqrt(3)
    identidad = np.eye(3)
    angulo = 2*np.pi/3
    curvas = anillos()
    rotacion = (identidad*np.cos(angulo) + np.outer(eje, eje)*(1-np.cos(angulo))
                + np.cross(eje, identidad).T*np.sin(angulo))
    np.testing.assert_allclose(curvas @ rotacion.T, np.roll(curvas, -1, axis=0), atol=1e-12, rtol=0)
