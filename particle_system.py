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
    def __init__(self, effects: list | None = None):
        self.particles: list[Particle] = []
        if effects is None:
            self.effects = []
        else:
            self.effects = list(effects)

    def add_effect(self, effect) -> None:
        self.effects.append(self.effect)

    def emit_burst(self, pos: tuple[float, float], count: int = BURST_COUNT) -> None:
        room = MAX_PARTICLES - len(self.particles)
        if room <= 0:
            return
        count = min(count, room)

        for _ in range(count):
            angle = random.uniform(0.0, 6.283185307)
            speed = random.uniform(PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX)
            vel = (speed * math.cos(angle),
                   speed * math.sin(angle))
            life = PARTICLE_LIFE * random.uniform(0.6, 1.1)
            size = random.uniform(PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX)
            self.particles.append(Particle(pos, vel, life, size, PARTICLE_COLOR))

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt, self.effects)
        self.particles = [p for p in self.particles if p.life > 0.0]

    def clear(self) -> None:
        self.particles.clear()

    def __len__(self) -> int:
        return len(self.particles)