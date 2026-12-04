"""Horóscopo chino de TautiAstra: animal + elemento según la fecha de nacimiento.

El año chino NO empieza el 1 de enero sino en el Año Nuevo Chino (luna nueva
entre el 21 de enero y el 20 de febrero). Si naciste antes de esa fecha, tu
animal es el del año anterior. Las fechas de 1900 a 2100 se calcularon con
efemérides (luna nueva en hora de China) y están en la tabla de abajo.
"""

from __future__ import annotations

from datetime import date

# Fecha (MMDD) del Año Nuevo Chino para cada año, desde 1900 hasta 2100.
_AÑO_NUEVO = "0131,0219,0208,0129,0216,0204,0125,0213,0202,0122,0210,0130,0218,0206,0126,0214,0204,0123,0211,0201,0220,0208,0128,0216,0205,0124,0213,0202,0123,0210,0130,0217,0206,0126,0214,0204,0124,0211,0131,0219,0208,0127,0215,0205,0125,0213,0202,0122,0210,0129,0217,0206,0127,0214,0203,0124,0212,0131,0218,0208,0128,0215,0205,0125,0213,0202,0121,0209,0130,0217,0206,0127,0215,0203,0123,0211,0131,0218,0207,0128,0216,0205,0125,0213,0202,0220,0209,0129,0217,0206,0127,0215,0204,0123,0210,0131,0219,0207,0128,0216,0205,0124,0212,0201,0122,0209,0129,0218,0207,0126,0214,0203,0123,0210,0131,0219,0208,0128,0216,0205,0125,0212,0201,0122,0210,0129,0217,0206,0126,0213,0203,0123,0211,0131,0219,0208,0128,0215,0204,0124,0212,0201,0122,0210,0130,0217,0206,0126,0214,0202,0123,0211,0201,0219,0208,0128,0215,0204,0124,0212,0202,0121,0209,0129,0217,0205,0126,0214,0203,0123,0211,0131,0219,0207,0127,0215,0205,0124,0212,0202,0122,0209,0129,0217,0206,0126,0214,0203,0124,0210,0130,0218,0207,0127,0215,0205,0125,0212,0201,0121,0209".split(",")

ANIMALES = ["Rata", "Buey", "Tigre", "Conejo", "Dragón", "Serpiente",
            "Caballo", "Cabra", "Mono", "Gallo", "Perro", "Cerdo"]
EMOJI = {"Rata": "🐀", "Buey": "🐂", "Tigre": "🐅", "Conejo": "🐇", "Dragón": "🐉", "Serpiente": "🐍",
         "Caballo": "🐎", "Cabra": "🐐", "Mono": "🐒", "Gallo": "🐓", "Perro": "🐕", "Cerdo": "🐖"}
ARCHIVO = {"Rata": "rata", "Buey": "buey", "Tigre": "tigre", "Conejo": "conejo", "Dragón": "dragon",
           "Serpiente": "serpiente", "Caballo": "caballo", "Cabra": "cabra", "Mono": "mono",
           "Gallo": "gallo", "Perro": "perro", "Cerdo": "cerdo"}
ELEMENTOS = ["Madera", "Fuego", "Tierra", "Metal", "Agua"]
EMOJI_ELEMENTO = {"Madera": "🌳", "Fuego": "🔥", "Tierra": "⛰️", "Metal": "⚙️", "Agua": "💧"}

LECTURA_ANIMAL = {
    "Rata": "Astuta, rápida y con olfato para las oportunidades. Encuentras el dato escondido antes que nadie "
            "y siempre tienes un plan B (y C) guardado.",
    "Buey": "Constante, paciente y confiable. No eres el más rápido del sprint, pero eres quien termina el "
            "proyecto cuando todos ya se rindieron.",
    "Tigre": "Valiente, intenso y con carisma de protagonista. Te lanzas a lo nuevo sin pedir permiso y "
             "contagias energía a todo el equipo.",
    "Conejo": "Diplomático, sensible y con buen gusto. Tienes el don de calmar cualquier reunión tensa y "
              "hacer que todo se vea bonito.",
    "Dragón": "Ambicioso, magnético y con suerte de serie. Llegas, brillas y la gente se pregunta de dónde "
              "sacas tanta seguridad.",
    "Serpiente": "Intuitiva, elegante y misteriosa. Piensas antes de hablar y cuando hablas, das en el clavo "
                 "con una precisión que asusta.",
    "Caballo": "Libre, alegre y siempre en movimiento. Te aburre la rutina, amas la aventura y tu energía "
               "es casi imposible de seguir.",
    "Cabra": "Creativa, tierna y con alma de artista. Necesitas un ambiente bonito y tranquilo para que salga "
             "lo mejor de ti, que es mucho.",
    "Mono": "Ingenioso, divertido y curioso. Resuelves problemas con trucos que nadie más vio y haces reír "
            "hasta en los lunes.",
    "Gallo": "Organizado, directo y perfeccionista. Tu agenda tiene colores, tus datos están limpios y dices "
             "las verdades sin anestesia.",
    "Perro": "Leal, honesto y protector. Eres la persona a la que todos llaman cuando algo sale mal, y nunca "
             "dejas tirado a nadie.",
    "Cerdo": "Generoso, gozón y de buen corazón. Sabes disfrutar la vida, compartes lo que tienes y la "
             "abundancia te persigue.",
}

LECTURA_ELEMENTO = {
    "Madera": "La Madera te da crecimiento y creatividad: te gusta construir cosas que duren.",
    "Fuego": "El Fuego te da pasión y liderazgo: cuando algo te importa, lo das todo.",
    "Tierra": "La Tierra te da estabilidad y sentido práctico: eres el polo a tierra del grupo.",
    "Metal": "El Metal te da determinación y estructura: lo que te propones, lo cumples.",
    "Agua": "El Agua te da intuición y adaptabilidad: fluyes y encuentras el camino donde otros ven muros.",
}

COMPATIBLES = {  # trígonos tradicionales del zodiaco chino
    "Rata": ("Dragón", "Mono"), "Buey": ("Serpiente", "Gallo"), "Tigre": ("Caballo", "Perro"),
    "Conejo": ("Cabra", "Cerdo"), "Dragón": ("Rata", "Mono"), "Serpiente": ("Buey", "Gallo"),
    "Caballo": ("Tigre", "Perro"), "Cabra": ("Conejo", "Cerdo"), "Mono": ("Rata", "Dragón"),
    "Gallo": ("Buey", "Serpiente"), "Perro": ("Tigre", "Caballo"), "Cerdo": ("Conejo", "Cabra"),
}


def año_nuevo_chino(anio: int) -> date | None:
    if 1900 <= anio <= 2100:
        mmdd = _AÑO_NUEVO[anio - 1900]
        return date(anio, int(mmdd[:2]), int(mmdd[2:]))
    return None


def año_chino(fecha: date) -> int:
    """Año chino al que pertenece una fecha (el anterior si es antes del Año Nuevo Chino)."""
    inicio = año_nuevo_chino(fecha.year) or date(fecha.year, 2, 4)
    return fecha.year - 1 if fecha < inicio else fecha.year


def signo_chino(fecha: date) -> dict:
    a = año_chino(fecha)
    animal = ANIMALES[(a - 4) % 12]
    elemento = ELEMENTOS[((a - 4) % 10) // 2]
    inicio, fin = año_nuevo_chino(a), año_nuevo_chino(a + 1)
    compa = COMPATIBLES[animal]
    return {
        "anio_chino": a,
        "animal": animal,
        "elemento": elemento,
        "emoji": EMOJI[animal],
        "emoji_elemento": EMOJI_ELEMENTO[elemento],
        "titulo": f"{animal} de {elemento}",
        "archivo": ARCHIVO[animal],
        "texto": LECTURA_ANIMAL[animal],
        "texto_elemento": LECTURA_ELEMENTO[elemento],
        "compatibles": f"{EMOJI[compa[0]]} {compa[0]} y {EMOJI[compa[1]]} {compa[1]}",
        "periodo": (inicio, fin),
        "antes_del_año_nuevo": a != fecha.year,
    }
