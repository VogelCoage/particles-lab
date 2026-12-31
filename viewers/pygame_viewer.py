# PygameViewer (con bloque Tahoe + HUD)
import os

# --- Bloque Tahoe: debe ir antes de importar pygame ---
os.environ["SDL_VIDEODRIVER"] = "cocoa"
os.environ["SDL_RENDER_DRIVER"] = "opengl"
# ------------------------------------------------------

import pygame
from config import FPS, FONT_NAME, FONT_SIZE, SIDEBAR_W
from viewers.base_viewer import (
    BaseViewer, KeyEvent, MouseClickEvent, QuitEvent, Event, MouseDownEvent, MouseUpEvent, MouseMoveEvent
)
from ui import Slider, Toggle, ColorButton, HSVAPopover, hsv_to_rgb, rgb_to_hsv

_KEYMAP = {
    pygame.K_SPACE: "space",
    pygame.K_ESCAPE: "esc",
    pygame.K_b: "b",
    pygame.K_c: "c",
    pygame.K_d: "d",
    pygame.K_f: "f",
    pygame.K_g: "g",
    pygame.K_l: "l",
    pygame.K_r: "r",
    pygame.K_s: "s",
    pygame.K_t: "t",
    pygame.K_x: "x",
    pygame.K_1: "1",
    pygame.K_2: "2",
    pygame.K_3: "3",
    pygame.K_4: "4",
    pygame.K_5: "5",
    pygame.K_6: "6",
    pygame.K_7: "7",
    pygame.K_8: "8",
    pygame.K_PERIOD: ".",
    pygame.K_KP_PERIOD: ".",
    pygame.K_BACKSPACE: "reset",
}

class PygameViewer(BaseViewer):
    def __init__(self):
        self._screen = None
        self._clock = None
        self._font = None
        self._running = False
        self._dt = 0.0
        self._fps = 0.0
        self._mouse_pos: tuple[float, float] = (0.0, 0.0)
        self._right_down = False

        self._scroll_y: int = 0                     # desplazamiento vertical actual del sidebar
        self._scroll_max: int = 0                   # máximo desplazamiento (calculado en draw)
        self._content_h: int = 0                    # altura total del contenido de widgets

        self.sliders: list[Slider] = []
        self.toggles: list[Toggle] = []
        self.buttons: list = []
        self.color_buttons: list[ColorButton] = []
        self.popover: HSVAPopover | None = None

        self._active_slider: Slider | None = None
        self._sidebar_rect = None
        self._viewport_rect = None

    @property
    def fps(self) -> float:
        return self._fps

    @property
    def mouse_pos(self) -> tuple[float, float]:
        return self._mouse_pos

    @property
    def viewport_rect(self) -> tuple[int, int, int, int]:
        if self._viewport_rect is None:
            return (0, 0, 0, 0)
        r = self._viewport_rect
        return (r.x, r.y, r.w, r.h)

    def setup(self, width: int, height: int, title: str) -> None:
            pygame.init()
            self._screen = pygame.display.set_mode((width, height))
            pygame.display.set_caption(title)
            self._clock = pygame.time.Clock()
            self._font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
            self._title_font = pygame.font.SysFont(FONT_NAME, FONT_SIZE + 4, bold = True)
            self._running = True

            self._trail_buf = pygame.Surface((width, height)).convert()
            self._trail_buf.fill((15, 15, 22))

            # Surface reutilizable para partículas con alpha/trail
            self._particle_surf = pygame.Surface((64, 64), pygame.SRCALPHA)

            # Layout: viewport a la derecha, sidebar a la izquierda
            self._sidebar_rect = pygame.Rect(0, 0, SIDEBAR_W, height)
            self._viewport_rect = pygame.Rect(SIDEBAR_W, 0, width - SIDEBAR_W, height)

    def add_slider(self, slider: Slider) -> None:
        self.sliders.append(slider)

    def add_toggle(self, toggle: Toggle) -> None:
        self.toggles.append(toggle)

    def add_color_button(self, button: ColorButton) -> None:
        self.color_buttons.append(button)

    def set_popover(self, popover: HSVAPopover) -> None:
        self.popover = popover 

    def add_button(self, button) -> None:
        self.buttons.append(button)

    # --- hit testing ---
    def _hit_slider(self, pos):
        # pos viene en coordenadas de pantalla; rstamos el offset para comparar con s.x, s.y
        px, py = pos[0], pos[1] - self._scroll_y
        for s in self.sliders:
            if s.hit((px, py)):
                return s
        return None

    def _hit_toggle(self, pos):
        px, py = pos[0], pos[1] - self._scroll_y
        for t in self.toggles:
            if t.hit((px, py)):
                return t
        return None

    def _hit_color_button(self, pos):
        px, py = pos[0], pos[1] - self._scroll_y
        for b in self.color_buttons:
            if b.hit((px, py)):
                return b
        return None

    def _hit_button(self, pos):
        px, py = pos[0], pos[1] - self._scroll_y
        for b in self.buttons:
            if b.hit((px, py)):
                return b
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

            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                pos = ev.pos

                # Popover abierto: máxima prioridad
                if self.popover and self.popover.open:
                    if self.popover.hit(self.popover.close_rect, pos):
                        self.popover.close()
                        continue
                    if self.popover.hit(self.popover.hue_rect, pos):
                        self.popover.dragging = "hue"
                        self.popover.set_hue_from_pos(pos)
                        continue
                    if self.popover.hit(self.popover.satval_rect, pos):
                        self.popover.dragging = "satval"
                        self.popover.set_satval_from_pos(pos)
                        continue
                    if self.popover.hit(self.popover.alpha_rect, pos):
                        self.popover.dragging = "alpha"
                        self.popover.set_alpha_from_pos(pos)
                        continue
                    if self.popover.contains(pos):
                        continue
                    self.popover.close()

                # Botón de color
                cb = self._hit_color_button(pos)
                if cb:
                    if cb.on_click:
                        cb.on_click()
                    continue

                # Switches de efectos
                tg = self._hit_toggle(pos)
                if tg:
                    tg.toggle()
                    continue

                # Sliders
                s = self._hit_slider(pos)
                if s:
                    self._active_slider = s
                    s.dragging = True
                    s.set_from_x(pos[0])
                    continue

                b = self._hit_button(pos)
                if b:
                    b.on_click()
                    continue

                # Click en viewport -> emitir
                if self._viewport_rect and self._viewport_rect.collidepoint(pos):
                    events.append(MouseClickEvent(pos = pos, button = "left", in_viewport = True))
            
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3:
                if self._viewport_rect and self._viewport_rect.collidepoint(ev.pos):
                    self._right_down = True
                    events.append(MouseDownEvent(pos = ev.pos, button = "right"))

            elif ev.type == pygame.MOUSEMOTION:
                self._mouse_pos = ev.pos
                # Arrastre de sliders
                if self._active_slider:
                    self._active_slider.set_from_x(ev.pos[0])
                # Arrastre dentro del popover
                if self.popover and self.popover.open and self.popover.dragging:
                    if self.popover.dragging == "hue":
                        self.popover.set_hue_from_pos(ev.pos)
                    elif self.popover.dragging == "satval":
                        self.popover.set_satval_from_pos(ev.pos)
                    elif self.popover.dragging == "alpha":
                        self.popover.set_alpha_from_pos(ev.pos)
                # Movimiento en el viewpor (para el atractor)
                if self._viewport_rect and self._viewport_rect.collidepoint(ev.pos):
                    events.append(MouseMoveEvent(pos = ev.pos, buttons = ev.buttons))

            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if self._active_slider:
                    self._active_slider.dragging = False
                    self._active_slider = None
                if self.popover:
                    self.popover.dragging = None

            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 3:
                if self._right_down:
                    self._right_down = False
                    events.append(MouseUpEvent(pos = ev.pos, button = "right"))

            elif ev.type == pygame.MOUSEWHEEL:
                # Solo hacemos el scroll si el cursor está sobre el sidebar
                mouse_pos = pygame.mouse.get_pos()
                if self._sidebar_rect and self._sidebar_rect.collidepoint(mouse_pos):
                    self._scroll_y += ev.y * 40             # 40px por "click"de rueda
                    # Clamp: no permitir scroll más allá del contenido
                    self._scroll_y = min(0, self._scroll_y)
                    self._scroll_y = max(-self._scroll_max, self._scroll_y)
                    
        return events

    def clock(self) -> float:
        self._dt = self._clock.tick(FPS) / 1000.0
        self._fps = self._clock.get_fps()
        return self._dt

    def clear(self, bg_color) -> None:
        # Velo semitransparente: cuanto más bajo el alpha, más larga
        # la estela.
        # 255 = limpia toda la estela cada frame; 10-30 = estela larga
        # y suave.
        fade_alpha = 45
        veil = pygame.Surface(self._trail_buf.get_size(), pygame.SRCALPHA)
        veil.fill((bg_color[0], bg_color[1], bg_color[2], fade_alpha))
        self._trail_buf.blit(veil, (0, 0))
        # Enviamos el buffer al screen(este blit no tiene alpha: sustituye)

    def draw_particles(self, particles: list) -> None:
        target = self._trail_buf
        surf = self._particle_surf
        for p in particles:
            x, y = int(p.pos[0]), int(p.pos[1])
            r = max(1, int(p.size))
            col = p.color

            # Trail (halo detrás)
            if p.trail_size > 0:
                tr = int(p.trail_size)
                if tr * 2 <= 64:
                    surf.fill((0, 0, 0, 0))             # Limpia la superficie reutilizable
                    trail_alpha = max(40, int(col[3] * 0.55))
                    trail_col = (
                        int(col[0] * 0.7),
                        int(col[1] * 0.7),
                        int(col[2] * 0.7),
                        trail_alpha,
                    )
                pygame.draw.circle(surf, trail_col, (tr, tr), tr)
                target.blit(surf.subsurface((0, 0, tr * 2, tr * 2)), (x - tr, y - tr))

            #cuerpo                
            if col[3] >= 250:
                pygame.draw.circle(target, col[:3], (x, y), r)
            else:
                if r * 2 + 2 <= 64:
                    surf.fill((0, 0, 0, 0))
                    pygame.draw.circle(surf, col, (r + 1, r + 1), r)
                    target.blit(surf.subsurface((0, 0, r * 2 + 2, r * 2 + 2)), (x - r - 1, y - r - 1))

        self._screen.blit(self._trail_buf, (0, 0))

    def draw_hud(self, data: dict) -> None:
        line_h = int(FONT_SIZE * 1.3)
        hud_x = self._viewport_rect.x + 14
        lines = [
            f"FPS: {data.get('fps', 0):.0f}",
            f"N: {data.get('n', 0)}",
            f"Preset: {data.get('preset', '_')}",
            f"Matrix: {data.get('matrix', '_')}",
        ]

        # Línea de estado de atracción
        if data.get("attractor_enabled"):
            mode = "REPEL" if data.get("attractor_repel") else "ATTRACT"
            active_mark = " (ACTIVE)" if data.get("attractor_active") else ""
            text = f"Attractor: {mode}{active_mark}"
            color = (255, 50, 50) if data.get("attractor_repel") else (50, 255, 100)
            surf = self._font.render(text, True, color)
            self._screen.blit(surf, (hud_x, 12 + len(lines) * line_h))
            lines.append("") # para no romper el conteo de líneas

        if data.get("target_alive") is not None:
            alive = data.get("target_alive")
            hp = data.get("target_hp", 0)
            hits = data.get("hits", 0)
            if alive:
                lines.append(f"Hits: {hits}   Target HP: {hp}")
            else:
                lines.append(f"Hits: {hits}   Target DOWN")

        # Línea de estado de efectos clave (opcional)
        flags = []
        if data.get("trail_enabled"):
            flags.append("Trail")
        if data.get("interaction_enabled"):
            flags.append("Interaction")
        if flags:
            lines.append("On: " + " . ".join(flags))

        if data.get("paused"):
            lines.append("PAUSED (space: resume, .: step)")

        for i, line in enumerate(lines):
            surf = self._font.render(line, True, (200, 200, 210))
            self._screen.blit(surf, (hud_x, 12 + i * line_h))

        self._content_h = self._compute_content_height()
        sidebar_h = self._sidebar_rect.h
        self._scroll_max = max(0, self._content_h - sidebar_h + 20)     # margen
        # Ajustar scroll actual a los límites
        self._scroll_y = max(-self._scroll_max, min(0, self._scroll_y))

        self._draw_sidebar()
        self._draw_widgets()
        self._draw_popover()

    def draw_attractor(self, pos, radius, repel = False):
        col = (255, 120, 120) if repel else (120, 200, 255)
        pygame.draw.circle(self._screen, col, (int(pos[0]), int(pos[1])), int(radius), width = 1)
        pygame.draw.circle(self._screen, col, (int(pos[0]), int(pos[1])), 4)

    def _draw_sidebar(self) -> None:
        pygame.draw.rect(self._screen, (24, 24, 34), self._sidebar_rect)
        # Separador
        sep_x = self._sidebar_rect.x + self._sidebar_rect.w
        pygame.draw.line(
            self._screen, (60, 60, 80),
            (sep_x, 0),
            (sep_x, self._sidebar_rect.h),
            width = 2,
        )
        # Título
        title = self._title_font.render("Ajustes", True, (230, 230, 240))
        self._screen.blit(title, (self._sidebar_rect.x + 16, 16))

        #Barra de scroll si hay contenido oculto
        if self._scroll_max > 0:
            track_x = self._sidebar_rect.right - 10
            track_y = 60
            track_h = self._sidebar_rect.h - 80
            # Track (fondo de la barra)
            pygame.draw.rect(self._screen, (40, 40, 55), (track_x, track_y, 6, track_h), border_radius = 3)
            # thumb (indicador de posición)
            visible_ratio = self._sidebar_rect.h / max(1, self._content_h)
            thumb_h = max(20, int(track_h * visible_ratio))
            # Cuanto más scroll hacia abajo (más negativo _scroll_y), más abajo el thumb
            progress = -self._scroll_y / max(1, self._scroll_max)
            thumb_y = track_y + int((track_h - thumb_h) * progress)
            pygame.draw.rect(self._screen, (120, 120, 150), (track_x, thumb_y, 6, thumb_h), border_radius = 3)

    def _compute_content_height(self) -> int:
        # Altura máxima ocupada por sliders/toggles/color button + margen
        max_y = 0
        for s in self.sliders:
            max_y = max(max_y, s.y + 40)
        for t in self.toggles:
            max_y = max(max_y, t.y + 40)
        for b in self.buttons:
            max_y = max(max_y, b.y + b.height + 20)
        for b in self.color_buttons:
            max_y = max(max_y, b.y + b.size + 20)
        return max_y

    def _draw_widgets(self) -> None:
        # Zona de contenido del sidebar: debajo del título, hasta el borde inferior
        content_top = 50                    # mismo que el track de la barra
        content_rect = pygame.Rect(
            self._sidebar_rect.x,
            content_top,
            self._sidebar_rect.w,
            self._sidebar_rect.h - content_top,
        )
        old_clip = self._screen.get_clip()
        self._screen.set_clip(content_rect)

        dy = self._scroll_y
        # sliders sueltos
        for s in self.sliders:
            self._draw_slider(s, dy)
        # toggles
        for t in self.toggles:
            self._draw_toggle(t, dy)
        # reset button
        for b in self.buttons:
            self._draw_button(b, dy)
        # color buttons
        for b in self.color_buttons:
            self._draw_color_button(b, dy)

        self._screen.set_clip(old_clip)

    def _draw_slider(self, s: Slider, dy: int = 0) -> None:
        y = s.y + dy
        pygame.draw.rect(self._screen, (60, 60, 75), (s.x, y, s.width, s.height), border_radius = 5)
        t = max(0.0, min(1.0, (s.value - s.min_val) / (s.max_val - s.min_val)))
        pygame.draw.rect(self._screen, (255, 0, 20), (s.x, y, int(s.width * t), s.height), border_radius = 5)
        pygame.draw.circle(self._screen, (240, 240, 250), (s.knob_x, y + s.height // 2), 6)
        label = f"{s.name}: {s.value:.1f}"
        surf = self._font.render(label, True, (220, 220, 230))
        self._screen.blit(surf, (s.x, y - FONT_SIZE - 6))

    def _draw_toggle(self, t: Toggle, dy: int = 0) -> None:
        y = t.y + dy
        # Switch redondeado: verde cuando ON, gris cuando OFF
        bg = (10, 230, 10) if t.value else (70, 70, 85)
        knob = (240, 240, 250)
        pygame.draw.rect(self._screen, bg, (t.x, y, t.width, t.height), border_radius = t.height // 2)
        knob_x = t.x + (t.width - t.height // 2) if t.value else t.x + t.height // 2
        pygame.draw.circle(self._screen, knob, (knob_x, y + t.height // 2), t.height // 2 - 2)
        pygame.draw.circle(self._screen, (150, 150, 150), (knob_x, y + t.height // 2), width = 2, radius = t.height // 2 - 2)
        label = self._font.render(t.name, True, (220, 220, 230))
        self._screen.blit(label, (t.x + t.width + 12, y - 4))

    def _draw_color_button(self, b: ColorButton, dy: int = 0) -> None:
        y = b.y + dy
        # Etiqueta (k0..k3 centrada encima del cuadrito)
        if b.name:
            label_surf = self._font.render(b.name, True, (220, 220, 230))
            lw, lh = label_surf.get_size()
            lx = b.x + (b.size - lw) // 2 # centrado horizontal
            ly = y - lh - 4               # justo encima con 4px de margen
            self._screen.blit(label_surf, (lx, ly))
        # Recuadro de color actual con borde: usa alpha si < 255
        if b.color[3] >= 250:
            pygame.draw.rect(self._screen, b.color[:3], (b.x, y, b.size, b.size), border_radius = 6)
        else:
            surf = pygame.Surface((b.size, b.size), pygame.SRCALPHA)
            pygame.draw.rect(surf, b.color, (0, 0, b.size, b.size), border_radius = 6)
            self._screen.blit(surf, (b.x, y))
        pygame.draw.rect(self._screen, (230, 230, 240), (b.x, y, b.size, b.size), width = 2, border_radius = 6)

    def _draw_button(self, b, dy: int = 0) -> None:
        y = b.y + dy
        # Fondo oscuro con borde magenta
        bg = (40, 15, 40) if not b.pressed else (60, 20, 60)
        border = (255, 60, 200) if not b.pressed else (255, 160, 240)
        pygame.draw.rect(self._screen, bg, (b.x, y, b.width, b.height), border_radius = 6)
        pygame.draw.rect(self._screen, border, (b.x, y, b.width, b.height), width = 2, border_radius = 6)
        # Texto magenta centrado
        text_surf = self._font.render(b.label, True, (255, 120, 220))
        tw, th = text_surf.get_size()
        tx = b.x + (b.width - tw) // 2
        ty = y + (b.height - th) // 2
        self._screen.blit(text_surf, (tx, ty))

    # ---- popover ----
    def _draw_popover(self) -> None:
        if not self.popover or not self.popover.open:
            return
        p = self.popover
        # Fondo + borde
        pygame.draw.rect(self._screen, (30, 30, 42), (p.x, p.y, p.width, p.height), border_radius = 10)
        pygame.draw.rect(self._screen, (80, 80, 110), (p.x, p.y, p.width, p.height), width = 2, border_radius = 10)

        # Botón cerrar (X)
        cx, cy, cw, ch = p.close_rect
        pygame.draw.rect(self._screen, (60, 60, 80), (cx, cy, cw, ch), border_radius = 4)
        x_surf = self._font.render("x", True, (230, 230, 240))
        self._screen.blit(x_surf, (cx + 6, cy + 2))

        # Título
        title = self._font.render("Color (H / S / V / A)", True, (220, 220, 230))
        self._screen.blit(title, (p.x + 14, p.y + 12))

        # ---- Barra Hue (arcoiris) ----
        hx, hy, hw, hh = p.hue_rect
        for i in range(hw):
            hue = (i / hw) * 360.0
            r, g, b = hsv_to_rgb(hue, 1.0, 1.0)
            pygame.draw.line(self._screen, (r, g, b), (hx + i, hy), (hx + i, hy + hh))

        # indicador de hue
        hx_ind = hx + int((p.hue / 360.0) * hw)
        pygame.draw.line(self._screen, (255, 255, 255), (hx_ind, hy - 2), (hx_ind, hy + hh + 2), width = 2)

        # ---- Cuadrado S/V ----
        sx, sy, sw, sh = p.satval_rect
        # Se pinta con un degradado: por filas, dibuja lineas horizontales
        # (izq -> blanco/sat 0; der -> color puro según hue)
        r_full, g_full, b_full = hsv_to_rgb(p.hue, 1.0, 1.0)
        
        # Para no hacer 160x280 pixeles por frame (que ralentiza), se dibuja
        # un degrade rápido con líneas:
        for x_i in range(sw):
            sat = x_i / sw
            # En esta columna, el color va de (val = 1) arriba a (val = 0) abajo
            # hacemos un solo color promedio para toda la columna (rápido y suficiente)
            r, g, b = hsv_to_rgb(p.hue, sat, 1.0)
            pygame.draw.line(self._screen, (r, g, b), (sx + x_i, sy), (sx + x_i, sy + sh))
        # Oscurecemos de arriba a abajo con un overlay negro semitransparente
        overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        for y in range(sh):
            alpha = int(255 * (y / sh))
            pygame.draw.line(overlay, (0, 0, 0, alpha), (0, y), (sw, y))
        self._screen.blit(overlay, (sx, sy))

        pygame.draw.rect(self._screen, (80, 80, 110), (sx, sy, sw, sh), width = 1)

        # Indicador S/V
        ix = sx + int(p.sat * sw)
        iy = sy + int((1.0 - p.val) * sh)
        pygame.draw.circle(self._screen, (255, 255, 255), (ix, iy), 6, width = 2)

        # ---- Barra Alpha ----
        ax, ay, aw, ah = p.alpha_rect
        # Fondo de cuadritos para transparencia (chekcerboard)
        cell = 6
        for yy in range(0, ah, cell):
            for xx in range( 0, aw, cell):
                col = (90, 90, 100) if ((xx // cell + yy // cell) % 2 == 0) else (60, 60, 70)
                pygame.draw.rect(self._screen, col, (ax + xx, ay + yy, cell, cell))
            
        # Degradado del color con alpha creciente
        r_full, g_full, b_full = hsv_to_rgb(p.hue, p.sat, p.val)
        grad = pygame.Surface((aw, ah), pygame.SRCALPHA)
        for x_i in range(aw):
            a_val = int(255 * (x_i / aw))
            pygame.draw.line(grad, (r_full, g_full, b_full, a_val), (x_i, 0), (x_i, ah))
        self._screen.blit(grad, (ax, ay))

        # Indicador alpha
        ax_ind = ax + int(p.alpha * aw)
        pygame.draw.line(self._screen, (255, 255, 255), (ax_ind, ay - 2), (ax_ind, ay + ah + 2), width = 2)

        # Preview del color final
        preview_x = p.x + p.width - 80
        preview_y = p.y + p.height - 56
        prev = pygame.Surface((60, 30), pygame.SRCALPHA)
        prev.fill(p.color)
        self._screen.blit(prev, (preview_x, preview_y))

    def draw_target(self, target, color_base = (200, 80, 80)) -> None:
        if not target.alive:
            return
        tx, ty = int(target.pos[0]), int(target.pos[1])
        tr = int(target.radius)

        # Color: parpadea a blanco si hay hit_flash, si no rojo apagado
        if target.hit_flash > 0:
            col = (255, 255, 255)
        else:
            col = color_base[:3]

        # Relleno semitransparente
        r, g, b = color_base[0], color_base[1], color_base[2]
        surf = pygame.Surface((tr * 2, tr * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (r, g, b, 60), (tr, tr), tr)
        self._screen.blit(surf, (tx - tr, ty - tr))

        # Contorno
        pygame.draw.circle(self._screen, col, (tx, ty), tr, width = 3)

        # Barra de HP encima
        bar_w = tr * 2
        bar_h = 6
        bar_x = tx - tr
        bar_y = ty - tr - 14
        pygame.draw.rect(self._screen, (60, 60, 75), (bar_x, bar_y, bar_w, bar_h))
        if target.max_hp > 0:
            ratio = max(0.0, target.hp / target.max_hp)
            pygame.draw.rect(self._screen, (80, 220, 100), (bar_x, bar_y, int(bar_w * ratio), bar_h))

    def present(self) -> None:
        pygame.display.flip()

    def clear_trail_buffer(self) -> None:
        self._trail_buf.fill((15, 15, 22))

    def is_running(self) -> bool:
        return self._running

    def stop(self) -> None:
        self._running = False

    def close(self) -> None:
        pygame.quit()
        