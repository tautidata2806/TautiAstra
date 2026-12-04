"""Tarjeta vertical (1080x1920) para compartir la carta en historias de Instagram."""

from __future__ import annotations

import io
import random
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import interpretaciones as I

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
FUENTE = ASSETS / "fuentes" / "DejaVuSans.ttf"
FUENTE_B = ASSETS / "fuentes" / "DejaVuSans-Bold.ttf"

ANCHO, ALTO = 1080, 1920
LILA, AZUL, BLANCO = (196, 181, 253), (56, 189, 248), (255, 255, 255)


def _f(tam: int, negrita: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FUENTE_B if negrita else FUENTE), tam)


def _fondo(semilla: str) -> Image.Image:
    arriba, abajo = (26, 8, 66), (6, 22, 58)
    grad = Image.new("RGB", (1, ALTO))
    for y in range(ALTO):
        t = y / (ALTO - 1)
        grad.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(arriba, abajo)))
    im = grad.resize((ANCHO, ALTO)).convert("RGBA")

    brillo = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(brillo)
    d.ellipse((-300, -250, 700, 650), fill=(139, 44, 245, 90))
    d.ellipse((500, 1350, 1450, 2250), fill=(14, 165, 233, 70))
    im.alpha_composite(brillo.filter(ImageFilter.GaussianBlur(160)))

    rng = random.Random(semilla)
    estrellas = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, r = rng.randrange(ANCHO), rng.randrange(ALTO), rng.choice([1, 1, 1, 2, 2, 3])
        color = rng.choice([(255, 255, 255), (233, 213, 255), (186, 230, 253)])
        estrellas.ellipse((x - r, y - r, x + r, y + r), fill=color + (rng.randrange(110, 255),))
    return im


def _centrado(d: ImageDraw.ImageDraw, y: int, texto: str, fuente, color) -> int:
    ancho = d.textlength(texto, font=fuente)
    d.text(((ANCHO - ancho) / 2, y), texto, font=fuente, fill=color)
    return y + fuente.size


def _caja(im: Image.Image, y: int, alto: int) -> None:
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle((90, y, ANCHO - 90, y + alto), radius=36, fill=(29, 14, 69, 215),
                        outline=(124, 77, 230, 255), width=3)
    im.alpha_composite(capa)


def generar_tarjeta(nombre: str, trio: dict, chino: dict | None = None, url_app: str = "") -> bytes:
    """trio = {"sol": "Leo", "luna": "Pis", "ascendente": "Sco"} con las claves de Kerykeion."""
    im = _fondo(nombre + "".join(trio.values()))
    d = ImageDraw.Draw(im)

    logo = Image.open(ASSETS / "logo_horizontal.png").convert("RGBA")
    logo = logo.resize((420, int(logo.height * 420 / logo.width)))
    im.alpha_composite(logo, ((ANCHO - logo.width) // 2, 220))

    y = 400
    y = _centrado(d, y, "La carta astral de", _f(40), LILA) + 14
    tam = 84
    while d.textlength(nombre, font=_f(tam, True)) > ANCHO - 180 and tam > 44:
        tam -= 4
    y = _centrado(d, y, nombre, _f(tam, True), BLANCO) + 40

    filas = [("sol", "☉  SOL · tu esencia"), ("luna", "☽  LUNA · tus emociones"),
             ("ascendente", "↑  ASCENDENTE · cómo te ven")]
    for clave, etiqueta in filas:
        signo = trio[clave]
        _caja(im, y, 172)
        d.text((150, y + 24), I.emoji_signo(signo), font=_f(110, True), fill=(192, 132, 252))
        d.text((320, y + 30), etiqueta, font=_f(30, True), fill=AZUL)
        d.text((320, y + 74), I.nombre_signo(signo), font=_f(70, True), fill=BLANCO)
        y += 190

    if chino:
        _caja(im, y, 172)
        ruta = ASSETS / "chino" / f"{chino['archivo']}.png"
        if ruta.exists():
            emo = Image.open(ruta).convert("RGBA")
            esc = 120 / max(emo.size)
            emo = emo.resize((int(emo.width * esc), int(emo.height * esc)))
            im.alpha_composite(emo, (150 + (120 - emo.width) // 2, y + 26 + (120 - emo.height) // 2))
        d.text((320, y + 30), "HORÓSCOPO CHINO", font=_f(30, True), fill=AZUL)
        tit = chino["titulo"]
        tam = 62
        while d.textlength(tit, font=_f(tam, True)) > ANCHO - 90 - 320 - 30 and tam > 36:
            tam -= 4
        d.text((320, y + 74 + (62 - tam) // 2), tit, font=_f(tam, True), fill=BLANCO)
        y += 190

    frase = f"Vivo {I.ESTILO_SIGNO.get(trio['sol'], 'a mi manera')}".rstrip('.') + '.'
    y += 10
    for linea in textwrap.wrap(f"“{frase}”", width=34):
        y = _centrado(d, y, linea, _f(42), (237, 233, 254)) + 12

    pie = 1570
    _centrado(d, pie, "Calcula la tuya en TautiAstra ✦", _f(40, True), BLANCO)
    if url_app:
        corta = url_app.replace("https://", "").replace("http://", "").rstrip("/")
        tam = 30
        while d.textlength(corta, font=_f(tam)) > ANCHO - 120 and tam > 18:
            tam -= 2
        _centrado(d, pie + 58, corta, _f(tam), LILA)
    _centrado(d, pie + 110, "Datos aceitosos para gente aceitosa · TautiData", _f(28), (139, 127, 184))

    salida = io.BytesIO()
    im.convert("RGB").save(salida, format="PNG", optimize=True)
    return salida.getvalue()
