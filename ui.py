from dataclasses import dataclass, field
from typing import Callable

RGBA = tuple[int, int, int, int]

# ---------- Helpers de conversión de color (puras, sin dependencias) -----------
def rgb_to_hsv(r: int, g: int, b: int) -> tuple[float, float, float]:
    """ Convierte RGB (0..255) a HSV con H en grados (0, 360), S y V en [0, 1]. """
    r, g, b = r /255.0, g / 255.0, b / 255.0
    mx = max(r, g, b)
    mn = min(r, g, b)
    diff = mx - mn
    if diff == 0:
        h = 0.0
    elif mx == r:
        h = (60 * ((g - b) / diff) + 360) % 360
    elif mx == g:
        h = (60 * ((b - r) / diff) + 120) % 360
    else:
        h = (60 * ((r - g) / diff) + 240) % 360
    s = 0.0 if mx == 0 else diff / mx
    v = mx
    return h, s, v

def hsv_to_rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    """ Convierte HSV (H en grados, S y V en [0, 1]) a RGB (0..255). """
    c = v * s
    x = c * (1 - abs(((h / 60.0) % 2) - 1))
    m = v - c
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))

# ---- Widget: Slider numérico ----
@dataclass
class Slider:
    name: str
    min_val: float
    max_val: float
    value: float
    x: int
    y: int
    width: int = 180
    height: int = 2
    dragging: bool = False
    on_change: Callable[[float], None] | None = None

    @property
    def knob_x(self) -> int:
        # Normaliza el valor a [0, 1] y lo mapea a pixeles
        t = (self.value - self.min_val) / (self.max_val - self.min_val)
        return int(self.x + max(0.0, min(1.0, t)) * self.width)

    def hit(self, pos: tuple[float, float]) -> bool:
        px, py = pos
        return (self.x <= px <= self.x + self.width and
                self.y - 6 <= py <= self.y + self.height + 6)

    def set_from_x(self, px: float) -> None:
        # Inversa del mapeo: px -> valor
        t = max(0.0, min(1.0, (px - self.x) / self.width))
        self.value = self.min_val + t * (self.max_val - self.min_val)
        if self.on_change:
            self.on_change(self.value)

# ---- Widget: Toggle (switch on/off) ----
@dataclass
class Toggle:
    name: str
    value: bool
    x: int
    y: int
    width: int = 44
    height: int = 22
    on_change: Callable[[bool], None] | None = None

    def hit(self, pos: tuple[float, float]) -> bool:
        px, py = pos
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def toggle(self) -> None:
        self.value = not self.value
        if self.on_change:
            self.on_change(self.value)

# ---- Widget: ColorButon (recuadro que abre el popover) ----
@dataclass
class ColorButton:
    name: str
    color: RGBA
    x: int
    y: int
    size: int = 44
    on_click: Callable[[], None] | None = None

    def hit(self, pos: tuple[float, float]) -> bool:
        px, py = pos
        return self.x <= px <= self.x + self.size and self.y <= py <= self.y + self.size

# ---- Widget: HSVAPopover (ventana emergente de color) ----
@dataclass
class HSVAPopover:
    """ Popover con:
    - Barra horizontal de Hue (0..360)
    - Cadrado 2D Sautración/Valor
    - Barra horizontal de Alpha (0..1)
    - Preview del color actual
    """
    color: RGBA
    x: int
    y: int
    width: int = 320
    height: int = 360
    hue: float = 0.0
    sat: float = 1.0
    val: float = 1.0
    alpha: float = 1.0
    open: bool = False
    dragging: str | None = None         # "hue" | "satval" | "alpha" | "None"
    on_change: Callable[[RGBA], None] | None = None

    # Layout interno (relativo a x, y)
    hue_h: int = 18
    satval_h: int = 160
    alpha_h: int = 18

    def __post_init__(self):
        # Inicializa H/S/V/A a patir del color RGBA actual
        r, g, b, a = self.color
        self.hue, self.sat, self.val = rgb_to_hsv(r, g, b)
        self.alpha = a / 255.0

    # Geometría de sub-áreas
    @property
    def hue_rect(self) -> tuple[int, int, int, int]:
        return (self.x + 14, self.y + 44, self.width - 28, self.hue_h)

    @property
    def satval_rect(self) -> tuple[int, int, int, int]:
        return (self.x + 14, self.y + 80, self.width - 28, self.satval_h)

    @property
    def alpha_rect(self) -> tuple[int, int, int, int]:
        return (self.x + 14, self.y + 80 + self.satval_h + 24, self.width - 28, self.alpha_h)

    @property
    def close_rect(self) -> tuple[int, int, int, int]:
        return (self.x + self.width - 32, self.y + 10, 22, 22)

    def contains(self, pos) -> bool:
        px, py = pos
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def hit(self, rect, pos) -> bool:
        rx, ry, rw, rh = rect
        px, py = pos
        return rx <= px <= rx + rw and ry <= py <= ry + rh

    def close(self) -> None:
        self.open = False
        self.dragging = None

    def toggle(self) -> None:
        self.open = not self.open
        if self.open:
            # Sincroniza con el color actual cada vez que se abre
            r, g, b, a = self.color
            self.hue, self.sat, self.val = rgb_to_hsv(r, g, b)
            self.alpha = a / 255.0

    def _emit(self) -> None:
        r, g, b = hsv_to_rgb(self.hue, self.sat, self.val)
        a = int(self.alpha * 255)
        self.color = (r, g, b, a)
        if self.on_change:
            self.on_change(self.color)

    def set_hue_from_pos(self, pos) -> None:
        rx, _, rw, _ = self.hue_rect
        t = max(0.0, min(1.0, (pos[0] - rx) / rw))
        self.hue = t * 360.0
        self._emit()

    def set_satval_from_pos(self, pos) -> None:
        rx, ry, rw, rh = self.satval_rect
        # x -> saturación ( 0..1), y -> valor (1 arriba -> 0 abajo)
        self.sat = max(0.0, min(1.0, (pos[0] - rx) / rw))
        self.val = max(0.0, min(1.0, 1.0 - (pos[1] - ry) / rh))
        self._emit()

    def set_alpha_from_pos(self, pos) -> None:
        rx, _, rw, _ = self.alpha_rect
        self.alpha = max(0.0, min(1.0, (pos[0] - rx) / rw))
        self._emit()

# ---- Botón de Reset ----
@dataclass
class Button:
    label: str
    x: int
    y: int
    width: int = 80
    height: int = 26
    on_click: Callable[[], None] | None = None
    hover: bool = False # se actualiza desde poll_events si quires hover visual
    pressed: bool = False

    def hit(self, pos: tuple[float, float]) -> bool:
        px, py = pos
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

