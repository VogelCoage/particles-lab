# Clase abstracta Effect + NullEffect (trivial)
from abc import ABC, abstractmethod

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
    def __init__(self, fade_to = (15, 15, 22, 0)):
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
    def apply(self, particle, dt: float) -> None:
        particle.trail_size = int(particle.size) + 4