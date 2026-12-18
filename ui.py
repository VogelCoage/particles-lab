from dataclasses import dataclass, field
from typing import Callable

Color = tuple[int, int, int]

@dataclass
class Slider:
    name: str
    min_val: float
    max_val: float
    value: float
    x: int
    y: int
    width: int = 180
    height: int = 10
    dragging: bool = False
    on_change: Callable[[float], None] | None = None

    @property
    def knob_x(self) -> int:
        t = (self.value - self.min_val) / (self.max_val - self.min_val)
        return int(self.x + max(0.0, min(1.0, t)) * self.width)

    def hit(self, pos: tuple[float, float]) -> bool:
        px, py = pos
        return (self.x <= px <= self.x + self.width and
                self.y - 6 <= py <= self.y + self.height + 6)

    def set_from_x(self, px: float) -> None:
        t = max(0.0, min(1.0, (px - self.x) / self.width))
        self.value = self.min_val + t * (self.max_val - self.min_val)
        if self.on_change:
            self.on_change(self.value)


@dataclass
class SwatchPalette:
    name: str
    colors: list[Color]
    selected: int
    x: int
    y: int
    cell: int = 22
    gap: int = 4
    on_change: Callable[[Color], None] | None = None

    def hit_index(self, pos: tuple[float, float]) -> int | None:
        px, py = pos
        for i in range(len(self.colors)):
            cx = self.x + i * (self.cell + self.gap)
            if cx <= px <= cx + self.cell and self.y <= py <= self.y + self.cell:
                return i
        return None

    def choose(self, idx: int) -> None:
        self.selected = idx
        if self.on_change:
            self.on_change(self.colors[idx])

    @property
    def current(self) -> Color:
        return self.colors[self.selected]

@dataclass
class RGBPicker:
    name: str
    color: Color
    x: int
    y: int
    sliders: list = field(default_factory = list)
    on_change: Callable[[Color], None] | None = None

    def __post_init__(self):
        r, g, b = self.color
        step = 44
        self.sliders = [
            Slider(f"{self.name}.R", 0, 255, r, self.x + 56, self.y + 0 * step),
            Slider(f"{self.name}.G", 0, 255, g, self.x + 56, self.y + 1 * step),
            Slider(f"{self.name}.B", 0, 255, b, self.x + 56, self.y + 2 * step),
        ]
        for s in self.sliders:
            s.on_change = self._cb

    def _cb(self, _value: float) -> None:
        self.color = self.current
        if self.on_change:
            self.on_change(self.color)

    @property
    def current(self) -> Color:
        return (
            int(self.sliders[0].value),
            int(self.sliders[1].value),
            int(self.sliders[2].value),
        )

    