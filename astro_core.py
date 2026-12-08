"""Lógica astrológica de TautiAstra: ubicar el lugar, calcular la carta,
escribir la lectura y armar el horóscopo diario personalizado.

Usa Kerykeion (efemérides suizas) en modo offline: nosotros le pasamos
latitud, longitud y zona horaria, así no necesita cuenta de GeoNames.
"""

from __future__ import annotations

import hashlib
import random
from urllib.parse import quote, quote_plus
from dataclasses import dataclass, asdict
from datetime import date, datetime
from zoneinfo import ZoneInfo

from kerykeion import AstrologicalSubjectFactory, ChartDataFactory, ChartDrawer

import interpretaciones as I

PLANETAS_PERSONALES = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
NOMBRE_KERY_A_CLAVE = {
    "Sun": "sun", "Moon": "moon", "Mercury": "mercury", "Venus": "venus", "Mars": "mars",
    "Jupiter": "jupiter", "Saturn": "saturn", "Uranus": "uranus", "Neptune": "neptune", "Pluto": "pluto",
}


# ---------------------------------------------------------------------------
# Datos de nacimiento
# ---------------------------------------------------------------------------
@dataclass
class DatosNacimiento:
    nombre: str
    anio: int
    mes: int
    dia: int
    hora: int
    minuto: int
    lugar: str
    lat: float
    lng: float
    tz: str
    pais: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "DatosNacimiento":
        campos = {k: d[k] for k in cls.__dataclass_fields__ if k in d}
        return cls(**campos)


# ---------------------------------------------------------------------------
# Geocodificación (lugar -> coordenadas + zona horaria)
# ---------------------------------------------------------------------------
def buscar_lugar(texto: str, max_resultados: int = 5) -> list[dict]:
    """Busca un lugar en OpenStreetMap (Nominatim) y devuelve candidatos
    con lat, lng y zona horaria. Requiere internet."""
    from geopy.geocoders import Nominatim
    from timezonefinder import TimezoneFinder

    geo = Nominatim(user_agent="TautiAstra/1.0 (app personal de carta astral)", timeout=10)
    resultados = geo.geocode(texto, exactly_one=False, limit=max_resultados, language="es", addressdetails=True) or []
    tf = TimezoneFinder()
    salida = []
    for r in resultados:
        tz = tf.timezone_at(lng=r.longitude, lat=r.latitude) or "UTC"
        pais = (r.raw.get("address", {}) or {}).get("country_code", "").upper()
        salida.append({"etiqueta": r.address, "lat": r.latitude, "lng": r.longitude, "tz": tz, "pais": pais})
    return salida


def zona_horaria_de(lat: float, lng: float) -> str:
    from timezonefinder import TimezoneFinder
    return TimezoneFinder().timezone_at(lng=lng, lat=lat) or "UTC"


# ---------------------------------------------------------------------------
# Carta natal
# ---------------------------------------------------------------------------
def crear_sujeto(d: DatosNacimiento):
    ciudad = d.lugar.split(",")[0].strip() if d.lugar else None
    return AstrologicalSubjectFactory.from_birth_data(
        d.nombre or "Persona aceitosa", d.anio, d.mes, d.dia, d.hora, d.minuto,
        city=ciudad, nation=d.pais or None,
        lng=d.lng, lat=d.lat, tz_str=d.tz,
        online=False, suppress_geonames_warning=True,
    )


def svg_carta(sujeto, solo_rueda: bool = False, pais: str = "") -> str:
    datos = ChartDataFactory.create_natal_chart_data(sujeto)
    drawer = ChartDrawer(datos, theme="dark", chart_language="ES", transparent_background=True)
    svg = drawer.generate_wheel_only_svg_string() if solo_rueda else drawer.generate_svg_string()
    if not pais:  # sin país conocido, Kerykeion pone "GB" por defecto: lo quitamos
        svg = svg.replace(f"{sujeto.city}, GB", str(sujeto.city))
    return svg


def _art(nombre: str) -> str:
    """Agrega artículo al Sol y la Luna ("el Sol", "la Luna")."""
    return {"Sol": "el Sol", "Luna": "la Luna"}.get(nombre, nombre)


def _cap(t: str) -> str:
    return t[:1].upper() + t[1:]


def _casa(obj) -> int | None:
    return I.NUM_CASA.get(str(getattr(obj, "house", "")))


def lectura_natal(sujeto) -> dict:
    """Devuelve un diccionario con todas las secciones de la lectura."""
    datos = ChartDataFactory.create_natal_chart_data(sujeto)
    sol, luna, asc = sujeto.sun, sujeto.moon, sujeto.ascendant

    trio = {
        "sol": {"signo": sol.sign, "texto": I.SOL_EN_SIGNO[sol.sign], "grado": sol.position},
        "luna": {"signo": luna.sign, "texto": I.LUNA_EN_SIGNO[luna.sign], "grado": luna.position},
        "ascendente": {"signo": asc.sign, "texto": I.ASCENDENTE_EN_SIGNO[asc.sign], "grado": asc.position},
    }

    planetas = []
    for clave in PLANETAS_PERSONALES:
        p = getattr(sujeto, clave, None)
        if p is None:
            continue
        info = I.PLANETAS[clave]
        casa = _casa(p)
        texto = f"{_cap(_art(info['nombre']))} habla de {info['tema']}. En {I.nombre_signo(p.sign)} lo vives {I.ESTILO_SIGNO[p.sign]}."
        if casa:
            texto += f" Cae en la casa {casa}, así que esa energía se nota sobre todo en {I.CASAS[casa]}."
        if getattr(p, "retrograde", False):
            texto += " Está retrógrado: esta energía se procesa más hacia adentro, con revisión y segundas vueltas."
        planetas.append({
            "clave": clave, "nombre": info["nombre"], "emoji": info["emoji"], "signo": p.sign,
            "grado": p.position, "casa": casa, "retrogrado": bool(getattr(p, "retrograde", False)), "texto": texto,
        })

    # Aspectos principales entre planetas (los más exactos primero)
    aspectos = []
    # Priorizamos los aspectos de planetas personales (los generacionales los comparte toda tu generación).
    lentos = {"Uranus", "Neptune", "Pluto"}

    def prioridad(x):
        return ((x.p1_name in lentos) + (x.p2_name in lentos), abs(x.orbit))

    for a in sorted(datos.aspects, key=prioridad):
        c1, c2 = NOMBRE_KERY_A_CLAVE.get(a.p1_name), NOMBRE_KERY_A_CLAVE.get(a.p2_name)
        if not c1 or not c2 or a.aspect not in I.ASPECTOS:
            continue
        asp = I.ASPECTOS[a.aspect]
        aspectos.append({
            "titulo": f"{I.PLANETAS[c1]['nombre']} {asp['simbolo']} {I.PLANETAS[c2]['nombre']} ({asp['nombre']})",
            "texto": f"Tu {I.PLANETAS[c1]['nombre']} {asp['verbo']} tu {I.PLANETAS[c2]['nombre']}. {I.LECTURA_ASPECTO[a.aspect]}",
            "orbe": abs(a.orbit),
        })
        if len(aspectos) >= 8:
            break

    ed = datos.element_distribution
    porcentajes = {
        "fire": ed.fire_percentage, "earth": ed.earth_percentage,
        "air": ed.air_percentage, "water": ed.water_percentage,
    }
    dominante = max(porcentajes, key=porcentajes.get)
    nombre_el, emoji_el, texto_el = I.ELEMENTOS[dominante]

    fase = None
    if sujeto.lunar_phase:
        fase = {
            "nombre": I.FASES_LUNA.get(sujeto.lunar_phase.moon_phase_name, sujeto.lunar_phase.moon_phase_name),
            "emoji": sujeto.lunar_phase.moon_emoji,
        }

    return {
        "trio": trio,
        "planetas": planetas,
        "aspectos": aspectos,
        "elementos": {"porcentajes": porcentajes, "dominante": nombre_el, "emoji": emoji_el, "texto": texto_el},
        "fase_lunar": fase,
    }


def resumen_signos(lectura: dict) -> dict:
    """Signos principales en español, para guardar en la base de datos."""
    t = lectura["trio"]
    return {
        "signo_sol": I.nombre_signo(t["sol"]["signo"]),
        "signo_luna": I.nombre_signo(t["luna"]["signo"]),
        "signo_ascendente": I.nombre_signo(t["ascendente"]["signo"]),
        "elemento_dominante": lectura["elementos"]["dominante"],
    }


def grado_a_texto(pos: float) -> str:
    g = int(pos)
    m = int(round((pos - g) * 60))
    if m == 60:
        g, m = g + 1, 0
    return f"{g}°{m:02d}'"


# ---------------------------------------------------------------------------
# Horóscopo diario personalizado (tránsitos del día sobre la carta natal)
# ---------------------------------------------------------------------------
def horoscopo_del_dia(d: DatosNacimiento, fecha: date | None = None, semilla_extra: str = "",
                      canciones_previas: set[tuple[str, str]] | None = None) -> dict:
    """Calcula los tránsitos del día (a mediodía, hora local del lugar de
    nacimiento) contra la carta natal y arma un horóscopo corto."""
    fecha = fecha or datetime.now(ZoneInfo(d.tz)).date()
    natal = crear_sujeto(d)
    hoy = AstrologicalSubjectFactory.from_birth_data(
        "Hoy", fecha.year, fecha.month, fecha.day, 12, 0,
        lng=d.lng, lat=d.lat, tz_str=d.tz, online=False, suppress_geonames_warning=True,
    )
    datos = ChartDataFactory.create_transit_chart_data(natal_subject=natal, transit_subject=hoy)

    # En cada aspecto, identificamos qué punto es del tránsito y cuál natal.
    rapidos = set(I.TRANSITO_PLANETA)
    candidatos = []
    for a in datos.aspects:
        if a.aspect not in I.ASPECTOS:
            continue
        if a.p1_owner == hoy.name:
            trans, natal_p = a.p1_name, a.p2_name
        else:
            trans, natal_p = a.p2_name, a.p1_name
        if trans not in rapidos or natal_p not in NOMBRE_KERY_A_CLAVE:
            continue
        candidatos.append((abs(a.orbit), trans, natal_p, a.aspect))
    candidatos.sort()

    lineas = []
    usados = set()
    aspectos_usados = []
    for _, trans, natal_p, asp in candidatos:
        if trans in usados:
            continue
        usados.add(trans)
        aspectos_usados.append(asp)
        info = I.ASPECTOS[asp]
        nombre_t = I.PLANETAS[NOMBRE_KERY_A_CLAVE[trans]]["nombre"]
        nombre_n = I.PLANETAS[NOMBRE_KERY_A_CLAVE[natal_p]]["nombre"]
        lineas.append(
            f"{I.PLANETAS[NOMBRE_KERY_A_CLAVE[trans]]['emoji']} {_cap(_art(nombre_t))} de hoy {info['verbo']} tu {nombre_n} natal: "
            f"{info['tono']} {I.TRANSITO_PLANETA[trans]}. {I.CONSEJO_ASPECTO[asp]}"
        )
        if len(lineas) >= 3:
            break

    if not lineas:
        lineas.append("✨ Cielo tranquilo para ti hoy: ideal para avanzar en lo pendiente sin dramas cósmicos.")

    luna_hoy = hoy.moon.sign
    sol_natal = natal.sun.sign
    semilla = int(hashlib.sha256(f"{fecha.isoformat()}|{d.nombre}|{semilla_extra}".encode()).hexdigest(), 16)
    rng = random.Random(semilla)

    return {
        "fecha": fecha,
        "signo_solar": sol_natal,
        "luna_hoy": luna_hoy,
        "intro": (
            f"Hoy la Luna pasa por {I.nombre_signo(luna_hoy)} {I.emoji_signo(luna_hoy)}, "
            f"así que el ambiente general se vive {I.ESTILO_SIGNO[luna_hoy]}."
        ),
        "lineas": lineas,
        "color": rng.choice(I.COLORES_SUERTE),
        "numero": rng.randint(1, 99),
        "dato": I.dato_del_dia(fecha, f"{d.nombre}|{semilla_extra}"),
        "cancion": cancion_del_dia(luna_hoy, aspectos_usados, rng, canciones_previas),
    }


def cancion_del_dia(signo_luna: str, aspectos: list[str], rng: random.Random,
                    excluir: set[tuple[str, str]] | None = None) -> dict:
    """Elige la canción según el elemento de la Luna de hoy y el tono de tus tránsitos.

    `excluir` son las canciones (artista, título) que esa persona ya recibió:
    se evitan. Si el grupo ideal ya se agotó, busca en grupos parecidos y, si ya
    escuchó TODO el catálogo, vuelve a empezar.
    """
    excluir = {(a.lower(), t.lower()) for a, t in (excluir or set())}
    elemento = I.SIGNOS[signo_luna]["elemento"]
    armonicos = sum(a in ("trine", "sextile") for a in aspectos)
    tensos = sum(a in ("square", "opposition", "quincunx") for a in aspectos)
    tono = "reto" if tensos > armonicos else "fluye"
    otro_tono = "fluye" if tono == "reto" else "reto"

    # Orden de búsqueda: mismo elemento y tono → mismo elemento → mismo tono → todo.
    grupos = [[(elemento, tono)], [(elemento, otro_tono)],
              [k for k in I.CANCIONES if k[1] == tono and k[0] != elemento],
              [k for k in I.CANCIONES if k[1] == otro_tono and k[0] != elemento]]
    elegido = None
    for claves in grupos:
        opciones = [(k, c) for k in claves for c in I.CANCIONES.get(k, [])
                    if (c[0].lower(), c[1].lower()) not in excluir]
        if opciones:
            elegido = rng.choice(opciones)
            break
    if elegido is None:  # ya escuchó todo el catálogo: se reinicia
        elegido = ((elemento, tono), rng.choice(I.CANCIONES[(elemento, tono)]))
    clave, (artista, titulo) = elegido
    busqueda = f"{artista} {titulo}"
    return {
        "artista": artista,
        "titulo": titulo,
        "por_que": I.POR_QUE_CANCION[clave],
        "youtube": "https://www.youtube.com/results?search_query=" + quote_plus(busqueda),
        "spotify": "https://open.spotify.com/search/" + quote(busqueda),
    }
