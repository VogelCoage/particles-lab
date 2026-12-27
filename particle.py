# Clase Particle
class Particle:
    __slots__ = (
        "pos", "vel", "acc", "life", "max_life",
        "size", "color", "trail_size", "kind",
    )

    def __init__(self, pos, vel, life, size, color, kind: int = 0):
        self.pos = pos                      # (x, y)
        self.vel = vel                      # (vx, vy)
        self.acc = (0.0, 0.0)               # (ax, ay) acumulador por frame
        self.life = life                    # segundos restantes
        self.max_life = life                # vida inicial (para % de vida)
        self.size = size
        self.color = color                  # (r, g, b, a) cada uno 0..255
        self.trail_size = 0             # 0 = sin estela; > 0 = radio de estela
        self.kind = kind

    def update(self, dt: float, effects: list) -> None:
        # Los efectos pueden modificar vel/acc/color/trail_size
        for effect in effects:
            if effect.enabled:
                effect.apply(self, dt)

        # Integración semi=implícita de Euler:
        # primero actualizamos velocidad con aceleración,
        # luego posición con la nueva velocidad.
        self.vel = (
            self.vel[0] + self.acc[0] * dt,
            self.vel[1] + self.acc[1] * dt,
        )
        self.pos = (
            self.pos[0] + self.vel[0] * dt,
            self.pos[1] + self.vel[1] * dt,
        )
        # Reseteamos la aceleración: cada frame los efectos vuelven a fijar
        self.acc = (0.0, 0.0)
        # Avanzamos el reloj de vida
        self.life -= dt
        