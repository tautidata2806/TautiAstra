# TautiAstra ✦ carta astral aceitosa by TautiData

> Datos aceitosos para gente aceitosa 🔮

App en **Python + Streamlit** que:

1. Pide **nombre, fecha, hora y lugar de nacimiento**.
2. Calcula y dibuja la **carta natal** (rueda completa, posiciones, casas y aspectos) con Kerykeion y las efemérides suizas.
3. Muestra la **lectura**: Sol, Luna y Ascendente, cada planeta en su signo y casa, aspectos destacados, elemento dominante y fase lunar.
4. Muestra el **horóscopo de hoy**, calculado con los tránsitos del día sobre *tu* carta (no es genérico por signo).
   Incluye **🎧 tu canción del día**: se elige según el elemento de la Luna de hoy y si tus tránsitos están armoniosos o tensos, sale de un catálogo de 386 canciones, **nunca se le repite a un suscriptor** hasta que haya escuchado todo el catálogo (casi un año), y trae enlaces a YouTube y Spotify (sin claves ni APIs).
5. Muestra tu **horóscopo chino** (animal + elemento), respetando la fecha del Año Nuevo Chino: si naciste en enero o principios de febrero, te toca el animal del año anterior.
6. Pestaña **📲 Para tu historia**: genera una tarjeta vertical (1080×1920) con Sol, Luna, Ascendente y animal chino, lista para subir a Instagram.
7. Guarda en **Supabase (PostgreSQL)** cada carta calculada (si la persona acepta) y los suscriptores, para que hagas analítica.
8. Tiene una **campanita 🔔** para suscribirse con el correo y recibir ese horóscopo **todos los días por email**.

## Archivos

| Archivo | Qué hace |
|---|---|
| `app.py` | La app de Streamlit (interfaz). |
| `astro_core.py` | Cálculos: lugar → coordenadas, carta, lectura y horóscopo diario. |
| `interpretaciones.py` | **Todos los textos** de la lectura. Edítalo para cambiar el tono. |
| `almacen.py` | Guarda cartas, suscriptores y canciones enviadas: en Supabase si hay `SUPABASE_DB_URL`, si no en `data/`. |
| `supabase_tablas.sql` | Crea las tablas y vistas en Supabase (pégalo en el SQL Editor). |
| `horoscopo_chino.py` | Animal y elemento chino, con la tabla de fechas del Año Nuevo Chino 1900–2100. |
| `tarjeta.py` | Dibuja la tarjeta para historias de Instagram (usa `assets/fuentes/` y `assets/chino/`). |
| `assets/canciones.csv` | Catálogo de canciones del día (edítalo en Excel). |
| `suscriptores.py` | Archivo antiguo, ya no se usa (puedes borrarlo). |
| `enviar_horoscopo.py` | Script que envía el correo diario. |
| `enviar_horoscopo.bat` | Atajo para programar el envío en Windows. |
| `.env.example` | Plantilla de credenciales del correo (cópiala como `.env`). |
| `assets/` | Logos y avatar de TautiData. |
| `.streamlit/config.toml` | Tema oscuro morado. |

## 1. Correrla en Positron

Necesitas **Python 3.12 o superior**.

1. Abre la carpeta `TautiAstra` en Positron (*File → Open Folder*).
2. Crea un entorno: paleta de comandos (`Ctrl+Shift+P`) → **Python: Create Environment** → *Venv* → elige Python 3.12+. Cuando pregunte, marca `requirements.txt` para instalar las dependencias.
   Si prefieres la terminal de Positron:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Abre `app.py` y dale al botón **▶ Run App** de la esquina superior derecha (Positron reconoce que es Streamlit), o en la terminal:
   ```powershell
   streamlit run app.py
   ```
4. Se abre en el visor de Positron o en `http://localhost:8501`.

**Cómo se usa:** llena tus datos en la barra lateral → escribe la ciudad y dale **🔎 Buscar lugar** → elige la opción correcta → **✨ Calcular mi carta**.
Si no hay internet para buscar la ciudad, abre *Coordenadas manuales* y pon latitud y longitud (la zona horaria se calcula sola).

## 2. Activar el horóscopo diario por correo

La suscripción (botón 🔔) **guarda** el correo y los datos de nacimiento en Supabase (o en `data/` si aún no lo configuras, ver sección 3). El envío lo hace otro script, que tiene que correr una vez al día. Para eso necesitas dos cosas:

### a) Una cuenta de correo que envíe (credenciales)

Con Gmail (recomendado):

1. Activa la verificación en dos pasos en tu cuenta de Google.
2. Crea una **contraseña de aplicación** en <https://myaccount.google.com/apppasswords> (16 letras). No uses tu contraseña normal.
3. Copia `.env.example` como `.env` y llena `TAUTI_SMTP_USER` (tu Gmail) y `TAUTI_SMTP_PASSWORD` (la contraseña de aplicación).

El `.env` está en `.gitignore`: no lo subas a ningún lado.

Pruébalo en la terminal:

```powershell
python enviar_horoscopo.py --vista-previa   # no envía nada, guarda el correo en salida_correos/ para verlo
python enviar_horoscopo.py --prueba         # te envía un correo de prueba a ti mismo
python enviar_horoscopo.py                  # envío real a todos los suscriptores
```

El script no envía dos veces el mismo día a la misma persona (usa `--forzar` si quieres reenviar).

Cada correo trae un enlace **"Darme de baja con un clic"**. Abre la app, desactiva a la persona en Supabase y le muestra la confirmación (con botón para arrepentirse). El enlace va firmado con una llave que sale de tu `SUPABASE_DB_URL`, así que nadie puede dar de baja a otra persona inventándose el enlace. Para eso, la `SUPABASE_DB_URL` de los Secrets de GitHub y la de Streamlit deben ser idénticas.

### b) Algo que lo corra todos los días

El correo sale solo si **algo ejecuta el script diariamente**. Opciones:

- **Tu PC con Windows (lo más fácil):** abre PowerShell y crea la tarea (cambia la ruta por la de tu carpeta):
  ```powershell
  schtasks /Create /SC DAILY /ST 07:00 /TN "TautiAstra Horoscopo" /TR "\"C:\ruta\a\TautiAstra\enviar_horoscopo.bat\""
  ```
  O hazlo a mano en el *Programador de tareas* → *Crear tarea básica* → Diariamente → Iniciar programa → `enviar_horoscopo.bat`.
  Ojo: el PC tiene que estar **encendido** a esa hora (si estaba apagado, en las propiedades de la tarea marca *"Ejecutar la tarea lo antes posible si se perdió un inicio programado"*). El resultado queda en `envios.log`.
- **En la nube con GitHub Actions (lo que usamos):** el archivo `.github/workflows/horoscopo_diario.yml` envía los correos **todos los días temprano en la mañana (desde las 5 a. m., hora Colombia)** sin que tu PC esté prendido. Como GitHub retrasa mucho las tareas programadas, hay varios intentos entre las 5 y las 9 a. m.: el primero que arranque envía y los demás no repiten correos. Lee los suscriptores y el historial de canciones desde Supabase. Para activarlo:
  1. En tu repositorio de GitHub: **Add file → Create new file**. En el nombre escribe exactamente `.github/workflows/horoscopo_diario.yml` (al escribir `/` GitHub crea las carpetas), pega el contenido del archivo y dale **Commit changes**.
  2. **Settings → Secrets and variables → Actions → New repository secret**. Crea estos 6, con los mismos valores de tu `.env`: `TAUTI_SMTP_HOST`, `TAUTI_SMTP_PORT`, `TAUTI_SMTP_USER`, `TAUTI_SMTP_PASSWORD`, `TAUTI_REMITENTE` y `SUPABASE_DB_URL`.
  3. Pestaña **Actions** → *Horóscopo diario* → **Run workflow** → modo `prueba`. Te debe llegar un correo. Desde ahí sale solo cada mañana.
  4. Si algo falla, la ejecución queda en rojo en *Actions* y GitHub te avisa por correo.
  Notas: GitHub puede arrancar las tareas programadas con mucho retraso (hasta horas), por eso hay varios intentos. En repositorios públicos, pausa las tareas programadas si pasan 60 días sin cambios en el repo; si pasa, la reactivas en Actions con un clic.

La app publicada en Streamlit Community Cloud permite que cualquiera se suscriba desde el celular. Allá las credenciales van en *Secrets* (no en `.env`).

## 3. Base de datos en Supabase

Todo se guarda en tu Supabase: cada carta calculada (solo si la persona marca *"Acepto que TautiData guarde estos datos"*), cada suscriptor y cada canción enviada.

1. Entra a <https://supabase.com>, crea una cuenta y un **New project**. Región sugerida: *South America (São Paulo)*. **Guarda la contraseña de la base de datos** que te pide.
2. En el menú izquierdo abre **SQL Editor** → *New query*, pega todo el contenido de `supabase_tablas.sql` y dale **Run**. Se crean:
   - `cartas_calculadas`: una fila por cada carta calculada (nombre, fecha, hora, lugar, coordenadas y signos Sol, Luna, Ascendente y elemento dominante).
   - `suscriptores`: correo, datos de nacimiento, signos, si está activo y el último envío.
   - `canciones_enviadas`: qué canción recibió cada quien y cuándo.
   - Vistas listas para análisis: `v_cartas_por_signo_sol`, `v_cartas_por_dia` y `v_suscriptores_activos`.
3. Arriba en el proyecto, botón **Connect** → *Connection string* → elige **Session pooler**, que funciona en cualquier red de internet. Copia la URI.
4. En tu `.env` pega esa URI en `SUPABASE_DB_URL` y reemplaza `[YOUR-PASSWORD]` por tu contraseña.
5. Reinstala dependencias (`pip install -r requirements.txt`, ahora incluye `psycopg`) y reinicia la app.
6. Prueba: calcula una carta con la casilla marcada y mírala en **Table Editor → cartas_calculadas**. El script de correo también avisa al iniciar: `Base de datos: Supabase · N suscriptor(es)`.

Si `SUPABASE_DB_URL` está vacío, todo sigue funcionando y se guarda en la carpeta `data/`.

**Para hacer analítica desde Positron**, usa la misma URI:

```python
import os, pandas as pd, psycopg
from dotenv import load_dotenv
load_dotenv()
with psycopg.connect(os.environ["SUPABASE_DB_URL"]) as con:
    cartas = pd.read_sql("select * from cartas_calculadas", con)
```

(En R: `DBI::dbConnect(RPostgres::Postgres(), ...)` con el host, usuario y clave de esa misma cadena.)

**Seguridad y privacidad:** las tablas tienen RLS activado sin políticas públicas, así que nadie puede leerlas con las llaves públicas de Supabase. Tu app entra con la cadena de conexión, que vive solo en tu `.env`. Como guardas datos personales, en Colombia aplica la Ley 1581 de 2012 (habeas data): la app pide consentimiento explícito antes de guardar. Si alguien te pide borrar sus datos, hazlo en el Table Editor. En el plan gratis, Supabase puede pausar el proyecto si pasa una semana sin actividad. Si pasa, lo reactivas desde el panel con un clic.

## 4. Personalizar

- Textos y tono: `interpretaciones.py` (signos, planetas, casas, aspectos, consejos, colores de la suerte y "datos aceitosos").
- Dato aceitoso del día: `assets/datos_aceitosos.csv` (366 frases; cada persona recibe su propio orden aleatorio y no se le repite ninguna en el año. Columnas `mes, dia, frase`; cámbialas en Excel y guarda como CSV UTF-8).
- Canciones del día: `assets/canciones.csv`. Cada fila es `elemento, tono, artista, cancion`, con elemento = Fuego/Tierra/Aire/Agua y tono = fluye (días armoniosos) o reto (días con fricción). Agrega todas las filas que quieras y guarda como **CSV UTF-8**. Entre más canciones, más tiempo pasa sin repetir.
- Colores y estilo: el bloque `<style>` al inicio de `app.py` y `.streamlit/config.toml`.
- Correo: la función `armar_html` en `enviar_horoscopo.py`.

## Notas

- Kerykeion tiene licencia **AGPL-3.0**: para uso personal no hay problema; si publicas la app como servicio, debes compartir el código fuente.
- La búsqueda de ciudades usa OpenStreetMap (Nominatim), que es gratis pero pide no abusar (máx. ~1 búsqueda por segundo).
- Hecho para divertirse ✨, no para tomar decisiones médicas ni financieras.
