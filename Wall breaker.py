
import os
import sys
import math
import random
import pygame

# ============================================================
# WALL BREAKER: PIXEL ARCADE EDITION
# Python 3.13 + Pygame 2.6.1
# ============================================================

pygame.init()

try:
    pygame.mixer.init()
    AUDIO_DISPONIBLE = True
except pygame.error:
    AUDIO_DISPONIBLE = False

ANCHO, ALTO = 1900, 1000
FPS = 60

# El HUD queda fuera del campo: la pelota solo se mueve debajo de esta zona.
CAMPO_IZQUIERDO = 25
CAMPO_SUPERIOR = 90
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
}

NOMBRES_POWERUPS = {
    "paleta_grande": "PAL. GRANDE",
    "paleta_pequena": "PAL. PEQUENA",
    "paleta_rapida": "PAL. RAPIDA",
    "paleta_lenta": "PAL. LENTA",
    "pelota_rapida": "BOLA RAPIDA",
    "pelota_lenta": "BOLA LENTA",
}

# ---------------------- TIPOGRAFIA ---------------------------

FUENTE_TITULO = pygame.font.SysFont("consolas", 94, bold=True)
FUENTE_GRANDE = pygame.font.SysFont("consolas", 56, bold=True)
FUENTE_MEDIANA = pygame.font.SysFont("consolas", 34, bold=True)
FUENTE_NORMAL = pygame.font.SysFont("consolas", 25, bold=True)
FUENTE_PEQUENA = pygame.font.SysFont("consolas", 19, bold=True)

# ---------------------- SONIDO ------------------------------

ruta_sonido = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "MA.mp3"
)

sonido_rebote = None
sonido_activado = True

if AUDIO_DISPONIBLE:
    try:
        sonido_rebote = pygame.mixer.Sound(ruta_sonido)
        sonido_rebote.set_volume(0.4)
    except (pygame.error, FileNotFoundError):
        print("Aviso: no se pudo cargar MA.mp3.")
        print("El juego funcionara sin efectos de sonido.")


def reproducir_sonido():
    """Reproduce el efecto solo cuando el sonido esta activado."""
    if sonido_activado and sonido_rebote is not None:
        sonido_rebote.play()

        
sonido_click = None

if AUDIO_DISPONIBLE:
    try:
        sonido_click = pygame.mixer.Sound(ruta_sonido)
        sonido_click.set_volume(0.18)
    except pygame.error:
        sonido_click = None


def reproducir_click():
    if sonido_activado and sonido_click is not None:
        sonido_click.play()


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
    1: {
        "nombre": "PRIMER CONTACTO",
        "filas": 10,
        "columnas": 30,
        "velocidad": 8,
        "vidas": 3,
    }
}

# ---------------------- JUGADOR Y PELOTA ---------------------

paleta = pygame.Rect(0, 0, 110, 12)
paleta.midbottom = (ANCHO // 2, ALTO - 35)

pelota = pygame.Rect(0, 0, 15, 15)

ANCHO_PALETA_BASE = 110
VELOCIDAD_PALETA_BASE = 12
VELOCIDAD_PELOTA_BASE = 8
DURACION_POWERUP = 8000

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


def dibujar_fondo():
    pantalla.fill(FONDO)

    # Cuadricula retro.
    for x in range(0, ANCHO, 50):
        pygame.draw.line(
            pantalla, (15, 23, 43),
            (x, 0), (x, ALTO), 1
        )

    for y in range(0, ALTO, 50):
        pygame.draw.line(
            pantalla, (15, 23, 43),
            (0, y), (ANCHO, y), 1
        )

    # Marco verde pegado al borde de la ventana, sin un segundo marco interior.
    pygame.draw.rect(
        pantalla, VERDE,
        (1, 1, ANCHO - 2, ALTO - 2), 3
    )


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


# ---------------------- NIVELES Y REINICIO -------------------


def crear_bloques():
    bloques.clear()

    configuracion = NIVELES_DISPONIBLES[nivel_actual]
    filas = configuracion["filas"]
    columnas = configuracion["columnas"]

    ancho_bloque = 50
    alto_bloque = 20
    separacion_x = 8
    separacion_y = 7

    ancho_total = (
        columnas * (ancho_bloque + separacion_x) - separacion_x
    )

    inicio_x = (ANCHO - ancho_total) // 2
    inicio_y = CAMPO_SUPERIOR + 25

    for fila in range(filas):
        for columna in range(columnas):
            x = inicio_x + columna * (ancho_bloque + separacion_x)
            y = inicio_y + fila * (alto_bloque + separacion_y)

            bloque = pygame.Rect(
                x, y, ancho_bloque, alto_bloque
            )

            bloques.append({
                "rect": bloque,
                "color": COLORES_BLOQUES[
                    fila % len(COLORES_BLOQUES)
                ],
            })


def preparar_pelota():
    global vel_x, vel_y, pelota_lanzada

    paleta.centerx = ANCHO // 2
    paleta.bottom = ALTO - 35

    pelota.centerx = paleta.centerx
    pelota.bottom = paleta.top - 5

    vel_x = 0.0
    vel_y = 0.0
    pelota_lanzada = False


def iniciar_nivel(numero):
    global nivel_actual, puntos, vidas
    global velocidad_pelota_actual, velocidad_paleta_actual
    global efectos_activos, powerups_caidos, tipos_powerups
    global estado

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

    tipos_powerups = (
        ["paleta_grande"] * 4
        + ["paleta_pequena"] * 4
        + ["paleta_rapida"] * 4
        + ["paleta_lenta"] * 4
        + ["pelota_rapida"] * 4
        + ["pelota_lenta"] * 4
    )
    random.shuffle(tipos_powerups)

    crear_bloques()
    preparar_pelota()
    estado = JUGANDO


# ---------------------- CONFIGURACION DE EFECTOS -------------


def actualizar_efectos():
    global velocidad_paleta_actual, velocidad_pelota_actual

    ahora = pygame.time.get_ticks()

    for tipo in list(efectos_activos):
        if efectos_activos[tipo] <= ahora:
            del efectos_activos[tipo]

    factor_ancho = 1.0

    if "paleta_grande" in efectos_activos:
        factor_ancho *= 1.3

    if "paleta_pequena" in efectos_activos:
        factor_ancho *= 0.75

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
        factor_paleta *= 1.2

    if "paleta_lenta" in efectos_activos:
        factor_paleta *= 0.8

    velocidad_paleta_actual = max(
        4,
        min(
            24,
            round(VELOCIDAD_PALETA_BASE * factor_paleta)
        )
    )

    factor_pelota = 1.0

    if "pelota_rapida" in efectos_activos:
        factor_pelota *= 1.2

    if "pelota_lenta" in efectos_activos:
        factor_pelota *= 0.8

    nueva_velocidad = max(
        4,
        min(16, VELOCIDAD_PELOTA_BASE * factor_pelota)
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


def recoger_powerup(powerup):
    tipo = powerup["tipo"]

    efectos_activos[tipo] = (
        pygame.time.get_ticks() + DURACION_POWERUP
    )

    powerups_caidos.remove(powerup)


# ---------------------- LOGICA DE LA PARTIDA -----------------


def actualizar_partida():
    global vel_x, vel_y, puntos, vidas, record
    global pelota_lanzada, estado

    teclas = pygame.key.get_pressed()

    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        paleta.x -= velocidad_paleta_actual

    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        paleta.x += velocidad_paleta_actual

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

    # Rebote en paredes.
    if pelota.left <= CAMPO_IZQUIERDO:
        pelota.left = CAMPO_IZQUIERDO
        vel_x = abs(vel_x)
        reproducir_sonido()

    if pelota.right >= CAMPO_DERECHO:
        pelota.right = CAMPO_DERECHO
        vel_x = -abs(vel_x)
        reproducir_sonido()

    # El limite superior del rebote esta debajo del HUD.
    if pelota.top <= CAMPO_SUPERIOR:
        pelota.top = CAMPO_SUPERIOR
        vel_y = abs(vel_y)
        reproducir_sonido()

    # Rebote con la paleta.
    if pelota.colliderect(paleta) and vel_y > 0:
        diferencia = (
            (pelota.centerx - paleta.centerx)
            / max(1, paleta.width / 2)
        )
        diferencia = max(-0.9, min(0.9, diferencia))

        vel_x = diferencia * velocidad_pelota_actual
        vel_y = -math.sqrt(
            max(
                0,
                velocidad_pelota_actual ** 2 - vel_x ** 2
            )
        )

        pelota.bottom = paleta.top
        fijar_velocidad()
        reproducir_sonido()

    # Colisiones con bloques.
    for bloque in bloques[:]:
        rect_bloque = bloque["rect"]

        if pelota.colliderect(rect_bloque):
            # Resolver la colision segun el lado de entrada.
            solape_izq = pelota.right - rect_bloque.left
            solape_der = rect_bloque.right - pelota.left
            solape_arriba = pelota.bottom - rect_bloque.top
            solape_abajo = rect_bloque.bottom - pelota.top

            minimo_x = min(solape_izq, solape_der)
            minimo_y = min(solape_arriba, solape_abajo)

            if minimo_x < minimo_y:
                vel_x *= -1
            else:
                vel_y *= -1

            bloques.remove(bloque)
            puntos += 10
            record = max(record, puntos)

            reproducir_sonido()

            if tipos_powerups and random.random() < 0.25:
                tipo = tipos_powerups.pop()

                powerups_caidos.append({
                    "rect": pygame.Rect(
                        rect_bloque.centerx - 12,
                        rect_bloque.centery - 12,
                        24, 24
                    ),
                    "tipo": tipo,
                })

            fijar_velocidad()
            break

    # Movimiento de power-ups: un solo recorrido.
    for powerup in powerups_caidos[:]:
        powerup["rect"].y += 3

        if powerup["rect"].colliderect(paleta):
            recoger_powerup(powerup)

        elif powerup["rect"].top > ALTO:
            powerups_caidos.remove(powerup)

    # Perder una vida.
    if pelota.top > ALTO:
        vidas -= 1

        if vidas <= 0:
            estado = GAME_OVER
        else:
            preparar_pelota()

    # Victoria al destruir todos los bloques.
    if not bloques:
        estado = VICTORIA


# ---------------------- HUD Y OBJETOS ------------------------


def dibujar_bloques():
    for bloque in bloques:
        rect = bloque["rect"]
        color = bloque["color"]

        pygame.draw.rect(pantalla, color, rect)
        pygame.draw.line(
            pantalla, BLANCO,
            rect.topleft, (rect.right - 1, rect.top), 2
        )
        pygame.draw.line(
            pantalla, (30, 30, 45),
            (rect.left, rect.bottom - 1),
            (rect.right, rect.bottom - 1), 2
        )


def dibujar_icono_powerup(tipo, centro_x, centro_y, tam=24):
    """Dibuja los seis iconos de power-ups con formas de Pygame."""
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
    estado_audio = "SONIDO: ON" if sonido_activado else "SONIDO: OFF"
    dibujar_texto(
        estado_audio,
        FUENTE_PEQUENA,
        VERDE if sonido_activado else ROJO,
        ANCHO - 125, 49
    )


def dibujar_partida():
    dibujar_fondo()
    dibujar_hud()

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

    pygame.draw.rect(
        pantalla, CIAN, paleta, border_radius=2
    )
    pygame.draw.rect(
        pantalla, BLANCO, paleta, 2
    )

    pygame.draw.ellipse(pantalla, BLANCO, pelota)
    pygame.draw.ellipse(
        pantalla, VERDE, pelota.inflate(4, 4), 1
    )

    dibujar_powerups()

    if not pelota_lanzada and estado == JUGANDO:
        dibujar_texto(
            "PRESIONA ESPACIO PARA LANZAR",
            FUENTE_MEDIANA, AMARILLO,
            ANCHO // 2, ALTO - 110
        )

    dibujar_pie()


# ---------------------- MENU PRINCIPAL -----------------------


BOTON_PLAY = pygame.Rect(700, 400, 500, 70)
BOTON_NIVELES = pygame.Rect(700, 490, 500, 70)
BOTON_CONFIG = pygame.Rect(700, 580, 500, 70)
BOTON_SALIR = pygame.Rect(700, 670, 500, 70)


def dibujar_menu():
    dibujar_fondo()
    dibujar_logo(180)

    dibujar_texto(
        "INSERT COIN  //  PRESS START",
        FUENTE_NORMAL, AMARILLO,
        ANCHO // 2, 325
    )

    dibujar_boton(BOTON_PLAY, "START")
    dibujar_boton(BOTON_NIVELES, "LEVEL SELECTION")
    dibujar_boton(BOTON_CONFIG, "CONFIGURATION")
    dibujar_boton(BOTON_SALIR, "EXIT")

    # Decoracion inferior.
    for i, color in enumerate(COLORES_BLOQUES):
        dibujar_bloque_decorativo(
            ANCHO // 2 - 150 + i * 52,
            805, color, 42, 22
        )

    dibujar_texto(
        "ARCADE SYSTEM // VERSION 1.0",
        FUENTE_PEQUENA, GRIS,
        ANCHO // 2, 870
    )

    dibujar_pie()


# ---------------------- SELECCION DE NIVELES -----------------


BOTON_VOLVER_NIVELES = pygame.Rect(55, 875, 260, 65)

TARJETAS_NIVELES = []

for i in range(6):
    columna = i % 3
    fila = i // 3

    rect = pygame.Rect(
        420 + columna * 365,
        355 + fila * 205,
        320,
        155
    )
    TARJETAS_NIVELES.append(rect)


def dibujar_niveles():
    dibujar_fondo()

    dibujar_texto(
        "SELECCION DE NIVELES",
        FUENTE_GRANDE, VERDE,
        ANCHO // 2, 160
    )

    dibujar_texto(
        "ELIGE TU SIGUIENTE DESAFIO",
        FUENTE_NORMAL, CIAN,
        ANCHO // 2, 225
    )

    for i, rect in enumerate(TARJETAS_NIVELES, start=1):
        disponible = i in NIVELES_DISPONIBLES

        dibujar_panel(rect)

        borde = VERDE if disponible else (65, 72, 91)
        pygame.draw.rect(pantalla, borde, rect, 3)

        if disponible:
            dibujar_texto(
                f"NIVEL {i}", FUENTE_MEDIANA, VERDE,
                rect.centerx, rect.y + 43
            )
            dibujar_texto(
                NIVELES_DISPONIBLES[i]["nombre"],
                FUENTE_PEQUENA, BLANCO,
                rect.centerx, rect.y + 88
            )
            dibujar_texto(
                "DISPONIBLE",
                FUENTE_PEQUENA, CIAN,
                rect.centerx, rect.y + 124
            )
        else:
            dibujar_texto(
                f"NIVEL {i}", FUENTE_MEDIANA, GRIS,
                rect.centerx, rect.y + 43
            )
            dibujar_texto(
                "PROXIMAMENTE",
                FUENTE_PEQUENA, GRIS,
                rect.centerx, rect.y + 93
            )

    dibujar_boton(BOTON_VOLVER_NIVELES, "< VOLVER")
    dibujar_pie()


# ---------------------- CONFIGURACION ------------------------


BOTON_SONIDO = pygame.Rect(680, 275, 540, 65)
BOTON_VOLVER_CONFIG = pygame.Rect(55, 875, 260, 65)


def dibujar_configuracion():
    dibujar_fondo()
    dibujar_texto("CONFIGURACION", FUENTE_GRANDE, VERDE, ANCHO // 2, 105)
    dibujar_texto("PERSONALIZA TU PARTIDA", FUENTE_NORMAL, CIAN, ANCHO // 2, 160)

    dibujar_panel(pygame.Rect(570, 195, 760, 190))
    dibujar_texto("EFECTOS DE SONIDO", FUENTE_MEDIANA, BLANCO, ANCHO // 2, 235)
    texto_audio = "SONIDO: ON" if sonido_activado else "SONIDO: OFF"
    dibujar_boton(BOTON_SONIDO, texto_audio, seleccionado=sonido_activado)

    dibujar_texto("GUIA DE SIMBOLOS // POWER-UPS", FUENTE_MEDIANA, VERDE, ANCHO // 2, 435)
    leyenda = [
        ("paleta_grande", "PAL. GRANDE", "+  AUMENTA EL ANCHO"),
        ("paleta_pequena", "PAL. PEQUENA", "-  REDUCE EL ANCHO"),
        ("paleta_rapida", "PAL. RAPIDA", "RAYO: MAS VELOCIDAD"),
        ("paleta_lenta", "PAL. LENTA", "TORTUGA: MENOS VELOCIDAD"),
        ("pelota_rapida", "PELOTA RAPIDA", "PELIGRO: MAS VELOCIDAD"),
        ("pelota_lenta", "PELOTA LENTA", "CARACOL: MENOS VELOCIDAD"),
    ]
    ancho_tarjeta, alto_tarjeta, separacion = 420, 125, 24
    inicio_x = (ANCHO - (ancho_tarjeta * 3 + separacion * 2)) // 2
    inicio_y = 475

    for indice, (tipo, nombre, descripcion) in enumerate(leyenda):
        columna, fila = indice % 3, indice // 3
        x = inicio_x + columna * (ancho_tarjeta + separacion)
        y = inicio_y + fila * (alto_tarjeta + 18)
        tarjeta = pygame.Rect(x, y, ancho_tarjeta, alto_tarjeta)
        dibujar_panel(tarjeta)
        pygame.draw.rect(pantalla, COLORES_POWERUPS[tipo], tarjeta, 2)
        icono_rect = pygame.Rect(x + 20, y + 30, 60, 60)
        pygame.draw.rect(pantalla, COLORES_POWERUPS[tipo], icono_rect)
        pygame.draw.rect(pantalla, BLANCO, icono_rect, 2)
        dibujar_icono_powerup(tipo, icono_rect.centerx, icono_rect.centery, tam=42)
        dibujar_texto(nombre, FUENTE_PEQUENA, BLANCO, x + 96, y + 42, centro=False)
        dibujar_texto(descripcion, FUENTE_PEQUENA, CIAN, x + 96, y + 75, centro=False)

    if not AUDIO_DISPONIBLE or sonido_rebote is None:
        dibujar_texto("MA.mp3 no esta disponible: revisa la carpeta del juego.",
                      FUENTE_PEQUENA, AMARILLO, ANCHO // 2, 825)
    dibujar_boton(BOTON_VOLVER_CONFIG, "< VOLVER")
    dibujar_pie()


# ---------------------- PAUSA ---------------------------------


BOTON_CONTINUAR = pygame.Rect(700, 420, 500, 75)
BOTON_REINICIAR = pygame.Rect(700, 515, 500, 75)
BOTON_MENU_PAUSA = pygame.Rect(700, 610, 500, 75)


def dibujar_pausa():
    dibujar_partida()

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((0, 0, 0, 205))
    pantalla.blit(capa, (0, 0))

    dibujar_texto(
        "JUEGO EN PAUSA",
        FUENTE_GRANDE, VERDE,
        ANCHO // 2, 300
    )

    dibujar_boton(BOTON_CONTINUAR, "CONTINUAR")
    dibujar_boton(BOTON_REINICIAR, "REINICIAR NIVEL")
    dibujar_boton(BOTON_MENU_PAUSA, "VOLVER AL MENU")


# ---------------------- FIN DE PARTIDA -----------------------


BOTON_REINTENTAR = pygame.Rect(700, 570, 500, 75)
BOTON_VOLVER_FINAL = pygame.Rect(700, 665, 500, 75)


def dibujar_fin(es_victoria):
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
        subtitulo = "Ni modo, vu"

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


def manejar_clic(posicion):
    global estado, sonido_activado

    if estado == MENU:
        if BOTON_PLAY.collidepoint(posicion):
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
            pygame.quit()
            sys.exit()

    elif estado == NIVELES:
        if BOTON_VOLVER_NIVELES.collidepoint(posicion):
            reproducir_click()
            estado = MENU
            return

        for numero, rect in enumerate(TARJETAS_NIVELES, start=1):
            if rect.collidepoint(posicion):
                # Solo el nivel disponible funciona como boton.
                if numero in NIVELES_DISPONIBLES:
                    reproducir_click()
                    iniciar_nivel(numero)
                return

    elif estado == CONFIGURACION:
        if BOTON_SONIDO.collidepoint(posicion):
            reproducir_click()
            sonido_activado = not sonido_activado

        elif BOTON_VOLVER_CONFIG.collidepoint(posicion):
            reproducir_click()
            estado = MENU

    elif estado == PAUSA:
        if BOTON_CONTINUAR.collidepoint(posicion):
            reproducir_click()
            estado = JUGANDO

        elif BOTON_REINICIAR.collidepoint(posicion):
            reproducir_click()
            iniciar_nivel(nivel_actual)

        elif BOTON_MENU_PAUSA.collidepoint(posicion):
            reproducir_click()
            estado = MENU

    elif estado in (GAME_OVER, VICTORIA):
        if BOTON_REINTENTAR.collidepoint(posicion):
            reproducir_click()
            iniciar_nivel(nivel_actual)

        elif BOTON_VOLVER_FINAL.collidepoint(posicion):
            reproducir_click()
            estado = MENU


# ---------------------- BUCLE PRINCIPAL ----------------------


while True:
    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                manejar_clic(evento.pos)

        if evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_ESCAPE:
                if estado == JUGANDO:
                    estado = PAUSA
                elif estado == PAUSA:
                    estado = JUGANDO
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

    # ---------------------- ACTUALIZACION ---------------------

    if estado == JUGANDO:
        actualizar_efectos()
        actualizar_partida()

    # ---------------------- DIBUJADO --------------------------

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
