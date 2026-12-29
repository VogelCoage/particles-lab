# Constantes: ventana, colores, dt, parámetros
WINDOW_W = 1440
WINDOW_H = 760
SIDEBAR_W = 360
VIEWPORT_W = WINDOW_W - SIDEBAR_W # 1080
VIEWPORT_H = WINDOW_H # 760
TITLE = "Particle Lab - Estudio 2"
FPS = 60

# Colores
BG_COLOR = (15, 15, 22, 255)
HUD_COLOR = (200, 200, 210)
PARTICLE_COLOR = (120, 200, 255, 255)

# Partículas
BURST_COUNT = 50
PARTICLE_LIFE = 3.0
PARTICLE_SPEED_MIN = 80.0
PARTICLE_SPEED_MAX = 260.0
PARTICLE_SIZE_MIN = 2.0
PARTICLE_SIZE_MAX = 5.0

# Límites de seguridad
MAX_PARTICLES = 6000

FONT_NAME = "Helvetica"
FONT_SIZE = 16 # 20px queda bien en sidebar de 360px con fuente de 20-22