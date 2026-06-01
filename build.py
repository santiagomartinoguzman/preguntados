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

def add_data(archivos):
    for src, dst in archivos:
        OPTS.extend(["--add-data", f"{src}{SEP}{dst}"])

OPTS = [
    "--onefile",
    "--noconsole",
    f"--name={NOMBRE_JUEGO}",
    f"--icon={ICONO}",
]

IMG = os.path.join(RUTA_SCRIPT, "imagenes")
add_data([
    (os.path.join(IMG, f), "imagenes") for f in [
        "espacio (1).png", "espacio (8).png",
        "FONDO JUEGO.png", "FONDO PARA PREGUNTAS.png",
        "sol.png", "luna.png", "saturno.png", "marte.png",
        "estrella.png", "tierra.png", "nave.png", "barco.png",
        "auto.png", "nube.png", "BOLA DE FUEGO.png",
        "astronauta.png", "cavernicola.png", "futbolista.png",
        "arco iris.png", "planeta anillos.png", "planeta tierra.png",
        "planeta malo.png", "logo_nacional.png", "planeta luna.png",
        "plato volador.png", "caballo.png", "bicicleta.png", "lupa.png",
        "telescopio mejor.png", "lentes de sol.png", "orbita.png",
        "autopista.png", "tobogan.png",
    ]
])

FNT = os.path.join(RUTA_SCRIPT, "fuentes")
add_data([
    (os.path.join(FNT, "matcha", "Matcha Cih.ttf"), "fuentes/matcha"),
    (os.path.join(FNT, "dacomment", "Dacomment.ttf"), "fuentes/dacomment"),
    (os.path.join(FNT, "trend", "Trend Bold.otf"), "fuentes/trend"),
    (os.path.join(FNT, "mochi", "Mochi Green.otf"), "fuentes/mochi"),
    (os.path.join(FNT, "coolvetica", "Coolvetica Rg.otf"), "fuentes/coolvetica"),
])

GIF = os.path.join(RUTA_SCRIPT, "gif")
add_data([
    (os.path.join(GIF, f), "gif") for f in [
        "nave dando vueltas al planeta.gif.gif",
        "luna y estrellas.gif.gif",
        "nave alrededor de la tierra.gif.gif",
        "osito astronauta ok.gif.gif",
        "luna.gif.gif", "sol.gif.gif", "plato volador.gif.gif",
        "mundo luna.gif.gif", "satelite alrededor de la tierra.gif.gif",
    ]
])

add_data([
    (os.path.join(RUTA_SCRIPT, "preguntas.json"), "."),
])

OPTS.extend([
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
])

def compilar(comando_base, desc):
    print(f"\n=== Compilando con {desc} ===")
    cmd = comando_base + ["-m", "PyInstaller"] + OPTS
    try:
        subprocess.run(cmd, cwd=RUTA_SCRIPT, check=True, timeout=600)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"Falló: {e}")
        return False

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

print("NOTA: Wine no disponible. Compilando binario nativo...")
if not compilar([sys.executable], f"Python nativo ({sys.executable})"):
    print("ERROR: Asegúrate de tener PyInstaller: pip install pyinstaller")
    sys.exit(1)

ext = ".exe" if os.name == "nt" else ""
print(f"\nCompilación exitosa: {os.path.join(RUTA_SCRIPT, 'dist', NOMBRE_JUEGO + ext)}")
