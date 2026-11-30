
import os
import asyncio
import sys
import math
import random
import pygame

CARPETA_JUEGO = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# WALL BREAKER: PIXEL ARCADE EDITION
# Python 3.13 + Pygame 2.6.1
# ============================================================

pygame.init()

try:
    pygame.mixer.init()
    pygame.mixer.set_num_channels(16)
    AUDIO_DISPONIBLE = True

except pygame.error as error:
    AUDIO_DISPONIBLE = False
    print(f"ERROR AL INICIAR AUDIO: {error}")

ANCHO, ALTO = 1900, 1000
FPS = 60

# El HUD queda fuera del campo: la pelota solo se mueve debajo de esta zona.
CAMPO_IZQUIERDO = 25
CAMPO_SUPERIOR = 125
CAMPO_DERECHO = ANCHO - 25
CAMPO_INFERIOR = ALTO - 25

pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("WALL BREAKER // PIXEL ARCADE")
reloj = pygame.time.Clock()

# ---------------------- PALETA DE COLORES --------------------

FONDO = (9, 12, 27)
PANEL = (18, 25, 48)
PANEL_CLARO = (28, 39, 68)
BLANCO = (240, 246, 255)
GRIS = (145, 160, 190)
VERDE = (57, 255, 136)
VERDE_OSCURO = (22, 105, 66)
CIAN = (44, 225, 255)
ROJO = (255, 65, 94)
AMARILLO = (255, 221, 74)
MORADO = (184, 104, 255)
NARANJA = (255, 153, 55)

COLORES_BLOQUES = [
    ROJO,
    NARANJA,
    AMARILLO,
    VERDE,
    CIAN,
    MORADO,
]

COLORES_POWERUPS = {
    "paleta_grande": CIAN,
    "paleta_pequena": ROJO,
    "paleta_rapida": VERDE,
    "paleta_lenta": AMARILLO,
    "pelota_rapida": MORADO,
    "pelota_lenta": (70, 235, 225),
    "superball": (255, 120, 35),
    "escudo": (90, 170, 255),
    "vida_extra": (57, 255, 136),      # Verde brillante
    "pelota_dividida": (255, 220, 80), # Divide la pelota en tres
}

NOMBRES_POWERUPS = {
    "paleta_grande": "PAL. GRANDE",
    "paleta_pequena": "PAL. PEQUENA",
    "paleta_rapida": "PAL. RAPIDA",
    "paleta_lenta": "PAL. LENTA",
    "pelota_rapida": "BOLA RAPIDA",
    "pelota_lenta": "BOLA LENTA",
    "superball": "SUPERBALL",
    "escudo": "ESCUDO",
    "vida_extra": "+1 VIDA",
    "pelota_dividida": "Clonacion",
}

# ---------------------- TIPOGRAFIA ---------------------------

FUENTE_TITULO = pygame.font.SysFont("consolas", 94, bold=True)
FUENTE_GRANDE = pygame.font.SysFont("consolas", 56, bold=True)
FUENTE_MEDIANA = pygame.font.SysFont("consolas", 34, bold=True)
FUENTE_NORMAL = pygame.font.SysFont("consolas", 25, bold=True)
FUENTE_PEQUENA = pygame.font.SysFont("consolas", 19, bold=True)

# ------------- CONFIGURACION VISUAL POR DIFICULTAD -----------

VISUALES_DIFICULTAD = {
    "MUY FACIL": {
        "color_base": (9, 12, 27),       # Azul muy oscuro (Original)
        "color_patron": (20, 25, 45),    # Patrón sutil
        "tipo_patron": "puntos",         # Puntos dispersos
        "opacidad": 0                    # Sin capa extra
    },
    "FACIL": {
        "color_base": (12, 25, 28),      # Verde azulado oscuro
        "color_patron": (25, 45, 40),    # Líneas verticales suaves
        "tipo_patron": "lineas_vert",
        "opacidad": 15                   # Muy leve oscurecimiento
    },
    "NORMAL": {
        "color_base": (25, 12, 25),      # Morado oscuro
        "color_patron": (45, 25, 45),    # Cuadrícula diagonal
        "tipo_patron": "diagonal",
        "opacidad": 25                   # Leve capa oscura
    },
    "DIFICIL": {
        "color_base": (28, 12, 12),      # Rojo oscuro
        "color_patron": (55, 20, 20),    # Cruces o rejilla densa
        "tipo_patron": "rejilla",
        "opacidad": 40                   # Capa media
    },
    "MUY DIFICIL": {
        "color_base": (20, 10, 5),       # Casi negro con tinte naranja
        "color_patron": (40, 25, 10),    # Triángulos/Pirámides
        "tipo_patron": "triangulos",
        "opacidad": 60                   # Ambiente tenso
    }
}

# ---------------------- SISTEMA DE PARTÍCULAS ----------------
class Particula:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vel_x = random.uniform(-3, 3)
        self.vel_y = random.uniform(-3, 3)
        self.vida = 25 # Duración en frames

    def actualizar(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vida -= 1

    def dibujar(self, superficie):
        if self.vida > 0:
            s = pygame.Surface((4, 4), pygame.SRCALPHA)
            alpha = int((self.vida / 25) * 255)
            s.fill((*self.color, alpha))
            superficie.blit(s, (int(self.x), int(self.y)))

lista_particulas = []

def crear_explosion(x, y, color):
    for _ in range(10):
        lista_particulas.append(Particula(x, y, color))

# ----------------- SONIDOS Y MUSICA --------------------

sonido_activado = True
musica_activada = True
volumen_musica = 0.35
sonidos_cache = {}

def obtener_sonido(tipo):
    """Carga los efectos de sonido y usa MA.ogg como respaldo."""

    if tipo in sonidos_cache:
        return sonidos_cache[tipo]

    mapa_archivos = {
        'pared': "rebote_pared.ogg",
        'paleta': "rebote_paleta.ogg",
        'bloque': "romper_bloque.ogg",
        'click': "MA.ogg"
    }

    nombre = mapa_archivos.get(tipo, "MA.ogg")
    ruta_sonido = os.path.join(CARPETA_JUEGO, nombre)

    try:
        if os.path.isfile(ruta_sonido):
            s = pygame.mixer.Sound(ruta_sonido)
            s.set_volume(0.4)
            sonidos_cache[tipo] = s
            return s

        print(f"SONIDO NO ENCONTRADO: {nombre}")

        # Recuperar MA.ogg como sonido de respaldo
        ruta_respaldo = os.path.join(CARPETA_JUEGO, "MA.ogg")

        if os.path.isfile(ruta_respaldo):
            if 'default' not in sonidos_cache:
                s_def = pygame.mixer.Sound(ruta_respaldo)
                s_def.set_volume(0.4)
                sonidos_cache['default'] = s_def

            return sonidos_cache['default']

        print("Tampoco se encontró MA.ogg")
        return None

    except pygame.error as error:
        print(f"ERROR AL CARGAR {nombre}: {error}")
        return None

def reproducir_sonido(tipo='pared'):
    if not sonido_activado or not AUDIO_DISPONIBLE:
        return

    s = obtener_sonido(tipo)

    if s:
        s.play()

# Musica original en WAV: funciona sin depender del soporte MP3 de SDL_mixer.
# Se buscan primero junto al .py y despues en carpetas music/ o musica/.
MUSICA_POR_DIFICULTAD = {
    "MUY FACIL": "musica_muy_facil.ogg",
    "FACIL": "musica_facil.ogg",
    "NORMAL": "musica_normal.ogg",
    "DIFICIL": "musica_dificil.ogg",
    "MUY DIFICIL": "musica_muy_dificil.ogg",
}
_musica_cargada = None


def buscar_archivo_musica(nombre):
    """Busca una pista en la carpeta del juego y en subcarpetas habituales."""
    if not nombre:
        return None
    base = os.path.splitext(nombre)[0]
    extensiones = (".wav", ".ogg", ".mp3")
    carpetas = (CARPETA_JUEGO, os.path.join(CARPETA_JUEGO, "musica"),
                os.path.join(CARPETA_JUEGO, "music"))
    candidatos = []
    for carpeta in carpetas:
        for extension in extensiones:
            candidatos.append(os.path.join(carpeta, base + extension))
    # Pista generica de respaldo, tambien acepta formatos alternativos.
    for carpeta in carpetas:
        for extension in extensiones:
            candidatos.append(os.path.join(carpeta, "musica_nivel" + extension))
    for ruta in candidatos:
        if os.path.isfile(ruta):
            return ruta
    return None

def iniciar_musica():
    global _musica_cargada

    if not AUDIO_DISPONIBLE or not musica_activada or estado != JUGANDO:
        return

    dificultad = NIVELES_DISPONIBLES[nivel_actual]["dificultad"]
    nombre = MUSICA_POR_DIFICULTAD.get(dificultad)
    ruta = buscar_archivo_musica(nombre)

    if ruta is None:
        pygame.mixer.music.stop()
        _musica_cargada = None
        return

    try:
        identidad = os.path.abspath(ruta)

        if _musica_cargada != identidad:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(ruta)
            _musica_cargada = identidad
            pygame.mixer.music.set_volume(volumen_musica)
            pygame.mixer.music.play(-1)

        elif not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)

    except (pygame.error, OSError) as error:
        print(f"No se pudo reproducir la musica '{ruta}': {error}")
        _musica_cargada = None


def pausar_musica():
    if AUDIO_DISPONIBLE and musica_activada:
        pygame.mixer.music.pause()


def reanudar_musica():
    if not AUDIO_DISPONIBLE or not musica_activada:
        return

    if _musica_cargada is not None:
        pygame.mixer.music.unpause()
    else:
        iniciar_musica()


def detener_musica():
    if AUDIO_DISPONIBLE:
        pygame.mixer.music.stop()


def alternar_efectos():
    global sonido_activado
    sonido_activado = not sonido_activado


def alternar_musica():
    global musica_activada

    musica_activada = not musica_activada

    if not musica_activada:
        if AUDIO_DISPONIBLE:
            pygame.mixer.music.pause()

    elif estado == JUGANDO:
        reanudar_musica()


def cambiar_volumen_musica(posicion_x, barra=None):
    global volumen_musica

    if barra is None:
        barra = BARRA_VOLUMEN_MUSICA

    inicio = barra.left
    ancho = barra.width

    volumen_musica = max(
        0.0,
        min(1.0, (posicion_x - inicio) / ancho)
    )

    if AUDIO_DISPONIBLE:
        pygame.mixer.music.set_volume(volumen_musica)


def reproducir_click():
    reproducir_sonido('click')

# ---------------------- ESTADOS DEL JUEGO --------------------

MENU = "menu"
NIVELES = "niveles"
CONFIGURACION = "configuracion"
JUGANDO = "jugando"
PAUSA = "pausa"
GAME_OVER = "game_over"
VICTORIA = "victoria"

estado = MENU
nivel_actual = 1

# Preparamos las futuras dificultades.
# Los niveles 2 a 6 estan reservados para futuras versiones.
NIVELES_DISPONIBLES = {
    1: {"nombre": "INICIO TRANQUILO", "dificultad": "MUY FACIL", "filas": 7, "columnas": 28, "velocidad": 7, "vidas": 4, "patron_muros": 0},
    2: {"nombre": "LLUVIA DE BLOQUES", "dificultad": "MUY FACIL", "filas": 8, "columnas": 28, "velocidad": 7, "vidas": 4, "patron_muros": 0},
    3: {"nombre": "PRIMEROS MUROS", "dificultad": "MUY FACIL", "filas": 8, "columnas": 28, "velocidad": 7.5, "vidas": 4, "patron_muros": 1},
    4: {"nombre": "RUTA ABIERTA", "dificultad": "FACIL", "filas": 8, "columnas": 28, "velocidad": 8, "vidas": 4, "patron_muros": 1},
    5: {"nombre": "DOBLE BARRERA", "dificultad": "FACIL", "filas": 9, "columnas": 28, "velocidad": 8, "vidas": 3, "patron_muros": 1},
    6: {"nombre": "MUROS DISPERSOS", "dificultad": "FACIL", "filas": 9, "columnas": 28, "velocidad": 8.5, "vidas": 3, "patron_muros": 2},
    7: {"nombre": "ZONA DE RIESGO", "dificultad": "NORMAL", "filas": 9, "columnas": 28, "velocidad": 9, "vidas": 3, "patron_muros": 2},
    8: {"nombre": "LABERINTO", "dificultad": "NORMAL", "filas": 10, "columnas": 28, "velocidad": 9.5, "vidas": 3, "patron_muros": 2},
    9: {"nombre": "DEFENSA CENTRAL", "dificultad": "NORMAL", "filas": 10, "columnas": 28, "velocidad": 10, "vidas": 3, "patron_muros": 3},
    10: {"nombre": "CORREDOR BLINDADO", "dificultad": "DIFICIL", "filas": 10, "columnas": 28, "velocidad": 10, "vidas": 3, "patron_muros": 3},
    11: {"nombre": "MURO CRUZADO", "dificultad": "DIFICIL", "filas": 11, "columnas": 28, "velocidad": 10.5, "vidas": 2, "patron_muros": 3},
    12: {"nombre": "FORTALEZA", "dificultad": "DIFICIL", "filas": 11, "columnas": 28, "velocidad": 11, "vidas": 2, "patron_muros": 4},
    13: {"nombre": "CAMPO MINADO", "dificultad": "MUY DIFICIL", "filas": 11, "columnas": 28, "velocidad": 11.5, "vidas": 2, "patron_muros": 4},
    14: {"nombre": "ULTIMA DEFENSA", "dificultad": "MUY DIFICIL", "filas": 12, "columnas": 28, "velocidad": 12, "vidas": 2, "patron_muros": 4},
    15: {"nombre": "MURO IMPENETRABLE", "dificultad": "MUY DIFICIL", "filas": 12, "columnas": 28, "velocidad": 13, "vidas": 2, "patron_muros": 5}
}

# ---------------------- JUGADOR Y PELOTA ---------------------

paleta = pygame.Rect(0, 0, 135, 12)
paleta.midbottom = (ANCHO // 2, ALTO - 70)

pelota = pygame.Rect(0, 0, 20, 20)

ANCHO_PALETA_BASE = 135
VELOCIDAD_PALETA_BASE = 16
VELOCIDAD_PALETA_VERTICAL = 7
PALETA_Y_MIN = ALTO - 117
PALETA_Y_MAX = ALTO - 47
VELOCIDAD_PELOTA_BASE = 11
DURACION_POWERUP = 20000
DURACION_SUPERBALL = 10000
DURACION_ESCUDO_MUY_FACIL = 10000
DURACION_ESCUDO_FACIL = 6000

velocidad_paleta_actual = VELOCIDAD_PALETA_BASE
velocidad_pelota_actual = VELOCIDAD_PELOTA_BASE

vel_x = 0.0
vel_y = 0.0
pelota_lanzada = False

puntos = 0
vidas = 3
record = 0

bloques = []
powerups_caidos = []
pelotas_extra = []
mensaje_powerup = ""
mensaje_powerup_hasta = 0
efectos_activos = {}
tipos_powerups = []

# ---------------------- UTILIDADES GRAFICAS ------------------


def dibujar_texto(texto, fuente, color, x, y, centro=True):
    superficie = fuente.render(texto, True, color)
    rect = superficie.get_rect()

    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    pantalla.blit(superficie, rect)
    return rect

def dibujar_fondo(dificultad=None):
    # 1. Determinar configuración visual
    if dificultad and dificultad in VISUALES_DIFICULTAD:
        config = VISUALES_DIFICULTAD[dificultad]
        color_base = config["color_base"]
        color_patron = config["color_patron"]
        tipo = config["tipo_patron"]
        opacidad = config["opacidad"]
    else:
        # Estilo por defecto (Menú o error)
        color_base = FONDO
        color_patron = (15, 23, 43)
        tipo = "cuadricula"
        opacidad = 0

    # 2. Rellenar base
    pantalla.fill(color_base)

    # 3. Aplicar capa de opacidad si es necesario
    if opacidad > 0:
        capa_oscura = pygame.Surface((ANCHO, ALTO))
        capa_oscura.fill((0, 0, 0))
        capa_oscura.set_alpha(opacidad)
        pantalla.blit(capa_oscura, (0, 0))

    # 4. Dibujar patrones decorativos sutiles
    if tipo == "puntos":
        for x in range(0, ANCHO, 40):
            for y in range(0, ALTO, 40):
                if (x + y) % 80 == 0: 
                    pygame.draw.circle(pantalla, color_patron, (x, y), 2)
    elif tipo == "lineas_vert":
        for x in range(0, ANCHO, 60):
            pygame.draw.line(pantalla, color_patron, (x, 0), (x, ALTO), 1)
    elif tipo == "diagonal":
        for i in range(-ALTO, ANCHO, 40):
            pygame.draw.line(pantalla, color_patron, (i, 0), (i + ALTO, ALTO), 1)
    elif tipo == "rejilla":
        tam_celda = 30
        for x in range(0, ANCHO, tam_celda):
            pygame.draw.line(pantalla, color_patron, (x, 0), (x, ALTO), 1)
        for y in range(0, ALTO, tam_celda):
            pygame.draw.line(pantalla, color_patron, (0, y), (ANCHO, y), 1)
    elif tipo == "triangulos":
        for x in range(0, ANCHO, 50):
            for y in range(0, ALTO, 50):
                pts = [(x, y), (x+25, y+25), (x, y+50)]
                pygame.draw.polygon(pantalla, color_patron, pts, 1)
    else: # Cuadricula clasica
        for x in range(0, ANCHO, 50):
            pygame.draw.line(pantalla, color_patron, (x, 0), (x, ALTO), 1)
        for y in range(0, ALTO, 50):
            pygame.draw.line(pantalla, color_patron, (0, y), (ANCHO, y), 1)

    # 5. Marco exterior (SIEMPRE verde para mantener la identidad)
    pygame.draw.rect(pantalla, VERDE, (1, 1, ANCHO - 2, ALTO - 2), 3)




def dibujar_boton(rect, texto, activo=True, seleccionado=False):
    mouse_encima = rect.collidepoint(pygame.mouse.get_pos())

    if not activo:
        fondo = (25, 29, 43)
        borde = (65, 72, 91)
        color_texto = (95, 105, 126)
    elif seleccionado or mouse_encima:
        fondo = VERDE_OSCURO
        borde = VERDE
        color_texto = BLANCO
    else:
        fondo = PANEL
        borde = CIAN
        color_texto = BLANCO

    pygame.draw.rect(pantalla, fondo, rect)
    pygame.draw.rect(pantalla, borde, rect, 3)

    # Esquinas pixeladas.
    largo = 13
    pygame.draw.rect(
        pantalla, borde,
        (rect.left, rect.top, largo, 4)
    )
    pygame.draw.rect(
        pantalla, borde,
        (rect.right - largo, rect.bottom - 4, largo, 4)
    )

    dibujar_texto(
        texto, FUENTE_NORMAL, color_texto,
        rect.centerx, rect.centery
    )


def dibujar_panel(rect):
    pygame.draw.rect(pantalla, PANEL, rect)
    pygame.draw.rect(pantalla, (48, 72, 102), rect, 2)


def dibujar_bloque_decorativo(x, y, color, ancho=42, alto=22):
    pygame.draw.rect(
        pantalla, color, (x, y, ancho, alto)
    )
    pygame.draw.rect(
        pantalla, BLANCO, (x, y, ancho, 3)
    )
    pygame.draw.rect(
        pantalla, (0, 0, 0), (x, y + alto - 4, ancho, 4)
    )


def dibujar_logo(y=165):
    # Sombra y texto principal.
    dibujar_texto(
        "WALL BREAKER",
        FUENTE_TITULO,
        (20, 110, 75),
        ANCHO // 2 + 5, y + 7
    )

    dibujar_texto(
        "WALL BREAKER",
        FUENTE_TITULO,
        VERDE,
        ANCHO // 2, y
    )

    dibujar_texto(
        "P I X E L   A R C A D E",
        FUENTE_NORMAL,
        CIAN,
        ANCHO // 2, y + 70
    )



def dibujar_pie():
    dibujar_texto(
        "FLECHAS / A-D: MOVER     ESPACIO: LANZAR     ESC: PAUSA",
        FUENTE_PEQUENA, GRIS,
        ANCHO // 2, ALTO - 48
    )


def dibujar_controles_partida():
    # Ayuda en una franja propia: nunca se dibuja encima de la partida.
    dibujar_texto(
        "FLECHAS / A-D: MOVER       ESPACIO: LANZAR       ESC: PAUSA",
        FUENTE_PEQUENA, GRIS, ANCHO // 2, 101
    )

# ---------------------- PLANTILLAS DE NIVELES (ESTILO MANY BRICK BREAKERS) ----------------------
# # = Bloque Irrompible (Muro)
# . = Bloque destructible; las zonas vacías se representan con espacios (no usadas en estas plantillas).

PLANTILLAS_NIVELES = {
    1: [ # Nivel 1: Muy Fácil - Entrada amplia central
        "....................",
        "####################",
        "####################",
        "######........######", 
        "####################",
        "####################",
        "####################"
    ],
    2: [ # Nivel 2: Muy Fácil - Torres abiertas
        "######......######",
        "######......######",
        "######......######",
        "..................",
        "######......######",
        "######......######",
        "######......######",
        "######......######"
    ],
    3: [ # Nivel 3: Fácil - Zig-Zag con pasillos laterales abiertos
        "#####.....########",
        "#####.###.########",
        "#####.###........#",
        "#####.###.#####.##",
        "#.......#####.####",
        ".#.#####.#####.###",
        ".#.#####.........#",
        "..###############.",
        ".................."
    ],
    4: [ # Nivel 4: Fácil - Fortaleza con entradas laterales
        "....................",
        ".##################.",
        ".#................#.",
        ".#.##############.#.",
        ".#.#............#.#.",
        ".#.#.##########.#.#.",
        ".#.#.#........#.#.#.",
        ".#.#.##########.#.#.",
        ".#.#............#.#.",
        ".#.##############.#.",
        ".#................#.",
        ".##################.",
        "...................."
    ],
    5: [ # Nivel 5: Normal - Escalera con base abierta
        "....................",
        "#...................",
        "##..................",
        "###.................",
        "####................",
        "#####...............",
        "######..............",
        "#######.............",
        "########............",
        "#########...........",
        "##########..........",
        "###########........."
    ]
}

# Para niveles superiores al 5, usaremos generación procedural basada en dificultad
def generar_plantilla_procedural(nivel, filas, columnas):
    """Genera patrones complejos pero JUSTOS para niveles 6 en adelante"""
    plantilla = []
    
    # Asegurar que la última fila siempre tenga huecos para que la pelota pueda entrar si rebota
    # o al menos dar una oportunidad. En Many Brick Breakers, los muros suelen tener entradas laterales.
    
    for f in range(filas):
        fila_str = ""
        for c in range(columnas):
            es_muro = False
            
            # Lógica de patrones basada en la fila
            if f < filas - 1: # No poner muros en la última fila absoluta para evitar bloqueos totales
                
                # Patrón 1: Columnas alternas con huecos grandes (Niveles pares)
                if nivel % 2 == 0:
                    if c % 4 != 0 and c % 4 != 3: # Deja pasillos cada 4 bloques
                        if random.random() > 0.3: # 70% chance de ser muro en esas columnas
                            es_muro = True
                
                # Patrón 2: Filas horizontales con ventanas (Niveles impares)
                else:
                    if f % 3 != 0: # Cada 3ra fila es un pasillo horizontal vacío
                        if c % 5 != 0: # Y deja huecos verticales cada 5 bloques
                            if random.random() > 0.4:
                                es_muro = True
            
            # Forzar huecos en los bordes laterales para facilitar ángulos
            if c == 0 or c == columnas - 1:
                if f > 2: # Los primeros 2 pisos pueden ser muros, el resto abierto
                    es_muro = False

            fila_str += "#" if es_muro else "."
        
        plantilla.append(fila_str)
    
    return plantilla

def dibujar_figura(plantilla, x_inicio, y_inicio, ancho, alto, tipo_bloque='C'):
    """Modifica una plantilla de caracteres colocando un tipo de bloque."""
    if not plantilla or tipo_bloque not in ('C', 'R', 'W', '#', '.'):
        return
    filas = [list(fila) for fila in plantilla]
    for y in range(max(0, y_inicio), min(y_inicio + alto, len(filas))):
        for x in range(max(0, x_inicio), min(x_inicio + ancho, len(filas[y]))):
            filas[y][x] = tipo_bloque
    plantilla[:] = [''.join(fila) for fila in filas]



def generar_nivel_geometrico(nivel, filas, columnas):
    """
    Genera 15 diseños fijos y diferentes.
    Los espacios representan pasillos y las letras representan bloques.
    Los recorridos inferiores permanecen conectados con la entrada.
    """

    mapa = [[' ' for _ in range(columnas)] for _ in range(filas)]

    def rect(f1, f2, c1, c2, tipo='C'):
        for f in range(max(0, f1), min(filas, f2 + 1)):
            for c in range(max(0, c1), min(columnas, c2 + 1)):
                mapa[f][c] = tipo

    def hueco(f1, f2, c1, c2):
        rect(f1, f2, c1, c2, ' ')

    def muro_h(f, c1, c2):
        rect(f, f, c1, c2, '#')

    def muro_v(c, f1, f2):
        rect(f1, f2, c, c, '#')

    # --------------------------------------------------------
    # 15 FORMACIONES DISEÑADAS INDIVIDUALMENTE
    # --------------------------------------------------------

    if nivel == 1:
        # Entrada central amplia y dos alas sencillas.
        rect(0, 1, 3, 24)
        rect(2, 4, 2, 8)
        rect(2, 4, 19, 25)
        rect(5, 5, 5, 22)
        hueco(5, 5, 12, 15)
        hueco(3, 4, 11, 16)

    elif nivel == 2:
        # Dos torres separadas con un corredor central.
        rect(0, 4, 1, 8)
        rect(0, 4, 19, 26)
        rect(0, 1, 9, 18)
        rect(5, 5, 3, 24)
        hueco(5, 5, 11, 16)
        hueco(2, 4, 11, 16)

    elif nivel == 3:
        # Escalones laterales con entrada central.
        rect(0, 1, 2, 25)
        rect(2, 2, 2, 10)
        rect(2, 2, 17, 25)
        rect(3, 3, 5, 12)
        rect(3, 3, 15, 22)
        rect(4, 4, 7, 10)
        rect(4, 4, 17, 20)
        muro_h(5, 2, 9)
        muro_h(5, 18, 25)
        hueco(2, 5, 12, 15)

    elif nivel == 4:
        # Fortaleza abierta con entrada inferior central.
        rect(0, 0, 2, 25)
        muro_v(2, 1, 5)
        muro_v(25, 1, 5)
        muro_h(2, 5, 22)
        muro_h(4, 5, 22)
        rect(1, 1, 5, 10)
        rect(1, 1, 17, 22)
        hueco(2, 4, 12, 15)
        hueco(4, 4, 10, 17)

    elif nivel == 5:
        # Doble barrera con accesos alternados.
        rect(0, 1, 1, 26)
        muro_h(2, 1, 10)
        muro_h(2, 16, 26)
        muro_h(4, 5, 22)
        muro_h(6, 1, 11)
        muro_h(6, 16, 26)
        hueco(2, 2, 11, 15)
        hueco(4, 4, 1, 4)
        hueco(4, 4, 23, 26)
        hueco(6, 6, 12, 15)

    elif nivel == 6:
        # Corredores laterales y núcleo escalonado.
        rect(0, 1, 2, 25)
        rect(2, 5, 2, 5)
        rect(2, 5, 22, 25)
        rect(2, 2, 6, 21)
        rect(3, 3, 7, 12)
        rect(3, 3, 15, 20)
        rect(4, 4, 9, 18)
        rect(5, 5, 6, 21)
        hueco(2, 5, 12, 15)
        hueco(5, 5, 1, 5)
        hueco(5, 5, 22, 26)

    elif nivel == 7:
        # Laberinto de tres pasillos horizontales.
        rect(0, 0, 1, 26)
        muro_h(2, 1, 22)
        muro_h(3, 5, 26)
        muro_h(4, 1, 22)
        muro_h(5, 5, 26)
        muro_h(6, 1, 22)
        hueco(2, 2, 23, 26)
        hueco(3, 3, 1, 4)
        hueco(4, 4, 23, 26)
        hueco(5, 5, 1, 4)
        hueco(6, 6, 12, 15)

    elif nivel == 8:
        # Laberinto central en forma de espiral abierta.
        rect(0, 0, 2, 25)
        muro_v(2, 1, 7)
        muro_h(2, 3, 22)
        muro_v(22, 2, 6)
        muro_h(6, 6, 22)
        muro_v(6, 3, 6)
        muro_h(3, 6, 17)
        muro_v(17, 3, 5)
        muro_h(5, 10, 17)
        hueco(2, 2, 23, 26)
        hueco(6, 6, 3, 5)
        hueco(3, 3, 3, 5)
        hueco(5, 5, 18, 21)
        hueco(6, 7, 12, 15)

    elif nivel == 9:
        # Defensa central con dos accesos laterales.
        rect(0, 1, 2, 25)
        rect(2, 5, 4, 10)
        rect(2, 5, 17, 23)
        muro_h(2, 11, 16)
        muro_h(4, 8, 19)
        muro_v(8, 3, 5)
        muro_v(19, 3, 5)
        hueco(2, 2, 2, 3)
        hueco(2, 2, 24, 25)
        hueco(4, 4, 11, 16)
        hueco(5, 7, 12, 15)

    elif nivel == 10:
        # Corredor blindado con entrada en zigzag.
        rect(0, 1, 1, 26)
        muro_h(2, 1, 23)
        muro_h(3, 5, 26)
        muro_h(4, 1, 23)
        muro_h(5, 5, 26)
        muro_h(6, 1, 23)
        hueco(2, 2, 24, 26)
        hueco(3, 3, 1, 4)
        hueco(4, 4, 24, 26)
        hueco(5, 5, 1, 4)
        hueco(6, 7, 12, 15)

    elif nivel == 11:
        # Muro cruzado con rutas laterales.
        rect(0, 1, 2, 25)
        muro_v(13, 1, 6)
        muro_h(3, 2, 11)
        muro_h(3, 15, 25)
        muro_h(5, 5, 22)
        muro_v(5, 3, 5)
        muro_v(22, 3, 5)
        hueco(1, 6, 11, 12)
        hueco(3, 3, 12, 14)
        hueco(5, 5, 2, 4)
        hueco(5, 5, 23, 25)
        hueco(6, 7, 12, 15)

    elif nivel == 12:
        # Fortaleza de cámaras conectadas.
        rect(0, 0, 2, 25)
        muro_v(2, 1, 6)
        muro_v(25, 1, 6)
        muro_h(2, 4, 23)
        muro_h(4, 2, 25)
        muro_h(6, 4, 23)
        muro_v(7, 2, 4)
        muro_v(20, 2, 4)
        hueco(2, 2, 2, 3)
        hueco(2, 2, 24, 25)
        hueco(4, 4, 11, 16)
        hueco(6, 6, 2, 3)
        hueco(6, 6, 24, 25)
        hueco(6, 7, 12, 15)

    elif nivel == 13:
        # Campo de obstáculos con corredores alternos.
        rect(0, 1, 1, 26)
        muro_h(2, 1, 10)
        muro_h(2, 16, 26)
        muro_h(3, 5, 22)
        muro_h(4, 1, 10)
        muro_h(4, 16, 26)
        muro_h(5, 5, 22)
        muro_h(6, 1, 10)
        muro_h(6, 16, 26)
        hueco(2, 2, 11, 15)
        hueco(3, 3, 1, 4)
        hueco(4, 4, 11, 15)
        hueco(5, 5, 23, 26)
        hueco(6, 7, 12, 15)

    elif nivel == 14:
        # Laberinto de anillos con conexiones laterales.
        rect(0, 0, 2, 25)
        muro_h(2, 3, 24)
        muro_v(3, 1, 6)
        muro_v(24, 1, 6)
        muro_h(5, 5, 22)
        muro_v(5, 3, 5)
        muro_v(22, 3, 5)
        muro_h(3, 8, 19)
        muro_h(6, 3, 24)
        hueco(2, 2, 12, 15)
        hueco(3, 3, 4, 7)
        hueco(3, 3, 20, 23)
        hueco(5, 5, 3, 4)
        hueco(5, 5, 23, 24)
        hueco(6, 7, 12, 15)

    else:
        # Nivel 15: fortaleza final con recorrido serpenteante.
        rect(0, 0, 1, 26)
        muro_h(2, 1, 24)
        muro_h(3, 4, 26)
        muro_h(4, 1, 24)
        muro_h(5, 4, 26)
        muro_h(6, 1, 24)
        muro_v(4, 2, 4)
        muro_v(23, 3, 5)
        hueco(2, 2, 25, 26)
        hueco(3, 3, 1, 3)
        hueco(4, 4, 25, 26)
        hueco(5, 5, 1, 3)
        hueco(6, 6, 12, 15)
        hueco(7, 7, 10, 17)

    # --------------------------------------------------------
    # ENTRADA INFERIOR Y RESISTENCIA SEGÚN DIFICULTAD
    # --------------------------------------------------------

    dificultad = NIVELES_DISPONIBLES[nivel]["dificultad"]

    # Mantener una entrada real desde la parte inferior.
    centro = columnas // 2

    ancho_entrada = {
        "MUY FACIL": 10,
        "FACIL": 8,
        "NORMAL": 6,
        "DIFICIL": 5,
        "MUY DIFICIL": 4,
    }[dificultad]

    hueco(
        max(0, filas - 2),
        filas - 1,
        centro - ancho_entrada // 2,
        centro + ancho_entrada // 2
    )

    # La resistencia se asigna de manera fija y ordenada.
    # No cambia aleatoriamente al reiniciar el nivel.
    for f in range(filas):
        for c in range(columnas):
            if mapa[f][c] != 'C':
                continue

            valor = (f * 17 + c * 11 + nivel * 7) % 100

            if dificultad == "MUY FACIL":
                continue

            elif dificultad == "FACIL":
                if valor < 5:
                    mapa[f][c] = 'R'

            elif dificultad == "NORMAL":
                if valor < 17:
                    mapa[f][c] = 'R'

            elif dificultad == "DIFICIL":
                if valor < 30:
                    mapa[f][c] = 'W'
                elif valor < 43:
                    mapa[f][c] = 'R'

            elif dificultad == "MUY DIFICIL":
                if valor < 35:
                    mapa[f][c] = 'X'
                elif valor < 60:
                    mapa[f][c] = 'W'
                elif valor < 72:
                    mapa[f][c] = 'R'

    return [''.join(fila) for fila in mapa]


# ---------------------- NIVELES Y REINICIO -------------------


def crear_bloques():
    global bloques, tipos_powerups
    bloques.clear()

    configuracion = NIVELES_DISPONIBLES[nivel_actual]
    filas_config = configuracion["filas"]
    columnas_config = configuracion["columnas"]
    dificultad = configuracion["dificultad"]

    # Los quince niveles usan una plantilla horizontal equilibrada y progresiva.
    plantilla_base = generar_nivel_geometrico(
        nivel_actual, filas_config, columnas_config
    )

    # Todas las filas deben tener el mismo ancho para mantener la alineación.
    ancho_plantilla = max((len(fila) for fila in plantilla_base), default=0)
    plantilla_base = [fila.ljust(ancho_plantilla) for fila in plantilla_base]

    # Cálculos de posicionamiento
    ancho_bloque = 48  
    alto_bloque = 18   
    separacion_x = 5   
    separacion_y = 5   
    
    ancho_total_plantilla = len(plantilla_base[0]) * (ancho_bloque + separacion_x)
    inicio_x = (ANCHO - ancho_total_plantilla) // 2
    inicio_y = CAMPO_SUPERIOR + 28

    temp_bloques = []

    # LECTURA DE LA PLANTILLA CARÁCTER POR CARÁCTER
    for fila_idx, fila_str in enumerate(plantilla_base):
        for col_idx, char in enumerate(fila_str):
            x = inicio_x + col_idx * (ancho_bloque + separacion_x)
            y = inicio_y + fila_idx * (alto_bloque + separacion_y)
            rect = pygame.Rect(x, y, ancho_bloque, alto_bloque)

            # CORRECCIÓN PRINCIPAL: Los '#' son muros grises, 
            # pero los '.' DENTRO DEL ÁREA DE JUEGO se convierten en bloques de color
            if char == '#':
                temp_bloques.append({
                    "rect": rect, "color": (105, 116, 139),
                    "irrompible": True, "resistente": True,
                    "impactos_requeridos": 999, "impactos": 0, "powerup": None
                })
            
            elif char == '.':
                # Convertir '.' en bloque de color SIEMPRE que esté dentro del área jugable
                # Usamos CAMPO_INFERIOR como límite real en lugar de ALTO - 100
                if y >= CAMPO_SUPERIOR and y <= CAMPO_INFERIOR: 
                    temp_bloques.append({
                        "rect": rect, 
                        "color": COLORES_BLOQUES[fila_idx % len(COLORES_BLOQUES)], 
                        "irrompible": False, "resistente": False, 
                        "impactos_requeridos": 1, "impactos": 0, "powerup": None
                    })
                
            elif char == 'C':  # Bloque de Color Destructible (para niveles geométricos)
                temp_bloques.append({
                    "rect": rect, 
                    "color": COLORES_BLOQUES[fila_idx % len(COLORES_BLOQUES)], 
                    "irrompible": False, "resistente": False, 
                    "impactos_requeridos": 1, "impactos": 0, "powerup": None
                })
            
            elif char == 'R':  # Bloque Resistente 
                temp_bloques.append({
                    "rect": rect, "color": GRIS, 
                    "irrompible": False, "resistente": True, 
                    "impactos_requeridos": 2, "impactos": 0, "powerup": None
                })
                
            elif char == 'W':  # Bloque Blanco Especial
                temp_bloques.append({
                    "rect": rect, "color": BLANCO, 
                    "irrompible": False, "resistente": True, 
                    "impactos_requeridos": 3, "impactos": 0, "powerup": None
                })

            elif char == 'X':  # Bloque especial de muy alta resistencia
                temp_bloques.append({
                    "rect": rect,
                    "color": MORADO,
                    "irrompible": False,
                    "resistente": True,
                    "impactos_requeridos": 6,
                    "impactos": 0,
                    "powerup": None
                })    

        # ASIGNACIÓN DE POWER-UPS (Incluyendo Vida Extra y Division de Pelotas)
    rompibles = [b for b in temp_bloques if not b["irrompible"]]
    
    # Power-ups disponibles; el multiplicador x3 ya no forma parte del juego.
    tipos_disponibles = (
        ["paleta_grande"] * 2 + ["paleta_pequena"] * 2
        + ["paleta_rapida"] * 2 + ["paleta_lenta"] * 2
        + ["pelota_rapida"] * 2 + ["pelota_lenta"] * 2
        + ["vida_extra"] * 2
        + ["pelota_dividida"] * 2
    )
    
    # Ajustes según dificultad
    if dificultad == "MUY FACIL":
        tipos_disponibles += ["superball"] * 2 + ["escudo"] * 2
    elif dificultad == "FACIL":
        tipos_disponibles += ["escudo"] * 2

    random.shuffle(tipos_disponibles)
    cantidad = min(len(rompibles), len(tipos_disponibles))
    if cantidad:
        seleccionados = random.sample(rompibles, cantidad)
        for bloque, tipo in zip(seleccionados, tipos_disponibles[:cantidad]):
            bloque["powerup"] = tipo

    bloques.extend(temp_bloques)


def preparar_pelota():
    global vel_x, vel_y, pelota_lanzada, pelotas_extra
    pelotas_extra.clear()

    paleta.centerx = ANCHO // 2
    paleta.bottom = ALTO - 70

    pelota.centerx = paleta.centerx
    pelota.bottom = paleta.top - 5

    vel_x = 0.0
    vel_y = 0.0
    pelota_lanzada = False


def iniciar_nivel(numero):
    global nivel_actual, puntos, vidas
    global velocidad_pelota_actual, velocidad_paleta_actual
    global efectos_activos, powerups_caidos, tipos_powerups, lista_particulas
    global pelotas_extra, estado

    if numero not in NIVELES_DISPONIBLES:
        return

    nivel_actual = numero
    puntos = 0
    vidas = NIVELES_DISPONIBLES[numero]["vidas"]

    velocidad_pelota_actual = (
        NIVELES_DISPONIBLES[numero]["velocidad"]
    )
    velocidad_paleta_actual = VELOCIDAD_PALETA_BASE

    efectos_activos.clear()
    powerups_caidos.clear()
    pelotas_extra.clear()
    lista_particulas.clear()

    tipos_powerups = []

    crear_bloques()
    preparar_pelota()
    estado = JUGANDO
    iniciar_musica()


# ---------------------- CONFIGURACION DE EFECTOS -------------


def actualizar_efectos():
    global velocidad_paleta_actual, velocidad_pelota_actual

    ahora = pygame.time.get_ticks()

    for tipo in list(efectos_activos):
        if efectos_activos[tipo] <= ahora:
            del efectos_activos[tipo]

    factor_ancho = 1.0

    if "paleta_grande" in efectos_activos:
        factor_ancho *= 1.4

    if "paleta_pequena" in efectos_activos:
        factor_ancho *= 0.7

    nuevo_ancho = max(
        55, min(220, round(ANCHO_PALETA_BASE * factor_ancho))
    )

    centro = paleta.centerx
    paleta.width = nuevo_ancho
    paleta.centerx = centro
    paleta.clamp_ip(pygame.Rect(
        CAMPO_IZQUIERDO, CAMPO_SUPERIOR,
        CAMPO_DERECHO - CAMPO_IZQUIERDO,
        CAMPO_INFERIOR - CAMPO_SUPERIOR
    ))

    factor_paleta = 1.0

    if "paleta_rapida" in efectos_activos:
        factor_paleta *= 1.3

    if "paleta_lenta" in efectos_activos:
        factor_paleta *= 0.6

    velocidad_paleta_actual = max(
        4,
        min(
            24,
            round(VELOCIDAD_PALETA_BASE * factor_paleta)
        )
    )

    factor_pelota = 1.0

    if "pelota_rapida" in efectos_activos:
        factor_pelota *= 1.3

    if "pelota_lenta" in efectos_activos:
        factor_pelota *= 0.6

    velocidad_base_nivel = NIVELES_DISPONIBLES[nivel_actual]["velocidad"]
    nueva_velocidad = max(
        4,
        min(16, velocidad_base_nivel * factor_pelota)
    )

    if abs(nueva_velocidad - velocidad_pelota_actual) > 0.01:
        velocidad_pelota_actual = nueva_velocidad
        fijar_velocidad()


def fijar_velocidad():
    global vel_x, vel_y

    rapidez = math.hypot(vel_x, vel_y)

    if rapidez > 0:
        vel_x = (vel_x / rapidez) * velocidad_pelota_actual
        vel_y = (vel_y / rapidez) * velocidad_pelota_actual


def dividir_pelota():
    """Añade dos pelotas con trayectorias distintas a la pelota principal."""
    rapidez = max(1, math.hypot(vel_x, vel_y))
    angulo = 0.55
    for signo in (-1, 1):
        vx = vel_x * math.cos(angulo) - vel_y * math.sin(angulo) * signo
        vy = vel_x * math.sin(angulo) * signo + vel_y * math.cos(angulo)
        magnitud = max(1, math.hypot(vx, vy))
        vx = vx / magnitud * rapidez
        vy = vy / magnitud * rapidez
        rect = pelota.copy()
        rect.centerx += signo * 10
        pelotas_extra.append({"rect": rect, "vel_x": vx, "vel_y": vy})


def actualizar_pelotas_extra():
    global puntos, record

    for extra in pelotas_extra[:]:
        rect = extra["rect"]

        rect.x += round(extra["vel_x"])
        rect.y += round(extra["vel_y"])

        # Rebote en paredes laterales
        if rect.left <= CAMPO_IZQUIERDO:
            rect.left = CAMPO_IZQUIERDO
            extra["vel_x"] = abs(extra["vel_x"])

        if rect.right >= CAMPO_DERECHO:
            rect.right = CAMPO_DERECHO
            extra["vel_x"] = -abs(extra["vel_x"])

        # Rebote en pared superior
        if rect.top <= CAMPO_SUPERIOR:
            rect.top = CAMPO_SUPERIOR
            extra["vel_y"] = abs(extra["vel_y"])

        # Rebote con la paleta
        if rect.colliderect(paleta) and extra["vel_y"] > 0:
            diferencia = (
                (rect.centerx - paleta.centerx)
                / max(1, paleta.width / 2)
            )

            diferencia = max(-0.85, min(0.85, diferencia))

            rapidez = math.hypot(
                extra["vel_x"], extra["vel_y"]
            )

            extra["vel_x"] = diferencia * rapidez
            extra["vel_y"] = -math.sqrt(
                max(0, rapidez ** 2 - extra["vel_x"] ** 2)
            )

            rect.bottom = paleta.top
            reproducir_sonido("paleta")

        # Colisiones con bloques
        for bloque in bloques[:]:
            rect_bloque = bloque["rect"]

            if not rect.colliderect(rect_bloque):
                continue

            irrompible = bloque.get("irrompible", False)
            superball_activa = "superball" in efectos_activos
            destruir = False

            if irrompible:
                destruir = False

            elif superball_activa:
                destruir = True

            else:
                bloque["impactos"] += 1
                destruir = (
                    bloque["impactos"]
                    >= bloque.get("impactos_requeridos", 1)
                )

            # Rebote si el bloque no puede atravesarse
            if irrompible or not superball_activa:
                solape_izq = rect.right - rect_bloque.left
                solape_der = rect_bloque.right - rect.left
                solape_arriba = rect.bottom - rect_bloque.top
                solape_abajo = rect_bloque.bottom - rect.top

                if min(solape_izq, solape_der) < min(
                    solape_arriba, solape_abajo
                ):
                    if solape_izq < solape_der:
                        rect.right = rect_bloque.left
                    else:
                        rect.left = rect_bloque.right

                    extra["vel_x"] *= -1

                else:
                    if solape_arriba < solape_abajo:
                        rect.bottom = rect_bloque.top
                    else:
                        rect.top = rect_bloque.bottom

                    extra["vel_y"] *= -1

            if destruir:
                crear_explosion(
                    rect_bloque.centerx,
                    rect_bloque.centery,
                    bloque["color"]
                )

                if bloque.get("powerup"):
                    powerups_caidos.append({
                        "rect": pygame.Rect(
                            rect_bloque.centerx - 12,
                            rect_bloque.centery - 12,
                            24, 24
                        ),
                        "tipo": bloque["powerup"],
                        "y_float": float(
                            rect_bloque.centery - 12
                        ),
                        "velocidad_caida": 2.4
                    })

                bloques.remove(bloque)
                puntos += 10
                record = max(record, puntos)
                reproducir_sonido("bloque")

            else:
                reproducir_sonido("pared")

            break

        # Protección inferior
        if "escudo" in efectos_activos and rect.bottom >= CAMPO_INFERIOR:
            rect.bottom = CAMPO_INFERIOR
            extra["vel_y"] = -abs(extra["vel_y"])

        # Eliminar pelota extra cuando abandona el campo
        elif rect.top > CAMPO_INFERIOR:
            if extra in pelotas_extra:
                pelotas_extra.remove(extra)


def recoger_powerup(powerup):
    global vidas, mensaje_powerup, mensaje_powerup_hasta

    tipo = powerup["tipo"]

    if tipo == "vida_extra":
        vidas += 1
        mensaje_powerup = "+1 VIDA"
        mensaje_powerup_hasta = pygame.time.get_ticks() + 1800
        powerups_caidos.remove(powerup)
        return

    if tipo == "pelota_dividida":
        if pelota_lanzada:
            dividir_pelota()
            mensaje_powerup = "¡PELOTAS DIVIDIDAS!"
            mensaje_powerup_hasta = pygame.time.get_ticks() + 1800
        powerups_caidos.remove(powerup)
        return

    duracion = DURACION_POWERUP

    if tipo == "superball":
        duracion = DURACION_SUPERBALL
    elif tipo == "escudo":
        dificultad = NIVELES_DISPONIBLES[nivel_actual]["dificultad"]
        duracion = (
            DURACION_ESCUDO_MUY_FACIL
            if dificultad == "MUY FACIL"
            else DURACION_ESCUDO_FACIL
        )

    efectos_activos[tipo] = pygame.time.get_ticks() + duracion
    powerups_caidos.remove(powerup)


# ---------------------- LOGICA DE LA PARTIDA -----------------


def actualizar_partida():
    global vel_x, vel_y, puntos, vidas, record
    global pelota_lanzada, estado

    teclas = pygame.key.get_pressed()

    # Movimiento horizontal.
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        paleta.x -= velocidad_paleta_actual

    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        paleta.x += velocidad_paleta_actual

    # Movimiento vertical limitado.
    if teclas[pygame.K_UP] or teclas[pygame.K_w]:
        paleta.y -= VELOCIDAD_PALETA_VERTICAL

    if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
        paleta.y += VELOCIDAD_PALETA_VERTICAL

    # Limitar el movimiento vertical.
    paleta.top = max(PALETA_Y_MIN, min(PALETA_Y_MAX, paleta.top))

    paleta.clamp_ip(pygame.Rect(
        CAMPO_IZQUIERDO, CAMPO_SUPERIOR,
        CAMPO_DERECHO - CAMPO_IZQUIERDO,
        CAMPO_INFERIOR - CAMPO_SUPERIOR
    ))

    if not pelota_lanzada:
        pelota.centerx = paleta.centerx
        pelota.bottom = paleta.top - 5
        return

    # Movimiento de la pelota.
    pelota.x += round(vel_x)
    pelota.y += round(vel_y)

    # Control de prioridad de sonidos.
    sonido_pared_pendiente = False
    bloque_destruido_en_este_frame = False

    # Rebote en paredes.
    if pelota.left <= CAMPO_IZQUIERDO:
        pelota.left = CAMPO_IZQUIERDO
        vel_x = abs(vel_x)
        sonido_pared_pendiente = True

    if pelota.right >= CAMPO_DERECHO:
        pelota.right = CAMPO_DERECHO
        vel_x = -abs(vel_x)
        sonido_pared_pendiente = True

    # Rebote en el limite superior.
    if pelota.top <= CAMPO_SUPERIOR:
        pelota.top = CAMPO_SUPERIOR
        vel_y = abs(vel_y)
        sonido_pared_pendiente = True

    # Rebote con la paleta.
    if pelota.colliderect(paleta) and vel_y > 0:
        diferencia = (
            (pelota.centerx - paleta.centerx)
            / max(1, paleta.width / 2)
        )

        diferencia = max(-0.85, min(0.85, diferencia))

        vel_x = diferencia * velocidad_pelota_actual
        vel_y = -math.sqrt(
            max(0, velocidad_pelota_actual ** 2 - vel_x ** 2)
        )

        pelota.bottom = paleta.top
        fijar_velocidad()
        reproducir_sonido('paleta')

    # Colisiones con bloques.
    superball_activa = "superball" in efectos_activos

    for bloque in bloques[:]:
        rect_bloque = bloque["rect"]

        if not pelota.colliderect(rect_bloque):
            continue

        irrompible = bloque.get("irrompible", False)
        destruir = False

        if irrompible:
            destruir = False

        elif superball_activa:
            destruir = True

        else:
            bloque["impactos"] += 1

            if bloque["impactos"] >= bloque.get("impactos_requeridos", 1):
                destruir = True

        # Rebote contra bloques que no atraviesa la pelota.
        if irrompible or not superball_activa:
            solape_izq = pelota.right - rect_bloque.left
            solape_der = rect_bloque.right - pelota.left
            solape_arriba = pelota.bottom - rect_bloque.top
            solape_abajo = rect_bloque.bottom - pelota.top

            if min(solape_izq, solape_der) < min(solape_arriba, solape_abajo):
                if solape_izq < solape_der:
                    pelota.right = rect_bloque.left
                else:
                    pelota.left = rect_bloque.right

                vel_x *= -1

            else:
                if solape_arriba < solape_abajo:
                    pelota.bottom = rect_bloque.top
                else:
                    pelota.top = rect_bloque.bottom

                vel_y *= -1

        # Si se destruye el bloque, tiene prioridad su sonido.
        if destruir:
            crear_explosion(
                rect_bloque.centerx,
                rect_bloque.centery,
                bloque["color"]
            )

            reproducir_sonido('bloque')
            bloque_destruido_en_este_frame = True

            # Generar power-up si el bloque tiene uno asignado.
            if bloque.get("powerup"):
                powerups_caidos.append({
                    "rect": pygame.Rect(
                        rect_bloque.centerx - 12,
                        rect_bloque.centery - 12,
                        24,
                        24
                    ),
                    "tipo": bloque["powerup"],
                    "y_float": float(rect_bloque.centery - 12),
                    "velocidad_caida": 2.4,
                })

            bloques.remove(bloque)
            puntos += 10
            record = max(record, puntos)

        else:
            # Si no se destruye, se registra el sonido de rebote.
            sonido_pared_pendiente = True

        break

    # Escudo: devuelve la pelota antes de que se pierda.
    if "escudo" in efectos_activos and pelota.bottom >= CAMPO_INFERIOR:
        pelota.bottom = CAMPO_INFERIOR
        vel_y = -abs(vel_y)
        sonido_pared_pendiente = True

    # Reproducir pared solamente si no se destruyo un bloque.
    if sonido_pared_pendiente and not bloque_destruido_en_este_frame:
        reproducir_sonido('pared')

    # Movimiento de power-ups.
    for powerup in powerups_caidos[:]:
        powerup["y_float"] += powerup.get("velocidad_caida", 2.4)
        powerup["rect"].y = round(powerup["y_float"])

        if powerup["rect"].colliderect(paleta):
            recoger_powerup(powerup)

        elif powerup["rect"].top > CAMPO_INFERIOR:
            powerups_caidos.remove(powerup)

    # Actualizar pelotas adicionales.
    actualizar_pelotas_extra()

    # Perder una vida solamente cuando no queda ninguna pelota.
    if pelota.top > CAMPO_INFERIOR:
        if pelotas_extra:
            siguiente = pelotas_extra.pop(0)
            pelota.update(siguiente["rect"])
            vel_x, vel_y = siguiente["vel_x"], siguiente["vel_y"]
            pelota_lanzada = True

        else:
            vidas -= 1

            if vidas <= 0:
                estado = GAME_OVER
            else:
                preparar_pelota()

        # Victoria cuando ya no quedan bloques destructibles.
    quedan_bloques_rompibles = any(
        not bloque.get("irrompible", False)
        for bloque in bloques
    )

    if (
        not quedan_bloques_rompibles
        and estado == JUGANDO
        and pelota_lanzada
    ):
        estado = VICTORIA


# ---------------------- HUD Y OBJETOS ------------------------


def dibujar_bloques():
    for bloque in bloques:
        rect = bloque["rect"]
        color = bloque["color"]
        pygame.draw.rect(pantalla, color, rect)
        pygame.draw.line(pantalla, BLANCO, rect.topleft,
                         (rect.right - 1, rect.top), 2)
        pygame.draw.line(pantalla, (30, 30, 45),
                         (rect.left, rect.bottom - 1),
                         (rect.right, rect.bottom - 1), 2)

        if bloque.get("irrompible", False):
            pygame.draw.line(pantalla, (35, 42, 58), rect.topleft, rect.bottomright, 3)
            pygame.draw.line(pantalla, (35, 42, 58), rect.topright, rect.bottomleft, 3)

        # Grietas progresivas en cualquier bloque que requiera varios impactos.
        impactos = bloque.get("impactos", 0)
        requeridos = bloque.get("impactos_requeridos", 1)
        if impactos > 0 and (requeridos > 1 or bloque.get("irrompible", False)):
            tinta_grieta = (35, 30, 38)
            centro = rect.center
            pygame.draw.line(pantalla, tinta_grieta,
                             (centro[0], rect.top + 2),
                             (centro[0] - 5, centro[1]), 2)
            pygame.draw.line(pantalla, tinta_grieta,
                             (centro[0] - 5, centro[1]),
                             (centro[0] + 3, rect.bottom - 2), 2)
            if impactos >= 2:
                pygame.draw.line(pantalla, tinta_grieta,
                                 (rect.left + 5, centro[1] - 2),
                                 (centro[0] - 5, centro[1]), 2)
                pygame.draw.line(pantalla, tinta_grieta,
                                 (centro[0] + 3, rect.top + 3),
                                 (rect.right - 5, centro[1] + 2), 2)
            if impactos >= 3:
                pygame.draw.line(pantalla, tinta_grieta,
                                 (centro[0] - 5, centro[1]),
                                 (rect.left + 8, rect.bottom - 3), 2)
                pygame.draw.line(pantalla, tinta_grieta,
                                 (centro[0] + 3, rect.top + 3),
                                 (rect.right - 8, rect.bottom - 3), 2)


def dibujar_icono_powerup(tipo, centro_x, centro_y, tam=24):
    """Dibuja los iconos de los diez power-ups con formas de Pygame."""
    escala = tam / 24

    def punto(x, y):
        return (round(centro_x + x * escala), round(centro_y + y * escala))

    def caja(x, y, ancho, alto):
        return pygame.Rect(round(centro_x + x * escala), round(centro_y + y * escala),
                           max(1, round(ancho * escala)), max(1, round(alto * escala)))

    tinta = FONDO
    grosor = max(2, round(3 * escala))

    if tipo == "paleta_grande":  # +
        pygame.draw.line(pantalla, tinta, punto(-8, 0), punto(8, 0), grosor)
        pygame.draw.line(pantalla, tinta, punto(0, -8), punto(0, 8), grosor)
    elif tipo == "paleta_pequena":  # -
        pygame.draw.line(pantalla, tinta, punto(-8, 0), punto(8, 0), grosor)
    elif tipo == "paleta_rapida":  # Rayo
        rayo = [(-2, -10), (5, -10), (1, -2), (7, -2), (-4, 10), (-1, 2), (-6, 2)]
        puntos = [punto(x, y) for x, y in rayo]
        pygame.draw.polygon(pantalla, AMARILLO, puntos)
        pygame.draw.polygon(pantalla, tinta, puntos, max(1, round(1 * escala)))
    elif tipo == "paleta_lenta":  # Tortuga
        verde_tortuga = (35, 125, 65)
        pygame.draw.ellipse(pantalla, verde_tortuga, caja(-8, -6, 15, 12))
        pygame.draw.ellipse(pantalla, tinta, caja(-8, -6, 15, 12), max(1, round(2 * escala)))
        pygame.draw.circle(pantalla, verde_tortuga, punto(9, -2), max(2, round(3 * escala)))
        for x, y in [(-6, -7), (3, -7), (-6, 5), (3, 5)]:
            pygame.draw.rect(pantalla, verde_tortuga, caja(x, y, 4, 4))
    elif tipo == "pelota_rapida":  # Peligro
        triangulo = [punto(0, -10), punto(10, 8), punto(-10, 8)]
        pygame.draw.polygon(pantalla, AMARILLO, triangulo)
        pygame.draw.polygon(pantalla, ROJO, triangulo, max(2, round(2 * escala)))
        pygame.draw.line(pantalla, ROJO, punto(0, -4), punto(0, 2), max(2, round(2 * escala)))
        pygame.draw.circle(pantalla, ROJO, punto(0, 5), max(1, round(2 * escala)))
    elif tipo == "pelota_lenta":  # Caracol
        color_concha = (190, 125, 65)
        color_cuerpo = (110, 75, 35)
        pygame.draw.ellipse(pantalla, color_concha, caja(-5, -7, 12, 13))
        pygame.draw.ellipse(pantalla, tinta, caja(-5, -7, 12, 13), max(1, round(2 * escala)))
        pygame.draw.arc(pantalla, tinta, caja(-3, -5, 8, 9), 0.3, 5.5, max(1, round(2 * escala)))
        pygame.draw.line(pantalla, color_cuerpo, punto(-7, 5), punto(8, 5), max(2, round(3 * escala)))
        pygame.draw.line(pantalla, tinta, punto(6, 2), punto(8, -2), max(1, round(1 * escala)))
        pygame.draw.line(pantalla, tinta, punto(9, 2), punto(11, -2), max(1, round(1 * escala)))
        pygame.draw.circle(pantalla, BLANCO, punto(8, -2), max(1, round(2 * escala)))
        pygame.draw.circle(pantalla, BLANCO, punto(11, -2), max(1, round(2 * escala)))
    elif tipo == "superball":
        pygame.draw.circle(pantalla, (255, 245, 220), punto(0, 0), max(5, round(9 * escala)))
        pygame.draw.circle(pantalla, tinta, punto(0, 0), max(5, round(9 * escala)), max(1, round(2 * escala)))
        pygame.draw.line(pantalla, ROJO, punto(-6, 5), punto(6, -5), max(2, round(3 * escala)))
    elif tipo == "vida_extra":
        pygame.draw.polygon(pantalla, tinta, [
        punto(-8, -4),
        punto(-8, -7),
        punto(-4, -7),
        punto(0, -3),
        punto(4, -7),
        punto(8, -7),
        punto(8, -4),
        punto(8, 0),
        punto(0, 8),
        punto(-8, 0)
    ])
    elif tipo == "pelota_dividida":
        for dx, dy in [(-7, 2), (0, -5), (7, 2)]:
            pygame.draw.circle(pantalla, tinta, punto(dx, dy), max(3, round(4 * escala)))
    elif tipo == "escudo":
        escudo = [punto(-9, -8), punto(9, -8), punto(8, 3), punto(0, 10), punto(-8, 3)]
        pygame.draw.polygon(pantalla, (170, 220, 255), escudo)
        pygame.draw.polygon(pantalla, tinta, escudo, max(1, round(2 * escala)))


def dibujar_powerups():
    for powerup in powerups_caidos:
        rect = powerup["rect"]
        tipo = powerup["tipo"]
        color = COLORES_POWERUPS[tipo]
        pygame.draw.rect(pantalla, color, rect)
        pygame.draw.rect(pantalla, BLANCO, rect, 2)
        dibujar_icono_powerup(tipo, rect.centerx, rect.centery, tam=22)


def dibujar_hud():
    pygame.draw.rect(pantalla, (12, 19, 36), (25, 25, ANCHO - 50, 48))
    pygame.draw.line(pantalla, VERDE, (25, 73), (ANCHO - 25, 73), 2)
    dibujar_texto(f"NIVEL {nivel_actual}", FUENTE_NORMAL, CIAN, 45, 37, centro=False)
    dibujar_texto(f"PUNTOS: {puntos}", FUENTE_NORMAL, AMARILLO, 420, 37, centro=False)
    dibujar_texto(f"VIDAS: {vidas}", FUENTE_NORMAL, BLANCO, 750, 37, centro=False)
    dibujar_texto(f"RECORD: {record}", FUENTE_NORMAL, VERDE, 1050, 37, centro=False)
    estado_audio = (
    f"SFX: {'ON' if sonido_activado else 'OFF'}"
    f" | MUS: {'ON' if musica_activada else 'OFF'}"
)
    dibujar_texto(
        estado_audio,
        FUENTE_PEQUENA,
        VERDE if sonido_activado else ROJO,
        ANCHO - 125, 49
    )


def dibujar_partida():
    # Dificultad del nivel actual para pintar el fondo correcto
    dificultad_actual = NIVELES_DISPONIBLES.get(nivel_actual, {}).get("dificultad", None)
    
    dibujar_fondo(dificultad_actual) 
    dibujar_hud()
    dibujar_controles_partida()

    # Campo de juego separado del HUD: sus paredes empiezan debajo
    # de la informacion y delimitan el recorrido de la pelota.
    pygame.draw.line(
        pantalla, VERDE_OSCURO,
        (CAMPO_IZQUIERDO, CAMPO_SUPERIOR),
        (CAMPO_DERECHO, CAMPO_SUPERIOR), 2
    )
    pygame.draw.line(
        pantalla, (23, 42, 61),
        (CAMPO_IZQUIERDO, CAMPO_SUPERIOR),
        (CAMPO_IZQUIERDO, CAMPO_INFERIOR), 2
    )
    pygame.draw.line(
        pantalla, (23, 42, 61),
        (CAMPO_DERECHO, CAMPO_SUPERIOR),
        (CAMPO_DERECHO, CAMPO_INFERIOR), 2
    )
    dibujar_bloques()

    if "escudo" in efectos_activos:
        pygame.draw.line(pantalla, (90, 170, 255),
                         (CAMPO_IZQUIERDO + 5, CAMPO_INFERIOR),
                         (CAMPO_DERECHO - 5, CAMPO_INFERIOR), 6)
        pygame.draw.line(pantalla, (190, 230, 255),
                         (CAMPO_IZQUIERDO + 5, CAMPO_INFERIOR - 3),
                         (CAMPO_DERECHO - 5, CAMPO_INFERIOR - 3), 2)

    pygame.draw.rect(
        pantalla, CIAN, paleta, border_radius=2
    )
    pygame.draw.rect(
        pantalla, BLANCO, paleta, 2
    )

    color_pelota = COLORES_POWERUPS["superball"] if "superball" in efectos_activos else BLANCO
    pygame.draw.ellipse(pantalla, color_pelota, pelota)
    pygame.draw.ellipse(
        pantalla, color_pelota,
        pelota.inflate(4, 4), 1
    )
    for extra in pelotas_extra:
        pygame.draw.ellipse(pantalla, color_pelota, extra["rect"])
        pygame.draw.ellipse(pantalla, color_pelota, extra["rect"].inflate(4, 4), 1)

    # DIBUJAR PARTÍCULAS
    for p in lista_particulas[:]:
        p.actualizar()
        p.dibujar(pantalla)
        if p.vida <= 0:
            lista_particulas.remove(p)


    dibujar_powerups()

    if mensaje_powerup and pygame.time.get_ticks() < mensaje_powerup_hasta:
        dibujar_texto(mensaje_powerup, FUENTE_MEDIANA, AMARILLO,
                      ANCHO // 2, ALTO - 150)

    if not pelota_lanzada and estado == JUGANDO:
        dibujar_texto(
            "PRESIONA ESPACIO PARA LANZAR",
            FUENTE_MEDIANA, AMARILLO,
            ANCHO // 2, ALTO - 110
        )


# ---------------------- MENU PRINCIPAL -----------------------


BOTON_JUGAR = pygame.Rect(700, 400, 500, 70)
BOTON_NIVELES = pygame.Rect(700, 490, 500, 70)
BOTON_CONFIG = pygame.Rect(700, 580, 500, 70)
BOTON_SALIR = pygame.Rect(700, 670, 500, 70)


def dibujar_menu():
    detener_musica()
    dibujar_fondo()
    dibujar_logo(180)

    dibujar_texto(
        "INSERTE MONEDA  //  PRESIONE JUGAR",
        FUENTE_NORMAL, AMARILLO,
        ANCHO // 2, 325
    )

    dibujar_boton(BOTON_JUGAR, "JUGAR")
    dibujar_boton(BOTON_NIVELES, "SELECCION DE NIVELES")
    dibujar_boton(BOTON_CONFIG, "CONFIGURACION")
    dibujar_boton(BOTON_SALIR, "SALIR")

    # Decoracion inferior.
    for i, color in enumerate(COLORES_BLOQUES):
        dibujar_bloque_decorativo(
            ANCHO // 2 - 150 + i * 52,
            805, color, 42, 22
        )

    dibujar_texto(
        "VERSION 1.0",
        FUENTE_PEQUENA, GRIS,
        ANCHO // 2, 870
    )

    dibujar_pie()


# ---------------------- SELECCION DE NIVELES -----------------


BOTON_VOLVER_NIVELES = pygame.Rect(55, 875, 260, 65)

TARJETAS_NIVELES = []

for i in range(15):
    columna = i % 5
    fila = i // 5
    rect = pygame.Rect(
        115 + columna * 340,
        255 + fila * 195,
        310,
        155
    )
    TARJETAS_NIVELES.append(rect)




def dibujar_niveles():
    dibujar_fondo()

    dibujar_texto(
        "SELECCION DE NIVELES",
        FUENTE_GRANDE, VERDE, ANCHO // 2, 95
    )
    dibujar_texto(
        "15 DESAFIOS // 5 RANGOS DE DIFICULTAD",
        FUENTE_NORMAL, CIAN, ANCHO // 2, 155
    )
    dibujar_texto(
        "MUROS GRISES: RESISTENTES  //  BLOQUES AGRIETADOS: VARIOS IMPACTOS",
        FUENTE_PEQUENA, GRIS, ANCHO // 2, 205
    )

    for numero, rect in enumerate(TARJETAS_NIVELES, start=1):
        datos = NIVELES_DISPONIBLES[numero]
        dificultad = datos["dificultad"]

        color_dificultad = {
            "MUY FACIL": VERDE,
            "FACIL": CIAN,
            "NORMAL": AMARILLO,
            "DIFICIL": NARANJA,
            "MUY DIFICIL": ROJO,
        }[dificultad]

        mouse_encima = rect.collidepoint(pygame.mouse.get_pos())

        dibujar_panel(rect)

        # Resaltado al pasar el cursor.
        if mouse_encima:
            pygame.draw.rect(pantalla, VERDE, rect, 5)
        else:
            pygame.draw.rect(pantalla, color_dificultad, rect, 3)

        # Informacion de cada nivel.
        dibujar_texto(
            f"NIVEL {numero:02}",
            FUENTE_MEDIANA, BLANCO,
            rect.centerx, rect.y + 35
        )

        dibujar_texto(
            datos["nombre"],
            FUENTE_PEQUENA, CIAN,
            rect.centerx, rect.y + 76
        )

        dibujar_texto(
            dificultad,
            FUENTE_PEQUENA, color_dificultad,
            rect.centerx, rect.y + 118
        )

    dibujar_boton(BOTON_VOLVER_NIVELES, "< VOLVER")
    dibujar_pie()



# ---------------------- CONFIGURACION ------------------------


BOTON_EFECTOS = pygame.Rect(650, 235, 280, 60)
BOTON_MUSICA = pygame.Rect(970, 235, 280, 60)

BARRA_VOLUMEN_MUSICA = pygame.Rect(760, 340, 380, 12)

BOTON_VOLVER_CONFIG = pygame.Rect(55, 875, 260, 65)


def dibujar_configuracion():
    dibujar_fondo()
    dibujar_texto("CONFIGURACION", FUENTE_GRANDE, VERDE, ANCHO // 2, 105)
    dibujar_texto("PERSONALIZA TU PARTIDA", FUENTE_NORMAL, CIAN, ANCHO // 2, 160)

    dibujar_panel(pygame.Rect(570, 195, 760, 190))

    # Interruptor de efectos de sonido.
    dibujar_texto(
        "EFECTOS DE SONIDO",
        FUENTE_PEQUENA, BLANCO, 790, 215
    )

    texto_efectos = "EFECTOS: ON" if sonido_activado else "EFECTOS: OFF"

    dibujar_boton(
        BOTON_EFECTOS,
        texto_efectos,
        seleccionado=sonido_activado
    )

    # Interruptor de música.
    dibujar_texto(
        "MUSICA",
        FUENTE_PEQUENA, BLANCO, 1110, 215
    )

    texto_musica = "MUSICA: ON" if musica_activada else "MUSICA: OFF"

    dibujar_boton(
        BOTON_MUSICA,
        texto_musica,
        seleccionado=musica_activada
    )

    # Medidor de volumen.
    porcentaje = int(volumen_musica * 100)

    dibujar_texto(
        f"VOLUMEN DE MUSICA: {porcentaje}%",
        FUENTE_PEQUENA, BLANCO,
        ANCHO // 2, 320
    )

    pygame.draw.rect(
        pantalla, GRIS,
        BARRA_VOLUMEN_MUSICA,
        border_radius=6
    )

    ancho_relleno = int(
        BARRA_VOLUMEN_MUSICA.width * volumen_musica
    )

    pygame.draw.rect(
        pantalla, VERDE,
        (
            BARRA_VOLUMEN_MUSICA.x,
            BARRA_VOLUMEN_MUSICA.y,
            ancho_relleno,
            BARRA_VOLUMEN_MUSICA.height
        ),
        border_radius=6
    )

    posicion_control = (
        BARRA_VOLUMEN_MUSICA.x + ancho_relleno,
        BARRA_VOLUMEN_MUSICA.centery
    )

    pygame.draw.circle(
        pantalla, BLANCO,
        posicion_control, 13
    )

    pygame.draw.circle(
        pantalla, VERDE,
        posicion_control, 13, 3
    )

    dibujar_texto("GUIA DE SIMBOLOS // POWER-UPS", FUENTE_MEDIANA, VERDE, ANCHO // 2, 420)
    leyenda = [
        ("paleta_grande", "PAL. GRANDE", "+  AUMENTA EL ANCHO"),
        ("paleta_pequena", "PAL. PEQUENA", "-  REDUCE EL ANCHO"),
        ("paleta_rapida", "PAL. RAPIDA", "RAYO: MAS VELOCIDAD"),
        ("paleta_lenta", "PAL. LENTA", "TORTUGA: MENOS VELOCIDAD"),
        ("pelota_rapida", "PELOTA RAPIDA", "PELIGRO: MAS VELOCIDAD"),
        ("pelota_lenta", "PELOTA LENTA", "CARACOL: MENOS VELOCIDAD"),
        ("superball", "SUPERBALL", "ATRAVIESA BLOQUES ROMPIBLES"),
        ("escudo", "ESCUDO", "PROTEGE LA ZONA INFERIOR"),
        ("vida_extra", "Corazon:", "AUMENTA UNA VIDA"),
        ("pelota_dividida", "Clonacion:", "CREA DOS PELOTAS EXTRA"),
    ]
    ancho_tarjeta, alto_tarjeta, separacion = 420, 112, 24
    inicio_x = (ANCHO - (ancho_tarjeta * 4 + separacion * 3)) // 2
    inicio_y = 430

    for indice, (tipo, nombre, descripcion) in enumerate(leyenda):
        columna, fila = indice % 4, indice // 4
        x = inicio_x + columna * (ancho_tarjeta + separacion)
        y = inicio_y + fila * (alto_tarjeta + 18)
        tarjeta = pygame.Rect(x, y, ancho_tarjeta, alto_tarjeta)
        dibujar_panel(tarjeta)
        pygame.draw.rect(pantalla, COLORES_POWERUPS[tipo], tarjeta, 2)
        icono_rect = pygame.Rect(x + 14, y + 26, 54, 54)
        pygame.draw.rect(pantalla, COLORES_POWERUPS[tipo], icono_rect)
        pygame.draw.rect(pantalla, BLANCO, icono_rect, 2)
        dibujar_icono_powerup(tipo, icono_rect.centerx, icono_rect.centery, tam=38)
        dibujar_texto(nombre, FUENTE_PEQUENA, BLANCO, x + 78, y + 34, centro=False)
        dibujar_texto(descripcion, FUENTE_PEQUENA, CIAN, x + 78, y + 67, centro=False)

    if not AUDIO_DISPONIBLE:
        dibujar_texto("AUDIO NO DISPONIBLE: revisa la salida de audio del equipo.",
                      FUENTE_PEQUENA, AMARILLO, ANCHO // 2, 825)
    elif not any(buscar_archivo_musica(nombre) for nombre in MUSICA_POR_DIFICULTAD.values()):
        dibujar_texto("No se encontraron pistas WAV/OGG/MP3 en la carpeta del juego.",
                      FUENTE_PEQUENA, AMARILLO, ANCHO // 2, 825)
    dibujar_boton(BOTON_VOLVER_CONFIG, "< VOLVER")
    dibujar_pie()


# ---------------------- PAUSA ---------------------------------


BOTON_CONTINUAR = pygame.Rect(700, 390, 500, 60)
BOTON_REINICIAR = pygame.Rect(700, 475, 500, 60)
BOTON_MENU_PAUSA = pygame.Rect(700, 560, 500, 60)
BOTON_AUDIO_PAUSA = pygame.Rect(700, 645, 500, 60)
BOTON_MUSICA_PAUSA = pygame.Rect(700, 730, 500, 60)

BARRA_VOLUMEN_MUSICA_PAUSA = pygame.Rect(760, 850, 380, 12)

def dibujar_pausa():
    dibujar_partida()

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((0, 0, 0, 205))
    pantalla.blit(capa, (0, 0))

    dibujar_texto(
        "JUEGO EN PAUSA",
        FUENTE_GRANDE, VERDE,
        ANCHO // 2, 290
    )

    dibujar_boton(BOTON_CONTINUAR, "CONTINUAR")
    dibujar_boton(BOTON_REINICIAR, "REINICIAR NIVEL")
    dibujar_boton(BOTON_MENU_PAUSA, "VOLVER AL MENU")

    texto_audio = "EFECTOS: ON" if sonido_activado else "EFECTOS: OFF"
    dibujar_boton(
        BOTON_AUDIO_PAUSA,
        texto_audio,
        seleccionado=sonido_activado
    )

    texto_musica = "MUSICA: ON" if musica_activada else "MUSICA: OFF"
    dibujar_boton(
        BOTON_MUSICA_PAUSA,
        texto_musica,
        seleccionado=musica_activada
    )

    porcentaje = int(volumen_musica * 100)

    dibujar_texto(
        f"VOLUMEN DE MUSICA: {porcentaje}%",
        FUENTE_PEQUENA, BLANCO,
        ANCHO // 2, 820
    )

    pygame.draw.rect(
        pantalla, GRIS,
        BARRA_VOLUMEN_MUSICA_PAUSA,
        border_radius=6
    )

    ancho_relleno = int(
        BARRA_VOLUMEN_MUSICA_PAUSA.width * volumen_musica
    )

    pygame.draw.rect(
        pantalla, VERDE,
        (
            BARRA_VOLUMEN_MUSICA_PAUSA.x,
            BARRA_VOLUMEN_MUSICA_PAUSA.y,
            ancho_relleno,
            BARRA_VOLUMEN_MUSICA_PAUSA.height
        ),
        border_radius=6
    )

    posicion_control = (
        BARRA_VOLUMEN_MUSICA_PAUSA.x + ancho_relleno,
        BARRA_VOLUMEN_MUSICA_PAUSA.centery
    )

    pygame.draw.circle(pantalla, BLANCO, posicion_control, 13)
    pygame.draw.circle(pantalla, VERDE, posicion_control, 13, 3)

# ---------------------- FIN DE PARTIDA -----------------------


BOTON_REINTENTAR = pygame.Rect(700, 570, 500, 75)
BOTON_VOLVER_FINAL = pygame.Rect(700, 665, 500, 75)


def dibujar_fin(es_victoria):
    detener_musica()
    dibujar_partida()

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((0, 0, 0, 220))
    pantalla.blit(capa, (0, 0))

    if es_victoria:
        titulo = "Level complete"
        color = VERDE
        subtitulo = "Eres un Crack"
    else:
        titulo = "GAME OVER"
        color = ROJO
        subtitulo = "Ni modo, vuelva a intentarlo"

    dibujar_texto(
        titulo, FUENTE_GRANDE, color,
        ANCHO // 2, 360
    )

    dibujar_texto(
        subtitulo, FUENTE_NORMAL, BLANCO,
        ANCHO // 2, 435
    )

    dibujar_texto(
        f"PUNTUACION FINAL: {puntos}",
        FUENTE_MEDIANA, AMARILLO,
        ANCHO // 2, 500
    )

    dibujar_boton(BOTON_REINTENTAR, "JUGAR DE NUEVO")
    dibujar_boton(BOTON_VOLVER_FINAL, "VOLVER AL MENU")


# ---------------------- EVENTOS --------------------------------

salir_juego = False

def manejar_clic(posicion):
    global estado, salir_juego

    if estado == MENU:
        if BOTON_JUGAR.collidepoint(posicion):
            reproducir_click()
            iniciar_nivel(1)

        elif BOTON_NIVELES.collidepoint(posicion):
            reproducir_click()
            estado = NIVELES

        elif BOTON_CONFIG.collidepoint(posicion):
            reproducir_click()
            estado = CONFIGURACION

        elif BOTON_SALIR.collidepoint(posicion):
            reproducir_click()
            salir_juego = True

    elif estado == NIVELES:
        if BOTON_VOLVER_NIVELES.collidepoint(posicion):
            reproducir_click()
            estado = MENU
            return

        for numero, rect in enumerate(TARJETAS_NIVELES, start=1):
            if rect.collidepoint(posicion):
                if numero in NIVELES_DISPONIBLES:
                    reproducir_click()
                    iniciar_nivel(numero)
                return

    elif estado == CONFIGURACION:
        if BOTON_EFECTOS.collidepoint(posicion):
            reproducir_click()
            alternar_efectos()

        elif BOTON_MUSICA.collidepoint(posicion):
            reproducir_click()
            alternar_musica()

        elif BARRA_VOLUMEN_MUSICA.inflate(0, 35).collidepoint(posicion):
            cambiar_volumen_musica(posicion[0])

        elif BOTON_VOLVER_CONFIG.collidepoint(posicion):
            reproducir_click()
            estado = MENU

    elif estado == PAUSA:
        if BOTON_CONTINUAR.collidepoint(posicion):
            reproducir_click()
            estado = JUGANDO
            reanudar_musica()

        elif BOTON_REINICIAR.collidepoint(posicion):
            reproducir_click()
            iniciar_nivel(nivel_actual)

        elif BOTON_MENU_PAUSA.collidepoint(posicion):
            reproducir_click()
            detener_musica()
            estado = MENU

        elif BOTON_AUDIO_PAUSA.collidepoint(posicion):
            reproducir_click()
            alternar_efectos()

        elif BOTON_MUSICA_PAUSA.collidepoint(posicion):
            reproducir_click()
            alternar_musica()

        elif BARRA_VOLUMEN_MUSICA_PAUSA.inflate(0, 35).collidepoint(posicion):
            cambiar_volumen_musica(
                posicion[0],
                BARRA_VOLUMEN_MUSICA_PAUSA
            )

    elif estado in (GAME_OVER, VICTORIA):
        if BOTON_REINTENTAR.collidepoint(posicion):
            reproducir_click()
            iniciar_nivel(nivel_actual)

        elif BOTON_VOLVER_FINAL.collidepoint(posicion):
            reproducir_click()
            estado = MENU


# ---------------------- BUCLE PRINCIPAL ASINCRONO ----------------------

async def main():
    global estado, pelota_lanzada, vel_x, vel_y

    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                ejecutando = False
                break

            if evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    manejar_clic(evento.pos)

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_ESCAPE:
                    if estado == JUGANDO:
                        detener_musica()
                        estado = PAUSA
                    elif estado == PAUSA:
                        estado = JUGANDO
                        iniciar_musica()
                    elif estado in (NIVELES, CONFIGURACION):
                        estado = MENU
                    elif estado in (GAME_OVER, VICTORIA):
                        estado = MENU

                if evento.key == pygame.K_SPACE:
                    if estado == JUGANDO and not pelota_lanzada:
                        pelota_lanzada = True
                        vel_x = random.choice([-4, 4])
                        vel_y = -math.sqrt(
                            max(
                                1,
                                velocidad_pelota_actual ** 2 - vel_x ** 2
                            )
                        )
                        fijar_velocidad()

                if evento.key == pygame.K_RETURN:
                    if estado == MENU:
                        iniciar_nivel(1)
                    elif estado == PAUSA:
                        estado = JUGANDO

        if not ejecutando:
            break

        # ACTUALIZACION
        if estado == JUGANDO:
            actualizar_efectos()
            actualizar_partida()

        # DIBUJADO
        if estado == MENU:
            dibujar_menu()
        elif estado == NIVELES:
            dibujar_niveles()
        elif estado == CONFIGURACION:
            dibujar_configuracion()
        elif estado == JUGANDO:
            dibujar_partida()
        elif estado == PAUSA:
            dibujar_pausa()
        elif estado == GAME_OVER:
            dibujar_fin(False)
        elif estado == VICTORIA:
            dibujar_fin(True)

        pygame.display.flip()
        reloj.tick(FPS)

        # Ceder el control al navegador
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())

