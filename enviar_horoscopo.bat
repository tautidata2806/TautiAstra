@echo off
REM Envia el horoscopo diario de TautiAstra. Programalo con el Programador de tareas de Windows.
cd /d "%~dp0"
set PYTHONUTF8=1
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" enviar_horoscopo.py >> envios.log 2>&1
) else (
  python enviar_horoscopo.py >> envios.log 2>&1
)
