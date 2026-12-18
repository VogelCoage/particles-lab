# Punto de entrada, bucle principal, handler de eventos
# ===========================================
# 1.0 - LABORATORIO DE PARTÍCULAS - ESTUDIO 2
# ===========================================

from config import (
    WINDOW_W, WINDOW_H, TITLE, BG_COLOR,
)
from effects import Gravity, Drag, ColorFade, TrailEffect
from particle_system import ParticleSystem
from ui import Slider, SwatchPalette, RGBPicker
from viewers import (
    PygameViewer, KeyEvent, MouseClickEvent, QuitEvent,
)

def main() -> None:
    viewer = PygameViewer()
    viewer.setup(WINDOW_W, WINDOW_H, TITLE)

    gravity = Gravity(400.0)
    drag = Drag(1.2)
    color_fade = ColorFade()
    trail = TrailEffect()

    system = ParticleSystem(effects = [gravity, drag, color_fade, trail])

    # --- UI: sliders de parámetros globales ---
    slider_speed = Slider(
        "Speed max", 50, 600, system.speed_max, 40, 190,
        on_change = lambda v: setattr(system, "speed_max", v),
    )
    slider_life = Slider(
        "Life", 0.2, 4.0, system.life, 40, 270,
        on_change = lambda v: setattr(gravity, "life", v),
    )
    slider_gravity = Slider(
        "Gravity", -1200, 1200, gravity.g, 40, 350,
        on_change = lambda v: setattr(gravity, "g", v),
    )
    slider_drag = Slider(
        "Drag", 0.0, 6.0, drag.k, 40, 430,
        on_change = lambda v: setattr(drag, "k", v),
    )

    viewer.add_slider(slider_speed)
    viewer.add_slider(slider_life)
    viewer.add_slider(slider_gravity)
    viewer.add_slider(slider_drag)

    # --- UI: paleta + RGB picker ---
    palette = SwatchPalette(
        "Paleta",
        colors = [
            (120, 200, 255), (255, 120, 120), (120, 255, 160),
            (255, 220, 120), (200, 120, 255), (255, 255, 255),
        ],
        selected = 0,
        x = 40, y = WINDOW_H - 110,
        cell = 28, gap = 6,
        on_change = lambda c: setattr(system, "color", c),
    )
    viewer.add_palette(palette)

    picker = RGBPicker(
        "Color",
        color = system.color,
        x = 280, y = WINDOW_H - 190,
        on_change = lambda c: setattr(system, "color", c),
    )
    viewer.add_rgb_picker(picker)

    paused = False

    while viewer.is_running():
        dt = viewer.clock()
        if dt > 0.1:
            dt = 0.1

        for ev in viewer.poll_events():
            if isinstance(ev, QuitEvent):
                viewer.stop()
            elif isinstance(ev, KeyEvent):
                if ev.key == "esc":
                    viewer.stop()
                elif ev.key == "space":
                    paused = not paused
                elif ev.key == "r":
                    system.clear()
                elif ev.key == "1":
                    system.preset = "default"
                elif ev.key == "2":
                    system.preset = "humo"
                elif ev.key == "3":
                    system.preset = "explosion"
                else:
                    for eff in system.effects:
                        if eff.key == ev.key:
                            eff.enabled = not eff.enabled
            elif isinstance(ev, MouseClickEvent):
                if ev.button == "left":
                    system.emit_burst(ev.pos)

        if not paused:
            system.update(dt)

        if not paused:
            system.update(dt)

        viewer.clear(BG_COLOR)
        viewer.draw_particles(system.particles)
        viewer.draw_hud({
            "fps": viewer.fps,
            "n": len(system),
            "preset": system.preset,
            "effects": system.effects,
        })

        viewer.present()

    viewer.close()

if __name__ == "__main__":
    main()