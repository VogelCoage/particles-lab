# PygameViewer (con bloque Tahoe + HUD)
import os

# --- Bloque Tahoe: debe ir antes de importar pygame ---
os.environ["SDL_VIDEODRIVER"] = "cocoa"
os.environ["SDL_RENDER_DRIVER"] = "opengl"
# ------------------------------------------------------

import pygame
from config import FPS, FONT_NAME, FONT_SIZE
from viewers.base_viewer import (
    BaseViewer, KeyEvent, MouseClickEvent, QuitEvent, Event,
)
from ui import Slider, SwatchPalette, RGBPicker

_KEYMAP = {
    pygame.K_SPACE: "space",
    pygame.K_r: "r",
    pygame.K_ESCAPE: "esc",
    pygame.K_g: "g",
    pygame.K_d: "d",
    pygame.K_t: "t",
    pygame.K_c: "c",
    pygame.K_f: "f",
    pygame.K_1: "1",
    pygame.K_2: "2",
    pygame.K_3: "3",
}

class PygameViewer(BaseViewer):
    def __init__(self):
        self._screen = None
        self._clock = None
        self._font = None
        self._running = False
        self._dt = 0.0
        self._fps = 0.0

        self.sliders: list[Slider] = []
        self.palettes: list[SwatchPalette] = []
        self.pickers: list[RGBPicker] = []

        self._active_slider: Slider | None = None

    @property
    def fps(self) -> float:
        return self._fps

    def add_slider(self, slider: Slider) -> None:
        self.sliders.append(slider)

    def add_palette(self, palette: SwatchPalette) -> None:
        self.palettes.append(palette)

    def add_rgb_picker(self, picker: RGBPicker) -> None:
        self.pickers.append(picker)

    def setup(self, width: int, height: int, title: str) -> None:
        pygame.init()
        self._screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self._clock = pygame.time.Clock()
        self._font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
        self._running = True

    # --- hit testing ---
    def _hit_slider(self, pos) -> Slider | None:
        for s in self.sliders:
            if s.hit(pos):
                return s
        for pk in self.pickers:
            for s in pk.sliders:
                if s.hit(pos):
                    return s

        return None

    def _hit_palette(self, pos) -> tuple[SwatchPalette, int] | None:
        for pal in self.palettes:
            idx = pal.hit_index(pos)
            if idx is not None:
                return pal, idx
        return None

    def poll_events(self) -> list[Event]:
        events: list[Event] = []
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                events.append(QuitEvent())

            elif ev.type == pygame.KEYDOWN:
                name = _KEYMAP.get(ev.key)
                if name:
                    events.append(KeyEvent(key = name))

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                pos = ev.pos
                if ev.button == 1:
                    hit_pal = self._hit_palette(pos)
                    if hit_pal:
                        pal, idx = hit_pal
                        pal.choose(idx)
                        continue
                    s = self._hit_slider(pos)
                    if s:
                        self._active_slider = s
                        s.dragging = True
                        s.set_from_x(pos[0])
                        continue

                    events.append(MouseClickEvent(pos = pos, button = "left"))
                    events.append(MouseClickEvent(pos = pos, button = "right"))

            elif ev.type == pygame.MOUSEMOTION:
                if self._active_slider:
                    self._active_slider.set_from_x(ev.pos[0])
                # No reenviamos motion a main; solo gestion de UI

            elif ev.type == pygame.MOUSEBUTTONUP:
                if ev.button == 1 and self._active_slider:
                    self._active_slider.dragging = False
                    self._active_slider = None
        return events

    def clock(self) -> float:
        self._dt = self._clock.tick(FPS) / 1000.0
        self._fps = self._clock.get_fps()
        return self._dt

    def clear(self, bg_color) -> None:
        self._screen.fill(bg_color)

    def draw_particles(self, particles: list) -> None:
        for p in particles:
            x, y = int(p.pos[0]), int(p.pos[1])
            r = max(1, int(p.size))
            if p.trail:
                # estela simple: circulo más grande y oscuro detrás
                trail_col = (
                    max(0, p.color[0] // 2),
                    max(0, p.color[1] // 2),
                    max(0, p.color[2] // 2),
                )
                pygame.draw.circle(self._screen, p.color, (x, y), r + 3)
            pygame.draw.circle(self._screen, p.color, (x, y), r)

    def draw_hud(self, data: dict) -> None:
        fps_txt = f"FPS: {data.get('fps', 0):.0f}"
        n_txt = f"NP: {data.get('n', 0)}"
        preset_txt = f"Preset: {data.get('preset', '_')}"
        effs = data.get("effects", [])
        eff_txt = " ".join(
            f"[{e.key.upper() if e.key else '_'}] {e.name}{'' if e.enabled else ' (off)'}"
            for e in effs
        )
        lines = [fps_txt, n_txt, preset_txt, eff_txt]

        line_h = int(FONT_SIZE * 1.25)
        y = 12

        for i, line in enumerate(lines):
            surf = self._font.render(line, True, (200, 200, 210))
            self._screen.blit(surf, (12, y + i * line_h))

        self._draw_widgets()

    def _draw_widgets(self) -> None:
        # sliders sueltos
        for s in self.sliders:
            self._draw_slider(s)
        # paletas
        for pal in self.palettes:
            self._draw_palette(pal)
        # rgb pickers
        for pk in self.pickers:
            self._draw_rgb_picker(pk)

    def _draw_slider(self, s: Slider) -> None:
        bg = (60, 60, 75)
        fg = (120, 200, 255)
        knob = (240, 240, 250)
        pygame.draw.rect(self._screen, bg, (s.x, s.y, s.width, s.height), border_radius = 5)
        pygame.draw.circle(self._screen, knob, (s.knob_x, s.y + s.height // 2), 7)
        label = f"{s.name}: {s.value:.1f}"
        surf = self._font.render(label, True, (220, 220, 230))
        self._screen.blit(surf, (s.x, s.y - FONT_SIZE - 8))

    def _draw_palette(self, pal: SwatchPalette) -> None:
        label = self._font.render(pal.name, True, (220, 220, 230))
        self._screen.blit(label, (pal.x, pal.y - FONT_SIZE - 8))
        for i, col in enumerate(pal.colors):
            cx = pal.x + i * (pal.cell + pal.gap)
            rect = pygame.Rect(cx, pal.y, pal.cell, pal.cell)
            pygame.draw.rect(self._screen, col, rect)
            if i == pal.selected:
                pygame.draw.rect(self._screen, (255, 255, 255), rect, 2)

    def _draw_rgb_picker(self, pk: RGBPicker) -> None:
        # preview
        h = (pk.sliders[-1].y - pk.y) + 40
        pygame.draw.rect(self._screen, pk.current, (pk.x, pk.y, 34, h))
        for s in pk.sliders:
            self._draw_slider(s)

    def present(self) -> None:
        pygame.display.flip()

    def is_running(self) -> bool:
        return self._running

    def stop(self) -> None:
        self._running = False

    def close(self) -> None:
        pygame.quit()
        