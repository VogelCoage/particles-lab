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
    in_viewport: bool = True            # True si el click fue dentro del área de muestreo

@dataclass
class MouseDownEvent:
    pos: tuple[float, float]
    button: str

@dataclass
class MouseUpEvent:
    pos: tuple[float, float]
    button: str

@dataclass
class MouseMoveEvent:
    pos: tuple[float, float]
    buttons: tuple[int, ...]

@dataclass
class QuitEvent:
    pass

@dataclass
class MouseWheelEvent:
    y: int                      # +1 = rueda hacia arriba, -1 = hacia abajo
    x: int = 0

Event = (
    KeyEvent | MouseClickEvent | MouseDownEvent |
    MouseUpEvent | MouseUpEvent | QuitEvent | MouseWheelEvent
 ) # devuelve una lista donde cada elemento es un KeyEvent, un MouseClickEvent o un QuitEvent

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

    # --- UI registration ---
    @abstractmethod
    def add_slider(self, slider) -> None: ...

    @abstractmethod
    def add_toggle(self, toggle) -> None: ...

    @abstractmethod
    def add_color_button(self, button) -> None: ...

    @abstractmethod
    def set_popover(self, popover) -> None: ...

    # ---- Layout ----
    @property
    @abstractmethod
    def viewport_rect(self) -> tuple[int, int, int, int]: ...
    
    @property
    @abstractmethod
    def fps(self) -> float: ...

    @property
    @abstractmethod
    def mouse_pos(self) -> tuple[float, float]: ...