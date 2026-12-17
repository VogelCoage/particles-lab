# PygameViewer (con bloque Tahoe + HUD)
import os

# --- Bloque Tahoe: debe ir antes de importar pygame ---
os.environ["SDL_VIDEODRIVER"] = "cocoa"
os.environ["SDL_RENDER_DRIVER"] = "opengl"
# ------------------------------------------------------

import pygame
from viewers.base_viewer import (
    BaseViewer, KeyEvent, MouseClickEvent, QuitEvent, Event,
)
from config import FPS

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

    @property
    def fps(self) -> float:
        return self._fps

    def setup(self, width: int, height: int, title: str) -> None:
        pygame.init()
        self._screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self._clock = pygame.time.Clock()
        self._font = pygame.font.SysFont("Helvetica", 28)
        self._running = True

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
                if ev.button == 1:
                    events.append(MouseClickEvent(pos = ev.pos, button = "left"))
                    events.append(MouseClickEvent(pos = ev.pos, button = "right"))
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
            pygame.draw.circle(self._screen, p.color, (x, y), r)

    def draw_hud(self, data: dict) -> None:
        fps_txt = f"FPS: {data.get('fps', 0):.0f}"
        n_txt = f"NP: {data.get('n', 0)}"
        surf1 = self._font.render(fps_txt, True, (200, 200, 210))
        surf2 = self._font.render(n_txt, True, (200, 200, 210))
        self._screen.blit(surf1, (12, 10))
        self._screen.blit(surf2, (12, 40))

    def present(self) -> None:
        pygame.display.flip()

    def is_running(self) -> bool:
        return self._running

    def stop(self) -> None:
        self._running = False

    def close(self) -> None:
        pygame.quit()
        