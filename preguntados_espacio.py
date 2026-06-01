# -*- coding: utf-8 -*-
import pygame
import random
import math
import json
import sys
import os
import hashlib
import asyncio

try:
    import edge_tts
    TTS_DISPONIBLE = True
except ImportError:
    TTS_DISPONIBLE = False
    print("Aviso: Para escuchar las voces, necesitas instalar edge-tts -> pip install edge-tts")

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)

if getattr(sys, 'frozen', False):
    ruta_script = sys._MEIPASS
else:
    ruta_script = os.path.dirname(os.path.abspath(__file__))

carpeta_sonidos = os.path.join(ruta_script, "sonidos_cache")
if not os.path.exists(carpeta_sonidos):
    os.makedirs(carpeta_sonidos)

sonidos_preguntas = {}

async def generar_audio(texto, archivo_mp3):
    # Usamos la voz argentina masculina "Tomas" y le subimos un poco el tono (pitch) para que suene más a niño
    if TTS_DISPONIBLE:
        comunicar = edge_tts.Communicate(texto, "es-AR-TomasNeural", rate="+5%", pitch="+25Hz")
        await comunicar.save(archivo_mp3)

def cargar_y_pregenerar_voces(preguntas):
    print("Verificando caché de voces...")
    
    textos_a_generar = set()
    
    for p in preguntas:
        textos_a_generar.add(p["pregunta"])
        if "explicacion_correcta" in p:
            textos_a_generar.add(p["explicacion_correcta"])
        if "explicacion_incorrecta" in p:
            textos_a_generar.add(p["explicacion_incorrecta"])
    
    textos_a_generar.add("¡Eres un experto del espacio! 🌟")
    textos_a_generar.add("¡Muy bien! ¡Sigue aprendiendo! 🚀")
    textos_a_generar.add("¡Sigue intentando! ¡Tú puedes! 💪")
    textos_a_generar.add("¡GANASTE! FELICITACIONES!!!")
    textos_a_generar.add("VUELVE A INTENTARLO!!!")
    
    if TTS_DISPONIBLE:
        async def _generar_faltantes():
            tareas = []
            for texto in textos_a_generar:
                hash_texto = hashlib.md5(texto.encode('utf-8')).hexdigest()
                archivo_mp3 = os.path.join(carpeta_sonidos, f"pregunta_{hash_texto}.mp3")
                if not os.path.exists(archivo_mp3):
                    tareas.append(generar_audio(texto, archivo_mp3))
            if tareas:
                print(f"Generando {len(tareas)} audios con edge-tts...")
                await asyncio.gather(*tareas)
        asyncio.run(_generar_faltantes())
        
    for texto in textos_a_generar:
        hash_texto = hashlib.md5(texto.encode('utf-8')).hexdigest()
        archivo_mp3 = os.path.join(carpeta_sonidos, f"pregunta_{hash_texto}.mp3")
        try:
            sonidos_preguntas[texto] = pygame.mixer.Sound(archivo_mp3)
        except Exception as e:
            print(f"No se pudo cargar audio para: {texto[:30]}... ({e})")

carpeta_imagenes = os.path.join(ruta_script, "imagenes")
carpeta_fuentes = os.path.join(ruta_script, "fuentes")

imagenes = {}
imagenes_escaladas = {}
imagen_fondo = None
imagen_fondo_juego = None
imagen_fondo_preguntas = None
logo_nacional = None
fuentes_personalizadas = {}

def cargar_fuentes():
    global fuentes_personalizadas
    ruta_fuentes = os.path.join(ruta_script, "fuentes")
    try:
        fuentes_personalizadas["titulo"] = pygame.font.Font(os.path.join(ruta_fuentes, "matcha", "Matcha Cih.ttf"), 72)
        fuentes_personalizadas["subtitulo_titulo"] = pygame.font.Font(os.path.join(ruta_fuentes, "matcha", "Matcha Cih.ttf"), 36)
    except:
        pass
    try:
        fuentes_personalizadas["pregunta"] = pygame.font.Font(os.path.join(ruta_fuentes, "matcha", "Matcha Cih.ttf"), 48)
    except:
        fuentes_personalizadas["pregunta"] = pygame.font.SysFont("Arial", 48, bold=True)
    try:
        fuente_opt = pygame.font.Font(os.path.join(ruta_fuentes, "dacomment", "Dacomment.ttf"), 28)
        # Verificar que la fuente soporte caracteres acentuados
        if fuente_opt.render("Ó", True, (0, 0, 0)).get_width() < 10:
            fuente_opt = pygame.font.SysFont("Comic Sans MS", 24)
        fuentes_personalizadas["opcion"] = fuente_opt
    except:
        pass
    try:
        fuentes_personalizadas["mensaje"] = pygame.font.Font(os.path.join(ruta_fuentes, "trend", "Trend Bold.otf"), 32)
    except:
        pass
    try:
        fuentes_personalizadas["puntaje"] = pygame.font.Font(os.path.join(ruta_fuentes, "mochi", "Mochi Green.otf"), 22)
    except:
        fuentes_personalizadas["puntaje"] = pygame.font.SysFont("Comic Sans MS", 22)
    try:
        fuentes_personalizadas["firma"] = pygame.font.Font(os.path.join(ruta_fuentes, "dacomment", "Dacomment.ttf"), 18)
    except:
        pass
    try:
        fuentes_personalizadas["explicacion"] = pygame.font.Font(os.path.join(ruta_fuentes, "coolvetica", "Coolvetica Rg.otf"), 29)
    except:
        pass
    try:
        fuentes_personalizadas["puntaje_go"] = pygame.font.Font(os.path.join(ruta_fuentes, "matcha", "Matcha Cih.ttf"), 56)
    except:
        pass
    try:
        fuentes_personalizadas["ganaste"] = pygame.font.Font(os.path.join(ruta_fuentes, "trend", "Trend Bold.otf"), 90)
    except:
        pass
    try:
        fuentes_personalizadas["vuelve"] = pygame.font.Font(os.path.join(ruta_fuentes, "trend", "Trend Bold.otf"), 100)
    except:
        pass

cargar_fuentes()

def cargar_imagenes():
    global imagenes, imagen_fondo, imagen_fondo_juego, imagen_fondo_preguntas, imagen_fondo_game_over, logo_nacional
    try:
        imagen_fondo = pygame.image.load(os.path.join(carpeta_imagenes, "espacio (1).png"))
        imagen_fondo = pygame.transform.scale(imagen_fondo, (ANCHO + 400, ALTO + 200))
    except:
        pass
    try:
        imagen_fondo_game_over = pygame.image.load(os.path.join(carpeta_imagenes, "espacio (8).png"))
        imagen_fondo_game_over = pygame.transform.scale(imagen_fondo_game_over, (ANCHO, ALTO))
    except:
        imagen_fondo_game_over = None
    try:
        imagen_fondo_juego = pygame.image.load(os.path.join(carpeta_imagenes, "FONDO JUEGO.png"))
        imagen_fondo_juego = pygame.transform.scale(imagen_fondo_juego, (ANCHO, ALTO))
    except:
        imagen_fondo_juego = None
    try:
        imagen_fondo_preguntas = pygame.image.load(os.path.join(carpeta_imagenes, "FONDO PARA PREGUNTAS.png"))
        imagen_fondo_preguntas = pygame.transform.scale(imagen_fondo_preguntas, (ANCHO, ALTO))
    except:
        imagen_fondo_preguntas = None
    try:
        imagenes["sol"] = pygame.image.load(os.path.join(carpeta_imagenes, "sol.png"))
        imagenes["sol"] = pygame.transform.scale(imagenes["sol"], (420, 420))
    except:
        pass
    try:
        imagenes["luna"] = pygame.image.load(os.path.join(carpeta_imagenes, "luna.png"))
        imagenes["luna"] = pygame.transform.scale(imagenes["luna"], (420, 420))
    except:
        pass
    try:
        imagenes["saturno"] = pygame.image.load(os.path.join(carpeta_imagenes, "saturno.png"))
        imagenes["saturno"] = pygame.transform.scale(imagenes["saturno"], (100, 100))
    except:
        pass
    try:
        imagenes["marte"] = pygame.image.load(os.path.join(carpeta_imagenes, "marte.png"))
        imagenes["marte"] = pygame.transform.scale(imagenes["marte"], (100, 100))
    except:
        pass
    try:
        imagenes["estrellas"] = pygame.image.load(os.path.join(carpeta_imagenes, "estrella.png"))
        imagenes["estrellas"] = pygame.transform.scale(imagenes["estrellas"], (100, 100))
    except:
        pass
    try:
        imagenes["tierra"] = pygame.image.load(os.path.join(carpeta_imagenes, "tierra.png"))
        imagenes["tierra"] = pygame.transform.scale(imagenes["tierra"], (100, 100))
    except:
        pass
    try:
        imagenes["cohete"] = pygame.image.load(os.path.join(carpeta_imagenes, "nave.png"))
        imagenes["cohete"] = pygame.transform.scale(imagenes["cohete"], (100, 100))
    except:
        pass
    try:
        imagenes["barco"] = pygame.image.load(os.path.join(carpeta_imagenes, "barco.png"))
        imagenes["barco"] = pygame.transform.scale(imagenes["barco"], (420, 420))
    except:
        pass
    try:
        imagenes["avion"] = pygame.image.load(os.path.join(carpeta_imagenes, "nave.png"))
        imagenes["avion"] = pygame.transform.scale(imagenes["avion"], (100, 100))
    except:
        pass
    try:
        imagenes["nave"] = pygame.image.load(os.path.join(carpeta_imagenes, "nave.png"))
        imagenes["nave"] = pygame.transform.scale(imagenes["nave"], (420, 420))
    except:
        pass
    try:
        imagenes["auto"] = pygame.image.load(os.path.join(carpeta_imagenes, "auto.png"))
        imagenes["auto"] = pygame.transform.scale(imagenes["auto"], (420, 420))
    except:
        pass
    try:
        imagenes["nube"] = pygame.image.load(os.path.join(carpeta_imagenes, "nube.png"))
        imagenes["nube"] = pygame.transform.scale(imagenes["nube"], (420, 420))
    except:
        pass
    try:
        imagenes["bola_fuego"] = pygame.image.load(os.path.join(carpeta_imagenes, "BOLA DE FUEGO.png"))
        imagenes["bola_fuego"] = pygame.transform.scale(imagenes["bola_fuego"], (420, 420))
    except:
        pass
    try:
        imagenes["astronauta"] = pygame.image.load(os.path.join(carpeta_imagenes, "astronauta.png"))
        imagenes["astronauta"] = pygame.transform.scale(imagenes["astronauta"], (420, 420))
    except:
        pass
    try:
        imagenes["cavernicola"] = pygame.image.load(os.path.join(carpeta_imagenes, "cavernicola.png"))
        imagenes["cavernicola"] = pygame.transform.scale(imagenes["cavernicola"], (420, 420))
    except:
        pass
    try:
        imagenes["futbolista"] = pygame.image.load(os.path.join(carpeta_imagenes, "futbolista.png"))
        imagenes["futbolista"] = pygame.transform.scale(imagenes["futbolista"], (420, 420))
    except:
        pass
    try:
        imagenes["arcoiris"] = pygame.image.load(os.path.join(carpeta_imagenes, "arco iris.png"))
        imagenes["arcoiris"] = pygame.transform.scale(imagenes["arcoiris"], (420, 420))
    except:
        pass
    try:
        imagenes["estrella"] = pygame.image.load(os.path.join(carpeta_imagenes, "estrella.png"))
        imagenes["estrella"] = pygame.transform.scale(imagenes["estrella"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_anillos"] = pygame.image.load(os.path.join(carpeta_imagenes, "planeta anillos.png"))
        imagenes["planeta_anillos"] = pygame.transform.scale(imagenes["planeta_anillos"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_tierra"] = pygame.image.load(os.path.join(carpeta_imagenes, "planeta tierra.png"))
        imagenes["planeta_tierra"] = pygame.transform.scale(imagenes["planeta_tierra"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_malo"] = pygame.image.load(os.path.join(carpeta_imagenes, "planeta malo.png"))
        imagenes["planeta_malo"] = pygame.transform.scale(imagenes["planeta_malo"], (420, 420))
    except:
        pass
    try:
        logo_nacional = pygame.image.load(os.path.join(carpeta_imagenes, "logo_nacional.png"))
        orig_w, orig_h = logo_nacional.get_size()
        proporcion = min(120 / orig_w, 120 / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        logo_nacional = escalar_imagen_seguro(logo_nacional, nuevo_w, nuevo_h)
    except:
        logo_nacional = None
    try:
        imagenes["planeta_luna"] = pygame.image.load(os.path.join(carpeta_imagenes, "planeta luna.png"))
        imagenes["planeta_luna"] = pygame.transform.scale(imagenes["planeta_luna"], (420, 420))
    except:
        pass
    try:
        imagenes["plato_volador"] = pygame.image.load(os.path.join(carpeta_imagenes, "plato volador.png"))
        imagenes["plato_volador"] = pygame.transform.scale(imagenes["plato_volador"], (420, 420))
    except:
        pass
    try:
        imagenes["caballo"] = pygame.image.load(os.path.join(carpeta_imagenes, "caballo.png"))
        imagenes["caballo"] = pygame.transform.scale(imagenes["caballo"], (420, 420))
    except:
        pass
    try:
        imagenes["bicicleta"] = pygame.image.load(os.path.join(carpeta_imagenes, "bicicleta.png"))
        imagenes["bicicleta"] = pygame.transform.scale(imagenes["bicicleta"], (420, 420))
    except:
        pass
    try:
        imagenes["lupa"] = pygame.image.load(os.path.join(carpeta_imagenes, "lupa.png"))
        imagenes["lupa"] = pygame.transform.scale(imagenes["lupa"], (420, 420))
    except:
        pass
    try:
        imagenes["telescopio_mejor"] = pygame.image.load(os.path.join(carpeta_imagenes, "telescopio mejor.png"))
        imagenes["telescopio_mejor"] = pygame.transform.scale(imagenes["telescopio_mejor"], (420, 420))
    except:
        pass
    try:
        imagenes["lentes_de_sol"] = pygame.image.load(os.path.join(carpeta_imagenes, "lentes de sol.png"))
        imagenes["lentes_de_sol"] = pygame.transform.scale(imagenes["lentes_de_sol"], (420, 420))
    except:
        pass
    try:
        imagenes["orbita"] = pygame.image.load(os.path.join(carpeta_imagenes, "orbita.png"))
        imagenes["orbita"] = pygame.transform.scale(imagenes["orbita"], (420, 420))
    except:
        pass
    try:
        imagenes["autopista"] = pygame.image.load(os.path.join(carpeta_imagenes, "autopista.png"))
        imagenes["autopista"] = pygame.transform.scale(imagenes["autopista"], (420, 420))
    except:
        pass
    try:
        imagenes["tobogan"] = pygame.image.load(os.path.join(carpeta_imagenes, "tobogan.png"))
        imagenes["tobogan"] = pygame.transform.scale(imagenes["tobogan"], (420, 420))
    except:
        pass

cargar_imagenes()

# --- Cargar GIF animado de la nave dando vueltas al planeta ---
try:
    from PIL import Image
    ruta_gif = os.path.join(ruta_script, "gif", "nave dando vueltas al planeta.gif.gif")
    marcianito_frames_pil = []
    with Image.open(ruta_gif) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                marcianito_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if marcianito_frames_pil:
        print(f"Nave animada cargada: {len(marcianito_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF de la nave: {e}")
    marcianito_frames_pil = []

MARCIONITO_DURACION_FRAME = 140  # ms por frame

# --- Cargar GIF animado de luna y estrellas ---
try:
    ruta_gif_luna = os.path.join(ruta_script, "gif", "luna y estrellas.gif.gif")
    luna_frames_pil = []
    with Image.open(ruta_gif_luna) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                luna_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if luna_frames_pil:
        print(f"Luna y estrellas animada cargada: {len(luna_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF luna y estrellas: {e}")
    luna_frames_pil = []

LUNA_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado de nave alrededor de la tierra ---
try:
    ruta_gif_tierra = os.path.join(ruta_script, "gif", "nave alrededor de la tierra.gif.gif")
    tierra_frames_pil = []
    with Image.open(ruta_gif_tierra) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                tierra_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if tierra_frames_pil:
        print(f"Nave alrededor de la tierra cargada: {len(tierra_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF nave alrededor de la tierra: {e}")
    tierra_frames_pil = []

TIERRA_DURACION_FRAME = 30  # ms por frame

# --- Cargar GIF animado del osito astronauta ---
try:
    ruta_gif_astronauta = os.path.join(ruta_script, "gif", "osito astronauta ok.gif.gif")
    astronauta_frames_pil = []
    with Image.open(ruta_gif_astronauta) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                astronauta_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if astronauta_frames_pil:
        print(f"Osito astronauta animado cargado: {len(astronauta_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF del osito astronauta: {e}")
    astronauta_frames_pil = []

ASTRONAUTA_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado de la luna ---
try:
    ruta_gif_luna_sola = os.path.join(ruta_script, "gif", "luna.gif.gif")
    luna_sola_frames_pil = []
    with Image.open(ruta_gif_luna_sola) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                luna_sola_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if luna_sola_frames_pil:
        print(f"Luna GIF animada cargada: {len(luna_sola_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF de la luna: {e}")
    luna_sola_frames_pil = []

LUNA_SOLA_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado del sol ---
try:
    from PIL import Image
    ruta_gif_sol = os.path.join(ruta_script, "gif", "sol.gif.gif")
    sol_frames_pil = []
    with Image.open(ruta_gif_sol) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                sol_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if sol_frames_pil:
        print(f"Sol animado cargado: {len(sol_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF del sol: {e}")
    sol_frames_pil = []

SOL_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado del plato volador ---
try:
    ruta_gif_plato = os.path.join(ruta_script, "gif", "plato volador.gif.gif")
    plato_frames_pil = []
    with Image.open(ruta_gif_plato) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                plato_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if plato_frames_pil:
        print(f"Plato volador animado cargado: {len(plato_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF del plato volador: {e}")
    plato_frames_pil = []

PLATO_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado de mundo luna ---
try:
    ruta_gif_mundo_luna = os.path.join(ruta_script, "gif", "mundo luna.gif.gif")
    mundo_luna_frames_pil = []
    with Image.open(ruta_gif_mundo_luna) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                mundo_luna_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if mundo_luna_frames_pil:
        print(f"Mundo luna animado cargado: {len(mundo_luna_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF del mundo luna: {e}")
    mundo_luna_frames_pil = []

MUNDO_LUNA_DURACION_FRAME = 100  # ms por frame

# --- Cargar GIF animado de satelite alrededor de la tierra ---
try:
    ruta_gif_satelite = os.path.join(ruta_script, "gif", "satelite alrededor de la tierra.gif.gif")
    satelite_frames_pil = []
    with Image.open(ruta_gif_satelite) as img:
        try:
            while True:
                frame = img.copy().convert("RGBA")
                frame_data = frame.tobytes()
                size = frame.size
                pygame_frame = pygame.image.frombytes(frame_data, size, "RGBA")
                satelite_frames_pil.append(pygame_frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
    if satelite_frames_pil:
        print(f"Satelite animado cargado: {len(satelite_frames_pil)} frames")
except Exception as e:
    print(f"No se pudo cargar el GIF del satelite: {e}")
    satelite_frames_pil = []

SATELITE_DURACION_FRAME = 100  # ms por frame

ANCHO = 1366
ALTO = 768
os.environ['SDL_VIDEO_CENTERED'] = '1'

# Obtener resolucion nativa
info = pygame.display.Info()
PANTALLA_ANCHO = info.current_w
PANTALLA_ALTO = info.current_h

OFFSET_X = max(0, (PANTALLA_ANCHO - ANCHO) // 2)
OFFSET_Y = max(0, (PANTALLA_ALTO - ALTO) // 2)

# Pantalla completa a resolucion nativa
flags = pygame.FULLSCREEN
ventana = pygame.display.set_mode((PANTALLA_ANCHO, PANTALLA_ALTO), flags)
pygame.display.set_caption("PREGUNTADOS KIDS - Una super aventura espacial!")

# Canvas interno de 1366x768 donde se dibuja todo
pantalla = pygame.Surface((ANCHO, ALTO))

def obtener_pos_mouse():
    mx, my = pygame.mouse.get_pos()
    return (mx - OFFSET_X, my - OFFSET_Y)
reloj = pygame.time.Clock()

def crear_sonido_feliz():
    sample_rate = 44100
    duracion = 0.5
    samples = int(sample_rate * duracion)
    
    buffer = bytearray()
    notas = [523, 659, 784, 1047]
    
    for i in range(samples):
        t = i / sample_rate
        nota_idx = min(int(t / (duracion / len(notas))), len(notas) - 1)
        freq = notas[nota_idx]
        volumen = max(0, 1 - (t / duracion))
        sample = int(127 * 0.8 * volumen * math.sin(2 * math.pi * freq * t))
        buffer.append(128 + sample)
    
    return pygame.mixer.Sound(buffer=bytes(buffer))

def crear_sonido_incorrecto():
    sample_rate = 44100
    duracion = 0.4
    samples = int(sample_rate * duracion)
    
    buffer = bytearray()
    for i in range(samples):
        t = i / sample_rate
        volumen = max(0, 1 - (t / duracion))
        freq = 300 - int(100 * t)
        sample = int(127 * 0.6 * volumen * math.sin(2 * math.pi * freq * t))
        buffer.append(128 + sample)
    
    return pygame.mixer.Sound(buffer=bytes(buffer))

sonido_correcto = crear_sonido_feliz()
sonido_incorrecto = crear_sonido_incorrecto()

sonido_correcto.set_volume(0.5)
sonido_incorrecto.set_volume(0.4)

def crear_musica_fondo():
    sample_rate = 44100
    duracion = 6.0
    samples = int(sample_rate * duracion)
    
    buffer = bytearray()
    
    melodia = [
        (196, 1.0), (220, 1.0), (247, 1.0),
        (262, 1.5), (247, 0.5), (220, 1.0),
        (196, 1.0), (0, 0.5),
        (220, 1.0), (247, 1.0), (294, 1.0),
        (262, 1.5), (294, 0.5), (247, 1.0),
        (220, 1.5), (196, 0.5), (220, 1.0),
        (247, 1.0), (0, 0.5),
        (196, 1.0), (220, 1.0), (247, 1.0),
        (262, 1.0), (247, 1.0), (220, 1.0),
        (196, 2.0), (0, 1.0),
    ]
    
    t_nota = 0
    for freq, dur in melodia:
        if freq == 0:
            inicio = int(t_nota * sample_rate)
            fin = int((t_nota + dur) * sample_rate)
            for i in range(inicio, min(fin, samples)):
                buffer.append(128)
            t_nota += dur
            continue
        
        inicio = int(t_nota * sample_rate)
        fin = int((t_nota + dur) * sample_rate)
        
        for i in range(inicio, min(fin, samples)):
            t = i / sample_rate
            posicion_nota = (i - inicio) / (fin - inicio)
            volumen = 0.08 * math.sin(math.pi * posicion_nota)
            
            armonicos = [freq, freq * 2, freq * 3]
            sample = 0
            for idx, f in enumerate(armonicos):
                peso = 1.0 / (idx + 1)
                sample += peso * math.sin(2 * math.pi * f * t)
            sample = sample / sum([1.0 / (idx + 1) for idx in range(len(armonicos))])
            sample = int(127 * volumen * sample)
            buffer.append(128 + sample)
        
        t_nota += dur
    
    return pygame.mixer.Sound(buffer=bytes(buffer))

musica_fondo = None

NEGRO = (10, 10, 30)
BLANCO = (255, 255, 255)
AMARILLO = (255, 220, 50)
AZUL = (100, 180, 255)
ROJO = (255, 100, 100)
VERDE = (100, 255, 150)
MORADO = (180, 100, 200)
CELESTE = (150, 220, 255)
NARANJA = (255, 180, 80)
ROSA = (255, 150, 180)
GRIS = (120, 120, 120)
MARRON = (139, 90, 43)
GRIS_CLARO = (200, 200, 200)

COLOR_BOTON = (80, 120, 200)
COLOR_BOTON_HOVER = (100, 150, 255)
COLOR_BOTON_CORRECTO = (80, 200, 100)
COLOR_BOTON_INCORRECTO = (220, 80, 80)

def renderizar_texto_centrado(texto, fuente, color_texto, color_borde, x, y, ancho_max):
    palabras = texto.split()
    lineas = []
    linea_actual = ""
    
    for palabra in palabras:
        prueba = linea_actual + palabra + " "
        if fuente.size(prueba)[0] <= ancho_max:
            linea_actual = prueba
        else:
            if linea_actual:
                lineas.append(linea_actual.strip())
            linea_actual = palabra + " "
    if linea_actual:
        lineas.append(linea_actual.strip())
    
    altura_linea = fuente.get_height()
    altura_total = len(lineas) * altura_linea
    y_inicio = y - altura_total // 2
    
    for i, linea in enumerate(lineas):
        y_pos = y_inicio + i * altura_linea
        
        for offset in range(5, 0, -1):
            texto_borde = fuente.render(linea, True, color_borde)
            texto_rect_borde = texto_borde.get_rect(center=(x - offset, y_pos - offset))
            pantalla.blit(texto_borde, texto_rect_borde)
            texto_rect_borde2 = texto_borde.get_rect(center=(x + offset, y_pos - offset))
            pantalla.blit(texto_borde, texto_rect_borde2)
            texto_rect_borde3 = texto_borde.get_rect(center=(x - offset, y_pos + offset))
            pantalla.blit(texto_borde, texto_rect_borde3)
            texto_rect_borde4 = texto_borde.get_rect(center=(x + offset, y_pos + offset))
            pantalla.blit(texto_borde, texto_rect_borde4)
            texto_rect_borde5 = texto_borde.get_rect(center=(x, y_pos))
            pantalla.blit(texto_borde, texto_rect_borde5)
        
        texto_surface_blanco = fuente.render(linea, True, color_texto)
        texto_rect_blanco = texto_surface_blanco.get_rect(center=(x, y_pos))
        pantalla.blit(texto_surface_blanco, texto_rect_blanco)

fuente_titulo = fuentes_personalizadas.get("titulo", pygame.font.SysFont("Comic Sans MS", 60, bold=True))
fuente_pregunta = fuentes_personalizadas.get("pregunta", pygame.font.SysFont("Comic Sans MS", 32, bold=True))
fuente_opcion = fuentes_personalizadas.get("opcion", pygame.font.SysFont("Comic Sans MS", 24))
fuente_puntaje = fuentes_personalizadas.get("puntaje", pygame.font.SysFont("Comic Sans MS", 22))
fuente_mensaje = pygame.font.SysFont("Comic Sans MS", 26)

def cargar_preguntas():
    try:
        if getattr(sys, 'frozen', False):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.abspath(__file__))
        ruta_json = os.path.join(ruta_base, "preguntas.json")
        with open(ruta_json, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        print(f"Error cargando preguntas.json: {e}")
        return []

preguntas = cargar_preguntas()
cargar_y_pregenerar_voces(preguntas)

class Boton:
    def __init__(self, x, y, ancho, alto, texto, color):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.texto = texto
        self.color = color
        self.color_original = color
        self.color_hover = tuple(min(c + 30, 255) for c in color)
        self.presionado = False
        self.tipo_imagen = None

    def dibujar(self, superficie):
        pos = obtener_pos_mouse()
        if self.rect.collidepoint(pos):
            pygame.draw.rect(superficie, self.color_hover, self.rect, border_radius=20)
        else:
            pygame.draw.rect(superficie, self.color, self.rect, border_radius=20)
        
        if self.tipo_imagen:
            centro_x = self.rect.centerx
            centro_y_img = self.rect.y + int(self.rect.height * 0.40)
            radio_img = int(self.rect.height * 0.35)
            
            dibujar_opcion(self.tipo_imagen, centro_x, centro_y_img, radio_img)
            
            texto_surface = fuente_opcion.render(self.texto, True, BLANCO)
            texto_borde = fuente_opcion.render(self.texto, True, NEGRO)
            
            y_texto = self.rect.y + int(self.rect.height * 0.85)
            texto_rect = texto_surface.get_rect(center=(centro_x, y_texto))
            
            for offset in range(3, 0, -1):
                superficie.blit(texto_borde, (texto_rect.x - offset, texto_rect.y - offset))
                superficie.blit(texto_borde, (texto_rect.x + offset, texto_rect.y - offset))
                superficie.blit(texto_borde, (texto_rect.x - offset, texto_rect.y + offset))
                superficie.blit(texto_borde, (texto_rect.x + offset, texto_rect.y + offset))
            
            superficie.blit(texto_surface, texto_rect)
        else:
            texto_surface = fuente_opcion.render(self.texto, True, NEGRO)
            texto_rect = texto_surface.get_rect(center=self.rect.center)
            superficie.blit(texto_surface, texto_rect)

    def clickeado(self):
        return self.rect.collidepoint(obtener_pos_mouse())

def dibujar_fondo_menu():
    pantalla.fill(NEGRO)
    if imagen_fondo:
        x_offset = -(imagen_fondo.get_width() - ANCHO) // 2
        y_offset = -(imagen_fondo.get_height() - ALTO) // 2
        pantalla.blit(imagen_fondo, (x_offset, y_offset))

# --- Animación del fondo de inicio ---
anim_frame = 0
estrellas_fondo = []
planetas_flotantes = []
cohete_animado = None
estrella_fugaz = None
satelites_animados = []

def inicializar_animacion_fondo():
    global estrellas_fondo, planetas_flotantes, cohete_animado, satelites_animados, anim_frame
    anim_frame = 0
    estrellas_fondo = []
    for _ in range(100):
        x = random.randint(0, ANCHO)
        y = random.randint(0, ALTO)
        tam = random.uniform(1.5, 3.5)
        vel_titileo = random.uniform(0.03, 0.1)
        fase = random.uniform(0, math.pi * 2)
        estrellas_fondo.append([float(x), float(y), tam, vel_titileo, fase])
    
    planetas_flotantes = [
        {"x": ANCHO * 0.12, "y": ALTO * 0.20, "radio": 28, "color": (230, 180, 100), "vel_x": 0.12, "vel_y": 0.08, "fase_x": 0.0, "fase_y": 0.0, "anillos": True},
        {"x": ANCHO * 0.88, "y": ALTO * 0.18, "radio": 22, "color": (130, 200, 240), "vel_x": 0.10, "vel_y": 0.10, "fase_x": 1.8, "fase_y": 2.2, "anillos": False},
        {"x": ANCHO * 0.78, "y": ALTO * 0.70, "radio": 24, "color": (250, 160, 100), "vel_x": 0.14, "vel_y": 0.06, "fase_x": 3.2, "fase_y": 1.5, "anillos": False},
        {"x": ANCHO * 0.25, "y": ALTO * 0.75, "radio": 18, "color": (150, 220, 150), "vel_x": 0.08, "vel_y": 0.12, "fase_x": 4.5, "fase_y": 0.8, "anillos": False},
        {"x": ANCHO * 0.55, "y": ALTO * 0.12, "radio": 15, "color": (220, 120, 160), "vel_x": 0.16, "vel_y": 0.05, "fase_x": 2.5, "fase_y": 3.5, "anillos": False},
    ]
    
    cohete_animado = {"x": ANCHO * 0.20, "y": ALTO * 0.58, "fase": random.uniform(0, math.pi * 2)}
    
    satelites_animados = []
    for _ in range(3):
        ang = random.uniform(0, math.pi * 2)
        dist = random.randint(80, 130)
        vel = random.uniform(0.5, 0.8)
        satelites_animados.append({"ang": ang, "dist": dist, "vel": vel, "color": random.choice([(220, 220, 220), (200, 200, 180), (180, 200, 220)])})

# --- Animación del fondo de game over (cielo galáctico) ---
go_anim_frame = 0
go_estrellas = []
go_nebulas = []
go_planetas_go = []
go_estrella_fugaz = None

def inicializar_animacion_game_over():
    global go_anim_frame, go_estrellas, go_nebulas, go_planetas_go, go_estrella_fugaz
    go_anim_frame = 0
    go_estrella_fugaz = None

    go_estrellas = []
    for _ in range(180):
        x = random.randint(0, ANCHO)
        y = random.randint(0, ALTO)
        tam = random.uniform(1, 4.5)
        vel_titileo = random.uniform(0.02, 0.12)
        fase = random.uniform(0, math.pi * 2)
        go_estrellas.append([float(x), float(y), tam, vel_titileo, fase])

    go_nebulas = [
        {"x": ANCHO * 0.15, "y": ALTO * 0.30, "radio": 220, "color": (80, 30, 130), "vel_x": 0.05, "vel_y": 0.03, "fase_x": 0.0, "fase_y": 0.0},
        {"x": ANCHO * 0.80, "y": ALTO * 0.65, "radio": 200, "color": (25, 50, 140), "vel_x": 0.04, "vel_y": 0.06, "fase_x": 1.5, "fase_y": 2.0},
        {"x": ANCHO * 0.50, "y": ALTO * 0.12, "radio": 180, "color": (110, 20, 90), "vel_x": 0.06, "vel_y": 0.02, "fase_x": 3.0, "fase_y": 1.0},
        {"x": ANCHO * 0.70, "y": ALTO * 0.82, "radio": 190, "color": (15, 70, 110), "vel_x": 0.03, "vel_y": 0.05, "fase_x": 4.0, "fase_y": 3.5},
    ]

    go_planetas_go = [
        {"x": ANCHO * 0.85, "y": ALTO * 0.22, "radio": 32, "color": (235, 180, 100), "vel_x": 0.10, "vel_y": 0.08, "fase_x": 0.0, "fase_y": 0.0, "anillos": True},
        {"x": ANCHO * 0.12, "y": ALTO * 0.72, "radio": 38, "color": (200, 90, 45), "vel_x": 0.08, "vel_y": 0.10, "fase_x": 2.0, "fase_y": 3.0, "anillos": False},
        {"x": ANCHO * 0.50, "y": ALTO * 0.88, "radio": 22, "color": (140, 210, 250), "vel_x": 0.12, "vel_y": 0.05, "fase_x": 4.0, "fase_y": 1.5, "anillos": False},
    ]

def actualizar_animacion_game_over():
    global go_anim_frame, go_estrella_fugaz

    for e in go_estrellas:
        e[4] += e[3]

    for n in go_nebulas:
        n["x"] += math.sin(go_anim_frame * 0.005 + n["fase_x"]) * n["vel_x"]
        n["y"] += math.cos(go_anim_frame * 0.004 + n["fase_y"]) * n["vel_y"]

    for p in go_planetas_go:
        p["x"] += math.sin(go_anim_frame * 0.008 + p["fase_x"]) * p["vel_x"]
        p["y"] += math.cos(go_anim_frame * 0.006 + p["fase_y"]) * p["vel_y"]

    if not go_estrella_fugaz and random.random() < 0.006:
        go_estrella_fugaz = {
            "x": float(random.randint(0, ANCHO // 2)),
            "y": float(random.randint(0, ALTO // 3)),
            "vel_x": random.uniform(8, 16),
            "vel_y": random.uniform(5, 10),
            "vida": 60
        }

    if go_estrella_fugaz:
        go_estrella_fugaz["x"] += go_estrella_fugaz["vel_x"]
        go_estrella_fugaz["y"] += go_estrella_fugaz["vel_y"]
        go_estrella_fugaz["vida"] -= 1
        if go_estrella_fugaz["vida"] <= 0 or go_estrella_fugaz["x"] > ANCHO + 50 or go_estrella_fugaz["y"] > ALTO + 50:
            go_estrella_fugaz = None

    go_anim_frame += 1

def dibujar_fondo_game_over_animado():
    pantalla.fill(NEGRO)
    if imagen_fondo_game_over:
        pantalla.blit(imagen_fondo_game_over, (0, 0))

    for n in go_nebulas:
        for i in range(6):
            r = n["radio"] - i * 30
            if r <= 0:
                continue
            alpha_val = max(5, 22 - i * 3)
            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            color_con_alpha = (*n["color"], alpha_val)
            pygame.draw.circle(surf, color_con_alpha, (r, r), r)
            pantalla.blit(surf, (int(n["x"]) - r, int(n["y"]) - r))

    for e in go_estrellas:
        brillo = (math.sin(e[4]) + 1) * 0.5
        alpha = int(80 + 175 * brillo)
        color = (alpha, alpha, int(alpha * 0.85))
        pygame.draw.circle(pantalla, color, (int(e[0]), int(e[1])), e[2])

    for p in go_planetas_go:
        cx, cy = int(p["x"]), int(p["y"])
        pygame.draw.circle(pantalla, p["color"], (cx, cy), p["radio"])
        pygame.draw.circle(pantalla, tuple(min(c + 40, 255) for c in p["color"]), (cx, cy), p["radio"], 2)
        if p.get("anillos"):
            pygame.draw.ellipse(pantalla, (200, 180, 140), (cx - p["radio"] - 8, cy - 5, p["radio"] * 2 + 16, 10), 2)
            pygame.draw.ellipse(pantalla, (180, 160, 120), (cx - p["radio"] - 5, cy - 3, p["radio"] * 2 + 10, 6), 1)

    if go_estrella_fugaz:
        x1, y1 = int(go_estrella_fugaz["x"]), int(go_estrella_fugaz["y"])
        dx, dy = int(go_estrella_fugaz["vel_x"] * 2), int(go_estrella_fugaz["vel_y"] * 2)
        for i in range(6):
            fac = 1.0 - i / 6.0
            alpha = int(200 * fac)
            grosor = max(1, int(3 * fac))
            pygame.draw.line(pantalla, (alpha, alpha, int(alpha * 0.7)),
                (x1 - dx * i, y1 - dy * i),
                (x1 - dx * (i + 1), y1 - dy * (i + 1)), grosor)
        pygame.draw.circle(pantalla, (255, 255, 220), (x1, y1), 3)

def actualizar_animacion_fondo():
    global anim_frame, estrella_fugaz, cohete_animado
    
    for e in estrellas_fondo:
        e[4] += e[3]
    
    for p in planetas_flotantes:
        p["x"] += math.sin(anim_frame * 0.008 + p["fase_x"]) * p["vel_x"]
        p["y"] += math.cos(anim_frame * 0.006 + p["fase_y"]) * p["vel_y"]
    
    if cohete_animado:
        cohete_animado["fase"] += 0.04
        cohete_animado["y"] = ALTO * 0.55 + math.sin(cohete_animado["fase"]) * 18
    
    for s in satelites_animados:
        s["ang"] += s["vel"] * 0.01
    
    if not estrella_fugaz and random.random() < 0.004:
        estrella_fugaz = {
            "x": float(random.randint(0, ANCHO // 2)),
            "y": float(random.randint(0, ALTO // 3)),
            "vel_x": random.uniform(7, 14),
            "vel_y": random.uniform(4, 8),
            "vida": 50
        }
    
    if estrella_fugaz:
        estrella_fugaz["x"] += estrella_fugaz["vel_x"]
        estrella_fugaz["y"] += estrella_fugaz["vel_y"]
        estrella_fugaz["vida"] -= 1
        if estrella_fugaz["vida"] <= 0 or estrella_fugaz["x"] > ANCHO + 50 or estrella_fugaz["y"] > ALTO + 50:
            estrella_fugaz = None
    
    anim_frame += 1

def dibujar_fondo_animado():
    dibujar_fondo_menu()
    
    for e in estrellas_fondo:
        brillo = (math.sin(e[4]) + 1) * 0.5
        alpha = int(100 + 155 * brillo)
        color = (alpha, alpha, int(alpha * 0.85))
        pygame.draw.circle(pantalla, color, (int(e[0]), int(e[1])), e[2])
    
    for p in planetas_flotantes:
        cx, cy = int(p["x"]), int(p["y"])
        pygame.draw.circle(pantalla, p["color"], (cx, cy), p["radio"])
        pygame.draw.circle(pantalla, tuple(min(c + 40, 255) for c in p["color"]), (cx, cy), p["radio"], 2)
        if p.get("anillos"):
            pygame.draw.ellipse(pantalla, (200, 180, 140, 40), (cx - p["radio"] - 8, cy - 5, p["radio"] * 2 + 16, 10), 2)
            pygame.draw.ellipse(pantalla, (180, 160, 120), (cx - p["radio"] - 5, cy - 3, p["radio"] * 2 + 10, 6), 1)
    
    if cohete_animado:
        cx, cy = int(cohete_animado["x"]), int(cohete_animado["y"])
        pygame.draw.polygon(pantalla, BLANCO, [(cx, cy - 35), (cx - 18, cy + 18), (cx + 18, cy + 18)])
        pygame.draw.polygon(pantalla, ROJO, [(cx, cy - 35), (cx - 10, cy - 5), (cx + 10, cy - 5)])
        pygame.draw.circle(pantalla, CELESTE, (cx, cy - 5), 8)
        pygame.draw.circle(pantalla, BLANCO, (cx - 3, cy - 7), 2)
        llama = math.sin(anim_frame * 0.3) * 3
        pygame.draw.ellipse(pantalla, NARANJA, (cx - 7, cy + 16, 14, 18 + llama))
        pygame.draw.ellipse(pantalla, AMARILLO, (cx - 4, cy + 18, 8, 14 + llama))
    
    for s in satelites_animados:
        if planetas_flotantes:
            centro = planetas_flotantes[1]
            sx = centro["x"] + math.cos(s["ang"]) * s["dist"]
            sy = centro["y"] + math.sin(s["ang"]) * s["dist"]
            pygame.draw.circle(pantalla, s["color"], (int(sx), int(sy)), 4)
    
    if estrella_fugaz:
        x1, y1 = int(estrella_fugaz["x"]), int(estrella_fugaz["y"])
        dx, dy = int(estrella_fugaz["vel_x"] * 2), int(estrella_fugaz["vel_y"] * 2)
        for i in range(6):
            fac = 1.0 - i / 6.0
            alpha = int(200 * fac)
            grosor = max(1, int(3 * fac))
            pygame.draw.line(pantalla, (alpha, alpha, int(alpha * 0.7)),
                (x1 - dx * i, y1 - dy * i),
                (x1 - dx * (i + 1), y1 - dy * (i + 1)), grosor)
        pygame.draw.circle(pantalla, (255, 255, 220), (x1, y1), 3)

def dibujar_fondo_juego():
    pantalla.fill(NEGRO)
    if imagen_fondo_preguntas:
        pantalla.blit(imagen_fondo_preguntas, (0, 0))
    elif imagen_fondo_juego:
        pantalla.blit(imagen_fondo_juego, (0, 0))

def dibujar_nebula(x, y, radio, color):
    for i in range(5):
        r = radio - i * 15
        alpha = 30 - i * 5
        color_alpha = tuple(min(c + alpha, 255) for c in color)
        pygame.draw.circle(pantalla, color_alpha, (x, y), r)

def dibujar_sol(x, y, radio):
    pygame.draw.circle(pantalla, AMARILLO, (x, y), radio)
    pygame.draw.circle(pantalla, NARANJA, (x, y), radio + 10, 3)

def dibujar_luna(x, y, radio):
    pygame.draw.circle(pantalla, (220, 220, 200), (x, y), radio)
    pygame.draw.circle(pantalla, (180, 180, 160), (x - radio//3, y - radio//4), radio//4)
    pygame.draw.circle(pantalla, (180, 180, 160), (x + radio//4, y + radio//3), radio//5)

def dibujar_estrellas(x, y):
    for i in range(5):
        py_y = y + (i - 2) * 15
        pygame.draw.circle(pantalla, AMARILLO, (x + i * 12, py_y), 3)
        pygame.draw.circle(pantalla, AMARILLO, (x + 48 - i * 12, py_y), 3)
    pygame.draw.circle(pantalla, AMARILLO, (x + 24, y), 4)

def dibujar_estrella_chica(x, y, radio):
    pygame.draw.circle(pantalla, AMARILLO, (x, y), radio)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        x_ext = x + int(math.cos(rad) * (radio + 8))
        y_ext = y + int(math.sin(rad) * (radio + 8))
        pygame.draw.line(pantalla, AMARILLO, (x, y), (x_ext, y_ext), 2)

def dibujar_tierra(x, y, radio):
    pygame.draw.circle(pantalla, AZUL, (x, y), radio)
    pygame.draw.circle(pantalla, VERDE, (x + radio//3, y - radio//4), radio//3)

def dibujar_marte(x, y, radio):
    pygame.draw.circle(pantalla, (200, 100, 50), (x, y), radio)
    pygame.draw.circle(pantalla, (180, 80, 40), (x - radio//3, y), radio//5)

def dibujar_jupiter(x, y, radio):
    pygame.draw.circle(pantalla, (230, 200, 150), (x, y), radio)
    pygame.draw.ellipse(pantalla, (200, 150, 100), (x - radio, y - 5, radio * 2, 10))

def dibujar_venus(x, y, radio):
    pygame.draw.circle(pantalla, (240, 200, 100), (x, y), radio)
    pygame.draw.circle(pantalla, (220, 180, 80), (x - radio//4, y - radio//4), radio//5)

def dibujar_mercurio(x, y, radio):
    pygame.draw.circle(pantalla, (160, 140, 130), (x, y), radio)
    pygame.draw.circle(pantalla, (140, 120, 110), (x + radio//3, y + radio//4), radio//4)

def dibujar_urano(x, y, radio):
    pygame.draw.circle(pantalla, (150, 220, 230), (x, y), radio)
    pygame.draw.ellipse(pantalla, (130, 200, 210, 30), (x - radio, y - 10, radio * 2, 20))

def dibujar_neptuno(x, y, radio):
    pygame.draw.circle(pantalla, (80, 100, 220), (x, y), radio)
    pygame.draw.circle(pantalla, (60, 80, 200), (x - radio//3, y + radio//4), radio//4)

def dibujar_cohete(x, y):
    pygame.draw.polygon(pantalla, BLANCO, [(x, y-40), (x-25, y+30), (x+25, y+30)])
    pygame.draw.polygon(pantalla, ROJO, [(x, y-40), (x-15, y), (x+15, y)])
    pygame.draw.circle(pantalla, CELESTE, (x, y-10), 10)
    pygame.draw.ellipse(pantalla, NARANJA, (x-10, y+30, 20, 25))

def dibujar_barco(x, y):
    pygame.draw.rect(pantalla, MARRON, (x-30, y-10, 60, 20), border_radius=5)
    pygame.draw.line(pantalla, MARRON, (x, y-10), (x, y-40), 3)
    pygame.draw.polygon(pantalla, ROSA, [(x, y-40), (x-15, y-25), (x+15, y-25)])
    pygame.draw.rect(pantalla, CELESTE, (x-25, y+10, 50, 15))

def dibujar_avion(x, y):
    pygame.draw.ellipse(pantalla, GRIS_CLARO, (x-30, y-10, 60, 20))
    pygame.draw.polygon(pantalla, BLANCO, [(x-30, y), (x-50, y+5), (x-30, y+10)])
    pygame.draw.polygon(pantalla, BLANCO, [(x+30, y), (x+50, y+5), (x+30, y+10)])
    pygame.draw.rect(pantalla, AZUL, (x-5, y-3, 10, 6))

def dibujar_nube(x, y):
    pygame.draw.circle(pantalla, BLANCO, (x-20, y), 15)
    pygame.draw.circle(pantalla, BLANCO, (x, y-5), 18)
    pygame.draw.circle(pantalla, BLANCO, (x+20, y), 15)
    pygame.draw.circle(pantalla, BLANCO, (x+10, y+8), 12)

def dibujar_cinco(x, y, radio):
    fuente_num = pygame.font.SysFont("Arial", 50, bold=True)
    texto = fuente_num.render("5", True, CELESTE)
    texto_rect = texto.get_rect(center=(x, y))
    pantalla.blit(texto, texto_rect)

def dibujar_ocho(x, y, radio):
    fuente_num = pygame.font.SysFont("Arial", 50, bold=True)
    texto = fuente_num.render("8", True, CELESTE)
    texto_rect = texto.get_rect(center=(x, y))
    pantalla.blit(texto, texto_rect)

def dibujar_diez(x, y, radio):
    fuente_num = pygame.font.SysFont("Arial", 50, bold=True)
    texto = fuente_num.render("10", True, CELESTE)
    texto_rect = texto.get_rect(center=(x, y))
    pantalla.blit(texto, texto_rect)

def dibujar_planetas(x, y):
    planetas = [(x, y, 15, (180, 180, 180)), (x+40, y-10, 25, (200, 150, 100)), 
                (x+90, y+5, 35, (230, 200, 150)), (x+150, y, 20, (150, 200, 255))]
    for px, py, r, c in planetas:
        pygame.draw.circle(pantalla, c, (px, py), r)

def dibujar_ciudad(x, y):
    pygame.draw.rect(pantalla, (80, 80, 100), (x-25, y+10, 15, 30))
    pygame.draw.rect(pantalla, (80, 80, 100), (x-5, y, 15, 40))
    pygame.draw.rect(pantalla, (80, 80, 100), (x+15, y+5, 15, 35))
    pygame.draw.rect(pantalla, NARANJA, (x-20, y+15, 5, 5))
    pygame.draw.rect(pantalla, NARANJA, (x, y+5, 5, 5))
    pygame.draw.rect(pantalla, NARANJA, (x+20, y+20, 5, 5))
    pygame.draw.rect(pantalla, (60, 60, 80), (x-30, y+40, 60, 10))

def dibujar_satelite(x, y, radio):
    pygame.draw.circle(pantalla, GRIS_CLARO, (x, y), radio)
    pygame.draw.rect(pantalla, GRIS, (x - radio - 10, y - 3, radio * 2 + 20, 6))
    pygame.draw.circle(pantalla, CELESTE, (x - 8, y - 3), 4)
    pygame.draw.circle(pantalla, CELESTE, (x + 6, y + 2), 3)
    pygame.draw.line(pantalla, GRIS_CLARO, (x + radio, y), (x + radio + 20, y - 20), 3)
    pygame.draw.polygon(pantalla, (220, 220, 80), [(x + radio + 20, y - 20), (x + radio + 10, y - 18), (x + radio + 20, y - 28)])

def escalar_imagen_seguro(superficie, nuevo_w, nuevo_h):
    try:
        return pygame.transform.smoothscale(superficie, (nuevo_w, nuevo_h))
    except ValueError:
        return pygame.transform.scale(superficie, (nuevo_w, nuevo_h))

def dibujar_opcion(tipo, x, y, radio):
    if tipo in imagenes:
        img_original = imagenes[tipo]
        
        max_size = radio * 2
        cache_key = (tipo, max_size)
        
        if cache_key not in imagenes_escaladas:
            orig_w, orig_h = img_original.get_size()
            proporcion = min(max_size / orig_w, max_size / orig_h)
            nuevo_w = max(1, int(orig_w * proporcion))
            nuevo_h = max(1, int(orig_h * proporcion))
            img_escalada = escalar_imagen_seguro(img_original, nuevo_w, nuevo_h)
            imagenes_escaladas[cache_key] = img_escalada
            
        img = imagenes_escaladas[cache_key]
        rect = img.get_rect(center=(x, y))
        pantalla.blit(img, rect)
        return
    
    if tipo == "sol":
        dibujar_sol(x, y, radio)
    elif tipo == "luna":
        dibujar_luna(x, y, radio)
    elif tipo == "estrella_chica":
        dibujar_estrella_chica(x, y, radio)
    elif tipo == "tierra":
        dibujar_tierra(x, y, radio)
    elif tipo == "marte":
        dibujar_marte(x, y, radio)
    elif tipo == "jupiter":
        dibujar_jupiter(x, y, radio)
    elif tipo == "venus":
        dibujar_venus(x, y, radio)
    elif tipo == "mercurio":
        dibujar_mercurio(x, y, radio)
    elif tipo == "urano":
        dibujar_urano(x, y, radio)
    elif tipo == "neptuno":
        dibujar_neptuno(x, y, radio)
    elif tipo == "cohete":
        dibujar_cohete(x, y)
    elif tipo == "barco":
        dibujar_barco(x, y)
    elif tipo == "avion":
        dibujar_avion(x, y)
    elif tipo == "nube":
        dibujar_nube(x, y)
    elif tipo == "cinco":
        dibujar_cinco(x, y, radio)
    elif tipo == "ocho":
        dibujar_ocho(x, y, radio)
    elif tipo == "diez":
        dibujar_diez(x, y, radio)
    elif tipo == "estrellas":
        dibujar_estrellas(x, y)
    elif tipo == "ciudad":
        dibujar_ciudad(x, y)
    elif tipo == "planetas":
        dibujar_planetas(x, y)
    elif tipo == "satelite":
        dibujar_satelite(x, y, radio)

def dibujar_imagen(tipo, x, y):
    radio = int(ALTO * 0.16)

    if tipo in ("cohete", "nave") and marcianito_frames_pil:
        total_ms = len(marcianito_frames_pil) * MARCIONITO_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // MARCIONITO_DURACION_FRAME
        frame = marcianito_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "estrella" and luna_frames_pil:
        total_ms = len(luna_frames_pil) * LUNA_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // LUNA_DURACION_FRAME
        frame = luna_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "planeta_tierra" and tierra_frames_pil:
        total_ms = len(tierra_frames_pil) * TIERRA_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // TIERRA_DURACION_FRAME
        frame = tierra_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "astronauta" and astronauta_frames_pil:
        total_ms = len(astronauta_frames_pil) * ASTRONAUTA_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // ASTRONAUTA_DURACION_FRAME
        frame = astronauta_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "luna" and luna_sola_frames_pil:
        total_ms = len(luna_sola_frames_pil) * LUNA_SOLA_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // LUNA_SOLA_DURACION_FRAME
        frame = luna_sola_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "plato_volador" and plato_frames_pil:
        total_ms = len(plato_frames_pil) * PLATO_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // PLATO_DURACION_FRAME
        frame = plato_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "sol" and sol_frames_pil:
        total_ms = len(sol_frames_pil) * SOL_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // SOL_DURACION_FRAME
        frame = sol_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "mundo_luna" and mundo_luna_frames_pil:
        total_ms = len(mundo_luna_frames_pil) * MUNDO_LUNA_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // MUNDO_LUNA_DURACION_FRAME
        frame = mundo_luna_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    elif tipo == "satelite" and satelite_frames_pil:
        total_ms = len(satelite_frames_pil) * SATELITE_DURACION_FRAME
        elapsed = pygame.time.get_ticks() % total_ms
        idx = elapsed // SATELITE_DURACION_FRAME
        frame = satelite_frames_pil[idx]

        max_size = radio * 2
        orig_w, orig_h = frame.get_size()
        proporcion = min(max_size / orig_w, max_size / orig_h)
        nuevo_w = max(1, int(orig_w * proporcion))
        nuevo_h = max(1, int(orig_h * proporcion))
        img_escalada = pygame.transform.smoothscale(frame, (nuevo_w, nuevo_h))
        rect = img_escalada.get_rect(center=(x, y))
        pantalla.blit(img_escalada, rect)
    else:
        dibujar_opcion(tipo, x, y, radio)

def pantalla_inicio():
    ejecutando = True
    boton_jugar = Boton(ANCHO//2 - 100, ALTO - 150, 200, 60, "¡JUGAR!", COLOR_BOTON)
    inicializar_animacion_fondo()
    
    logo_img = None
    try:
        logo_img = pygame.image.load(os.path.join(ruta_script, "imagenes", "logo_nacional.png")).convert_alpha()
        orig_w, orig_h = logo_img.get_size()
        proporcion = min(200 / orig_w, 200 / orig_h)
        logo_img = pygame.transform.scale(logo_img, (max(1, int(orig_w * proporcion)), max(1, int(orig_h * proporcion))))
    except:
        pass
    
    while ejecutando:
        dibujar_fondo_animado()
        actualizar_animacion_fondo()
        
        fuente_subtitulo = fuentes_personalizadas.get("subtitulo_titulo", pygame.font.SysFont("Arial", 30))
        subtitulo_texto = "¡Una Aventura Espacial!"
        subtitulo_borde_negro = fuente_subtitulo.render(subtitulo_texto, True, NEGRO)
        subtitulo = fuente_subtitulo.render(subtitulo_texto, True, AZUL)
        subtitulo_rect = subtitulo.get_rect(center=(ANCHO//2, 80))

        for offset in range(4, 0, -1):
            for dx, dy in [(-offset, -offset), (offset, -offset), (-offset, offset), (offset, offset)]:
                pantalla.blit(subtitulo_borde_negro, (subtitulo_rect.x + dx, subtitulo_rect.y + dy))

        pantalla.blit(subtitulo, subtitulo_rect)

        titulo_texto = "PREGUNTADOS KIDS"
        titulo = fuente_titulo.render(titulo_texto, True, AMARILLO)
        titulo_rect = titulo.get_rect(center=(ANCHO//2, 170))

        for offset in range(5, 0, -1):
            for dx, dy in [(-offset, -offset), (offset, -offset), (-offset, offset), (offset, offset)]:
                pantalla.blit(fuente_titulo.render(titulo_texto, True, NEGRO), (titulo_rect.x + dx, titulo_rect.y + dy))

        pantalla.blit(titulo, titulo_rect)
        
        boton_jugar.dibujar(pantalla)

        fuente_firma = fuentes_personalizadas.get("firma", pygame.font.SysFont("Comic Sans MS", 18))
        y_base = ALTO - 15

        def renderizar_con_sombra(texto, fuente, x, y, alinear="left"):
            superficie = fuente.render(texto, True, BLANCO)
            sombra = fuente.render(texto, True, NEGRO)
            if alinear == "left":
                rect = superficie.get_rect(bottomleft=(x, y))
            elif alinear == "center":
                rect = superficie.get_rect(midbottom=(x, y))
            else:
                rect = superficie.get_rect(bottomright=(x, y))
            pantalla.blit(sombra, (rect.x + 1, rect.y + 1))
            pantalla.blit(superficie, rect)

        texto_izq = fuente_firma.render("Desarrollo de Software", True, BLANCO)
        rect_izq = texto_izq.get_rect(bottomleft=(15, y_base))
        pantalla.blit(fuente_firma.render("Desarrollo de Software", True, NEGRO), (rect_izq.x + 1, rect_izq.y + 1))
        pantalla.blit(texto_izq, rect_izq)

        if logo_img:
            logo_rect = logo_img.get_rect(midbottom=(ANCHO // 2, y_base + 2))
            pantalla.blit(logo_img, logo_rect)

        renderizar_con_sombra("By Santi Martino", fuente_firma, ANCHO - 15, y_base, "right")
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return "salir"
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if boton_jugar.clickeado():
                    return "jugar"
        
        ventana.fill(NEGRO)
        ventana.blit(pantalla, (OFFSET_X, OFFSET_Y))
        pygame.display.flip()
        reloj.tick(60)

def pantalla_juego():
    preguntas_mezcladas = preguntas.copy()
    random.shuffle(preguntas_mezcladas)
    
    pregunta_actual = 0
    pregunta_anterior = -1
    puntaje = 0
    respuestas = {}
    mostrar_resultado = False
    resultado_correcto = False
    boton_continuar = None
    opciones_actuales = None
    indice_correcto = None
    
    while True:
        dibujar_fondo_juego()
        
        puntaje_surface = fuente_puntaje.render(f"Puntaje: {puntaje}", True, BLANCO)
        puntaje_rect = puntaje_surface.get_rect(topleft=(ANCHO - 200, 30))
        for offset in range(3, 0, -1):
            for dx, dy in [(-offset,-offset),(offset,-offset),(-offset,offset),(offset,offset)]:
                pantalla.blit(fuente_puntaje.render(f"Puntaje: {puntaje}", True, NEGRO), puntaje_rect.move(dx, dy))
        pantalla.blit(puntaje_surface, puntaje_rect)


        
        if pregunta_actual < len(preguntas_mezcladas):
            pregunta = preguntas_mezcladas[pregunta_actual]
            
            pregunta_con_signos = pregunta["pregunta"]
            
            if pregunta_actual != pregunta_anterior:
                pregunta_anterior = pregunta_actual
                if pregunta_con_signos in sonidos_preguntas:
                    sonidos_preguntas[pregunta_con_signos].play()
            
            dibujar_imagen(pregunta["imagen"], int(ANCHO * 0.25), int(ALTO * 0.32))
            renderizar_texto_centrado(pregunta_con_signos, fuentes_personalizadas["pregunta"], BLANCO, NEGRO, int(ANCHO * 0.62), int(ALTO * 0.32), int(ANCHO * 0.45))
            
            if opciones_actuales is None:
                opciones_originales = pregunta["opciones"]
                indice_correcta_original = pregunta["correcta"]
                
                opcion_correcta = opciones_originales[indice_correcta_original]
                otras_opciones = [op for i, op in enumerate(opciones_originales) if i != indice_correcta_original]
                random.shuffle(otras_opciones)
                
                opciones_actuales = [opcion_correcta] + otras_opciones
                random.shuffle(opciones_actuales)
                indice_correcto = opciones_actuales.index(opcion_correcta)
            
            opciones = opciones_actuales
            botones = []
            
            tamano_imagen = 220
            gap = 50
            padding = (ANCHO - (tamano_imagen * 3 + gap * 2)) // 2
            
            if not mostrar_resultado:
                for i, opcion in enumerate(opciones):
                    x = padding + i * (tamano_imagen + gap)
                    y = ALTO - tamano_imagen - 60
                    boton = Boton(x, y, tamano_imagen, tamano_imagen, opcion["nombre"], COLOR_BOTON)
                    boton.tipo_imagen = opcion["tipo"]
                    botones.append(boton)
                    boton.dibujar(pantalla)
            else:
                for i, opcion in enumerate(opciones):
                    x = padding + i * (tamano_imagen + gap)
                    y = ALTO - tamano_imagen - 60
                    if i == indice_correcto:
                        color = COLOR_BOTON_CORRECTO
                    elif respuestas.get(pregunta_actual) == i and not resultado_correcto:
                        color = COLOR_BOTON_INCORRECTO
                    else:
                        color = (100, 100, 100)
                    boton = Boton(x, y, tamano_imagen, tamano_imagen, opcion["nombre"], color)
                    boton.tipo_imagen = opcion["tipo"]
                    botones.append(boton)
                    boton.dibujar(pantalla)
                
                fuente_explicacion = fuentes_personalizadas.get("explicacion", pygame.font.SysFont("Comic Sans MS", 29))
                
                texto_explicacion = pregunta.get("explicacion_correcta", "") if resultado_correcto else pregunta.get("explicacion_incorrecta", "")
                palabras = texto_explicacion.split()
                mitad = len(palabras) // 2
                linea1 = " ".join(palabras[:mitad])
                linea2 = " ".join(palabras[mitad:])

                for i, (linea, y_pos) in enumerate([(linea1, int(ALTO * 0.55)), (linea2, int(ALTO * 0.55) + 35)]):
                    for offset in range(3, 0, -1):
                        for dx, dy in [(-offset, -offset), (offset, -offset), (-offset, offset), (offset, offset)]:
                            pantalla.blit(fuente_explicacion.render(linea, True, NEGRO), (ANCHO//2 + dx - fuente_explicacion.size(linea)[0]//2, y_pos + dy))
                    pantalla.blit(fuente_explicacion.render(linea, True, BLANCO), (ANCHO//2 - fuente_explicacion.size(linea)[0]//2, y_pos))

                if boton_continuar is None:
                    boton_continuar = Boton(ANCHO//2 - 100, ALTO - 70, 200, 50, "Continuar", BLANCO)
                boton_continuar.dibujar(pantalla)
            
            progreso = fuente_opcion.render(f"Pregunta {pregunta_actual + 1}/{len(preguntas)}", True, (150, 150, 150))
            pantalla.blit(progreso, (20, ALTO - 30))
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return False, puntaje
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return False, puntaje
                
                if evento.type == pygame.MOUSEBUTTONDOWN and not mostrar_resultado:
                    for i, boton in enumerate(botones):
                        if boton.clickeado():
                            if pregunta_con_signos in sonidos_preguntas:
                                sonidos_preguntas[pregunta_con_signos].stop()
                            respuestas[pregunta_actual] = i
                            if i == indice_correcto:
                                puntaje += 100
                                resultado_correcto = True
                            mostrar_resultado = True
                            
                            texto_explicacion_audio = pregunta.get("explicacion_correcta", "") if resultado_correcto else pregunta.get("explicacion_incorrecta", "")
                            if texto_explicacion_audio in sonidos_preguntas:
                                sonidos_preguntas[texto_explicacion_audio].play()
                            break
                
                if evento.type == pygame.MOUSEBUTTONDOWN and mostrar_resultado and boton_continuar:
                    if boton_continuar.clickeado():
                        texto_explicacion_audio = pregunta.get("explicacion_correcta", "") if resultado_correcto else pregunta.get("explicacion_incorrecta", "")
                        if texto_explicacion_audio in sonidos_preguntas:
                            sonidos_preguntas[texto_explicacion_audio].stop()
                        pregunta_actual += 1
                        mostrar_resultado = False
                        resultado_correcto = False
                        boton_continuar = None
                        opciones_actuales = None
                        indice_correcto = None
                        
                        if pregunta_actual >= len(preguntas_mezcladas):
                            return True, puntaje
        else:
            return True, puntaje
        
        ventana.fill(NEGRO)
        ventana.blit(pantalla, (OFFSET_X, OFFSET_Y))
        pygame.display.flip()
        reloj.tick(60)

def pantalla_game_over(puntaje):
    ejecutando = True
    boton_reiniciar = Boton(ANCHO//2 - 100, ALTO - 200, 200, 60, "Jugar de nuevo", COLOR_BOTON)
    
    puntaje_maximo = len(preguntas) * 100

    if puntaje >= 500:
        mensaje = "¡Eres un experto del espacio! 🌟"
    elif puntaje >= 300:
        mensaje = "¡Muy bien! ¡Sigue aprendiendo! 🚀"
    else:
        mensaje = "¡Sigue intentando! ¡Tú puedes! 💪"
        
    if puntaje == puntaje_maximo:
        if "¡GANASTE! FELICITACIONES!!!" in sonidos_preguntas:
            sonidos_preguntas["¡GANASTE! FELICITACIONES!!!"].play()
    else:
        if "VUELVE A INTENTARLO!!!" in sonidos_preguntas:
            sonidos_preguntas["VUELVE A INTENTARLO!!!"].play()
    
    inicializar_animacion_game_over()
    
    while ejecutando:
        actualizar_animacion_game_over()
        dibujar_fondo_game_over_animado()

        fuente_puntaje_go = fuentes_personalizadas.get("puntaje_go", pygame.font.SysFont("Comic Sans MS", 56, bold=True))
        puntaje_texto = fuente_puntaje_go.render(f"Puntaje: {puntaje}", True, AMARILLO)
        puntaje_rect = puntaje_texto.get_rect(center=(ANCHO//2, 70))
        pantalla.blit(puntaje_texto, puntaje_rect)

        if puntaje == puntaje_maximo:
            fuente_ganaste = fuentes_personalizadas.get("ganaste", pygame.font.SysFont("Comic Sans MS", 90, bold=True))
            for texto, y in [("¡GANASTE!", 350), ("FELICITACIONES!!!", 460)]:
                for offset in range(3, 0, -1):
                    for dx, dy in [(-offset, -offset), (offset, -offset), (-offset, offset), (offset, offset)]:
                        pantalla.blit(fuente_ganaste.render(texto, True, NEGRO), (ANCHO//2 - fuente_ganaste.size(texto)[0]//2 + dx, y + dy))
                pantalla.blit(fuente_ganaste.render(texto, True, BLANCO), (ANCHO//2 - fuente_ganaste.size(texto)[0]//2, y))
        else:
            fuente_vuelve = fuentes_personalizadas.get("vuelve", pygame.font.SysFont("Comic Sans MS", 100, bold=True))
            for texto, y in [("VUELVE A", 340), ("INTENTARLO!!!", 430)]:
                for offset in range(3, 0, -1):
                    for dx, dy in [(-offset, -offset), (offset, -offset), (-offset, offset), (offset, offset)]:
                        pantalla.blit(fuente_vuelve.render(texto, True, NEGRO), (ANCHO//2 - fuente_vuelve.size(texto)[0]//2 + dx, y + dy))
                pantalla.blit(fuente_vuelve.render(texto, True, BLANCO), (ANCHO//2 - fuente_vuelve.size(texto)[0]//2, y))

        titulo = fuente_titulo.render("¡Fin del juego!", True, AMARILLO)
        titulo_rect = titulo.get_rect(center=(ANCHO//2, 160))
        pantalla.blit(titulo, titulo_rect)
        
        boton_reiniciar.dibujar(pantalla)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if boton_reiniciar.clickeado():
                    if mensaje in sonidos_preguntas:
                        sonidos_preguntas[mensaje].stop()
                    return True
        
        ventana.fill(NEGRO)
        ventana.blit(pantalla, (OFFSET_X, OFFSET_Y))
        pygame.display.flip()
        reloj.tick(30)

def main():
    while True:
        opcion = pantalla_inicio()
        if opcion == "salir" or opcion is False:
            break
            
        if opcion == "jugar" or opcion is True:
            res_juego = pantalla_juego()
            if not res_juego[0]:
                break
            if not pantalla_game_over(res_juego[1]):
                break
    
    pygame.quit()

if __name__ == "__main__":
    main()