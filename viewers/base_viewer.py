# BaseViewer (ABC) + eventos normalizados
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

@dataclass
class KeyEvent:
    key: str   # "space", "r", "esc", "9", ...

@dataclass
class MouseClickEvent:
    pos: tuple[float, float]
    button: str    # "left" | "right"

@dataclass
class QuitEvent:
    pass

Event = KeyEvent | MouseClickEvent | QuitEvent # devuelve una lista donde cada elemento es un KeyEvent, un MouseClickEvent o un QuitEvent

class BaseViewer(ABC):
    @abstractmethod
    def setup(self, width: int, height: int, title: str) -> None: ...

    @abstractmethod
    def poll_events(self) -> list[Event]: ...

    @abstractmethod
    def clock(self) -> float:
        """Devuelve dt en segundos desde el último frame."""
        ...

    @abstractmethod
    def clear(self, bg_color) -> None: ...

    @abstractmethod
    def draw_particles(self, particles: list) -> None: ...

    @abstractmethod
    def draw_hud(self, data: dict[str, Any]) -> None: ...

    @abstractmethod
    def present(self) -> None: ...

    @abstractmethod
    def is_running(self) -> bool: ...

    @abstractmethod
    def stop(self) -> None: ...

    @abstractmethod
    def close(self) -> None: ...