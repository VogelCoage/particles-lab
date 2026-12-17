# Punto de entrada, bucle principal, handler de eventos
# ========================================================================
# 1.0 - LABORATORIO DE PARTÍCULAS - ESTRUCTURA DE ARCHIVOS Y SETUP INICIAL
# ========================================================================

from config import (
    WINDOW_W, WINDOW_H, TITLE, BG_COLOR, FPS,
)
from effects import NullEffect
from particle_system import ParticleSystem
from viewers import (
    PygameViewer, KeyEvent, MouseClickEvent, QuitEvent,
)

def main() -> None:
    viewer = PygameViewer()
    viewer.setup(WINDOW_W, WINDOW_H, TITLE)

    system = ParticleSystem(effects = [NullEffect()])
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
        })

        viewer.present()

    viewer.close()

if __name__ == "__main__":
    main()