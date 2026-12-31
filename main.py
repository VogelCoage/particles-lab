# Punto de entrada, bucle principal, handler de eventos
# ===========================================
# 1.2 - LABORATORIO DE PARTÍCULAS - ESTUDIO 2
# ===========================================

from config import (
    WINDOW_W, WINDOW_H, TITLE, SIDEBAR_W,
)
from effects import (
    Gravity, Drag, ColorFade, TrailEffect,
    BoundaryEffect, Attractor, InteractionForce, MATRIX_PRESETS
)
from particle_system import ParticleSystem
from ui import Slider, Toggle, ColorButton, HSVAPopover, rgb_to_hsv, Button
from viewers import (
    PygameViewer, KeyEvent, MouseClickEvent,
    MouseDownEvent, MouseUpEvent, MouseMoveEvent, QuitEvent,
)
from storage import save_preset, load_preset, PRESET_FILE
from game import Target, HitDetector

def main() -> None:
    viewer = PygameViewer()
    viewer.setup(WINDOW_W, WINDOW_H, TITLE)

    # ---- Efectos ----
    gravity = Gravity(400.0)
    drag = Drag(0.3)
    color_fade = ColorFade()
    trail = TrailEffect()
    boundary = BoundaryEffect(rect = viewer.viewport_rect, restitution = 0.8)
    attractor = Attractor(pos = (0.0, 0.0), strength = 1500.0, radius = 260.0)
    interaction = InteractionForce(strength = 350.0, radius = 90.00)
    preset_name = "Normal" # Nombre del preset activo de interacción

    system = ParticleSystem(effects = [gravity, drag, color_fade, trail, boundary, attractor, interaction])
    color_fade.enabled = False
    system.life = 3.5
    #system.add_effect(attractor)

    paused = False
    step_once = False

    # ---- Target dummy (para simular impactos de munición) ----
    vx, vy, vw, vh = viewer.viewport_rect
    target = Target(
        pos = (vx + vw * 0.5, vy + vh * 0.45),
        radius = 40.0,
        hp = 10,
    )
    detector = HitDetector(
        target = target,
        system = system,
        bullet_kind = 0,
        bullet_color = (255, 255, 200, 255),
        explotion_count = 12,
        explotion_speed = 180.0,
    )

    # ---- Geometría del sidebar ----
    SIDEBAR_X = 24
    COL_W = SIDEBAR_W - 48

    # ---- Sliders de parámetros globales ----
    slider_speed = Slider(
        "Speed max", 50, 600, system.speed_max,
        SIDEBAR_X, 80, width = COL_W,
        on_change = lambda v: setattr(system, "speed_max", v),
    )
    slider_size_scale = Slider(
        "Size scale", 0.2, 4.0, system.size_scale,
        SIDEBAR_X, 140, width = COL_W,
        on_change = lambda v: setattr(system, "size_scale", v),
    )
    slider_life = Slider(
        "Life", 0.0, 8.0, system.life,
        SIDEBAR_X, 200, width = COL_W,
        on_change = lambda v: setattr(system, "life", v),
    )
    slider_gravity = Slider(
        "Gravity", -1200, 1200, gravity.g,
        SIDEBAR_X, 260, width = COL_W,
        on_change = lambda v: setattr(gravity, "g", v),
    )
    slider_drag = Slider(
        "Drag", 0.0, 6.0, drag.k,
        SIDEBAR_X, 320, width = COL_W,
        on_change = lambda v: setattr(drag, "k", v),
    )
    slider_trail = Slider(
        "Trail length", 0.0, 30.0, trail.length,
        SIDEBAR_X, 380, width = COL_W,
        on_change = lambda v: setattr(trail, "length", v),
    )
    slider_attr = Slider(
        "Attractor k", 0.0, 3000.0, attractor.strength,
        SIDEBAR_X, 440, width = COL_W,
        on_change = lambda v: setattr(attractor, "strength", v),
    )
    slider_inter_k = Slider(
        "Interaction k", -1500.0, 1500.0, interaction.strength,
        SIDEBAR_X, 500, width = COL_W,
        on_change = lambda v: setattr(interaction, "strength", v),
    )
    slider_inter_r = Slider(
        "Interaction R", 20.0, 200.0, interaction.radius,
        SIDEBAR_X, 560, width = COL_W,
        on_change = lambda v: setattr(interaction, "radius", v),
    )
    for s in (
        slider_speed, slider_size_scale, slider_life, slider_gravity,
        slider_drag, slider_trail, slider_attr, slider_inter_k,
        slider_inter_r
        ):
        viewer.add_slider(s)

    # ---- Switches de efectos ----
    toggles = []
    effects_list = [gravity, drag, color_fade, trail, boundary, attractor, interaction]

    # ---- Snapshot de valores iniciales para el reset ----
    default_state = {
        "speed_max": system.speed_max,
        "size_scale": system.size_scale,
        "life": system.life,
        "gravity_g": gravity.g,
        "drag_k": drag.k,
        "trail_length": trail.length,
        "attractor_strength": attractor.strength,
        "attractor_radius": attractor.radius,
        "attractor_repel": attractor.repel,
        "interaction_strength": interaction.strength,
        "interaction_radius": interaction.radius,
        "preset_name": preset_name,
        "matrix": interaction.matrix,
        "color": system.color,
        "palette_kinds": [list(c) for c in system.palette_kinds],
        "effect_enabled": {eff.name: eff.enabled for eff in effects_list},
    }
    
    # Layout: dos columnas dentro del sidebar
    TOGGLE_COL_X = [SIDEBAR_X, SIDEBAR_X + COL_W // 2 + 12] # 2 columnas
    TOGGLE_Y0 = 590
    TOGGLE_DY = 38

    for i, eff in enumerate(effects_list):
        col = i % 2                 # 0 o 1
        row = i // 2                # 0, 1 o 2
        tg = Toggle(
            eff.name,
            value = eff.enabled,
            x = TOGGLE_COL_X[col],
            y = TOGGLE_Y0 + row * TOGGLE_DY,
            on_change = lambda v, e = eff: setattr(e, "enabled", v),
        )
        viewer.add_toggle(tg)
        toggles.append(tg)

    def reset_to_defaults():
        nonlocal preset_name, paused
        paused = False
        # Restaura valores de system y efectos
        system.speed_max = default_state["speed_max"]
        system.size_scale = default_state["size_scale"]
        system.life = default_state["life"]
        gravity.g = default_state["gravity_g"]
        drag.k = default_state["drag_k"]
        trail.length = default_state["trail_length"]
        attractor.strength = default_state["attractor_strength"]
        attractor.radius = default_state["attractor_radius"]
        attractor.repel = default_state["attractor_repel"]
        attractor.active = False
        interaction.strength = default_state["interaction_strength"]
        interaction.radius = default_state["interaction_radius"]
        system.color = default_state["color"]
        interaction.matrix = default_state["matrix"]
        
        # Restaura enabled de cada efecto
        for eff in effects_list:
            if eff.name in default_state["effect_enabled"]:
                eff.enabled = default_state["effect_enabled"][eff.name]

        system.palette_kinds = [tuple(c) for c in default_state["palette_kinds"]]
        for k, cb in enumerate(color_buttons):
            cb.color = system.palette_kinds[k]
        
        # Sincroniza la UI
        slider_speed.value = system.speed_max
        slider_size_scale.value = system.size_scale
        slider_life.value = system.life
        slider_gravity.value = gravity.g
        slider_drag.value = drag.k
        slider_trail.value = trail.length
        slider_attr.value = attractor.strength
        slider_inter_k.value = interaction.strength
        slider_inter_r.value = interaction.radius
        for eff, tg in zip(effects_list, toggles):
            tg.value = eff.enabled
        
        r, g, b, a = system.color
        popover.hue, popover.sat, popover.val = rgb_to_hsv(r, g, b)
        popover.alpha = a / 255.0
        
        # Limpia partículas y estela
        system.clear()
        viewer.clear_trail_buffer()

    reset_button = Button(
        "Reset",
        x = TOGGLE_COL_X[1],
        y = TOGGLE_Y0 + 3 * TOGGLE_DY,
        width = 80, height = 26,
        on_click = reset_to_defaults,
    )
    viewer.add_button(reset_button)

    # ---- 4 ColorButton (uno por kind) + popover ----
    active_kind = [0] # lista mutable: índice del kind cuyo color se está editando
    
    popover = HSVAPopover(
        color = system.palette_kinds[0],
        x = SIDEBAR_W + 24,         # aparece a la derecha del sidebar
        y = WINDOW_H - 380,
        height = 360,
    )

    color_buttons = []

    def make_on_click(idx: int):
        def _on_click():
            active_kind[0] = idx
            # Sincroniza el popover con el color actual del kind
            popover.color = system.palette_kinds[idx]
            r, g, b, a = popover.color
            popover.hue, popover.sat, popover.val = rgb_to_hsv(r, g, b)
            popover.alpha = a / 255.0
            popover.toggle()
        return _on_click

    for k in range(4):
        cb = ColorButton(
            name = f"K{k}",
            color = system.palette_kinds[k],
            x = SIDEBAR_X + k * 56,
            y = WINDOW_H,
            size = 44,
            on_click = make_on_click(k),
        )
        viewer.add_color_button(cb)
        color_buttons.append(cb)

    viewer.set_popover(popover)

    # Cuando el popover cambia de color, actualizamos palette_kinds[active_kind]
    def _on_popover_change(c):
        idx = active_kind[0]
        system.palette_kinds[idx] = c
        color_buttons[idx].color = c

    popover.on_change = _on_popover_change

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
                    viewer.clear_trail_buffer()
                    target.revive()
                    detector.hits = 0
                elif ev.key == "x":
                    attractor.repel = not attractor.repel
                elif ev.key == "1":
                    system.preset = "default"
                elif ev.key == "2":
                    system.preset = "humo"
                elif ev.key == "3":
                    system.preset = "explosion"
                elif ev.key == "4":
                    preset_name = "Predador"
                    interaction.matrix = MATRIX_PRESETS[preset_name]
                elif ev.key == "5":
                    preset_name = "Células"
                    interaction.matrix = MATRIX_PRESETS[preset_name]
                elif ev.key == "6":
                    preset_name = "Caos"
                    interaction.matrix = MATRIX_PRESETS[preset_name]
                elif ev.key == "7":
                    preset_name = "Enjambre"
                    interaction.matrix = MATRIX_PRESETS[preset_name]
                elif ev.key == "8":
                    preset_name = "Normal"
                    interaction.matrix = MATRIX_PRESETS[preset_name]
                elif ev.key == ".":
                    if paused:
                        step_once = True
                elif ev.key == "s":
                    save_preset(PRESET_FILE, system, effects_list, preset_name)
                    print("Preset guardado en: ", PRESET_FILE)
                elif ev.key == "l":
                    loaded = load_preset(PRESET_FILE, system, effects_list, MATRIX_PRESETS)
                    print("loaded =", repr(loaded))
                    if loaded:
                        preset_name = loaded
                        # Sincroniza los toggles con los enabled de los efectos
                        for eff, tg in zip(effects_list, toggles):
                            tg.value = eff.enabled

                        for k, cb in enumerate(color_buttons):
                            cb.color = system.palette_kinds[k]
                        popover.color = system.palette_kinds[active_kind[0]]
                        r, g, b, a = popover.color
                        popover.hue, popover.sat, popover.val = rgb_to_hsv(r, g, b)
                        popover.alpha = a / 255.0
                        # Sincroniza sliders con los valores cargados
                        slider_speed.value = system.speed_max
                        slider_size_scale.value = system.size_scale
                        slider_life.value = system.life
                        slider_gravity.value = gravity.g
                        slider_drag.value = drag.k
                        slider_trail.value = trail.length
                        slider_attr.value = attractor.strength
                        slider_inter_k.value = interaction.strength
                        slider_inter_r.value = interaction.radius
                        popover.color = system.color
                        r, g, b, a = system.color
                        popover.hue, popover.sat, popover.val = rgb_to_hsv(r, g, b)
                        print("Preset cargado: ", loaded)
                elif ev.key == "reset":
                    reset_to_defaults()
                    print("Reset a valores por defecto")
                else:
                    # Sincroniza toggles con las teclas
                    for eff, tg in zip(effects_list, toggles):
                        if eff.key == ev.key:
                            eff.enabled = not eff.enabled
                            tg.value = eff.enabled
            elif isinstance(ev, MouseClickEvent):
                if ev.button == "left" and ev.in_viewport:
                    system.emit_burst(ev.pos)

            elif isinstance(ev, MouseDownEvent):
                if ev.button == "right":
                    attractor.active = True
                    attractor.pos = ev.pos

            elif isinstance(ev, MouseUpEvent):
                if ev.button == "right":
                    attractor.active = False

            elif isinstance(ev, MouseMoveEvent):
                if attractor.active:
                    attractor.pos = ev.pos

        if not paused:
            system.update(dt)
            detector.update(dt)
        elif step_once:
            system.update(1.0 / 60.0)
            detector.update(1.0 / 60.0)
            step_once = False

        viewer.clear((15, 15, 22))
        viewer.draw_particles(system.particles)
        bullet_col = system.palette_kinds[detector.bullet_kind] if detector.bullet_kind is not None else (200, 80, 80)
        viewer.draw_target(target, color_base = bullet_col)
        if attractor.active:
            viewer.draw_attractor(attractor.pos, attractor.radius, attractor.repel)
        viewer.draw_hud({
            "fps": viewer.fps,
            "n": len(system),
            "preset": system.preset,
            "matrix": preset_name,
            "paused": paused,
            "attractor_enabled": attractor.enabled,
            "attractor_repel": attractor.repel,
            "attractor_active": attractor.active,
            "trail_enabled": trail.enabled,
            "interaction_enabled": interaction.enabled,
            "hits": detector.hits,
            "target_hp": target.hp,
            "target_alive": target.alive,
        })

        viewer.present()

    viewer.close()

if __name__ == "__main__":
    main()