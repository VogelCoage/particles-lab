# Clase abstracta Effect + NullEffect (trivial)
from abc import ABC, abstractmethod
import math

# Presets de matriz 4x4 para InteractionForce.
# Cada fila i, columna j: fuerza que ejerce el tipo j sobre el tipo i.
# positivo = atrae, negativo = repele.
MATRIX_PRESETS: dict[str, list[list[float]]] = {
    "Predador": [
        [0.4, 0.7, -0.2, -0.3],
        [-0.3, 0.4, 0.7, -0.2],
        [-0.2, -0.3, 0.4, 0.7],
        [0.7, -0.2, -0.3, 0.4],
    ],
    "Células": [
        [0.6, -0.4, -0.4, -0.4],
        [-0.4, 0.6, -0.4, -0.4],
        [-0.4, -0.4, 0.6, -0.4],
        [-0.4, -0.4, -0.4, 0.6],
    ],
    "Caos": [
        [0.5, -0.8, 0.3, -0.6],
        [-0.7, 0.4, -0.5, 0.8],
        [0.6, -0.2, 0.5, -0.7],
        [-0.4, 0.7, -0.6, 0.3],
    ],
    "Enjambre": [
        [ 0.8,  0.3,  0.3,  0.3],
        [ 0.3,  0.8,  0.3,  0.3],
        [ 0.3,  0.3,  0.8,  0.3],
        [ 0.3,  0.3,  0.3,  0.8],
    ],
    "Normal": [
        [0.5, -0.3, 0.2, -0.4],
        [-0.3, 0.5, -0.2, 0.3],
        [0.2, -0.2, 0.5, -0.3],
        [-0.4, 0.3, -0.3, 0.5],
    ],
}

class Effect(ABC):
    """ Contrato base de todo efecto,
    cualquier subclase debe implementar apply(particle, dt). """
    name: str = "base"
    key: str | None = None
    enabled: bool = True

    @abstractmethod
    def apply(self, particle, dt: float) -> None: ...

class NullEffect(Effect):
    """Efecto trivial para validar el contrato sin alterar la física. El contrato
    se define como el conjunto de reglas y acuerdos que dada pieza cumple para que
    las demás puedan usarla sin saber cómo está hecha por dentro: Es lo que una clase
    promete hacer y no cómo lo hace."""
    name = "Null"
    key = None

    def apply(self, particle, dt: float) -> None:
        pass

class Gravity(Effect):
    name = "Gravedad"
    key = "g"
    def __init__(self, g: float = 400.0):
        self.g = g
    def apply(self, particle, dt: float) -> None:
        particle.acc = (particle.acc[0], particle.acc[1] + self.g)


class Drag(Effect):
    name = "Drag"
    key = "d"
    def __init__(self, k: float = 1.2):
        self.k = k
    def apply(self, particle, dt: float) -> None:
        # Factor multiplicativo por frame: nunca negativo
        f = max(0.0, 1.0 - self.k * dt)
        particle.vel = (particle.vel[0] * f, particle.vel[1] * f)


class ColorFade(Effect):
    """ Interpola el color RGBA de la partícula hacia 'fade_to
    a medida que su vida se agota (t = 1 al nacer, t = 0 al morir). """
    name = "ColorFade"
    key = "c"
    def __init__(self, fade_to = (15, 15, 22, 60)):
        self.fade_to = fade_to

    def apply(self, particle, dt: float) -> None:
        # t: 1 -> vivo, 0 -> muerto
        t = max(0.0, min(1.0, particle.life / particle.max_life))
        r0, g0, b0, a0 = particle.color
        r1, g1, b1, a1 = self.fade_to
        particle.color = (
            int(r1 + (r0 - r1) * t),
            int(g1 + (g0 - g1) * t),
            int(b1 + (b0 - b1) * t),
            int(a1 + (a0 - a1) * t),
        )


class TrailEffect(Effect):
    """No modifica la física: solo marca a la partícula para que el viewer
    dibuje una estela. El viewer consulta el flag."""
    name = "Trail"
    key = "t"

    def __init__(self, length: float = 6.0):
        self.length = length

    def apply(self, particle, dt: float) -> None:
        particle.trail_size = int(particle.size + self.length)

class BoundaryEffect(Effect):
    """ Rebote de partículas contra los bordes del viewport.
    rect = (x, y, w, h) en coordenadas de la pantalla.
    restitución == 1.0 -> rebote perfecto; 0.0 -> se queda pegada.
     """
    name = "Boundary"
    key = "b"

    def __init__(self, rect = (0, 0, 0, 0), restitution: float = 0.8):
        self.rect = rect
        self.restitution = restitution

    def apply(self, particle, dt: float) -> None:
        x, y, w, h = self.rect
        if w <= 0 or h <= 0:
            return

        px, py = particle.pos
        vx, vy = particle.vel

        # Pared izquierda / derecha
        if px < x:
            particle.pos = (x, py)
            particle.vel = (- vx * self.restitution, vy)
        elif px > x + w:
            particle.pos = (x + w, py)
            particle.vel = (- vx * self.restitution, vy)

        # Pared superior / inferior
        if py < y:
            particle.pos = (px, y)
            particle.vel = (particle.vel[0], -vy * self.restitution)
        elif py > y + h:
            particle.pos = (px, y + h)
            particle.vel = (particle.vel[0], -vy * self.restitution)

class Attractor(Effect):
    """ Atrae o repele partículas hacia/desde un punto (el cursor).
    - active: si False, no hace nada (controlado por click derecho).
    - repel: True = repele, False atrae.
    - strength: magnitud de la fuerza (px/s).
    - radius: solo afecta a partículas dentro de este radio.
    """
    name = "Attractor"
    key = "a"

    def __init__(self, pos = (0.0, 0.0), strength: float = 600.0,
                 radius: float = 260.0, active: bool = False,
                 repel: bool = False):
        self.pos = pos
        self.strength = strength
        self.radius = radius
        self.active = active
        self.repel = repel

    def apply(self, particle, dt: float) -> None:
        if not self.active:
            return
        dx = self.pos[0] - particle.pos[0]
        dy = self.pos[1] - particle.pos[1]
        dist2 = dx * dx + dy * dy
        if dist2 < 1e-6 or dist2 > self.radius * self.radius:
            return

        dist = math.sqrt(dist2)
        # Falloff lineal: máxima fuerza cerca del cursor, 0 en el
        # borde del radio
        falloff = 1.0 - (dist / self.radius)
        # Fuerza inversamente proporcional a la distancia (cuave en
        # el centro)
        f = self.strength * falloff
        if self.repel:
            f = -f
        ux = dx / dist
        uy = dy / dist
        particle.acc = (
            particle.acc[0] + ux * f,
            particle.acc[1] + uy * f,
        )

class InteractionForce(Effect):
    """ Atracción/repulsión entre partículas según la distancia.
    Usa spatial hashing para evitar 0(N2): cada patícula solo compara
    con las de su celda y las 8 vecinas.
    - strength: magnitud de la fuerza (px/s2).
    - radius: radio de interacción (más allá, no hay fuera).
    - cell_size: tamaño de celda del hash (normalmente radius).
    """
    name = "Interaction"
    key = "i"

    def __init__(self, strength: float = 350.0, radius: float = 90.0, matrix: list[list[float]] | None = None):
        self.strength = strength
        self.radius = radius
        self.cell_size = radius
        self.matrix = matrix if matrix else MATRIX_PRESETS["Normal"]

    def apply(self, particle, dt: float) -> None:
        # No se usa InteractionForce actúa a nivel de sistema.
        pass

    def apply_to_system(self, particles: list, dt: float) -> None:
        if not self.enabled or not particles:
            return

        r = self.radius
        r2 = r * r
        cell = max(1.0, self.cell_size)

        # Construir el hash: celda (cx, cy) -> lista de índices de partícula
        grid: dict[tuple[int, int], list[int]] = {}
        for i, p in enumerate(particles):
            cx = int(p.pos[0] // cell)
            cy = int(p.pos[1] // cell)
            grid.setdefault((cx, cy), []).append(i)

        # Para cada partícula, comparar con vecinas de su celda y 8 celdas
        # adyacentes. Acumular fuerza  en p.acc.
        for i, p in enumerate(particles):
            cx = int(p.pos[0] // cell)
            cy = int(p.pos[1] // cell)
            fx = 0.0
            fy = 0.0

            for dx_cell in (-1, 0, 1):
                for dy_cell in (-1, 0, 1):
                    bucket = grid.get((cx + dx_cell, cy + dy_cell))
                    if not bucket:
                        continue
                    for j in bucket:
                        if j == i:
                            continue
                        q = particles[j]
                        dx = q.pos[0] - p.pos[0]
                        dy = q.pos[1] - p.pos[1]
                        d2 = dx * dx + dy * dy
                        if d2 < 1e-6 or d2 > r2:
                            continue
                        d = math.sqrt(d2)
                        # Falloff lineal: fuerza máxima en el centro, 0 en el borde
                        f = self.strength * self.matrix[p.kind][q.kind] * (1.0 - d / r)
                        # Atración: empuja hacia q (dirección +dx, +dy)
                        ux = dx / d
                        uy = dy / d
                        fx += ux * f
                        fy += uy * f

            p.acc = (p.acc[0] + fx, p.acc[1] + fy)