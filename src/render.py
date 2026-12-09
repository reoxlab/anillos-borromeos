"""Render vertical en VTK (v1.1.0, esqueleto maestro 45 s) y montaje con Montserrat y música CC BY 3.0."""

import argparse
from functools import lru_cache
import os
from pathlib import Path
import subprocess
from time import monotonic

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.styles import get_style_by_name

os.environ.setdefault("LP_NUM_THREADS", "3")
os.environ.setdefault("VTK_SMP_MAX_THREADS", "2")
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

from src.geometria import BASE, anillos, malla

ANCHO, ALTO = 1080, 1920
FPS, DURACION = 30, 45
TOTAL_FOTOGRAMAS = FPS * DURACION
DESPLAZAMIENTO_VERTICAL = 144
COLORES = [(1., .14, .09), (.14, .63, 1.), (.10, .72, .30)]

# Fronteras temporales del esqueleto maestro (en segundos).
T_GANCHO = 3.0
T_REFERENCIA = 10.0
T_CAMBIO = 20.0
T_NUCLEO = 24.0
T_CONTRASTE = 36.0
T_VEREDICTO = 42.0

# Paleta institucional Reox Lab.
VINO = (128, 0, 30)       # #80001E
DORADO = (204, 167, 87)   # #CCA757
MARFIL = (255, 246, 232)  # #FFF6E8
BLANCO = (255, 255, 255)  # #FFFFFF
GRIS = (181, 171, 179)    # #B5ABB3
PANEL_FONDO = (20, 18, 24, 228)
PASTILLA_FONDO = (32, 24, 28, 238)
BORDE_SUAVE = (84, 72, 78, 255)

# Rutas de recursos en SAL-9000 (con respaldo relativo al repositorio).
RAIZ_REPO = Path(__file__).resolve().parents[1]
RUTAS_MONTSERRAT = (
    Path("/home/rixuko/logisticarl-revision-v103/assets/fonts/Montserrat-Variable.ttf"),
    Path("/home/rixuko/logisticarl-revision-v103/assets/fonts/Montserrat-Regular.ttf"),
)
RUTAS_LOGO_V2 = (
    Path("/home/rixuko/logo-v2.png"),
    RAIZ_REPO / "assets" / "logo-v2.png",
)
FUENTE_MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
FUENTE_MONO_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")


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


@lru_cache(maxsize=64)
def cargar_fuente(tamano, peso="Bold", mono=False):
    """Carga y cachea Montserrat (o DejaVu Sans Mono para bloques de código)."""
    if mono:
        ruta = FUENTE_MONO_BOLD if peso == "Bold" else FUENTE_MONO
        return ImageFont.truetype(str(ruta), tamano)
    for ruta in RUTAS_MONTSERRAT:
        if ruta.is_file():
            fuente = ImageFont.truetype(str(ruta), tamano)
            try:
                fuente.set_variation_by_name(peso)
            except Exception:
                pass
            return fuente
    raise FileNotFoundError(f"No se encontró la tipografía Montserrat en {RUTAS_MONTSERRAT}")


@lru_cache(maxsize=4)
def cargar_logo_v2(tamano):
    """Carga el emblema gráfico logo v2 dorado y vuelve transparente el fondo oscuro."""
    from PIL import ImageEnhance, ImageFilter

    ruta = next((p for p in RUTAS_LOGO_V2 if p.is_file()), None)
    if ruta is None:
        raise FileNotFoundError(f"No se encontró logo-v2.png en {RUTAS_LOGO_V2}")
    imagen = Image.open(ruta).convert("RGB").crop((270, 260, 1340, 1340))
    if tamano <= 80:
        # Refuerza el trazado fino del circuito antes de reducir al tamaño de cabecera.
        imagen = imagen.filter(ImageFilter.MaxFilter(5))
    imagen = imagen.resize((tamano, tamano), Image.Resampling.LANCZOS)
    bruto = np.array(imagen)
    alfa = np.clip((bruto[:, :, 1].astype(np.float32) - 27.0) / 38.0, 0.0, 1.0)
    realzado = np.array(ImageEnhance.Brightness(imagen).enhance(1.20))
    rgba = np.dstack((realzado, (alfa * 255).astype(np.uint8)))
    return Image.fromarray(rgba, mode="RGBA")


@lru_cache(maxsize=1)
def extraer_codigo_nucleo():
    """Extrae 6 líneas reales de ``anillos`` en ``src/geometria.py`` con coloración sintáctica."""
    ruta = Path(__file__).resolve().parent / "geometria.py"
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    inicio = next(i for i, l in enumerate(lineas) if l.startswith("def anillos("))
    bloque = []
    en_docstring = False
    for linea in lineas[inicio + 1:]:
        if linea and not linea.startswith(" "):
            break
        limpia = linea.strip()
        if limpia.startswith('"""'):
            en_docstring = not (en_docstring or limpia.count('"""') >= 2)
            continue
        if en_docstring or not limpia:
            continue
        bloque.append(linea[4:] if linea.startswith("    ") else linea)
        if len(bloque) == 6:
            break
    estilo = get_style_by_name("monokai")
    filas = [[]]
    for token, valor in lex("\n".join(bloque), PythonLexer()):
        color = estilo.style_for_token(token)["color"]
        rgb = tuple(int(color[k:k+2], 16) for k in (0, 2, 4)) if color else MARFIL
        for idx, parte in enumerate(valor.split("\n")):
            if idx:
                filas.append([])
            if parte:
                filas[-1].append((parte, rgb))
    return filas[:-1] if filas and not filas[-1] else filas


def _texto(dibujo, xy, texto, tamano, color=MARFIL, peso="Bold", anchor="mm", mono=False):
    """Dibuja texto en Montserrat (o monoespaciada) con el anclaje indicado."""
    dibujo.text(xy, texto, font=cargar_fuente(tamano, peso=peso, mono=mono),
                fill=color, anchor=anchor)


def _dibujar_mu123(dibujo, cx, y, tamano, color=DORADO):
    """Dibuja «μ̄₁₂₃ = −1» en Montserrat con barra superior centrada sobre μ."""
    fuente = cargar_fuente(tamano, peso="Bold")
    texto = "μ₁₂₃ = −1"
    dibujo.text((cx, y), texto, font=fuente, fill=color, anchor="mm")
    bbox_tot = dibujo.textbbox((cx, y), texto, font=fuente, anchor="mm")
    bbox_mu = dibujo.textbbox((bbox_tot[0], y), "μ", font=fuente, anchor="lm")
    x0 = bbox_mu[0] + 4
    x1 = bbox_mu[2] - 2
    yb = bbox_mu[1] - max(5, tamano // 14)
    dibujo.line((x0, yb, x1, yb), fill=color, width=max(4, tamano // 12))


def _capa_cabecera():
    """Construye la capa fija RGBA (0–42 s): logo v2, REOX LAB y pastilla superior."""
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    dibujo = ImageDraw.Draw(capa, "RGBA")
    dibujo.rounded_rectangle((56, 48, 122, 114), radius=15,
                             fill=(36, 8, 18, 255), outline=DORADO + (255,), width=2)
    marca = cargar_logo_v2(54)
    capa.paste(marca, (62, 54), marca)
    _texto(dibujo, (138, 81), "REOX LAB", 35, DORADO + (255,), peso="Bold", anchor="lm")
    _texto(dibujo, (346, 82), "/  ANILLOS BORROMEOS", 21, GRIS + (255,), peso="Medium", anchor="lm")
    # Pastilla de herramienta bajo la cabecera (y = 132..184), nunca en la franja inferior.
    dibujo.rounded_rectangle((56, 132, 546, 184), radius=26,
                             fill=PASTILLA_FONDO, outline=DORADO + (255,), width=2)
    _texto(dibujo, (301, 158), "Geometría y render · Python + VTK", 22,
           MARFIL + (255,), peso="SemiBold", anchor="mm")
    return capa


def _tarjeta_inferior(dibujo, borde=BORDE_SUAVE):
    """Dibuja la tarjeta inferior de lectura respetando la zona segura y >= 1660."""
    dibujo.rounded_rectangle((60, 1412, 1020, 1624), radius=28,
                             fill=PANEL_FONDO, outline=borde, width=3)


def _capa_titulo(titulo, subtitulo=None, color_titulo=BLANCO):
    """Genera una capa RGBA con cabecera fija y título superior de escena."""
    capa = _capa_cabecera().copy()
    dibujo = ImageDraw.Draw(capa, "RGBA")
    if subtitulo is None:
        _texto(dibujo, (540, 266), titulo, 50, color_titulo + (255,), peso="Bold", anchor="mm")
    else:
        _texto(dibujo, (540, 252), titulo, 44, color_titulo + (255,), peso="Bold", anchor="mm")
        _texto(dibujo, (540, 310), subtitulo, 26, DORADO + (255,), peso="Medium", anchor="mm")
    return capa


def _capa_nucleo():
    """Precalcula la capa RGBA fija de núcleo técnico (20–24 s) con 6 líneas reales."""
    capa = _capa_titulo("Núcleo geométrico real", "Tres elipses congruentes a 120°")
    dibujo = ImageDraw.Draw(capa, "RGBA")
    dibujo.rounded_rectangle((36, 696, 1044, 1196), radius=28,
                             fill=(18, 17, 22, 236), outline=DORADO + (240,), width=3)
    dibujo.rounded_rectangle((36, 696, 1044, 760), radius=28, fill=(56, 22, 32, 245))
    dibujo.rectangle((36, 730, 1044, 760), fill=(56, 22, 32, 245))
    _texto(dibujo, (64, 728), "src/geometria.py  ·  anillos()", 22,
           DORADO + (255,), peso="Bold", anchor="lm", mono=True)

    mono = cargar_fuente(21, peso="Bold", mono=True)
    for i, fila in enumerate(extraer_codigo_nucleo()):
        y = 796 + i * 52
        x = 60.0
        for parte, rgb in fila:
            dibujo.text((x, y), parte, font=mono, fill=rgb + (255,), anchor="lm")
            x += mono.getlength(parte)

    dibujo.line((64, 1118, 1016, 1118), fill=BORDE_SUAVE, width=2)
    _texto(dibujo, (540, 1158), "Rotación de 120° alrededor de (1, 1, 1)", 24,
           DORADO + (255,), peso="SemiBold", anchor="mm")
    _texto(dibujo, (540, 1485), "Código completo en el repositorio", 25,
           GRIS + (255,), peso="Medium", anchor="mm")
    return capa


def _tarjeta_final():
    """Genera la tarjeta final única (42–45 s) en vino #80001E, dorado y blanco."""
    imagen = Image.new("RGB", (ANCHO, ALTO), VINO)
    dibujo = ImageDraw.Draw(imagen)
    dibujo.rounded_rectangle((52, 260, 1028, 1540), radius=46,
                             fill=VINO, outline=DORADO, width=4)
    marca = cargar_logo_v2(220)
    imagen.paste(marca, ((ANCHO - marca.width) // 2, 360), marca)
    _texto(dibujo, (540, 690), "¡Suscríbete!", 68, DORADO, peso="Bold", anchor="mm")
    _texto(dibujo, (540, 865), "Ciencia y tecnología", 62, BLANCO, peso="Bold", anchor="mm")
    _texto(dibujo, (540, 955), "sin humo", 68, BLANCO, peso="Bold", anchor="mm")
    _texto(dibujo, (540, 1185), "@reoxlab", 54, DORADO, peso="Bold", anchor="mm")
    return imagen


def placas():
    """Precalcula todas las capas RGBA/RGB del esqueleto maestro v1.1.0."""
    gancho = _capa_titulo("¿Qué pasa si quitas un anillo?")

    referencia = _capa_titulo("Tres anillos enlazados en conjunto",
                              "Cada anillo en un plano perpendicular")
    d_ref = ImageDraw.Draw(referencia, "RGBA")
    _tarjeta_inferior(d_ref, BORDE_SUAVE)
    _texto(d_ref, (540, 1468), "Enlace por pares = 0", 50, DORADO + (255,), peso="Bold", anchor="mm")
    _texto(d_ref, (540, 1534), "Ningún par está enlazado por sí solo", 26,
           MARFIL + (255,), peso="SemiBold", anchor="mm")
    _texto(d_ref, (540, 1582), "Integral de Gauss ≈ 0 en los tres pares", 22,
           GRIS + (255,), peso="Regular", anchor="mm")

    cambio = _capa_titulo("Sin la superficie de Seifert",
                          "Solo los tres anillos girando")
    d_cam = ImageDraw.Draw(cambio, "RGBA")
    _tarjeta_inferior(d_cam, BORDE_SUAVE)
    _texto(d_cam, (540, 1468), "Distancia mínima = 0,527385948", 42,
           DORADO + (255,), peso="Bold", anchor="mm")
    _texto(d_cam, (540, 1534), "Los tres pares de elipses sin auto-intersección", 25,
           MARFIL + (255,), peso="SemiBold", anchor="mm")
    _texto(d_cam, (540, 1582), "Congruentes por rotación de 120° alrededor de (1,1,1)", 21,
           GRIS + (255,), peso="Regular", anchor="mm")

    nucleo = _capa_nucleo()

    contraste = []
    for valor, sub, pie in (
        ("χ = −3", "Característica de Euler (V − E + F)", "género 1  ·  3 fronteras"),
        ("Género = 1", "Mínimo posible para anillos borromeos", "χ = −3  ·  3 fronteras"),
        ("3 fronteras", "Exactamente los tres anillos de colores", "χ = −3  ·  género 1"),
    ):
        capa = _capa_titulo("Superficie de Seifert real",
                            "Frontera exacta en los tres anillos")
        d_con = ImageDraw.Draw(capa, "RGBA")
        _tarjeta_inferior(d_con, DORADO + (255,))
        _texto(d_con, (540, 1468), valor, 56, DORADO + (255,), peso="Bold", anchor="mm")
        _texto(d_con, (540, 1534), sub, 26, MARFIL + (255,), peso="SemiBold", anchor="mm")
        _texto(d_con, (540, 1582), pie, 23, GRIS + (255,), peso="Medium", anchor="mm")
        contraste.append(capa)

    veredicto = _capa_titulo("Quita uno y los otros dos se liberan",
                             "Enlace brunniano · resultado medido")
    d_ver = ImageDraw.Draw(veredicto, "RGBA")
    _tarjeta_inferior(d_ver, DORADO + (255,))
    _dibujar_mu123(d_ver, 540, 1472, 58, color=DORADO + (255,))
    _texto(d_ver, (540, 1538), "Invariante triple de Milnor", 27,
           MARFIL + (255,), peso="SemiBold", anchor="mm")
    _texto(d_ver, (540, 1584), "Enlace por pares = 0  ·  χ = −3  ·  género 1", 22,
           GRIS + (255,), peso="Medium", anchor="mm")

    return {
        "gancho": gancho,
        "referencia": referencia,
        "cambio": cambio,
        "nucleo": nucleo,
        "contraste": contraste,
        "veredicto": veredicto,
        "cierre": _tarjeta_final(),
    }


def captura_rgb(ventana, captura):
    """Lee la ventana VTK con su filtro de captura y devuelve una imagen RGB.

    Se corrige el origen inferior de OpenGL y se desplaza el dibujo hacia
    arriba en píxeles para equilibrar cabecera y tarjetas inferiores.
    """
    ventana.Render()
    captura.Modified()
    captura.Update()
    matriz = vtk_to_numpy(captura.GetOutput().GetPointData().GetScalars())
    imagen = Image.fromarray(matriz.reshape(ALTO, ANCHO, 3)[::-1])
    return imagen.crop((0, DESPLAZAMIENTO_VERTICAL, ANCHO, ALTO+DESPLAZAMIENTO_VERTICAL))


def opacidad_lamina(t):
    """Devuelve la opacidad de la superficie de Seifert en el instante t (segundos)."""
    if t < T_REFERENCIA:
        return 1.0
    if t < T_NUCLEO:
        return 1.0 - paso(T_REFERENCIA, T_REFERENCIA + 1.4, t)
    return paso(T_NUCLEO, T_NUCLEO + 1.4, t)


def capa_en_instante(t, capas):
    """Selecciona la capa RGBA de superposición correspondiente al instante t."""
    if t < T_GANCHO:
        return capas["gancho"]
    if t < T_REFERENCIA:
        return capas["referencia"]
    if t < T_CAMBIO:
        return capas["cambio"]
    if t < T_NUCLEO:
        return capas["nucleo"]
    if t < T_CONTRASTE:
        idx = min(2, int((t - T_NUCLEO) // 4.0))
        return capas["contraste"][idx]
    return capas["veredicto"]


def fotograma(t, estudio, capas=None):
    """Devuelve una imagen RGB de la animación en el segundo t.

    estudio contiene la ventana, la cámara y los actores. capas contiene las
    placas de texto precalculadas que se componen según la fase del esqueleto.
    """
    if capas is None:
        capas = placas()
    if t >= T_VEREDICTO:
        return capas["cierre"].copy()

    ventana, captura, camara, lamina, _ = estudio
    angulo = 2*np.pi*t/30 + .13
    altura = 1.15 + .52*np.sin(angulo)
    direccion = (np.array([np.cos(angulo), np.sin(angulo), altura]) @ BASE)
    camara.SetPosition(*(12*direccion/np.linalg.norm(direccion)))
    camara.SetViewUp(*BASE[2])
    camara.SetFocalPoint(*(np.array([0, 0, -.32]) @ BASE))

    opacidad = opacidad_lamina(t)
    lamina.SetVisibility(opacidad > 0)
    lienzo = captura_rgb(ventana, captura)
    if 0 < opacidad < 1:
        lamina.VisibilityOff()
        lienzo = Image.blend(captura_rgb(ventana, captura), lienzo, opacidad)

    lienzo = Image.alpha_composite(lienzo.convert("RGBA"), capa_en_instante(t, capas))
    return lienzo.convert("RGB")


def video(salida, musica):
    """Renderiza 45 s exactos en salida MP4 y mezcla la pista de música sin renormalizar."""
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
        for i in range(TOTAL_FOTOGRAMAS):
            proceso.stdin.write(fotograma(i/FPS, estudio, capas).tobytes())
            if (i+1) % 60 == 0:
                print(f"{i+1}/{TOTAL_FOTOGRAMAS} fotogramas · {monotonic()-inicio:.1f} s", flush=True)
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
