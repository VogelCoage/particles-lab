# Clase abstracta Effect + NullEffect (trivial)
from abc import ABC, abstractmethod

class Effect(ABC):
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
