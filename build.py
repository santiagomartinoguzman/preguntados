import os
import sys
import subprocess

RUTA_SCRIPT = os.path.dirname(os.path.abspath(__file__))
NOMBRE_JUEGO = "PreguntadosKids"
SEP = ";" if os.name == "nt" else ":"

ICONO = os.path.join(RUTA_SCRIPT, "imagenes", "icono.ico")
if not os.path.exists(ICONO):
    print("Generando icono.ico...")
    subprocess.run([sys.executable, "-c", f"""
from PIL import Image
img = Image.open(r"{os.path.join(RUTA_SCRIPT, 'imagenes', 'astronauta para logo.png')}")
img.save(r"{ICONO}", format="ICO", sizes=[(256, 256)])
"""], check=True)

OPTS = [
    "--onefile",
    "--noconsole",
    f"--name={NOMBRE_JUEGO}",
    f"--icon={ICONO}",
    "--add-data", f"{os.path.join(RUTA_SCRIPT, 'imagenes')}{SEP}imagenes",
    "--add-data", f"{os.path.join(RUTA_SCRIPT, 'fuentes')}{SEP}fuentes",
    "--add-data", f"{os.path.join(RUTA_SCRIPT, 'gif')}{SEP}gif",
    "--add-data", f"{os.path.join(RUTA_SCRIPT, 'sonidos_cache')}{SEP}sonidos_cache",
    "--add-data", f"{os.path.join(RUTA_SCRIPT, 'preguntas.json')}{SEP}.",
    "--hidden-import", "pygame",
    "--hidden-import", "PIL",
    "--hidden-import", "PIL.Image",
    "--hidden-import", "edge_tts",
    "--hidden-import", "asyncio",
    "--hidden-import", "hashlib",
    "--hidden-import", "json",
    "--hidden-import", "random",
    "--hidden-import", "math",
    os.path.join(RUTA_SCRIPT, "preguntados_espacio.py"),
]

def compilar(comando_base, desc):
    print(f"\n=== Compilando con {desc} ===")
    cmd = comando_base + ["-m", "PyInstaller"] + OPTS
    try:
        subprocess.run(cmd, cwd=RUTA_SCRIPT, check=True, timeout=600)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"Falló: {e}")
        return False

# Prioridad 1: Wine (genera .exe para Windows)
try:
    r = subprocess.run(["wine", "python", "-c", "import PyInstaller"],
                       capture_output=True, text=True, timeout=15)
    if r.returncode == 0:
        print("Wine + Windows Python detectado. Compilando .exe...")
        if compilar(["wine", "python"], "Wine + Windows Python"):
            print(f"\nEXE generado: {os.path.join(RUTA_SCRIPT, 'dist', NOMBRE_JUEGO + '.exe')}")
            sys.exit(0)
except FileNotFoundError:
    pass

# Prioridad 2: Native Python
print("NOTA: Wine no disponible. Para generar .exe de Windows, instale Wine y Python Windows.")
print("Compilando binario nativo...")
if not compilar([sys.executable], f"Python nativo ({sys.executable})"):
    print("ERROR: No se pudo compilar. Asegúrate de tener PyInstaller instalado:")
    print("  pip install pyinstaller")
    sys.exit(1)

ext = ""
if os.name == "nt":
    ext = ".exe"
print(f"\nCompilación exitosa: {os.path.join(RUTA_SCRIPT, 'dist', NOMBRE_JUEGO + ext)}")
