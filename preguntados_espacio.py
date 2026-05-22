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

carpeta_sonidos = "sonidos_cache"
if not os.path.exists(carpeta_sonidos):
    os.makedirs(carpeta_sonidos)

sonidos_preguntas = {}

async def generar_audio(texto, archivo_mp3):
    # Usamos la voz argentina masculina "Tomas" y le subimos un poco el tono (pitch) para que suene más a niño
    if TTS_DISPONIBLE:
        comunicar = edge_tts.Communicate(texto, "es-AR-TomasNeural", rate="+5%", pitch="+25Hz")
        await comunicar.save(archivo_mp3)

def cargar_y_pregenerar_voces(preguntas):
    if not TTS_DISPONIBLE:
        return
    print("Verificando caché de voces (con edge-tts)...")
    
    # Creamos un loop asíncrono para generar los archivos necesarios
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    tareas = []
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
    
    for texto in textos_a_generar:
        hash_texto = hashlib.md5(texto.encode('utf-8')).hexdigest()
        archivo_mp3 = os.path.join(carpeta_sonidos, f"pregunta_{hash_texto}.mp3")
        
        if not os.path.exists(archivo_mp3):
            tareas.append(generar_audio(texto, archivo_mp3))
            
    if tareas:
        loop.run_until_complete(asyncio.gather(*tareas))
        
    for texto in textos_a_generar:
        hash_texto = hashlib.md5(texto.encode('utf-8')).hexdigest()
        archivo_mp3 = os.path.join(carpeta_sonidos, f"pregunta_{hash_texto}.mp3")
        try:
            sonidos_preguntas[texto] = pygame.mixer.Sound(archivo_mp3)
        except Exception as e:
            print(f"Error cargando audio {archivo_mp3}: {e}")

carpeta_imagenes = "imagenes"
carpeta_fuentes = "fuentes"

imagenes = {}
imagenes_escaladas = {}
imagen_fondo = None
imagen_fondo_juego = None
imagen_fondo_preguntas = None
fuentes_personalizadas = {}

def cargar_fuentes():
    global fuentes_personalizadas
    try:
        fuentes_personalizadas["titulo"] = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\matcha\\Matcha Cih.ttf", 72)
        fuentes_personalizadas["subtitulo_titulo"] = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\matcha\\Matcha Cih.ttf", 36)
    except:
        pass
    try:
        fuentes_personalizadas["pregunta"] = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\matcha\\Matcha Cih.ttf", 48)
    except:
        fuentes_personalizadas["pregunta"] = pygame.font.SysFont("Arial", 48, bold=True)
    try:
        fuentes_personalizadas["opcion"] = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\dacomment\\Dacomment.ttf", 28)
    except:
        pass
    try:
        fuentes_personalizadas["mensaje"] = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\trend\\Trend Bold.otf", 32)
    except:
        pass

cargar_fuentes()

def cargar_imagenes():
    global imagenes, imagen_fondo, imagen_fondo_juego, imagen_fondo_preguntas
    try:
        imagen_fondo = pygame.image.load(carpeta_imagenes + "\\espacio.png")
        imagen_fondo = pygame.transform.scale(imagen_fondo, (ANCHO + 400, ALTO + 200))
    except:
        pass
    try:
        imagen_fondo_juego = pygame.image.load(carpeta_imagenes + "\\FONDO JUEGO.png")
        imagen_fondo_juego = pygame.transform.scale(imagen_fondo_juego, (ANCHO, ALTO))
    except:
        imagen_fondo_juego = None
    try:
        imagen_fondo_preguntas = pygame.image.load(carpeta_imagenes + "\\FONDO PARA PREGUNTAS.png")
        imagen_fondo_preguntas = pygame.transform.scale(imagen_fondo_preguntas, (ANCHO, ALTO))
    except:
        imagen_fondo_preguntas = None
    try:
        imagenes["sol"] = pygame.image.load(carpeta_imagenes + "\\sol.png")
        imagenes["sol"] = pygame.transform.scale(imagenes["sol"], (420, 420))
    except:
        pass
    try:
        imagenes["luna"] = pygame.image.load(carpeta_imagenes + "\\luna.png")
        imagenes["luna"] = pygame.transform.scale(imagenes["luna"], (420, 420))
    except:
        pass
    try:
        imagenes["saturno"] = pygame.image.load(carpeta_imagenes + "\\saturno.png")
        imagenes["saturno"] = pygame.transform.scale(imagenes["saturno"], (100, 100))
    except:
        pass
    try:
        imagenes["marte"] = pygame.image.load(carpeta_imagenes + "\\marte.png")
        imagenes["marte"] = pygame.transform.scale(imagenes["marte"], (100, 100))
    except:
        pass
    try:
        imagenes["estrellas"] = pygame.image.load(carpeta_imagenes + "\\estrella.png")
        imagenes["estrellas"] = pygame.transform.scale(imagenes["estrellas"], (100, 100))
    except:
        pass
    try:
        imagenes["tierra"] = pygame.image.load(carpeta_imagenes + "\\tierra.png")
        imagenes["tierra"] = pygame.transform.scale(imagenes["tierra"], (100, 100))
    except:
        pass
    try:
        imagenes["cohete"] = pygame.image.load(carpeta_imagenes + "\\nave.png")
        imagenes["cohete"] = pygame.transform.scale(imagenes["cohete"], (100, 100))
    except:
        pass
    try:
        imagenes["barco"] = pygame.image.load(carpeta_imagenes + "\\barco.png")
        imagenes["barco"] = pygame.transform.scale(imagenes["barco"], (420, 420))
    except:
        pass
    try:
        imagenes["avion"] = pygame.image.load(carpeta_imagenes + "\\nave.png")
        imagenes["avion"] = pygame.transform.scale(imagenes["avion"], (100, 100))
    except:
        pass
    try:
        imagenes["nave"] = pygame.image.load(carpeta_imagenes + "\\nave.png")
        imagenes["nave"] = pygame.transform.scale(imagenes["nave"], (420, 420))
    except:
        pass
    try:
        imagenes["auto"] = pygame.image.load(carpeta_imagenes + "\\auto.png")
        imagenes["auto"] = pygame.transform.scale(imagenes["auto"], (420, 420))
    except:
        pass
    try:
        imagenes["nube"] = pygame.image.load(carpeta_imagenes + "\\nube.png")
        imagenes["nube"] = pygame.transform.scale(imagenes["nube"], (420, 420))
    except:
        pass
    try:
        imagenes["bola_fuego"] = pygame.image.load(carpeta_imagenes + "\\BOLA DE FUEGO.png")
        imagenes["bola_fuego"] = pygame.transform.scale(imagenes["bola_fuego"], (420, 420))
    except:
        pass
    try:
        imagenes["astronauta"] = pygame.image.load(carpeta_imagenes + "\\astronauta.png")
        imagenes["astronauta"] = pygame.transform.scale(imagenes["astronauta"], (420, 420))
    except:
        pass
    try:
        imagenes["cavernicola"] = pygame.image.load(carpeta_imagenes + "\\cavernicola.png")
        imagenes["cavernicola"] = pygame.transform.scale(imagenes["cavernicola"], (420, 420))
    except:
        pass
    try:
        imagenes["futbolista"] = pygame.image.load(carpeta_imagenes + "\\futbolista.png")
        imagenes["futbolista"] = pygame.transform.scale(imagenes["futbolista"], (420, 420))
    except:
        pass
    try:
        imagenes["arcoiris"] = pygame.image.load(carpeta_imagenes + "\\arco iris.png")
        imagenes["arcoiris"] = pygame.transform.scale(imagenes["arcoiris"], (420, 420))
    except:
        pass
    try:
        imagenes["estrella"] = pygame.image.load(carpeta_imagenes + "\\estrella.png")
        imagenes["estrella"] = pygame.transform.scale(imagenes["estrella"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_anillos"] = pygame.image.load(carpeta_imagenes + "\\planeta anillos.png")
        imagenes["planeta_anillos"] = pygame.transform.scale(imagenes["planeta_anillos"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_tierra"] = pygame.image.load(carpeta_imagenes + "\\planeta tierra.png")
        imagenes["planeta_tierra"] = pygame.transform.scale(imagenes["planeta_tierra"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_malo"] = pygame.image.load(carpeta_imagenes + "\\planeta malo.png")
        imagenes["planeta_malo"] = pygame.transform.scale(imagenes["planeta_malo"], (420, 420))
    except:
        pass
    try:
        imagenes["planeta_luna"] = pygame.image.load(carpeta_imagenes + "\\planeta luna.png")
        imagenes["planeta_luna"] = pygame.transform.scale(imagenes["planeta_luna"], (420, 420))
    except:
        pass

cargar_imagenes()

<<<<<<< HEAD
ANCHO = 1280
ALTO = 720
pantalla = pygame.display.set_mode((ANCHO, ALTO))
=======
# Usamos la resolución típica de una laptop de 14 pulgadas (1366x768)
ANCHO = 1366
ALTO = 768
os.environ['SDL_VIDEO_CENTERED'] = '1'

# NO_FRAME y SCALED hace que parezca pantalla completa pero sin adueñarse de los monitores ni parpadear.
# Para agregar los botones nativos (X y -), usamos pygame.RESIZABLE junto con WINDOWMAXIMIZED.
# En Pygame CE (la versión que tienes instalada), WINDOWMAXIMIZED asegura que la ventana tome todo el espacio de la barra de tareas hacia arriba.
flags = pygame.RESIZABLE | pygame.SCALED | getattr(pygame, 'WINDOWMAXIMIZED', 0)
pantalla = pygame.display.set_mode((ANCHO, ALTO), flags)
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
pygame.display.set_caption("PREGUNTADOS KIDS - Una super aventura espacial!")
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
fuente_puntaje = pygame.font.SysFont("Comic Sans MS", 28)
fuente_mensaje = pygame.font.SysFont("Comic Sans MS", 26)

def cargar_preguntas():
    try:
        # Asegurar que se cargue desde el mismo directorio donde está el script
        ruta_script = os.path.dirname(os.path.abspath(__file__))
        ruta_json = os.path.join(ruta_script, "preguntas.json")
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
        pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(pos):
            pygame.draw.rect(superficie, self.color_hover, self.rect, border_radius=20)
        else:
            pygame.draw.rect(superficie, self.color, self.rect, border_radius=20)
        
        if self.tipo_imagen:
            # Dibujar imagen
            centro_x = self.rect.centerx
<<<<<<< HEAD
            centro_y = self.rect.centery
            dibujar_opcion(self.tipo_imagen, centro_x, centro_y, 130)
=======
            centro_y_img = self.rect.y + int(self.rect.height * 0.40)
            radio_img = int(self.rect.height * 0.35)
            
            dibujar_opcion(self.tipo_imagen, centro_x, centro_y_img, radio_img)
            
            # Dibujar el texto debajo de la imagen
            texto_surface = fuente_opcion.render(self.texto, True, BLANCO)
            texto_borde = fuente_opcion.render(self.texto, True, NEGRO)
            
            y_texto = self.rect.y + int(self.rect.height * 0.85)
            texto_rect = texto_surface.get_rect(center=(centro_x, y_texto))
            
            # Borde del texto
            for offset in range(3, 0, -1):
                superficie.blit(texto_borde, (texto_rect.x - offset, texto_rect.y - offset))
                superficie.blit(texto_borde, (texto_rect.x + offset, texto_rect.y - offset))
                superficie.blit(texto_borde, (texto_rect.x - offset, texto_rect.y + offset))
                superficie.blit(texto_borde, (texto_rect.x + offset, texto_rect.y + offset))
            
            superficie.blit(texto_surface, texto_rect)
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
        else:
            texto_surface = fuente_opcion.render(self.texto, True, NEGRO)
            texto_rect = texto_surface.get_rect(center=self.rect.center)
            superficie.blit(texto_surface, texto_rect)

    def clickeado(self):
        return self.rect.collidepoint(pygame.mouse.get_pos())

def dibujar_fondo_menu():
    pantalla.fill(NEGRO)
    if imagen_fondo:
        x_offset = -(imagen_fondo.get_width() - ANCHO) // 2
        y_offset = -(imagen_fondo.get_height() - ALTO) // 2
        pantalla.blit(imagen_fondo, (x_offset, y_offset))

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
            
            img_escalada = pygame.transform.smoothscale(img_original, (nuevo_w, nuevo_h))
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

def dibujar_imagen(tipo, x, y):
<<<<<<< HEAD
    dibujar_opcion(tipo, x, y, 140)

def dibujar_corazones(vidas):
    for i in range(vidas):
        x = 40 + i * 50
        y = 40
        pygame.draw.circle(pantalla, ROJO, (x + 12, y + 12), 15)
        pygame.draw.circle(pantalla, ROJO, (x + 38, y + 12), 15)
        pygame.draw.polygon(pantalla, ROJO, [(x, y + 22), (x + 25, y + 42), (x + 50, y + 22)])

def pantalla_inicio():
    ejecutando = True
    boton_jugar = Boton(540, 580, 220, 70, "¡JUGAR!", COLOR_BOTON)
=======
    dibujar_opcion(tipo, x, y, int(ALTO * 0.20))

def pantalla_inicio():
    ejecutando = True
    boton_jugar = Boton(ANCHO//2 - 100, ALTO - 150, 200, 60, "¡JUGAR!", COLOR_BOTON)
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
    
    while ejecutando:
        dibujar_fondo_menu()
        
        fuente_subtitulo = fuentes_personalizadas.get("subtitulo_titulo", pygame.font.SysFont("Arial", 30))
        subtitulo_texto = "¡Una Aventura Espacial!"
        subtitulo_borde_negro = fuente_subtitulo.render(subtitulo_texto, True, NEGRO)
        subtitulo = fuente_subtitulo.render(subtitulo_texto, True, AZUL)
        subtitulo_rect = subtitulo.get_rect(center=(ANCHO//2, 80))

        for offset in range(6, 0, -1):
            pantalla.blit(subtitulo_borde_negro, (subtitulo_rect.x - offset, subtitulo_rect.y - offset))

        pantalla.blit(subtitulo, subtitulo_rect)

        titulo_texto = "PREGUNTADOS KIDS"
        titulo_borde_rojo = fuente_titulo.render(titulo_texto, True, ROJO)
        titulo_borde_negro = fuente_titulo.render(titulo_texto, True, NEGRO)

        for offset in range(8, 2, -1):
            titulo_rect_borde2 = titulo_borde_rojo.get_rect(center=(ANCHO//2 - offset, 170 - offset))
            pantalla.blit(titulo_borde_rojo, titulo_rect_borde2)

        for offset in range(3, 1, -1):
            titulo_rect_borde3 = titulo_borde_negro.get_rect(center=(ANCHO//2 - offset, 170 - offset))
            pantalla.blit(titulo_borde_negro, titulo_rect_borde3)

        titulo = fuente_titulo.render(titulo_texto, True, AMARILLO)
        titulo_rect = titulo.get_rect(center=(ANCHO//2, 170))
        pantalla.blit(titulo, titulo_rect)
        
        boton_jugar.dibujar(pantalla)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if boton_jugar.clickeado():
                    return "jugar"
        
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
        
<<<<<<< HEAD
        dibujar_corazones(vidas)

=======
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
        puntaje_text = fuente_puntaje.render(f"Puntaje: {puntaje}", True, AMARILLO)
        pantalla.blit(puntaje_text, (ANCHO - 200, 30))
        
        if pregunta_actual < len(preguntas_mezcladas):
            pregunta = preguntas_mezcladas[pregunta_actual]
            
            pregunta_con_signos = pregunta["pregunta"]
            
<<<<<<< HEAD
            dibujar_imagen(pregunta["imagen"], ANCHO - 150, 250)

            renderizar_texto_centrado(pregunta_con_signos, fuentes_personalizadas["pregunta"], BLANCO, NEGRO, 450, 250, 600)
=======
            if pregunta_actual != pregunta_anterior:
                pregunta_anterior = pregunta_actual
                if pregunta_con_signos in sonidos_preguntas:
                    sonidos_preguntas[pregunta_con_signos].play()
            
            dibujar_imagen(pregunta["imagen"], int(ANCHO * 0.75), int(ALTO * 0.25))
            renderizar_texto_centrado(pregunta_con_signos, fuentes_personalizadas["pregunta"], BLANCO, NEGRO, int(ANCHO * 0.35), int(ALTO * 0.25), int(ANCHO * 0.5))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
            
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
<<<<<<< HEAD

            gap = 20
            tamano_imagen = int((ANCHO - 80) / 3)
            padding = 40
            y_opciones = 500

            if not mostrar_resultado:
                for i, opcion in enumerate(opciones):
                    x = padding + i * (tamano_imagen + gap)
                    y = y_opciones
                    boton = Boton(x, y, tamano_imagen, tamano_imagen + 20, opcion["nombre"], COLOR_BOTON)
=======
            
            tamano_imagen = 220
            gap = 50
            padding = (ANCHO - (tamano_imagen * 3 + gap * 2)) // 2
            
            if not mostrar_resultado:
                for i, opcion in enumerate(opciones):
                    x = padding + i * (tamano_imagen + gap)
                    y = ALTO - tamano_imagen - 100
                    boton = Boton(x, y, tamano_imagen, tamano_imagen, opcion["nombre"], COLOR_BOTON)
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                    boton.tipo_imagen = opcion["tipo"]
                    botones.append(boton)
                    boton.dibujar(pantalla)
            else:
                for i, opcion in enumerate(opciones):
                    x = padding + i * (tamano_imagen + gap)
<<<<<<< HEAD
                    y = y_opciones
=======
                    y = ALTO - tamano_imagen - 100
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                    if i == indice_correcto:
                        color = COLOR_BOTON_CORRECTO
                    elif respuestas.get(pregunta_actual) == i and not resultado_correcto:
                        color = COLOR_BOTON_INCORRECTO
                    else:
                        color = (100, 100, 100)
                    boton = Boton(x, y, tamano_imagen, tamano_imagen + 20, opcion["nombre"], color)
                    boton.tipo_imagen = opcion["tipo"]
                    botones.append(boton)
                    boton.dibujar(pantalla)
                
<<<<<<< HEAD
                fuente_explicacion = pygame.font.Font("C:\\Users\\jeremiasgusman710\\Desktop\\preguntados\\fuentes\\coolvetica\\Coolvetica Rg.otf", 34)
                texto_explicacion = pregunta["explicacion"]
=======
                try:
                    fuente_explicacion = pygame.font.Font("fuentes/coolvetica/Coolvetica Rg.otf", 29)
                except:
                    fuente_explicacion = pygame.font.SysFont("Comic Sans MS", 29)
                
                texto_explicacion = pregunta.get("explicacion_correcta", "") if resultado_correcto else pregunta.get("explicacion_incorrecta", "")
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                palabras = texto_explicacion.split()
                mitad = len(palabras) // 2
                linea1 = " ".join(palabras[:mitad])
                linea2 = " ".join(palabras[mitad:])

                texto1_borde = fuente_explicacion.render(linea1, True, NEGRO)
<<<<<<< HEAD
                rect1_borde = texto1_borde.get_rect(center=(ANCHO//2, 420))
=======
                rect1_borde = texto1_borde.get_rect(center=(ANCHO//2, int(ALTO * 0.43)))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                pantalla.blit(texto1_borde, rect1_borde)

                texto1 = fuente_explicacion.render(linea1, True, BLANCO)
<<<<<<< HEAD
                rect1 = texto1.get_rect(center=(ANCHO//2, 420))
=======
                rect1 = texto1.get_rect(center=(ANCHO//2, int(ALTO * 0.43)))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                pantalla.blit(texto1, rect1)

                texto2_borde = fuente_explicacion.render(linea2, True, NEGRO)
<<<<<<< HEAD
                rect2_borde = texto2_borde.get_rect(center=(ANCHO//2, 465))
=======
                rect2_borde = texto2_borde.get_rect(center=(ANCHO//2, int(ALTO * 0.43) + 40))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                pantalla.blit(texto2_borde, rect2_borde)

                texto2 = fuente_explicacion.render(linea2, True, BLANCO)
<<<<<<< HEAD
                rect2 = texto2.get_rect(center=(ANCHO//2, 465))
=======
                rect2 = texto2.get_rect(center=(ANCHO//2, int(ALTO * 0.43) + 40))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                pantalla.blit(texto2, rect2)

                if boton_continuar is None:
<<<<<<< HEAD
                    boton_continuar = Boton(540, 640, 220, 55, "Continuar", BLANCO)
=======
                    boton_continuar = Boton(ANCHO//2 - 100, ALTO - 80, 200, 50, "Continuar", BLANCO)
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
                boton_continuar.dibujar(pantalla)
            
            progreso = fuente_opcion.render(f"Pregunta {pregunta_actual + 1}/{len(preguntas)}", True, (150, 150, 150))
            pantalla.blit(progreso, (20, ALTO - 30))
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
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
        
        pygame.display.flip()
        reloj.tick(60)

def pantalla_game_over(puntaje):
    ejecutando = True
<<<<<<< HEAD
    boton_reiniciar = Boton(530, 500, 240, 70, "Jugar de nuevo", COLOR_BOTON)

=======
    boton_reiniciar = Boton(ANCHO//2 - 100, ALTO - 200, 200, 60, "Jugar de nuevo", COLOR_BOTON)
    
    if puntaje >= 500:
        mensaje = "¡Eres un experto del espacio! 🌟"
    elif puntaje >= 300:
        mensaje = "¡Muy bien! ¡Sigue aprendiendo! 🚀"
    else:
        mensaje = "¡Sigue intentando! ¡Tú puedes! 💪"
        
    if mensaje in sonidos_preguntas:
        sonidos_preguntas[mensaje].play()
    
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
    while ejecutando:
        dibujar_fondo_juego()

        titulo = fuente_titulo.render("¡Fin del juego!", True, AMARILLO)
        titulo_rect = titulo.get_rect(center=(ANCHO//2, 200))
        pantalla.blit(titulo, titulo_rect)

        puntaje_text = fuente_pregunta.render(f"Tu puntaje: {puntaje}", True, CELESTE)
        puntaje_rect = puntaje_text.get_rect(center=(ANCHO//2, 320))
        pantalla.blit(puntaje_text, puntaje_rect)

        if puntaje >= 500:
            mensaje_pantalla = "¡Eres un experto del espacio! 🌟"
        elif puntaje >= 300:
            mensaje_pantalla = "¡Muy bien! ¡Sigue aprendiendo! 🚀"
        else:
<<<<<<< HEAD
            mensaje = "¡Sigue intentando! ¡Tú puedes! 💪"

        mensaje_text = fuente_mensaje.render(mensaje, True, VERDE)
        mensaje_rect = mensaje_text.get_rect(center=(ANCHO//2, 420))
=======
            mensaje_pantalla = "¡Sigue intentando! ¡Tú puedes! 💪"
        
        mensaje_text = fuente_mensaje.render(mensaje_pantalla, True, VERDE)
        mensaje_rect = mensaje_text.get_rect(center=(ANCHO//2, 330))
>>>>>>> 36941e6cb1e338edc76d2f7b6943596a9fde5eaa
        pantalla.blit(mensaje_text, mensaje_rect)
        
        boton_reiniciar.dibujar(pantalla)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if boton_reiniciar.clickeado():
                    if mensaje in sonidos_preguntas:
                        sonidos_preguntas[mensaje].stop()
                    return True
        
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