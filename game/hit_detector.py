import math
import random

from particle import Particle

class HitDetector:
    """ Detecta colisiones entre partículas 'bala' y un Target.
    - bullet_kind: que kind de partícula cuenta como bala (por defecto 0 = rojo).
    Si es None, todas las partículas cuentan como bala.
    - bullet_color: color de las mini_explosiones generadas en el impacto.
    - explosion_count/explosion_speed: parámetros de la ráfagade impacto.
    """

    def __init__(self, target, system,
                bullet_kind: int | None = 0,
                bullet_color = (255, 255, 200, 255),
                explotion_count: int = 12,
                explotion_speed: float = 180.0):
        self.target = target
        self.system = system
        self.bullet_kind = bullet_kind
        self.bullet_color = bullet_color
        self.explotion_count = explotion_count
        self.explotion_speed = explotion_speed
        self.hits = 0 # Contador total de impactos

    def update(self, dt: float) -> None:
        # Decrecer flash del target
        if self.target.hit_flash > 0:
            self.target.hit_flash = max(0.0, self.target.hit_flash - dt)

        if not self.target.alive:
            return

        tx, ty = self.target.pos
        tr2 = self.target.radius * self.target.radius

        # Iterar partículas y comprobar impacto
        for p in self.system.particles:
            if p.life <= 0:
                continue
            if self.bullet_kind is not None and p.kind != self.bullet_kind:
                continue
            dx = p.pos[0] - tx
            dy = p.pos[1] - ty
            if dx * dx + dy * dy <= tr2:
                self.target.hit()
                self.hits += 1
                self._spawn_explotion(p.pos)
                p.life = 0
                if not self.target.alive:
                    break

    def _spawn_explotion(self, pos) -> None:
        for _ in range(self.explotion_count):
            angle = random.uniform(0.0, 2.0 * math.pi)
            speed = random.uniform(0.3, 1.0) * self.explotion_speed
            vel = (speed * math.cos(angle), speed * math.sin(angle))
            life = random.uniform(0.3, 0.6)
            size = random.uniform(1.5, 3.0)
            self.system.particles.append(
                Particle(pos, vel, life, size, self.bullet_color, kind = 1)
            )

        