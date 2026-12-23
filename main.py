# Punto de entrada, bucle principal, handler de eventos
# ===========================================
# 1.2 - LABORATORIO DE PARTÍCULAS - ESTUDIO 2
# ===========================================

from config import (
    WINDOW_W, WINDOW_H, TITLE, SIDEBAR_W,
)
from effects import Gravity, Drag, ColorFade, TrailEffect
from particle_system import ParticleSystem
from ui import Slider, Toggle, ColorButton, HSVAPopover
from viewers import (
    PygameViewer, KeyEvent, MouseClickEvent, QuitEvent,
)

def main() -> None:
    viewer = PygameViewer()
    viewer.setup(WINDOW_W, WINDOW_H, TITLE)

    # ---- Efectos ----
    gravity = Gravity(400.0)
    drag = Drag(1.2)
    color_fade = ColorFade()
    trail = TrailEffect()

    system = ParticleSystem(effects = [gravity, drag, color_fade, trail])

    # ---- Geometría del sidebar ----
    SIDEBAR_X = 24
    COL_W = SIDEBAR_W - 48

    # ---- Sliders de parámetros globales ----
    slider_speed = Slider(
        "Speed max", 50, 600, system.speed_max,
        SIDEBAR_X, 120, width = COL_W,
        on_change = lambda v: setattr(system, "speed_max", v),
    )
    slider_life = Slider(
        "Life", 0.2, 4.0, system.life,
        SIDEBAR_X, 200, width = COL_W,
        on_change = lambda v: setattr(system, "life", v),
    )
    slider_gravity = Slider(
        "Gravity", -1200, 1200, gravity.g,
        SIDEBAR_X, 280, width = COL_W,
        on_change = lambda v: setattr(gravity, "g", v),
    )
    slider_drag = Slider(
        "Drag", 0.0, 6.0, drag.k,
        SIDEBAR_X, 360, width = COL_W,
        on_change = lambda v: setattr(drag, "k", v),
    )
    for s in (slider_speed, slider_life, slider_gravity, slider_drag):
        viewer.add_slider(s)

    # ---- Switches de efectos ----
    toggles = []
    effects_list = [gravity, drag, color_fade, trail]
    toggle_y0 = 460
    for i, eff in enumerate(effects_list):
        tg = Toggle(
            eff.name,
            value = eff.enabled,
            x = SIDEBAR_X,
            y = toggle_y0 + i * 44,
            on_change = lambda v, e = eff: setattr(e, "enabled", v),
        )
        viewer.add_toggle(tg)
        toggles.append(tg)

    # ---- Botón de color + popover ----
    color_state = {"color": system.color}
    popover = HSVAPopover(
        color = system.color,
        x = SIDEBAR_W + 24,         # aparece a la derecha del sidebar
        y = WINDOW_H - 360,
        height = 360,
        on_change = lambda c: setattr(system, "color", c),
    )

    def on_color_button_click():
        popover.toggle()
        # Mantén el botón sincronizado si el popover cambia el color
        color_button.color = popover.color

    color_button = ColorButton(
        "Color",
        color = system.color,
        x = SIDEBAR_X,
        y = WINDOW_H - 90,
        size = 44,
        on_click = on_color_button_click,
    )
    viewer.add_color_button(color_button)
    viewer.set_popover(popover)

    # ---- Sincroniza el botón cuando el popover cambia el color ----
    original_popover_cb = popover.on_change

    def _on_popover_change(c):
        color_button.color = c
        if original_popover_cb:
            original_popover_cb(c)

    popover.on_change = _on_popover_change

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
                    # Sincroniza toggles con las teclas
                    for eff, tg in zip(effects_list, toggles):
                        if eff.key == ev.key:
                            eff.enabled = not eff.enabled
                            tg.value = eff.enabled
            elif isinstance(ev, MouseClickEvent):
                if ev.button == "left" and ev.in_viewport:
                    system.emit_burst(ev.pos)

        if not paused:
            system.update(dt)

        viewer.clear((15, 15, 22))
        viewer.draw_particles(system.particles)
        viewer.draw_hud({
            "fps": viewer.fps,
            "n": len(system),
            "preset": system.preset,
        })

        viewer.present()

    viewer.close()

if __name__ == "__main__":
    main()