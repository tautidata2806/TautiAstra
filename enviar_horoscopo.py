"""Envía el horóscopo diario de TautiAstra a todos los suscriptores activos.

Uso (desde la terminal, en la carpeta del proyecto):

    python enviar_horoscopo.py --vista-previa     # no envía nada, guarda los correos como HTML
    python enviar_horoscopo.py --prueba           # te envía UN correo de prueba a ti (TAUTI_SMTP_USER)
    python enviar_horoscopo.py                    # envío real a todos los suscriptores
    python enviar_horoscopo.py --forzar           # reenvía aunque hoy ya se haya enviado

Las credenciales se leen de variables de entorno (o del archivo .env):
    TAUTI_SMTP_HOST, TAUTI_SMTP_PORT, TAUTI_SMTP_USER, TAUTI_SMTP_PASSWORD, TAUTI_REMITENTE
Nunca escribas la contraseña en el código.
"""

from __future__ import annotations

import argparse
import base64
import html
import os
import smtplib
import ssl
import sys
from datetime import date
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid, parseaddr
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

# En Windows la consola a veces no soporta emojis: evitamos que eso tumbe el envío.
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from dotenv import load_dotenv
    load_dotenv(BASE / ".env")
except ImportError:
    pass

import astro_core as A
import interpretaciones as I
import almacen as S

def env(nombre: str, defecto: str = "") -> str:
    """Lee una variable de entorno y le quita espacios y saltos de línea
    sobrantes (pasa mucho al pegar valores en los Secrets de GitHub)."""
    return " ".join((os.getenv(nombre) or defecto).split())


LOGO_URL = env("TAUTI_LOGO_URL",
               "https://raw.githubusercontent.com/tautidata2806/tautiastra/main/assets/logo_horizontal.png")

APP_URL = env("TAUTI_APP_URL", "https://tautiastra-ekkymspxz9kbktqyyehj23.streamlit.app")

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_bonita(f: date) -> str:
    return f"{f.day} de {MESES[f.month - 1]} de {f.year}"


def armar_html(nombre: str, h: dict, logo_src: str | None, url_baja: str = "") -> str:
    signo = h["signo_solar"]
    c = h["cancion"]
    logo = (f'<img src="{logo_src}" alt="TautiData" width="220" style="display:block;margin:0 auto 8px;">'
            if logo_src else '<div style="font-size:28px;font-weight:800;color:#a855f7;">TautiData</div>')
    lineas = "".join(
        f'<p style="margin:0 0 14px;line-height:1.55;">{html.escape(l)}</p>' for l in h["lineas"]
    )
    return f"""<!doctype html>
<html lang="es"><body style="margin:0;background:#0b0620;font-family:Segoe UI,Helvetica,Arial,sans-serif;color:#ede9fe;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0b0620;">
<tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#160b35;border:1px solid #3b1d7a;border-radius:18px;">
<tr><td style="padding:28px 28px 8px;text-align:center;">
  {logo}
  <div style="color:#c4b5fd;font-size:13px;letter-spacing:.08em;text-transform:uppercase;">Tu horóscopo aceitoso · {fecha_bonita(h["fecha"])}</div>
</td></tr>
<tr><td style="padding:12px 28px 0;">
  <h1 style="margin:8px 0 6px;font-size:24px;color:#ffffff;">¡Hola, {html.escape(nombre)}! {I.emoji_signo(signo)}</h1>
  <p style="margin:0 0 18px;color:#a5b4fc;">Sol en {I.nombre_signo(signo)} · Luna de hoy en {I.nombre_signo(h["luna_hoy"])}</p>
  <p style="margin:0 0 18px;line-height:1.55;">{html.escape(h["intro"])}</p>
  {lineas}
</td></tr>
<tr><td style="padding:6px 28px 20px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
    <td style="background:#24124f;border-radius:12px;padding:12px;text-align:center;width:50%;">
      <div style="font-size:12px;color:#c4b5fd;">Color de la suerte</div>
      <div style="font-size:16px;font-weight:700;color:#fff;">{html.escape(h["color"])}</div></td>
    <td style="width:10px;"></td>
    <td style="background:#0c2a5a;border-radius:12px;padding:12px;text-align:center;width:50%;">
      <div style="font-size:12px;color:#93c5fd;">Número aceitoso</div>
      <div style="font-size:16px;font-weight:700;color:#fff;">{h["numero"]}</div></td>
  </tr></table>
</td></tr>
<tr><td style="padding:0 28px 24px;">
  <div style="border-left:4px solid #38bdf8;background:#120a2e;padding:12px 14px;border-radius:8px;">
    <b style="color:#7dd3fc;">Dato aceitoso del día:</b> {html.escape(h["dato"])}
  </div>
</td></tr>
<tr><td style="padding:0 28px 24px;">
  <div style="background:linear-gradient(135deg,#2a1660,#0c2a5a);border:1px solid #4c2a99;border-radius:14px;padding:16px 18px;">
    <div style="font-size:12px;color:#7dd3fc;letter-spacing:.08em;text-transform:uppercase;">🎧 Tu canción del día</div>
    <div style="font-size:18px;font-weight:800;color:#fff;margin:4px 0 2px;">{html.escape(c["titulo"])}</div>
    <div style="color:#c4b5fd;margin-bottom:8px;">{html.escape(c["artista"])}</div>
    <div style="color:#ddd6fe;font-size:14px;line-height:1.5;margin-bottom:12px;">{html.escape(c["por_que"])}</div>
    <a href="{html.escape(c["youtube"])}" style="display:inline-block;background:#8b2cf5;color:#fff;text-decoration:none;font-weight:700;padding:8px 14px;border-radius:10px;margin-right:6px;">▶ YouTube</a>
    <a href="{html.escape(c["spotify"])}" style="display:inline-block;background:#0ea5e9;color:#fff;text-decoration:none;font-weight:700;padding:8px 14px;border-radius:10px;">Spotify</a>
  </div>
</td></tr>
<tr><td style="padding:0 28px 26px;text-align:center;">
  <a href="{html.escape(APP_URL)}" style="display:inline-block;background:linear-gradient(90deg,#8b2cf5,#0ea5e9);background-color:#8b2cf5;color:#fff;text-decoration:none;font-weight:800;font-size:16px;padding:13px 26px;border-radius:12px;">✨ Abrir TautiAstra</a>
  <div style="color:#a5b4fc;font-size:13px;margin-top:8px;">Mira tu carta completa, tu horóscopo chino y descarga tu tarjeta para historias</div>
</td></tr>
<tr><td style="padding:16px 28px 26px;border-top:1px solid #3b1d7a;text-align:center;font-size:12px;color:#8b7fb8;">
  Datos aceitosos para gente aceitosa ✦ TautiAstra by TautiData<br>
  <a href="{html.escape(APP_URL)}" style="color:#a78bfa;">Abrir TautiAstra</a> ·
  {f'<a href="{html.escape(url_baja)}" style="color:#a78bfa;">Darme de baja con un clic</a>' if url_baja else 'Si ya no quieres recibir estos correos, responde con la palabra "BAJA".'}
</td></tr>
</table></td></tr></table></body></html>"""


def armar_texto(nombre: str, h: dict, url_baja: str = "") -> str:
    return "\n\n".join([
        f"¡Hola, {nombre}! Tu horóscopo aceitoso del {fecha_bonita(h['fecha'])}",
        h["intro"], *h["lineas"],
        f"Color de la suerte: {h['color']} · Número aceitoso: {h['numero']}",
        f"Dato aceitoso del día: {h['dato']}",
        f"🎧 Tu canción del día: {h['cancion']['titulo']} · {h['cancion']['artista']}\n"
        f"{h['cancion']['por_que']}\nYouTube: {h['cancion']['youtube']}\nSpotify: {h['cancion']['spotify']}",
        f"✨ Abre TautiAstra: {APP_URL}",
        "Datos aceitosos para gente aceitosa ✦ TautiData. "
        + (f"Para darte de baja con un clic: {url_baja}" if url_baja else "Responde BAJA para dejar de recibirlo."),
    ])


def construir_mensaje(correo: str, datos: A.DatosNacimiento, remitente: str,
                      canciones_previas: set | None = None) -> tuple[EmailMessage, str, dict]:
    h = A.horoscopo_del_dia(datos, semilla_extra=correo, canciones_previas=canciones_previas)
    nombre = (datos.nombre or "").split()[0] if datos.nombre else "estrella"
    msg = EmailMessage()
    msg["Subject"] = f"{I.emoji_signo(h['signo_solar'])} Tu horóscopo aceitoso de hoy, {nombre}"
    msg["From"] = remitente
    msg["To"] = correo.strip()
    # Encabezados que ayudan a no caer en spam (fecha, id único y cómo darse de baja).
    correo_remitente = parseaddr(remitente)[1] or "tautiastra@localhost"
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=correo_remitente.split("@")[-1])
    msg["Reply-To"] = correo_remitente
    url_baja = S.enlace_baja(correo, APP_URL) if APP_URL else ""
    msg["List-Unsubscribe"] = (f"<{url_baja}>, " if url_baja else "") + f"<mailto:{correo_remitente}?subject=BAJA>"
    msg.set_content(armar_texto(nombre, h, url_baja))

    # El logo va como imagen pública (desde GitHub) en lugar de adjunto: el
    # correo pesa mucho menos y Gmail lo muestra mejor.
    logo = BASE / "assets" / "logo_horizontal.png"
    msg.add_alternative(armar_html(nombre, h, LOGO_URL or None, url_baja), subtype="html")
    vista = armar_html(nombre, h, "data:image/png;base64," + base64.b64encode(logo.read_bytes()).decode()
                       if logo.exists() else None, url_baja)
    return msg, vista, h["cancion"]


def conectar():
    host = env("TAUTI_SMTP_HOST", "smtp.gmail.com")
    puerto = int(env("TAUTI_SMTP_PORT", "465"))
    usuario = env("TAUTI_SMTP_USER")
    clave = env("TAUTI_SMTP_PASSWORD")
    if not usuario or not clave:
        sys.exit("Faltan TAUTI_SMTP_USER y/o TAUTI_SMTP_PASSWORD. Revisa tu archivo .env (mira .env.example).")
    contexto = ssl.create_default_context()
    if puerto == 465:
        srv = smtplib.SMTP_SSL(host, puerto, context=contexto, timeout=30)
    else:
        srv = smtplib.SMTP(host, puerto, timeout=30)
        srv.starttls(context=contexto)
    srv.login(usuario, clave)
    return srv, usuario


def main() -> None:
    ap = argparse.ArgumentParser(description="Envía el horóscopo diario de TautiAstra.")
    ap.add_argument("--vista-previa", action="store_true", help="No envía; guarda los correos en salida_correos/")
    ap.add_argument("--prueba", action="store_true", help="Envía solo un correo de prueba a TAUTI_SMTP_USER")
    ap.add_argument("--forzar", action="store_true", help="Reenvía aunque hoy ya se haya enviado")
    args = ap.parse_args()

    hoy = date.today().isoformat()
    if os.getenv("GITHUB_ACTIONS") and not S.usando_supabase():
        sys.exit("Falta el secreto SUPABASE_DB_URL en GitHub (Settings → Secrets and variables → Actions).")
    activos = S.listar_suscriptores()
    print(f"Base de datos: {'Supabase' if S.usando_supabase() else 'local (carpeta data/)'} · {len(activos)} suscriptor(es) activo(s)")
    if not activos and not args.prueba:
        print("No hay suscriptores activos todavía. Suscríbete desde la app con el botón 🔔.")
        return

    usuario_env = env("TAUTI_SMTP_USER")
    remitente = formataddr((env("TAUTI_REMITENTE", "TautiAstra by TautiData"), usuario_env or "tautiastra@localhost"))

    if args.vista_previa:
        carpeta = BASE / "salida_correos"
        carpeta.mkdir(exist_ok=True)
        for s in activos:
            _, vista, _ = construir_mensaje(s["correo"], A.DatosNacimiento.from_dict(s["datos"]), remitente,
                                            S.canciones_previas(s["correo"]))
            ruta = carpeta / f"{hoy}_{s['correo'].replace('@', '_at_')}.html"
            ruta.write_text(vista, encoding="utf-8")
            print(f"Vista previa guardada: {ruta}")
        return

    # Hay varios intentos programados al día: si ya todos recibieron el de hoy,
    # termina sin conectarse al correo.
    if not args.prueba and not args.forzar and all(s.get("ultimo_envio") == hoy for s in activos):
        print(f"Todos ya recibieron el horóscopo de hoy ({hoy}). Nada que enviar.")
        return

    srv, usuario = conectar()
    try:
        if args.prueba:
            if activos:
                datos, origen = A.DatosNacimiento.from_dict(activos[0]["datos"]), f"los datos de {activos[0]['correo']}"
            else:  # sin suscriptores aún: usamos una persona de ejemplo
                datos = A.DatosNacimiento("Laura Aceitosa", 1997, 3, 21, 8, 15, "Medellín, Colombia",
                                          6.2442, -75.5812, "America/Bogota", "CO")
                origen = "una persona de ejemplo"
            msg, _, _ = construir_mensaje(usuario, datos, remitente)
            srv.send_message(msg)
            print(f"Correo de prueba enviado a {usuario} (con {origen}).")
            return

        enviados = errores = 0
        for s in activos:
            if s.get("ultimo_envio") == hoy and not args.forzar:
                print(f"Ya enviado hoy: {s['correo']}")
                continue
            try:
                msg, _, cancion = construir_mensaje(s["correo"], A.DatosNacimiento.from_dict(s["datos"]), remitente,
                                                    S.canciones_previas(s["correo"]))
                srv.send_message(msg)
                S.marcar_enviado(s["correo"], hoy, cancion)
                enviados += 1
                print(f"✔ Enviado a {s['correo']}")
            except Exception as e:  # sigue con los demás si uno falla
                errores += 1
                print(f"✘ Error con {s['correo']}: {e}")
        print(f"Listo: {enviados} correo(s) enviado(s), {errores} error(es).")
    finally:
        srv.quit()
    if errores:
        sys.exit(1)  # así GitHub marca la ejecución en rojo y te avisa


if __name__ == "__main__":
    main()
