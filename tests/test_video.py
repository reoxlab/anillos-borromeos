"""Valida las fases, el esqueleto maestro v1.1.0 y los flujos del vídeo terminado."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
import pytest

from src.render import (
    ALTO,
    ANCHO,
    DURACION,
    FPS,
    TOTAL_FOTOGRAMAS,
    VINO,
    capa_en_instante,
    escena,
    extraer_codigo_nucleo,
    fotograma,
    placas,
)

RUTA_VIDEO = Path("video/anillos-borromeos-v110-9x16.mp4")


@pytest.fixture(scope="module")
def estudio_render():
    """Prepara una sola escena VTK y sus capas para las pruebas directas de fotogramas."""
    return escena(), placas()


@pytest.fixture(scope="module")
def video_validado(tmp_path_factory):
    """Usa el MP4 v1.1.0 local o genera una copia temporal si todavía no existe."""
    ruta = Path(os.environ.get("BORROMEO_VIDEO", RUTA_VIDEO))
    if not ruta.is_file():
        ruta = tmp_path_factory.mktemp("video") / RUTA_VIDEO.name
        subprocess.run(["nice", "-n", "19", sys.executable, "-m", "src.render",
                        "--salida", str(ruta)], check=True)
    return ruta


def imagen(ruta, t):
    """Decodifica en RGB un fotograma del segundo t y devuelve la matriz completa."""
    imagen_rgb = subprocess.check_output([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t),
        "-i", str(ruta), "-frames:v", "1", "-threads", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    return np.frombuffer(imagen_rgb, dtype=np.uint8).reshape(ALTO, ANCHO, 3)


def test_duracion_y_formato(video_validado):
    """Verifica duración de 45,0 s, formato 1080×1920, 30 fps y pista de audio sin recorte."""
    datos = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(video_validado),
    ]))
    streams_video = [s for s in datos["streams"] if s["codec_type"] == "video"]
    streams_audio = [s for s in datos["streams"] if s["codec_type"] == "audio"]
    assert len(streams_video) == 1
    assert len(streams_audio) == 1
    video, audio = streams_video[0], streams_audio[0]
    assert video["codec_name"] == "h264"
    assert (video["width"], video["height"]) == (ANCHO, ALTO)
    assert video["avg_frame_rate"] == f"{FPS}/1"
    assert int(video["nb_frames"]) == TOTAL_FOTOGRAMAS == 1350
    assert float(datos["format"]["duration"]) == pytest.approx(DURACION, abs=1 / FPS)
    assert audio["codec_name"] == "aac"
    assert float(audio["duration"]) == pytest.approx(DURACION, abs=1 / FPS)

    vol = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(video_validado),
        "-af", "volumedetect", "-f", "null", "-",
    ], check=True, capture_output=True, text=True).stderr
    media = float(re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol).group(1))
    pico = float(re.search(r"max_volume:\s*([-\d.]+)\s*dB", vol).group(1))
    assert -22.0 <= media <= -16.0
    assert pico < 0.0


def test_primer_fotograma_en_movimiento(estudio_render, video_validado):
    """El fotograma 0 ya muestra los anillos y la lámina girando, no una portada estática."""
    estudio, capas = estudio_render
    f0 = np.asarray(fotograma(0.0, estudio, capas))
    f1 = np.asarray(fotograma(1.0 / FPS, estudio, capas))
    assert f0.shape == (ALTO, ANCHO, 3)
    # La pregunta en una línea es visible arriba y la simulación ya está en movimiento.
    assert (f0[220:315].max(axis=2) > 200).sum() > 2000
    assert np.any(f0[420:1420] != f1[420:1420])
    # Franja inferior libre de pastillas y créditos.
    assert (f0[1660:] <= 4).all()

    mp4_t0 = imagen(video_validado, 0.0)
    mp4_t1 = imagen(video_validado, 0.5)
    assert np.any(mp4_t0[420:1420] != mp4_t1[420:1420])


def test_cabecera_logo_v2_desde_fotograma_cero(estudio_render, video_validado):
    """Logo v2, REOX LAB y la pastilla superior están presentes desde t=0 hasta t=42 s."""
    estudio, capas = estudio_render
    for t in (0.0, 21.5, 39.0):
        arr = np.asarray(fotograma(t, estudio, capas))
        # Emblema gráfico logo v2 en cabecera (x=56..122, y=48..114).
        assert (arr[52:110, 60:118, 0] > 160).sum() > 150
        # Texto REOX LAB junto al emblema.
        assert (arr[55:110, 135:340].max(axis=2) > 180).sum() > 600
        # Pastilla «Geometría y render · Python + VTK» bajo la cabecera (y=132..184).
        assert (arr[132:186, 56:546].max(axis=2) > 180).sum() > 1200
        # Franja inferior libre.
        assert (arr[1660:] <= 4).all()

    foto_mp4 = imagen(video_validado, 0.0)
    assert (foto_mp4[52:110, 60:118, 0] > 150).sum() > 120
    assert (foto_mp4[132:186, 56:546].max(axis=2) > 170).sum() > 1000


def test_nucleo_tecnico_fijo_y_real(estudio_render, video_validado):
    """Entre 20 y 24 s hay un fragmento fijo de 1–6 líneas reales de src/geometria.py."""
    codigo_fuente = Path("src/geometria.py").read_text(encoding="utf-8")
    filas = extraer_codigo_nucleo()
    assert 1 <= len(filas) <= 6
    for fila in filas:
        linea = "".join(parte for parte, _ in fila)
        assert linea in codigo_fuente

    estudio, capas = estudio_render
    f_ini = np.asarray(fotograma(20.0, estudio, capas))
    f_fin = np.asarray(fotograma(23.5, estudio, capas))
    # La capa de núcleo técnico es idéntica durante 20–24 s mientras los anillos giran detrás.
    capa_ini = np.asarray(capa_en_instante(20.0, capas))
    capa_fin = np.asarray(capa_en_instante(23.5, capas))
    assert np.array_equal(capa_ini, capa_fin)
    centro_texto = (capa_ini[765:1110, 50:1030, 3] == 255) & (
        capa_ini[765:1110, 50:1030, :3].max(axis=2) > 170
    )
    assert centro_texto.sum() > 1500
    assert np.array_equal(f_ini[765:1110, 50:1030][centro_texto],
                          f_fin[765:1110, 50:1030][centro_texto])
    assert np.any(f_ini[420:690] != f_fin[420:690])

    mp4_21 = imagen(video_validado, 21.0)
    mp4_23 = imagen(video_validado, 23.0)
    assert (mp4_21[765:1110, 50:1030].max(axis=2) > 180).sum() > 2500
    assert np.any(mp4_21[420:690] != mp4_23[420:690])


@pytest.mark.parametrize("t,con_lamina", [(1.5, True), (6.0, True), (16.0, False), (27.0, True), (39.0, True)])
def test_fotogramas(video_validado, t, con_lamina):
    """Comprueba tubos rojo/azul/verde, lámina plateada según fase y zona segura libre."""
    foto = imagen(video_validado, t)
    assert (foto[1660:] <= 12).all()
    assert (foto[220:330].max(axis=2) > 190).sum() > 2000
    muestra = foto[420:1400].astype(np.int16)
    r, g, b = muestra.transpose(2, 0, 1)
    cantidades = {
        "rojo": ((r > 95) & (r > g + 35) & (r > b + 35)).sum(),
        "azul": ((b > 95) & (b > r + 35) & (g > r + 24)).sum(),
        "verde": ((g > 95) & (g > r + 35) & (g > b + 35)).sum(),
    }
    gris = ((muestra.min(axis=2) > 48) & (np.ptp(muestra, axis=2) < 38)).sum()
    assert all(pixeles > 400 for pixeles in cantidades.values()), cantidades
    assert (gris > 12_000) if con_lamina else (gris < 4000)


def test_tarjeta_final_ultimos_3_segundos(estudio_render, video_validado):
    """La tarjeta vino #80001E aparece únicamente en los últimos 3,0 s (42–45 s)."""
    estudio, capas = estudio_render
    antes = fotograma(42.0 - 1.0 / FPS, estudio, capas)
    inicio = fotograma(42.0, estudio, capas)
    fin = fotograma((TOTAL_FOTOGRAMAS - 1) / FPS, estudio, capas)
    assert antes.getpixel((10, 10)) != VINO
    assert inicio.getpixel((10, 10)) == VINO
    assert fin.getpixel((10, 10)) == VINO

    mp4_antes = imagen(video_validado, 41.5)
    mp4_final = imagen(video_validado, 43.5)
    assert tuple(int(c) for c in mp4_antes[10, 10]) != VINO
    fondo = mp4_final[10, 10].astype(np.int16)
    assert abs(int(fondo[0]) - VINO[0]) <= 8
    assert int(fondo[1]) <= 8
    assert abs(int(fondo[2]) - VINO[2]) <= 8
    # Contenido dorado/blanco visible dentro de la tarjeta vino.
    assert (mp4_final[350:1250].max(axis=2) > 200).sum() > 5000


def test_video_sin_fotogramas_negros(video_validado):
    """Decodifica todo el flujo y comprueba que cada cuadro tiene píxeles visibles."""
    resultado = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(video_validado),
        "-an", "-vf", "blackframe=amount=100:threshold=24", "-f", "null", "-",
    ], check=True, capture_output=True, text=True)
    assert "pblack:" not in resultado.stderr
