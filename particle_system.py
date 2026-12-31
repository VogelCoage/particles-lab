# Clase ParticleSystem (orquesta partículas y efectos)
import random
from config import (
    BURST_COUNT, MAX_PARTICLES, PARTICLE_COLOR, PARTICLE_LIFE,
    PARTICLE_SIZE_MAX, PARTICLE_SIZE_MIN,
    PARTICLE_SPEED_MAX, PARTICLE_SPEED_MIN,
)
from particle import Particle
import math

class ParticleSystem:
    def __init__(self, effects = None, color = PARTICLE_COLOR):
        self.particles: list[Particle] = []
        self.effects: list = list(effects) if effects else []
        #if effects is None:
        #    self.effects = []
        #else:
        #    self.effects = list(effects)

        # Parámetros mutables (la UI los modifica en vivo)
        self.color = color                      # (r, g, b, a)
        self.burst_count = BURST_COUNT
        self.life = PARTICLE_LIFE
        self.speed_min = PARTICLE_SPEED_MIN
        self.speed_max = PARTICLE_SPEED_MAX
        self.size_min = PARTICLE_SIZE_MIN
        self.size_max = PARTICLE_SIZE_MAX
        self.size_scale = 1.0

        self.palette_kinds: list[tuple[int, int, int, int]] = [
            (255, 100, 100, 255), # kind 0: Rojo
            (100, 255, 120, 255), # kind 1: Verde
            (120, 180, 255, 255), # kind 2: Azul
            (255, 230, 100, 255), # kind 3: Amarillo
        ]

        self.preset = "default"

    def add_effect(self, effect) -> None:
        self.effects.append(effect)

    def emit_burst(self, pos, count: int | None = None) -> None:
        n = count if count is not None else self.burst_count
        room = MAX_PARTICLES - len(self.particles)
        if room <= 0:
            return
        n = min(n, room)

        if self.preset == "humo":
            speed_min, speed_max = 20.0, 90.0
            life_mult = 1.8
            size_min, size_max = 4.0, 9.0
        elif self.preset == "explosion":
            speed_min, speed_max = 180.0, 420.0
            life_mult = 0.8
            size_min, size_max = 2.0, 5.0
        else: # default / chispas
            speed_min, speed_max = self.speed_min, self.speed_max
            life_mult = 1.0
            size_min, size_max = self.size_min, self.size_max

        for _ in range(n):
            angle = random.uniform(0.0, 2.0 * math.pi)
            speed = random.uniform(speed_min, speed_max)
            vel = (speed * math.cos(angle),
                   speed * math.sin(angle))
            life = self.life * life_mult * random.uniform(0.6, 1.1)
            size = random.uniform(size_min, size_max) * self.size_scale
            kind = random.randint(0, 3)
            color = self.palette_kinds[kind]
            self.particles.append(Particle(pos, vel, life, size, color, kind))

    def update(self, dt: float) -> None:
        # Efectos "de sistema" (pares, colisiones globales, etc.)
        for effect in self.effects:
            if effect.enabled and hasattr(effect, "apply_to_system"):
                effect.apply_to_system(self.particles, dt)

        # Efectos normales, partícula por partícula
        for p in self.particles:
            p.update(dt, self.effects)
        # Purga: solo sobreviven las que siguen vivas
        self.particles = [p for p in self.particles if p.life > 0.0]

    def clear(self) -> None:
        self.particles.clear()

    def __len__(self) -> int:
        return len(self.particles)