"""Valida las fases y los flujos del vídeo terminado."""

import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from src.render import ALTO, ANCHO, DURACION, FPS

RUTA_VIDEO = Path("video/anillos-borromeos-v010-9x16.mp4")


@pytest.fixture(scope="module")
def video_validado(tmp_path_factory):
    """Usa el MP4 local o genera una copia temporal si todavía no existe."""
    ruta = Path(os.environ.get("BORROMEO_VIDEO", RUTA_VIDEO))
    if not ruta.is_file():
        ruta = tmp_path_factory.mktemp("video")/RUTA_VIDEO.name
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
    """Verifica duración, formato vertical, cadencia, conteo de cuadros y pista de audio."""
    datos = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(video_validado),
    ]))
    video, audio = datos["streams"]
    assert video["codec_type"] == "video"
    assert (video["width"], video["height"]) == (ANCHO, ALTO)
    assert video["avg_frame_rate"] == f"{FPS}/1"
    assert int(video["nb_frames"]) == FPS*DURACION
    assert float(datos["format"]["duration"]) == pytest.approx(DURACION, abs=1/FPS)
    assert audio["codec_type"] == "audio"
    assert float(audio["duration"]) == pytest.approx(DURACION, abs=1/FPS)


@pytest.mark.parametrize("t,con_lamina", [(2, True), (8, True), (16, False), (27, True), (36, True)])
def test_fotogramas(video_validado, t, con_lamina):
    """Busca tubos rojos, azules y dorados y verifica el área plateada en la fase correspondiente."""
    foto = imagen(video_validado, t)
    assert (foto[:120] <= 3).all()
    assert (foto[220:380].max(axis=2) > 200).sum() > 3000
    muestra = foto[430:1330].astype(np.int16)
    r, g, b = muestra.transpose(2, 0, 1)
    cantidades = {
        "rojo": ((r > 95) & (r > g+35) & (r > b+35)).sum(),
        "azul": ((b > 95) & (b > r+35) & (g > r+24)).sum(),
        "dorado": ((r > 100) & (g > 80) & (g > b+40) & (r > b+55)).sum(),
    }
    gris = ((muestra.min(axis=2) > 48) & (np.ptp(muestra, axis=2) < 38)).sum()
    assert all(pixeles > 400 for pixeles in cantidades.values()), cantidades
    if t >= 12:
        subtitulo = foto[1450:1570]
        assert (subtitulo.max(axis=2) > 200).sum() > 2000
        assert (np.ptp(subtitulo, axis=2) > 55).sum() < 5
    assert (gris > 12_000) if con_lamina else (gris < 4000)


def test_tarjeta_final(video_validado):
    """Comprueba el cierre iluminado sobre negro y la ausencia de tubos en esta fase."""
    foto = imagen(video_validado, 43)
    assert (foto[720:1100].max(axis=2) > 200).sum() > 3000
    assert np.ptp(foto, axis=2).max() <= 3


def test_video_sin_fotogramas_negros(video_validado):
    """Decodifica todo el flujo y comprueba que cada cuadro tiene píxeles visibles."""
    resultado = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(video_validado),
        "-an", "-vf", "blackframe=amount=100:threshold=24", "-f", "null", "-",
    ], check=True, capture_output=True, text=True)
    assert "pblack:" not in resultado.stderr
