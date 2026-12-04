"""Render vertical en VTK y montaje con tipografía, música y créditos."""

import argparse
import os
from pathlib import Path
import subprocess
from time import monotonic

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

os.environ.setdefault("LP_NUM_THREADS", "3")
os.environ.setdefault("VTK_SMP_MAX_THREADS", "2")
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

from src.geometria import BASE, anillos, malla

ANCHO, ALTO = 1080, 1920
FPS, DURACION = 30, 45
DESPLAZAMIENTO_VERTICAL = 144
COLORES = [(1., .14, .09), (.14, .63, 1.), (.10, .72, .30)]
SERIF = "/usr/share/fonts/opentype/urw-base35/P052-Roman.otf"
SANS = "/usr/share/fonts/truetype/lato/Lato-Medium.ttf"


def polidatos(vertices, celdas, cerradas=False):
    """Convierte vértices y celdas de ancho fijo en un objeto vtkPolyData.

    Con cerradas=True, cada celda es una polilínea y sus índices incluyen el
    vértice de cierre. En los otros casos, cada celda corresponde a una cara.
    """
    puntos = vtk.vtkPoints()
    puntos.SetData(numpy_to_vtk(np.ascontiguousarray(vertices), deep=True))
    ancho = celdas.shape[1]
    indices = vtk.vtkCellArray()
    indices.SetData(numpy_to_vtkIdTypeArray(np.arange(0, (len(celdas)+1)*ancho, ancho), deep=True),
                    numpy_to_vtkIdTypeArray(celdas.ravel(), deep=True))
    datos = vtk.vtkPolyData()
    datos.SetPoints(puntos)
    if cerradas:
        datos.SetLines(indices)
    else:
        datos.SetPolys(indices)
    return datos


def actor(conexion, color, lamina=False):
    """Devuelve un actor Phong para la conexión VTK y el color RGB indicado.

    Se selecciona un material con brillo más intenso cuando lamina es True.
    Los colores se expresan en el intervalo [0, 1].
    """
    enlace = vtk.vtkPolyDataMapper()
    enlace.SetInputConnection(conexion)
    objeto = vtk.vtkActor()
    objeto.SetMapper(enlace)
    material = objeto.GetProperty()
    material.SetColor(color)
    material.SetAmbient(.14 if lamina else .27)
    material.SetDiffuse(.33 if lamina else .71)
    material.SetSpecular(1 if lamina else .66)
    material.SetSpecularPower(70 if lamina else 45)
    material.SetInterpolationToPhong()
    return objeto


def escena():
    """Prepara la escena negra, los tubos, la lámina, la cámara y la captura RGB."""
    vista = vtk.vtkRenderer()
    vista.SetBackground(0, 0, 0)
    vista.AutomaticLightCreationOff()
    ventana = vtk.vtkRenderWindow()
    ventana.SetOffScreenRendering(1)
    ventana.SetSize(ANCHO, ALTO)
    ventana.SetMultiSamples(4)
    ventana.AddRenderer(vista)
    r = anillos()
    v, f = malla(r)
    normales = vtk.vtkPolyDataNormals()
    normales.SetInputData(polidatos(v, f))
    normales.SplittingOff()
    lamina = actor(normales.GetOutputPort(), (.82, .86, .93), lamina=True)
    vista.AddActor(lamina)
    tubos = []
    for curva, color in zip(r, COLORES):
        datos = polidatos(curva, np.r_[np.arange(len(curva)), 0][None, :], cerradas=True)
        tubo = vtk.vtkTubeFilter()
        tubo.SetInputData(datos)
        tubo.SetRadius(.058)
        tubo.SetNumberOfSides(20)
        objeto = actor(tubo.GetOutputPort(), color)
        vista.AddActor(objeto)
        tubos.append(objeto)
    for posicion, color, intensidad in [
        ((-.5, .9, 1), (1., .97, .91), 1.3),
        ((.85, -.35, .7), (.81, .89, 1.), .84),
        ((.65, .6, -.8), (.9, .94, 1.), .52),
        ((-.85, -.8, .38), (1., 1., 1.), .47),
    ]:
        luz = vtk.vtkLight()
        luz.SetLightTypeToCameraLight()
        luz.SetPosition(*posicion)
        luz.SetFocalPoint(0, 0, 0)
        luz.SetColor(*color)
        luz.SetIntensity(intensidad)
        vista.AddLight(luz)
    camara = vista.GetActiveCamera()
    camara.ParallelProjectionOn()
    camara.SetParallelScale(5.95)
    camara.SetClippingRange(3, 26)
    captura = vtk.vtkWindowToImageFilter()
    captura.SetInput(ventana)
    captura.ReadFrontBufferOff()
    captura.ShouldRerenderOff()
    return ventana, captura, camara, lamina, tubos


def paso(a, b, t):
    """Interpola de 0 a 1 entre a y b en segundos, con extremos de pendiente cero."""
    x = min(1., max(0., (t-a)/(b-a)))
    return x*x*(3-2*x)


def rotulo(lienzo, texto, fuente, tamano, x, y, luminosidad=1.):
    """Dibuja texto centrado en (x, y) sobre el lienzo y devuelve None.

    La ruta fuente identifica la tipografía, tamano se mide en píxeles y
    luminosidad fija el nivel de gris dentro de [0, 1].
    """
    tipo = ImageFont.truetype(fuente, tamano)
    ImageDraw.Draw(lienzo).multiline_text((x, y), texto, font=tipo,
        fill=(round(255*luminosidad),)*3, anchor="mm", align="center", spacing=14)


def placas():
    """Precalcula las capas de texto y devuelve imágenes RGB del tamaño final."""
    base = Image.new("RGB", (ANCHO, ALTO))
    rotulo(base, "Superficie de Borromeo", SERIF, 78, 540, 305)
    rotulo(base, "Geometría y render · Python + VTK", SANS, 28, 540, 1630, .70)
    fase_b, fase_c = base.copy(), base.copy()
    rotulo(fase_b, "Tres anillos enlazados…\npero de dos en dos, no lo están",
           SANS, 45, 540, 1510)
    rotulo(fase_c, "Quita uno y los otros dos se liberan", SANS, 44, 540, 1510)
    cierre = Image.new("RGB", (ANCHO, ALTO))
    rotulo(cierre, "@reoxlab", SERIF, 111, 540, 815)
    rotulo(cierre, "Ciencia y tecnología sin humo", SANS, 43, 540, 939)
    rotulo(cierre, "Suscríbete", SANS, 32, 540, 1041, .80)
    rotulo(cierre, "Música · Heroic Age, Kevin MacLeod · CC BY 3.0", SANS, 26, 540, 1460, .72)
    return base, fase_b, fase_c, cierre


def captura_rgb(ventana, captura):
    """Lee la ventana VTK con su filtro de captura y devuelve una imagen RGB.

    Se corrige el origen inferior de OpenGL y se desplaza el dibujo hacia
    arriba en píxeles para reservar espacio para el subtítulo.
    """
    ventana.Render()
    captura.Modified()
    captura.Update()
    matriz = vtk_to_numpy(captura.GetOutput().GetPointData().GetScalars())
    imagen = Image.fromarray(matriz.reshape(ALTO, ANCHO, 3)[::-1])
    return imagen.crop((0, DESPLAZAMIENTO_VERTICAL, ANCHO, ALTO+DESPLAZAMIENTO_VERTICAL))


def fotograma(t, estudio, capas):
    """Devuelve una imagen RGB de la animación en el segundo t.

    estudio contiene la ventana, la cámara y los actores. capas contiene las
    placas de texto precalculadas que se componen según la fase.
    """
    ventana, captura, camara, lamina, _ = estudio
    base, fase_b, fase_c, cierre = capas
    if t >= 39.2:
        return cierre

    angulo = 2*np.pi*t/30 + .13
    altura = 1.15 + .52*np.sin(angulo)
    direccion = (np.array([np.cos(angulo), np.sin(angulo), altura]) @ BASE)
    camara.SetPosition(*(12*direccion/np.linalg.norm(direccion)))
    camara.SetViewUp(*BASE[2])
    camara.SetFocalPoint(*(np.array([0, 0, -.32]) @ BASE))
    opacidad = 1 - paso(11.8, 13.2, t) + paso(19.4, 21.0, t)
    lamina.SetVisibility(opacidad > 0)
    lienzo = captura_rgb(ventana, captura)
    if 0 < opacidad < 1:
        lamina.VisibilityOff()
        lienzo = Image.blend(captura_rgb(ventana, captura), lienzo, opacidad)
    placa = fase_b if 12 <= t < 20 else fase_c if 20 <= t < 38 else base
    lienzo = ImageChops.lighter(lienzo, placa)
    fundido = paso(38, 39.2, t)
    return Image.blend(lienzo, cierre, fundido) if fundido else lienzo


def video(salida, musica):
    """Renderiza 45 s en salida MP4 y mezcla el archivo de música indicado."""
    salida.parent.mkdir(parents=True, exist_ok=True)
    temporal = salida.with_suffix(".tmp.mp4")
    estudio, capas = escena(), placas()
    comando = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
               "-r", str(FPS), "-i", "-", "-i", str(musica),
               "-map", "0:v", "-map", "1:a", "-af",
               "volume=0.74,afade=t=in:d=1.6,afade=t=out:st=42:d=3",
               "-filter_threads", "2", "-threads:v", "3", "-c:v", "libx264",
               "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-t", str(DURACION),
               "-movflags", "+faststart", str(temporal)]
    inicio = monotonic()
    with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
        for i in range(DURACION*FPS):
            proceso.stdin.write(fotograma(i/FPS, estudio, capas).tobytes())
            if (i+1) % 60 == 0:
                print(f"{i+1}/{DURACION*FPS} fotogramas · {monotonic()-inicio:.1f} s", flush=True)
        proceso.stdin.close()
        if proceso.wait():
            raise RuntimeError("FFmpeg no pudo completar el montaje")
    temporal.replace(salida)


def principal():
    """Lee argumentos de la terminal y genera el vídeo o una muestra PNG."""
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--salida", type=Path, required=True)
    argumentos.add_argument("--musica", type=Path, default=Path("assets/heroic-age.mp3"))
    argumentos.add_argument("--muestra", type=float)
    config = argumentos.parse_args()
    if config.muestra is None:
        video(config.salida, config.musica)
    else:
        config.salida.parent.mkdir(parents=True, exist_ok=True)
        fotograma(config.muestra, escena(), placas()).save(config.salida)


if __name__ == "__main__":
    principal()
