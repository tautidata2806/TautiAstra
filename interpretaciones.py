"""Textos de interpretación de TautiAstra (en español, con sabor aceitoso).

Todo el contenido de lectura vive aquí para que puedas editarlo sin tocar
la lógica de la app. Las claves de signo son las que usa Kerykeion
("Ari", "Tau", ...).
"""

SIGNOS = {
    "Ari": {"nombre": "Aries", "emoji": "♈", "elemento": "Fuego", "modalidad": "Cardinal", "regente": "Marte"},
    "Tau": {"nombre": "Tauro", "emoji": "♉", "elemento": "Tierra", "modalidad": "Fija", "regente": "Venus"},
    "Gem": {"nombre": "Géminis", "emoji": "♊", "elemento": "Aire", "modalidad": "Mutable", "regente": "Mercurio"},
    "Can": {"nombre": "Cáncer", "emoji": "♋", "elemento": "Agua", "modalidad": "Cardinal", "regente": "Luna"},
    "Leo": {"nombre": "Leo", "emoji": "♌", "elemento": "Fuego", "modalidad": "Fija", "regente": "Sol"},
    "Vir": {"nombre": "Virgo", "emoji": "♍", "elemento": "Tierra", "modalidad": "Mutable", "regente": "Mercurio"},
    "Lib": {"nombre": "Libra", "emoji": "♎", "elemento": "Aire", "modalidad": "Cardinal", "regente": "Venus"},
    "Sco": {"nombre": "Escorpio", "emoji": "♏", "elemento": "Agua", "modalidad": "Fija", "regente": "Plutón"},
    "Sag": {"nombre": "Sagitario", "emoji": "♐", "elemento": "Fuego", "modalidad": "Mutable", "regente": "Júpiter"},
    "Cap": {"nombre": "Capricornio", "emoji": "♑", "elemento": "Tierra", "modalidad": "Cardinal", "regente": "Saturno"},
    "Aqu": {"nombre": "Acuario", "emoji": "♒", "elemento": "Aire", "modalidad": "Fija", "regente": "Urano"},
    "Pis": {"nombre": "Piscis", "emoji": "♓", "elemento": "Agua", "modalidad": "Mutable", "regente": "Neptuno"},
}

# Estilo de cada signo: cómo "colorea" a cualquier planeta que caiga ahí.
ESTILO_SIGNO = {
    "Ari": "con impulso, valentía y cero paciencia para los loaders lentos",
    "Tau": "con calma, constancia y un gusto fino por lo que se puede tocar (y comer)",
    "Gem": "con curiosidad, rapidez mental y mil pestañas abiertas a la vez",
    "Can": "con sensibilidad, memoria emocional y ganas de cuidar a tu gente",
    "Leo": "con brillo, generosidad y un talento natural para el escenario",
    "Vir": "con precisión, orden y un ojo clínico para el dato que no cuadra",
    "Lib": "con diplomacia, sentido estético y búsqueda de equilibrio",
    "Sco": "con intensidad, profundidad y un radar infalible para lo oculto",
    "Sag": "con optimismo, sed de aventura y preguntas filosóficas a las 2 a. m.",
    "Cap": "con disciplina, ambición y planes a cinco años en Excel",
    "Aqu": "con originalidad, visión de futuro y alergia a lo convencional",
    "Pis": "con imaginación, empatía y una conexión casi mística con todo",
}

PLANETAS = {
    "sun": {"nombre": "Sol", "emoji": "☉", "tema": "tu esencia, tu identidad y lo que te hace brillar"},
    "moon": {"nombre": "Luna", "emoji": "☽", "tema": "tus emociones, lo que te da seguridad y tu mundo interno"},
    "mercury": {"nombre": "Mercurio", "emoji": "☿", "tema": "tu forma de pensar, aprender y comunicarte"},
    "venus": {"nombre": "Venus", "emoji": "♀", "tema": "cómo amas, qué valoras y qué te parece bello"},
    "mars": {"nombre": "Marte", "emoji": "♂", "tema": "tu energía, tu deseo y tu manera de pelear por lo tuyo"},
    "jupiter": {"nombre": "Júpiter", "emoji": "♃", "tema": "dónde creces, tu suerte y tu fe en la vida"},
    "saturn": {"nombre": "Saturno", "emoji": "♄", "tema": "tus responsabilidades, límites y lecciones de madurez"},
    "uranus": {"nombre": "Urano", "emoji": "♅", "tema": "tu chispa rebelde y lo que te hace diferente (generacional)"},
    "neptune": {"nombre": "Neptuno", "emoji": "♆", "tema": "tus sueños, tu intuición y tu espiritualidad (generacional)"},
    "pluto": {"nombre": "Plutón", "emoji": "♇", "tema": "tus transformaciones profundas y tu poder personal (generacional)"},
}

SOL_EN_SIGNO = {
    "Ari": "Naciste para arrancar cosas. Eres pura iniciativa: ves un problema y ya estás corriendo el primer script. Tu reto es terminar lo que empiezas con la misma pasión.",
    "Tau": "Eres la base de datos estable del zodiaco: confiable, paciente y difícil de corromper. Disfrutas lo bueno de la vida y construyes despacio pero para siempre. Tu reto: soltar la terquedad cuando los datos cambian.",
    "Gem": "Tu mente es una API con mil endpoints. Aprendes rápido, conversas de todo y te aburres de la rutina. Tu reto es profundizar en vez de solo hacer scroll.",
    "Can": "Tienes un corazón enorme y una memoria emocional de alta resolución. Tu hogar y tu gente son tu centro. Tu reto: no esconderte en el caparazón cuando algo duele.",
    "Leo": "Viniste a brillar y a hacer brillar a otros. Eres generoso, creativo y con carisma de dashboard bien diseñado. Tu reto: recordar que el aplauso no define tu valor.",
    "Vir": "Eres el analista del zodiaco: detallista, útil y con estándares altísimos. Ves el outlier que nadie ve. Tu reto: aceptar que lo hecho es mejor que lo perfecto.",
    "Lib": "Buscas armonía, belleza y justicia en todo. Eres excelente conectando personas e ideas. Tu reto: decidir sin pedir 15 opiniones antes.",
    "Sco": "Intenso, magnético y profundo. No te conformas con la superficie: tú haces el análisis de causa raíz de la vida. Tu reto: confiar y soltar el control.",
    "Sag": "Eres el explorador: optimista, honesto y siempre buscando el siguiente horizonte (o el siguiente vuelo). Tu reto: aterrizar las grandes ideas en planes concretos.",
    "Cap": "Ambicioso, responsable y estratégico. Escalas montañas un paso a la vez y llegas. Tu reto: permitirte descansar y celebrar los logros.",
    "Aqu": "Original, independiente y adelantado a tu época. Piensas en sistemas y en el bien colectivo. Tu reto: conectar desde el corazón, no solo desde la idea.",
    "Pis": "Soñador, intuitivo y profundamente empático. Sientes lo que otros no dicen. Tu reto: poner límites sanos para no absorber las emociones de todos.",
}

LUNA_EN_SIGNO = {
    "Ari": "Tus emociones salen rápido y se van rápido. Necesitas acción y libertad para sentirte bien.",
    "Tau": "Te calma lo estable: rutina, buena comida, comodidad. Emocionalmente eres un ancla.",
    "Gem": "Procesas lo que sientes hablándolo o escribiéndolo. Necesitas estímulo mental para estar en paz.",
    "Can": "La Luna está en casa: sensibilidad máxima, intuición potente y necesidad de nido seguro.",
    "Leo": "Necesitas sentirte visto y querido. Das amor a lo grande y lo esperas igual.",
    "Vir": "Te sientes seguro cuando las cosas están en orden y eres útil. Ojo con la autocrítica.",
    "Lib": "Necesitas armonía y compañía. Los conflictos te desajustan más de lo que admites.",
    "Sco": "Emociones profundas e intensas, todo o nada. Tu lealtad es feroz y tu intuición, afilada.",
    "Sag": "Te nutre la libertad, el humor y aprender cosas nuevas. Odias sentirte encerrado.",
    "Cap": "Eres emocionalmente reservado y responsable. Te da paz tener el control y un plan.",
    "Aqu": "Necesitas espacio y amigos que respeten tu rareza. Procesas emociones con cierta distancia.",
    "Pis": "Esponja emocional: sientes todo. Necesitas momentos de silencio, arte o mar para recargar.",
}

ASCENDENTE_EN_SIGNO = {
    "Ari": "Llegas con energía y franqueza. La gente te percibe directo, valiente y un poco acelerado.",
    "Tau": "Transmites calma y confianza. Tu presencia se siente sólida y agradable.",
    "Gem": "Te ven curioso, conversador y ágil. Primera impresión: alguien con quien nunca te aburres.",
    "Can": "Proyectas calidez y cercanía. La gente siente que puede contarte cosas.",
    "Leo": "Entras y la sala lo nota. Proyectas seguridad, estilo y carisma.",
    "Vir": "Te ven ordenado, observador y confiable. Das la impresión de tener todo bajo control.",
    "Lib": "Encantador y diplomático. Tu primera impresión es amable, elegante y equilibrada.",
    "Sco": "Mirada intensa y aura misteriosa. La gente siente que ves a través de ellos.",
    "Sag": "Proyectas alegría, aventura y buena vibra. Pareces siempre listo para un plan.",
    "Cap": "Te ven serio, competente y maduro. Inspiras respeto desde el primer momento.",
    "Aqu": "Original y algo inclasificable. La gente te nota distinto, en el mejor sentido.",
    "Pis": "Suave, soñador y empático. Tu presencia tiene algo mágico y difícil de explicar.",
}

CASAS = {
    1: "la identidad y la forma de presentarte al mundo",
    2: "el dinero, los recursos y tu autoestima",
    3: "la comunicación, el aprendizaje y tu entorno cercano",
    4: "el hogar, la familia y tus raíces",
    5: "la creatividad, el romance, el juego y la diversión",
    6: "el trabajo diario, los hábitos y la salud",
    7: "las relaciones, la pareja y los socios",
    8: "las transformaciones, la intimidad y los recursos compartidos",
    9: "los viajes, los estudios superiores y tu filosofía de vida",
    10: "la carrera, la vocación y tu imagen pública",
    11: "los amigos, las comunidades y tus sueños a futuro",
    12: "el inconsciente, la espiritualidad y lo que haces en silencio",
}

NUM_CASA = {
    "First_House": 1, "Second_House": 2, "Third_House": 3, "Fourth_House": 4,
    "Fifth_House": 5, "Sixth_House": 6, "Seventh_House": 7, "Eighth_House": 8,
    "Ninth_House": 9, "Tenth_House": 10, "Eleventh_House": 11, "Twelfth_House": 12,
}

ASPECTOS = {
    "conjunction": {"nombre": "conjunción", "verbo": "se fusiona con", "tono": "intensifica", "simbolo": "☌"},
    "opposition": {"nombre": "oposición", "verbo": "se opone a", "tono": "tensiona", "simbolo": "☍"},
    "trine": {"nombre": "trígono", "verbo": "fluye en armonía con", "tono": "favorece", "simbolo": "△"},
    "square": {"nombre": "cuadratura", "verbo": "choca con", "tono": "reta", "simbolo": "□"},
    "sextile": {"nombre": "sextil", "verbo": "abre oportunidades con", "tono": "facilita", "simbolo": "⚹"},
    "quincunx": {"nombre": "quincuncio", "verbo": "pide ajustes a", "tono": "ajusta", "simbolo": "⚻"},
}

LECTURA_ASPECTO = {
    "conjunction": "Estas dos energías trabajan pegadas: se potencian, para bien y para mal.",
    "opposition": "Hay un tira y afloje entre estas dos partes de ti. El truco es integrarlas, no elegir una.",
    "trine": "Talento natural: aquí las cosas te fluyen sin mucho esfuerzo.",
    "square": "Fricción que te hace crecer. Es incómoda, pero es tu motor de acción.",
    "sextile": "Una oportunidad que se activa cuando le pones intención.",
    "quincunx": "Dos energías que no se entienden del todo: requieren ajustes constantes.",
}

ELEMENTOS = {
    "fire": ("Fuego", "🔥", "Tienes mucha energía, entusiasmo e iniciativa. Te mueve la pasión."),
    "earth": ("Tierra", "🌱", "Eres práctico, realista y constante. Te mueve construir cosas que duren."),
    "air": ("Aire", "💨", "Vives en el mundo de las ideas, la comunicación y las conexiones."),
    "water": ("Agua", "🌊", "Tu brújula es emocional e intuitiva. Sientes antes de pensar."),
}

FASES_LUNA = {
    "New Moon": "Luna Nueva", "Waxing Crescent": "Luna Creciente", "First Quarter": "Cuarto Creciente",
    "Waxing Gibbous": "Gibosa Creciente", "Full Moon": "Luna Llena", "Waning Gibbous": "Gibosa Menguante",
    "Last Quarter": "Cuarto Menguante", "Waning Crescent": "Luna Menguante",
}

# Para el horóscopo diario: qué significa que un planeta en tránsito toque tu carta.
TRANSITO_PLANETA = {
    "Sun": "tu energía vital del día",
    "Moon": "tu estado de ánimo de hoy",
    "Mercury": "las conversaciones, mensajes y decisiones mentales",
    "Venus": "el amor, la plata y los gustos",
    "Mars": "tu energía para actuar y la paciencia",
    "Jupiter": "las oportunidades y la expansión",
    "Saturn": "la disciplina y las responsabilidades",
}

CONSEJO_ASPECTO = {
    "conjunction": "Día para enfocarte en esto con toda: la energía está concentrada.",
    "opposition": "Busca el punto medio; no todo es blanco o negro.",
    "trine": "Aprovecha, que hoy fluye solito. Di que sí.",
    "square": "Respira antes de reaccionar. La tensión es señal de que algo quiere cambiar.",
    "sextile": "Hay una puerta entreabierta: empújala un poquito.",
    "quincunx": "Ajusta expectativas y sé flexible con el plan.",
}

COLORES_SUERTE = ["morado galáctico", "azul eléctrico", "lavanda", "violeta neón", "turquesa", "índigo",
                  "plateado lunar", "fucsia", "azul medianoche", "lila", "dorado solar", "negro espacial"]

DATOS_ACEITOSOS = [
    "Un dato limpio vale más que mil gráficos bonitos.",
    "Si no lo puedes medir, al menos ponle un buen nombre a la variable.",
    "Hoy es buen día para comentar tu código. Tu yo del futuro te lo agradecerá.",
    "La correlación no es causalidad, pero sí es buen chisme.",
    "Guarda tu trabajo. Ahora. Sí, ahora.",
    "El outlier de hoy puede ser el insight de mañana.",
    "Menos pestañas abiertas, más claridad mental.",
    "Un buen promedio esconde historias: mira la distribución.",
    "Hidrátate como si fueras un servidor en producción.",
    "Documenta hoy lo que mañana jurarás que ibas a recordar.",
    "Los datos aceitosos fluyen mejor cuando duermes bien.",
    "No hay pregunta tonta, solo queries sin WHERE.",
]


def nombre_signo(clave: str) -> str:
    return SIGNOS.get(clave, {}).get("nombre", clave)


def emoji_signo(clave: str) -> str:
    return SIGNOS.get(clave, {}).get("emoji", "✦")


# ---------------------------------------------------------------------------
# Tu canción del día
# ---------------------------------------------------------------------------
# Se elige según el elemento del signo donde está la Luna hoy y el "tono" de
# tus tránsitos: "fluye" (días armoniosos) o "reto" (días con fricción).
# El catálogo vive en assets/canciones.csv (columnas: elemento, tono, artista,
# cancion). Ábrelo en Excel o Positron y agrega todas las filas que quieras.
def _cargar_datos_aceitosos() -> dict:
    """Una frase distinta para cada día del año (assets/datos_aceitosos.csv: mes, dia, frase)."""
    import csv
    from pathlib import Path

    ruta = Path(__file__).resolve().parent / "assets" / "datos_aceitosos.csv"
    frases: dict = {}
    if ruta.exists():
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            for fila in csv.DictReader(f):
                if (fila.get("frase") or "").strip():
                    frases[(int(fila["mes"]), int(fila["dia"]))] = fila["frase"].strip()
    return frases


DATOS_DEL_AÑO = _cargar_datos_aceitosos()


def dato_del_dia(fecha, persona: str = "") -> str:
    """Dato aceitoso de esa fecha para esa persona.

    Cada persona tiene su propio orden aleatorio de las 366 frases para cada año
    (sale de su correo/nombre + el año), así que dos personas ven frases distintas
    el mismo día y a nadie se le repite una frase dentro del mismo año."""
    import hashlib
    import random
    from datetime import date

    frases = [DATOS_DEL_AÑO[k] for k in sorted(DATOS_DEL_AÑO)] or DATOS_ACEITOSOS
    semilla = int(hashlib.sha256(f"{fecha.year}|{persona.strip().lower()}".encode()).hexdigest(), 16)
    orden = list(range(len(frases)))
    random.Random(semilla).shuffle(orden)
    dia = date(2024, fecha.month, fecha.day).timetuple().tm_yday - 1  # 0..365, el 29 de feb incluido
    return frases[orden[dia % len(orden)]]


def _cargar_canciones() -> dict:
    import csv
    from pathlib import Path

    ruta = Path(__file__).resolve().parent / "assets" / "canciones.csv"
    catalogo: dict = {}
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            clave = (fila["elemento"].strip().capitalize(), fila["tono"].strip().lower())
            artista, cancion = fila["artista"].strip(), fila["cancion"].strip()
            if artista and cancion and (artista, cancion) not in catalogo.setdefault(clave, []):
                catalogo[clave].append((artista, cancion))
    return catalogo


CANCIONES = _cargar_canciones()

POR_QUE_CANCION = {
    ("Fuego", "fluye"): "La Luna anda en signo de fuego y tus tránsitos están de buenas: hoy toca moverse y brillar.",
    ("Fuego", "reto"): "Hay fuego en el cielo y algo de fricción en tu carta: canción de pelea para convertir la tensión en gasolina.",
    ("Tierra", "fluye"): "Luna en tierra y día tranquilo: algo sabroso para disfrutar el momento sin afán.",
    ("Tierra", "reto"): "Luna en tierra con tránsitos exigentes: una canción para recordar quién eres y seguir firme.",
    ("Aire", "fluye"): "Luna en aire y buena conexión mental: ideas ligeras, buena vibra y ganas de conversar.",
    ("Aire", "reto"): "Luna en aire con la cabeza a mil: algo para pensar, procesar y soltar.",
    ("Agua", "fluye"): "Luna en agua y emociones fluyendo bonito: canción para sentir y agradecer.",
    ("Agua", "reto"): "Luna en agua con el corazón movido: hoy se vale sentirlo todo (con audífonos).",
}
