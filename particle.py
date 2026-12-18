# Clase Particle
class Particle:
    __slots__ = ("pos", "vel", "acc", "life", "max_life", "size", "color", "trail")

    def __init__(self, pos, vel, life, size, color):
        self.pos = pos
        self.vel = vel
        self.acc = (0.0, 0.0)
        self.life = life
        self.max_life = life
        self.size = size
        self.color = color
        self.trail = False

    def update(self, dt: float, effects: list) -> None:
        for effect in effects:
            if effect.enabled:
                effect.apply(self, dt)

        self.vel = (
            self.vel[0] + self.acc[0] * dt,
            self.vel[1] + self.acc[1] * dt,
        )
        self.pos = (
            self.pos[0] + self.vel[0] * dt,
            self.pos[1] + self.vel[1] * dt,
        )
        self.acc = (0.0, 0.0)
        self.life -= dt
        