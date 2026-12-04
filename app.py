"""TautiAstra ✦ Carta astral aceitosa by TautiData

Correr desde Positron (terminal):  streamlit run app.py
"""

from __future__ import annotations

import base64
import calendar
import random
from datetime import date, time
from pathlib import Path

import streamlit as st

import astro_core as A
import interpretaciones as I
import almacen as S
import horoscopo_chino as CH
import tarjeta as T

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"

st.set_page_config(page_title="TautiAstra · Carta astral aceitosa", page_icon="🔮", layout="wide")


# ---------------------------------------------------------------------------
# Estilos (línea gráfica TautiData: morados, azules, fondo espacial)
# ---------------------------------------------------------------------------
def b64(ruta: Path) -> str:
    return base64.b64encode(ruta.read_bytes()).decode()


st.markdown(
    """
<style>
:root { --morado:#8b2cf5; --morado2:#a855f7; --lila:#c4b5fd; --azul:#0ea5e9; --azul2:#38bdf8; --fondo:#0b0620; --card:#160b35; --borde:#3b1d7a; }
.stApp {
  background:
    radial-gradient(1px 1px at 10% 20%, #fff8 50%, transparent 51%),
    radial-gradient(1px 1px at 30% 80%, #fff6 50%, transparent 51%),
    radial-gradient(1.5px 1.5px at 70% 30%, #e9d5ff 50%, transparent 51%),
    radial-gradient(1px 1px at 85% 70%, #fff7 50%, transparent 51%),
    radial-gradient(1.5px 1.5px at 50% 50%, #bae6fd 50%, transparent 51%),
    radial-gradient(1px 1px at 92% 12%, #fff9 50%, transparent 51%),
    radial-gradient(1px 1px at 18% 62%, #fff5 50%, transparent 51%),
    radial-gradient(ellipse at 20% 0%, #3b0f7a55 0%, transparent 55%),
    radial-gradient(ellipse at 100% 100%, #0c4a8a44 0%, transparent 50%),
    var(--fondo);
  background-size: 300px 300px, 400px 400px, 500px 500px, 350px 350px, 600px 600px, 450px 450px, 380px 380px, 100% 100%, 100% 100%, 100% 100%;
}
[data-testid="stSidebar"] { background: linear-gradient(180deg, #170a3a 0%, #0b0620 100%); border-right: 1px solid var(--borde); }
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3 { letter-spacing: -0.01em; }
.titulo-grad { font-size: 2.2rem; font-weight: 800; line-height: 1.1; margin: 0;
  background: linear-gradient(90deg, #a855f7 0%, #8b5cf6 45%, #38bdf8 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.lema { color: var(--lila); font-size: 1rem; margin-top: .25rem; }
.card { background: linear-gradient(160deg, #1d0e45 0%, #120a2e 100%); border: 1px solid var(--borde); border-radius: 18px; padding: 18px 20px; height: 100%; box-shadow: 0 0 24px #8b2cf522; }
.card .etq { font-size: .75rem; text-transform: uppercase; letter-spacing: .1em; color: var(--azul2); }
.card .signo { font-size: 1.6rem; font-weight: 800; color: #fff; margin: 2px 0 6px; }
.card .signo span { font-size: 2rem; margin-right: 6px; }
.card p { color: #ddd6fe; margin: 0; line-height: 1.5; }
.chip { display:inline-block; padding: 2px 10px; border-radius: 999px; background:#2a1660; color:#e9d5ff; font-size:.8rem; margin: 0 6px 6px 0; border:1px solid #4c2a99; }
.barra { height: 12px; border-radius: 999px; background: #1f1446; overflow: hidden; margin: 4px 0 12px; }
.barra > div { height: 100%; border-radius: 999px; }
.horoscopo { background: linear-gradient(135deg, #24124f 0%, #0c2a5a 100%); border: 1px solid #4c2a99; border-radius: 18px; padding: 22px; }
.horoscopo p { color: #ede9fe; line-height: 1.6; }
.pie { text-align:center; color:#8b7fb8; font-size:.85rem; padding: 30px 0 10px; }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  background: linear-gradient(90deg, #8b2cf5, #0ea5e9); color: white; border: 0; border-radius: 12px; font-weight: 700; }
.stButton > button:hover, .stFormSubmitButton > button:hover { filter: brightness(1.15); color: white; }
.stLinkButton a { background: linear-gradient(90deg, #8b2cf5, #0ea5e9); color: white !important; border: 0; border-radius: 12px; font-weight: 700; }
.stLinkButton a:hover { filter: brightness(1.15); }
.rueda img { width: 100%; max-width: 1100px; display:block; margin: 0 auto; }
</style>
""",
    unsafe_allow_html=True,
)

FRASES_CARGA = [
    "Alineando planetas con un LEFT JOIN cósmico…",
    "Consultando a las efemérides suizas…",
    "Limpiando datos estelares aceitosos…",
    "Calculando casas sin pagar arriendo…",
    "Pidiéndole permiso a Mercurio retrógrado…",
]


def correo_contacto() -> str:
    """Correo de contacto para la política de datos (TAUTI_CONTACTO o el remitente)."""
    import os
    for clave in ("TAUTI_CONTACTO", "TAUTI_SMTP_USER"):
        valor = os.getenv(clave, "").strip()
        if not valor:
            try:
                valor = str(st.secrets.get(clave, "")).strip()
            except Exception:
                valor = ""
        if valor:
            return valor
    return "el mismo correo desde el que te llega el horóscopo diario"


@st.dialog("📄 Política de tratamiento de datos", width="large")
def ver_politica():
    texto = (BASE / "politica_datos.md").read_text(encoding="utf-8")
    st.markdown(texto.replace("{contacto}", correo_contacto()).replace("{fecha}", "4 de diciembre de 2026"))


def url_app() -> str:
    import os
    return os.getenv("TAUTI_APP_URL", "").strip() or "https://tautiastra-ekkymspxz9kbktqyyehj23.streamlit.app"


@st.cache_data(show_spinner=False)
def tarjeta_cache(nombre: str, sol: str, luna: str, asc: str, chino: dict, url: str) -> bytes:
    return T.generar_tarjeta(nombre, {"sol": sol, "luna": luna, "ascendente": asc}, chino, url)


@st.cache_data(show_spinner=False, ttl=3600)
def buscar_lugar_cache(texto: str):
    return A.buscar_lugar(texto)


@st.cache_data(show_spinner=False)
def calcular(datos_dict: dict):
    d = A.DatosNacimiento.from_dict(datos_dict)
    sujeto = A.crear_sujeto(d)
    return A.svg_carta(sujeto, pais=d.pais), A.lectura_natal(sujeto)


@st.cache_data(show_spinner=False, ttl=3600)
def horoscopo_cache(datos_dict: dict, hoy: str):
    return A.horoscopo_del_dia(A.DatosNacimiento.from_dict(datos_dict))


# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
col_logo, col_tit, col_campana = st.columns([1.2, 3, 1.4], vertical_alignment="center")
with col_logo:
    st.image(str(ASSETS / "logo_horizontal.png"), width="stretch")
with col_tit:
    st.markdown('<div class="titulo-grad">TautiAstra ✦ tu carta astral</div>'
                '<div class="lema">Datos aceitosos para gente aceitosa 🔮</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Baja con un clic (enlace que llega en cada correo: ?baja=...&t=...)
# ---------------------------------------------------------------------------
if "baja" in st.query_params:
    correo_baja = S.verificar_baja(st.query_params.get("baja", ""), st.query_params.get("t", ""))
    estado_baja = "invalido"
    if correo_baja:
        try:
            S.cancelar(correo_baja)
            estado_baja = "ok"
        except Exception:
            estado_baja = "error"
    st.session_state.baja_info = (estado_baja, correo_baja)
    st.query_params.clear()

if "baja_info" in st.session_state:
    estado_baja, correo_baja = st.session_state.baja_info
    if estado_baja == "ok":
        st.markdown(
            f'<div class="card"><div class="etq">Suscripción cancelada</div>'
            f'<div class="signo">Listo, te diste de baja 👋</div>'
            f'<p>No te enviaremos más horóscopos a <b>{correo_baja}</b>. Gracias por leernos. '
            f'Las estrellas siguen aquí cuando quieras volver ✨</p></div>',
            unsafe_allow_html=True,
        )
        c_re, c_ok, _ = st.columns([1.6, 0.7, 2.2])
        if c_re.button("Me arrepentí, volver a suscribirme", key="reactivar"):
            try:
                S.reactivar(correo_baja)
                st.session_state.baja_info = ("reactivado", correo_baja)
            except Exception:
                st.session_state.baja_info = ("error", correo_baja)
            st.rerun()
        if c_ok.button("Cerrar", key="cerrar_baja", width="stretch"):
            del st.session_state.baja_info
            st.rerun()
    elif estado_baja == "reactivado":
        st.success(f"¡Volviste! 🌙 Mañana te llega otra vez tu horóscopo a {correo_baja}.")
        del st.session_state.baja_info
    elif estado_baja == "error":
        st.error("No pude procesar la baja en este momento. Intenta de nuevo en un rato o responde "
                 "\"BAJA\" al correo y lo hacemos a mano.")
        del st.session_state.baja_info
    else:
        st.warning("Ese enlace de baja no es válido o está incompleto. Puedes darte de baja desde la 🔔 "
                   "de arriba o respondiendo \"BAJA\" a cualquier correo.")
        del st.session_state.baja_info
    st.write("")

# ---------------------------------------------------------------------------
# Barra lateral: datos de nacimiento
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image(str(ASSETS / "avatar.jpg"), width="stretch")
    st.markdown("**¡Hola! Soy Tauti.** Dame tus datos de nacimiento y te leo las estrellas con datos 📊✨")

    nombre = st.text_input("Tu nombre", placeholder="Ej: Ana Aceitosa")
    # Día / mes / año por separado: el calendario de Streamlit solo deja ver ±10 años.
    MESES_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
                "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    st.markdown("**Fecha de nacimiento**")
    c_dia, c_mes = st.columns([1, 1.7])
    anios = list(range(date.today().year, 1899, -1))
    # Ojo: las opciones de cada lista NO pueden cambiar según lo elegido. Si cambian,
    # Streamlit reinicia el widget y el día volvía a 15 al cambiar el mes.
    dia_n = c_dia.selectbox("Día", list(range(1, 32)), index=14, key="dia_nac")
    mes_n = c_mes.selectbox("Mes", list(range(1, 13)), index=5, format_func=lambda m: MESES_ES[m - 1],
                            key="mes_nac")
    anio_n = st.selectbox("Año", anios, index=anios.index(1995), key="anio_nac")
    dias_mes = calendar.monthrange(anio_n, mes_n)[1]
    fecha_ok = dia_n <= dias_mes
    if not fecha_ok:
        st.warning(f"{MESES_ES[mes_n - 1]} de {anio_n} solo tiene {dias_mes} días. Revisa el día 🙃")
    fecha = min(date(anio_n, mes_n, min(dia_n, dias_mes)), date.today())
    hora = st.time_input("Hora de nacimiento", value=time(12, 0), step=60,
                         help="Entre más exacta, mejor el ascendente y las casas. Si no la sabes, deja 12:00.")

    lugar_txt = st.text_input("Lugar de nacimiento", placeholder="Ej: Bogotá, Colombia")
    if st.button("🔎 Buscar lugar", width="stretch") and lugar_txt.strip():
        try:
            with st.spinner("Buscando en el mapa…"):
                st.session_state.candidatos = buscar_lugar_cache(lugar_txt.strip())
            if not st.session_state.candidatos:
                st.warning("No encontré ese lugar. Prueba con 'Ciudad, País' o usa coordenadas manuales.")
        except Exception as e:  # sin internet o servicio caído
            st.session_state.candidatos = []
            st.error(f"No pude buscar el lugar ({e.__class__.__name__}). Usa coordenadas manuales abajo.")

    lugar_sel = None
    candidatos = st.session_state.get("candidatos", [])
    if candidatos:
        idx = st.selectbox("¿Cuál de estos?", range(len(candidatos)),
                           format_func=lambda i: candidatos[i]["etiqueta"])
        lugar_sel = candidatos[idx]
        st.caption(f"📍 {lugar_sel['lat']:.4f}, {lugar_sel['lng']:.4f} · 🕒 {lugar_sel['tz']}")

    with st.expander("Coordenadas manuales (opcional)"):
        manual = st.checkbox("Usar coordenadas manuales")
        lat_m = st.number_input("Latitud", value=4.7110, format="%.4f", min_value=-90.0, max_value=90.0)
        lng_m = st.number_input("Longitud", value=-74.0721, format="%.4f", min_value=-180.0, max_value=180.0)
        tz_m = st.text_input("Zona horaria (IANA)", value="", placeholder="Se calcula sola, ej: America/Bogota")

    guardar_ok = st.checkbox(
        "Acepto que TautiData guarde estos datos para estadísticas 📊",
        help="Guardamos nombre, fecha, hora y lugar de nacimiento (y tus signos) solo para análisis "
             "estadísticos de TautiData. No se venden ni se comparten. Puedes pedir que los borremos "
             "cuando quieras (Ley 1581 de 2012, habeas data). Si no marcas la casilla, igual ves tu carta "
             "y no se guarda nada.",
    )
    if st.button("📄 Leer la política de datos", type="tertiary", key="pol_sidebar"):
        ver_politica()
    calcular_btn = st.button("✨ Calcular mi carta", type="primary", width="stretch")

if calcular_btn:
    if manual:
        tz = tz_m.strip() or A.zona_horaria_de(lat_m, lng_m)
        lugar = {"etiqueta": lugar_txt.strip() or f"{lat_m:.2f}, {lng_m:.2f}", "lat": lat_m, "lng": lng_m, "tz": tz, "pais": ""}
    else:
        lugar = lugar_sel
    if not fecha_ok:
        st.sidebar.error("La fecha de nacimiento no existe. Corrige el día antes de calcular.")
    elif not lugar:
        st.sidebar.warning("Primero busca y elige tu lugar de nacimiento (o usa coordenadas manuales).")
    else:
        datos = A.DatosNacimiento(
            nombre=nombre.strip() or "Persona aceitosa", anio=fecha.year, mes=fecha.month, dia=fecha.day,
            hora=hora.hour, minuto=hora.minute, lugar=lugar["etiqueta"], lat=lugar["lat"], lng=lugar["lng"],
            tz=lugar["tz"], pais=lugar.get("pais", ""),
        )
        with st.spinner(random.choice(FRASES_CARGA)):
            try:
                _, lectura = calcular(datos.to_dict())
                st.session_state.datos = datos.to_dict()
                st.session_state.celebrar = True
            except Exception as e:
                lectura = None
                st.error(f"Algo salió mal calculando la carta: {e}")
        if lectura and guardar_ok:
            try:
                S.registrar_carta(datos.to_dict(), A.resumen_signos(lectura))
            except Exception as e:  # la carta se muestra igual aunque falle el guardado
                st.toast(f"No pude guardar los datos ({e.__class__.__name__}). Revisa SUPABASE_DB_URL.", icon="⚠️")

datos_dict = st.session_state.get("datos")

# ---------------------------------------------------------------------------
# Campanita de suscripción (horóscopo diario por correo)
# ---------------------------------------------------------------------------
with col_campana:
    with st.popover("🔔 Horóscopo diario", width="stretch"):
        st.markdown("**Recibe tu horóscopo personalizado cada mañana** 💌\n\n"
                    "Se calcula con los tránsitos del día sobre *tu* carta, no es genérico por signo.")
        if not datos_dict:
            st.info("Primero calcula tu carta (barra lateral) para que el horóscopo sea tuyo.")
        else:
            with st.form("suscripcion", clear_on_submit=False):
                correo = st.text_input("Tu correo", placeholder="tucorreo@gmail.com")
                acepto = st.checkbox("Acepto recibir un correo diario de TautiAstra y que TautiData guarde "
                                     "mi correo y mis datos de nacimiento para enviármelo")
                ok = st.form_submit_button("Suscribirme ✨", width="stretch")
            if st.button("📄 Política de datos (Ley 1581)", type="tertiary", key="pol_popover"):
                ver_politica()
            if ok:
                if not acepto:
                    st.warning("Marca la casilla para confirmar.")
                elif not S.correo_valido(correo):
                    st.error("Ese correo no parece válido.")
                else:
                    try:
                        _, lectura = calcular(datos_dict)
                        estado = S.agregar_suscriptor(correo, datos_dict, A.resumen_signos(lectura))
                        st.success("¡Listo! Te llegará tu horóscopo diario 🌙" if estado == "nuevo"
                                   else "Actualicé tus datos de suscripción 🌙")
                    except Exception as e:
                        st.error(f"No pude guardar la suscripción ({e.__class__.__name__}). Intenta de nuevo.")
        st.divider()
        baja = st.text_input("¿Ya no quieres recibirlo? Escribe tu correo", key="baja")
        if st.button("Cancelar suscripción", key="btn_baja") and baja:
            try:
                st.toast("Suscripción cancelada 👋" if S.cancelar(baja) else "No encontré ese correo.")
            except Exception as e:
                st.toast(f"No pude cancelar ahora ({e.__class__.__name__}). Intenta de nuevo.")

# ---------------------------------------------------------------------------
# Contenido principal
# ---------------------------------------------------------------------------
if not datos_dict:
    c1, c2 = st.columns([2, 1], vertical_alignment="center")
    with c1:
        st.markdown(
            """
<div class="card">
<div class="etq">Cómo funciona</div>
<div class="signo">Tu cielo, en datos 🌌</div>
<p>1. Escribe tu nombre, fecha y hora de nacimiento en la barra lateral.<br>
2. Busca tu ciudad y elígela de la lista.<br>
3. Dale a <b>✨ Calcular mi carta</b> y mira tu rueda natal, tu big three y la lectura completa.<br>
4. Toca la 🔔 para recibir tu horóscopo diario personalizado por correo.</p>
</div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.image(str(ASSETS / "logo_td.png"), width="stretch")
else:
    svg, L = calcular(datos_dict)
    d = A.DatosNacimiento.from_dict(datos_dict)
    if st.session_state.pop("celebrar", False):
        st.balloons()

    st.markdown(f"### ✨ La carta de {d.nombre}")
    st.markdown(
        f'<span class="chip">📅 {d.dia:02d}/{d.mes:02d}/{d.anio}</span>'
        f'<span class="chip">🕒 {d.hora:02d}:{d.minuto:02d}</span>'
        f'<span class="chip">📍 {d.lugar}</span>'
        + (f'<span class="chip">{L["fase_lunar"]["emoji"]} {L["fase_lunar"]["nombre"]}</span>' if L["fase_lunar"] else ""),
        unsafe_allow_html=True,
    )

    # Big three
    cols = st.columns(3)
    for col, (clave, etiqueta) in zip(cols, [("sol", "☉ Sol · tu esencia"), ("luna", "☽ Luna · tus emociones"),
                                              ("ascendente", "↑ Ascendente · tu primera impresión")]):
        t = L["trio"][clave]
        with col:
            st.markdown(
                f'<div class="card"><div class="etq">{etiqueta}</div>'
                f'<div class="signo"><span>{I.emoji_signo(t["signo"])}</span>{I.nombre_signo(t["signo"])} '
                f'<small style="color:#a5b4fc;font-size:1rem;">{A.grado_a_texto(t["grado"])}</small></div>'
                f'<p>{t["texto"]}</p></div>',
                unsafe_allow_html=True,
            )

    # Horóscopo chino (animal + elemento, respetando el Año Nuevo Chino)
    ch = CH.signo_chino(date(d.anio, d.mes, d.dia))
    inicio, fin = ch["periodo"]
    nota_cny = ""
    if ch["antes_del_año_nuevo"]:
        nota_cny = (f"<br><small style='color:#a5b4fc;'>Ojo: naciste antes del Año Nuevo Chino de {d.anio}, "
                    f"así que te toca el animal de {ch['anio_chino']} y no el de {d.anio}.</small>")
    periodo = (f"Año del {ch['animal']}: del {inicio:%d/%m/%Y} al {fin:%d/%m/%Y}" if inicio and fin
               else f"Año chino {ch['anio_chino']}")
    st.write("")
    st.markdown(
        f'<div class="card"><div class="etq">🏮 Horóscopo chino · {periodo}</div>'
        f'<div class="signo"><span>{ch["emoji"]}</span>{ch["titulo"]} {ch["emoji_elemento"]}</div>'
        f'<p>{ch["texto"]} {ch["texto_elemento"]}<br>'
        f'<b style="color:#7dd3fc;">Haces match con:</b> {ch["compatibles"]}{nota_cny}</p></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    tab_carta, tab_lectura, tab_hoy, tab_historia = st.tabs(
        ["🌌 Tu carta", "📖 Lectura completa", "🔮 Horóscopo de hoy", "📲 Para tu historia"])

    with tab_carta:
        st.markdown(f'<div class="rueda"><img src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"></div>',
                    unsafe_allow_html=True)
        st.download_button("⬇️ Descargar carta (SVG)", svg, file_name=f"carta_{d.nombre.replace(' ', '_')}.svg",
                           mime="image/svg+xml")

    with tab_lectura:
        izq, der = st.columns([2, 1])
        with izq:
            st.markdown("#### 🪐 Tus planetas")
            for p in L["planetas"]:
                rx = " ℞" if p["retrogrado"] else ""
                casa = f" · casa {p['casa']}" if p["casa"] else ""
                with st.expander(f"{p['emoji']} {p['nombre']} en {I.nombre_signo(p['signo'])} "
                                 f"{I.emoji_signo(p['signo'])}{casa}{rx}", expanded=p["clave"] in ("sun", "moon")):
                    st.write(p["texto"])
            st.markdown("#### 🔗 Aspectos destacados")
            for a in L["aspectos"]:
                st.markdown(f"**{a['titulo']}** · orbe {a['orbe']:.1f}°  \n{a['texto']}")
        with der:
            el = L["elementos"]
            st.markdown(f'<div class="card"><div class="etq">Elemento dominante</div>'
                        f'<div class="signo"><span>{el["emoji"]}</span>{el["dominante"]}</div><p>{el["texto"]}</p></div>',
                        unsafe_allow_html=True)
            st.write("")
            colores = {"fire": "#f472b6", "earth": "#a3e635", "air": "#38bdf8", "water": "#8b5cf6"}
            nombres = {"fire": "🔥 Fuego", "earth": "🌱 Tierra", "air": "💨 Aire", "water": "🌊 Agua"}
            barras = "".join(
                f'<div style="color:#ddd6fe;font-size:.9rem;">{nombres[k]} · {v}%</div>'
                f'<div class="barra"><div style="width:{v}%;background:{colores[k]};"></div></div>'
                for k, v in el["porcentajes"].items()
            )
            st.markdown(f'<div class="card"><div class="etq">Tu mezcla de elementos</div>{barras}</div>',
                        unsafe_allow_html=True)

    with tab_hoy:
        h = horoscopo_cache(datos_dict, date.today().isoformat())
        lineas = "".join(f"<p>{l}</p>" for l in h["lineas"])
        st.markdown(
            f'<div class="horoscopo"><div class="etq" style="color:#7dd3fc;">Tu horóscopo aceitoso de hoy</div>'
            f'<h3 style="margin:.2rem 0 1rem;">{I.emoji_signo(h["signo_solar"])} {d.nombre}, esto dice el cielo</h3>'
            f'<p>{h["intro"]}</p>{lineas}'
            f'<p><span class="chip">🎨 {h["color"]}</span><span class="chip">🔢 {h["numero"]}</span></p>'
            f'<p><b style="color:#7dd3fc;">Dato aceitoso:</b> {h["dato"]}</p></div>',
            unsafe_allow_html=True,
        )
        c = h["cancion"]
        st.write("")
        st.markdown(
            f'<div class="card"><div class="etq">🎧 Tu canción del día</div>'
            f'<div class="signo">{c["titulo"]} <small style="color:#a5b4fc;font-size:1rem;">· {c["artista"]}</small></div>'
            f'<p>{c["por_que"]}</p></div>',
            unsafe_allow_html=True,
        )
        b1, b2, _ = st.columns([1, 1, 2])
        b1.link_button("▶️ Escuchar en YouTube", c["youtube"], width="stretch")
        b2.link_button("🟢 Abrir en Spotify", c["spotify"], width="stretch")
        st.caption("¿Lo quieres cada mañana en tu correo, con canción incluida? Toca la 🔔 de arriba.")

    with tab_historia:
        png = tarjeta_cache(d.nombre, L["trio"]["sol"]["signo"], L["trio"]["luna"]["signo"],
                            L["trio"]["ascendente"]["signo"],
                            {k: v for k, v in ch.items() if k in ("titulo", "archivo")}, url_app())
        c_img, c_txt = st.columns([1, 2], vertical_alignment="center")
        c_img.image(png, width=300)
        with c_txt:
            st.markdown("#### Presume tu cielo en Instagram ✨")
            st.markdown("Tu tarjeta ya viene en tamaño historia (1080×1920) con tu Sol, Luna, Ascendente y "
                        "tu animal del horóscopo chino. Descárgala y súbela tal cual.")
            st.download_button("📲 Descargar para historia", png, width="stretch",
                               file_name=f"tautiastra_{d.nombre.replace(' ', '_')}.png", mime="image/png")
            st.caption("Tip: etiqueta a tus amigos para que calculen la suya 😉")

_, c_pol, _ = st.columns([2, 1, 2])
if c_pol.button("📄 Política de tratamiento de datos", type="tertiary", key="pol_pie", width="stretch"):
    ver_politica()
st.markdown('<div class="pie">TautiAstra by TautiData ✦ Datos aceitosos para gente aceitosa<br>'
            'Cálculos con Kerykeion y efemérides suizas · Hecho para divertirse, no para tomar decisiones médicas ni financieras 😉</div>',
            unsafe_allow_html=True)
