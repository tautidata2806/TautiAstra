"""Dónde se guardan los datos de TautiAstra.

- Si en el archivo .env existe SUPABASE_DB_URL → todo se guarda en Supabase
  (PostgreSQL): cartas calculadas, suscriptores y canciones enviadas.
- Si no existe → se guarda localmente en la carpeta data/ (JSON), útil para
  probar sin internet.

Las tablas de Supabase se crean con supabase_tablas.sql.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import tempfile
from datetime import date, datetime, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

try:
    from dotenv import load_dotenv
    load_dotenv(BASE / ".env")
except ImportError:
    pass


def correo_valido(correo: str) -> bool:
    return bool(PATRON_CORREO.match((correo or "").strip()))


def usando_supabase() -> bool:
    return bool(os.getenv("SUPABASE_DB_URL", "").strip())


def _conectar():
    import psycopg
    return psycopg.connect(os.environ["SUPABASE_DB_URL"].strip(), connect_timeout=15)


def _fila_nacimiento(datos: dict) -> dict:
    """Convierte los datos de nacimiento de la app en columnas de la base."""
    return {
        "nombre": datos.get("nombre"),
        "fecha_nacimiento": date(datos["anio"], datos["mes"], datos["dia"]),
        "hora_nacimiento": time(datos["hora"], datos["minuto"]),
        "lugar": datos.get("lugar"),
        "pais": datos.get("pais") or None,
        "lat": datos["lat"],
        "lng": datos["lng"],
        "zona_horaria": datos["tz"],
    }


def _datos_desde_fila(f: dict) -> dict:
    fn, hn = f["fecha_nacimiento"], f["hora_nacimiento"]
    return {
        "nombre": f["nombre"], "anio": fn.year, "mes": fn.month, "dia": fn.day,
        "hora": hn.hour, "minuto": hn.minute, "lugar": f["lugar"] or "", "pais": f["pais"] or "",
        "lat": f["lat"], "lng": f["lng"], "tz": f["zona_horaria"],
    }


# ---------------------------------------------------------------------------
# Respaldo local (JSON) cuando no hay Supabase
# ---------------------------------------------------------------------------
def _leer_json(nombre: str, defecto):
    ruta = DATA / nombre
    if not ruta.exists():
        return defecto
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return defecto


def _escribir_json(nombre: str, contenido) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DATA, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(contenido, f, ensure_ascii=False, indent=2, default=str)
    os.replace(tmp, DATA / nombre)


# ---------------------------------------------------------------------------
# API que usan app.py y enviar_horoscopo.py
# ---------------------------------------------------------------------------
def registrar_carta(datos: dict, resumen: dict) -> bool:
    """Guarda una carta calculada. `resumen` trae signo_sol, signo_luna,
    signo_ascendente y elemento_dominante.
    Si la misma persona (mismo nombre, fecha, hora y lugar) ya estaba guardada,
    no se repite la fila. Devuelve True si guardó una fila nueva."""
    fila = {**_fila_nacimiento(datos), **resumen}
    if usando_supabase():
        cols = list(fila)
        with _conectar() as con:
            cur = con.execute(
                f"insert into public.cartas_calculadas ({', '.join(cols)}) "
                f"select {', '.join(['%s'] * len(cols))} where not exists ("
                "select 1 from public.cartas_calculadas where lower(coalesce(nombre, '')) = lower(%s) "
                "and fecha_nacimiento = %s and hora_nacimiento = %s "
                "and round(lat::numeric, 3) = round(%s::numeric, 3) and round(lng::numeric, 3) = round(%s::numeric, 3))",
                [fila[c] for c in cols] + [fila["nombre"] or "", fila["fecha_nacimiento"], fila["hora_nacimiento"],
                                           fila["lat"], fila["lng"]],
            )
            return cur.rowcount > 0
    cartas = _leer_json("cartas.json", [])
    clave = lambda f: ((f.get("nombre") or "").lower(), str(f["fecha_nacimiento"]), str(f["hora_nacimiento"]),
                       round(f["lat"], 3), round(f["lng"], 3))
    if any(clave(c) == clave(fila) for c in cartas):
        return False
    cartas.append({"creado_en": datetime.now().isoformat(timespec="seconds"), **fila})
    _escribir_json("cartas.json", cartas)
    return True


def agregar_suscriptor(correo: str, datos: dict, resumen: dict) -> str:
    """Agrega o actualiza un suscriptor. Devuelve 'nuevo' o 'actualizado'."""
    correo = correo.strip().lower()
    if not correo_valido(correo):
        raise ValueError("Ese correo no parece válido.")
    fila = {**_fila_nacimiento(datos),
            **{k: resumen.get(k) for k in ("signo_sol", "signo_luna", "signo_ascendente")}}
    if usando_supabase():
        cols = list(fila)
        actualizar = ", ".join(f"{c} = excluded.{c}" for c in cols)
        with _conectar() as con:
            existe = con.execute("select 1 from public.suscriptores where correo = %s", [correo]).fetchone()
            con.execute(
                f"insert into public.suscriptores (correo, {', '.join(cols)}) "
                f"values (%s, {', '.join(['%s'] * len(cols))}) "
                f"on conflict (correo) do update set {actualizar}, activo = true, "
                f"actualizado_en = now(), consentimiento_en = now()",
                [correo] + [fila[c] for c in cols],
            )
        return "actualizado" if existe else "nuevo"

    lista = _leer_json("suscriptores.json", [])
    ahora = datetime.now().isoformat(timespec="seconds")
    for s in lista:
        if s["correo"] == correo:
            s.update({"datos": datos, "activo": True, "actualizado": ahora})
            _escribir_json("suscriptores.json", lista)
            return "actualizado"
    lista.append({"correo": correo, "datos": datos, "activo": True, "creado": ahora,
                  "ultimo_envio": None, "canciones": []})
    _escribir_json("suscriptores.json", lista)
    return "nuevo"


def cancelar(correo: str) -> bool:
    correo = correo.strip().lower()
    if usando_supabase():
        with _conectar() as con:
            cur = con.execute("update public.suscriptores set activo = false, actualizado_en = now() "
                              "where correo = %s and activo", [correo])
            return cur.rowcount > 0
    lista = _leer_json("suscriptores.json", [])
    encontrado = False
    for s in lista:
        if s["correo"] == correo and s.get("activo", True):
            s["activo"] = False
            encontrado = True
    if encontrado:
        _escribir_json("suscriptores.json", lista)
    return encontrado


def reactivar(correo: str) -> bool:
    """Vuelve a activar una suscripción (por si alguien se dio de baja sin querer)."""
    correo = correo.strip().lower()
    if usando_supabase():
        with _conectar() as con:
            cur = con.execute("update public.suscriptores set activo = true, actualizado_en = now(), "
                              "consentimiento_en = now() where correo = %s", [correo])
            return cur.rowcount > 0
    lista = _leer_json("suscriptores.json", [])
    encontrado = False
    for s in lista:
        if s["correo"] == correo:
            s["activo"] = True
            encontrado = True
    if encontrado:
        _escribir_json("suscriptores.json", lista)
    return encontrado


# ---------------------------------------------------------------------------
# Enlace de baja con un clic: ?baja=<correo codificado>&t=<firma>
# La firma (HMAC) usa como llave TAUTI_BAJA_SECRETO o, si no existe, la misma
# SUPABASE_DB_URL que ya tienen la app y GitHub Actions. Así nadie puede dar de
# baja a otra persona inventándose el enlace.
# ---------------------------------------------------------------------------
def _llave_baja() -> bytes:
    secreto = " ".join((os.getenv("TAUTI_BAJA_SECRETO") or os.getenv("SUPABASE_DB_URL") or "tautiastra-local").split())
    return hashlib.sha256(("tautiastra-baja|" + secreto).encode()).digest()


def _firma(correo: str) -> str:
    return hmac.new(_llave_baja(), correo.encode(), hashlib.sha256).hexdigest()[:24]


def parametros_baja(correo: str) -> dict:
    correo = correo.strip().lower()
    codigo = base64.urlsafe_b64encode(correo.encode()).decode().rstrip("=")
    return {"baja": codigo, "t": _firma(correo)}


def enlace_baja(correo: str, url_app: str) -> str:
    p = parametros_baja(correo)
    return f"{url_app.rstrip('/')}/?baja={p['baja']}&t={p['t']}"


def verificar_baja(codigo: str, firma: str) -> str | None:
    """Devuelve el correo si el enlace es auténtico, o None."""
    try:
        correo = base64.urlsafe_b64decode(codigo + "=" * (-len(codigo) % 4)).decode().strip().lower()
    except Exception:
        return None
    if correo_valido(correo) and hmac.compare_digest(_firma(correo), (firma or "").strip()):
        return correo
    return None


def listar_suscriptores(solo_activos: bool = True) -> list[dict]:
    """Devuelve [{correo, datos, activo, ultimo_envio}]."""
    if usando_supabase():
        from psycopg.rows import dict_row
        with _conectar() as con:
            con.row_factory = dict_row
            filas = con.execute("select * from public.suscriptores"
                                + (" where activo" if solo_activos else "") + " order by creado_en").fetchall()
        return [{"correo": f["correo"], "datos": _datos_desde_fila(f), "activo": f["activo"],
                 "ultimo_envio": f["ultimo_envio"].isoformat() if f["ultimo_envio"] else None} for f in filas]
    lista = _leer_json("suscriptores.json", [])
    return [s for s in lista if s.get("activo", True)] if solo_activos else lista


def canciones_previas(correo: str) -> set[tuple[str, str]]:
    """Canciones que esa persona ya recibió, como {(artista, título)}."""
    correo = correo.strip().lower()
    if usando_supabase():
        with _conectar() as con:
            return {(a, t) for a, t in con.execute(
                "select artista, titulo from public.canciones_enviadas where correo = %s", [correo])}
    for s in _leer_json("suscriptores.json", []):
        if s["correo"] == correo:
            return {tuple(c) for c in s.get("canciones", [])}
    return set()


def marcar_enviado(correo: str, fecha_iso: str, cancion: dict | None = None) -> None:
    correo = correo.strip().lower()
    if usando_supabase():
        with _conectar() as con:
            con.execute("update public.suscriptores set ultimo_envio = %s where correo = %s", [fecha_iso, correo])
            if cancion:
                con.execute("insert into public.canciones_enviadas (correo, fecha, artista, titulo) "
                            "values (%s, %s, %s, %s)", [correo, fecha_iso, cancion["artista"], cancion["titulo"]])
        return
    lista = _leer_json("suscriptores.json", [])
    for s in lista:
        if s["correo"] == correo:
            s["ultimo_envio"] = fecha_iso
            if cancion:
                s.setdefault("canciones", []).append([cancion["artista"], cancion["titulo"]])
    _escribir_json("suscriptores.json", lista)
