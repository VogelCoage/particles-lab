# Particle Lab 🔬

![Demo](imgs/cap_01.png)

Un laboratorio interactivo de partículas 2D escrito en Python con Pygame, construido en tres "estudios" progresivos. Cada estudio añade un nivel de complejidad sin romper la arquitectura anterior, demostrando un enfoque OOP escalable y desacoplado.

**Estado:** v1.0.0 — Estudios 1, 2 y 3 completos.

![Demo](imgs/cap_02.png)

---

## ✨ Qué incluye

- **Motor de partículas OOP** con contrato `Effect` desacoplado.
- **Renderizado con framebuffer persistente** para estelas luminosas.
- **UI propia** sin dependencias externas: sliders, toggles, selector de color HSV/Alpha con popover, scroll, botones.
- **Física de interacción** partícula-partícula con *spatial hashing* (Particle Life con 4 tipos y matriz 4×4).
- **Efectos configurables en vivo**: gravedad, drag, color fade, trail, rebote en bordes, atractor/repulsor con cursor, interacción por matriz.
- **Entidades de juego**: target con HP y detector de impactos (munición expansiva estilo *Contra*).
- **Persistencia de estado** en JSON (`S` / `L`).
- **Reset** de parámetros con botón o atajo.
- **Pausa y paso a paso** (`.`) para depuración.

![Demo](imgs/cap_03.png)

---

## 🖥️ Requisitos

- Python 3.12+ (probado en 3.14.4)
- `pygame-ce` 2.5.8+
- Probado en macOS Tahoe 26.5 (Apple Silicon). El bloque de configuración de SDL en `pygame_viewer.py` evita el crash de Metal en Tahoe.

---

## 🚀 Instalación y ejecución

```bash
git clone https://github.com/VogelCoage/particles-lab.git
cd particles-lab

python3 -m venv .venv
source .venv/bin/activate
pip install pygame-ce

python main.py
```
Si usas macOS y no encuentras python3, instala Python con Homebrew (brew install python) o desde python.org.

![Demo](imgs/cap_04.png)

---

## 🎮 Controles

| Tecla | Acción |
| :--- | :--- |
| `Click izq.` (en viewport) | Emitir ráfaga de partículas |
| `Click der.` mantenido | Atractor/repulsor en el cursor |
| `Espacio` | Pausar / reanudar |
| `.` | Avanzar un frame (cuando está pausado) |
| `R` | Limpiar partículas y estela, revivir target |
| `Backspace` | Reset completo de parámetros |
| `S` / `L` | Guardar / cargar preset (JSON) |
| `1` / `2` / `3` | Preset de emisión: default / humo / explosión |
| `4` / `5` / `6` / `7` / `8` | Matriz de interacción: Predador / Células / Caos / Enjambre / Normal |
| `G` `D` `C` `T` `B` `A` `I` | Toggle de efectos: Gravedad, Drag, ColorFade, Trail, Boundary, Attractor, Interaction |
| `X` | Cambiar atractor entre atraer / repeler |
| `Esc` | Salir |

**En el sidebar (panel izquierdo):**

- **Sliders**: Speed max, Size scale, Life, Gravity, Drag, Trail length, Attractor k, Interaction k/R.

- **Toggles**: activar/desactivar cada efecto.

- **Botón Reset**.

- **4 ColorButton** (K0..K3): color de cada tipo de partícula.

- **Scroll**: rueda del ratón sobre el sidebar.

![Demo](imgs/cap_05.png)

---

## 🏗️ Estructura del proyecto
```
particle_lab/
├── main.py                  # Bucle principal, handler de eventos
├── config.py                # Constantes: ventana, colores, parámetros
├── particle.py              # Clase Particle (pos, vel, life, color RGBA, kind)
├── particle_system.py       # ParticleSystem (emisión, update, paleta de kinds)
├── effects.py               # Effect (ABC) + efectos concretos + MATRIX_PRESETS
├── ui.py                    # Widgets: Slider, Toggle, ColorButton, Button, HSVAPopover
├── storage.py               # Guardar/cargar preset en JSON
├── game/
│   ├── __init__.py          # Exports: Target, HitDetector
│   ├── target.py            # Target: hitbox circular, HP, flash
│   └── hit_detector.py      # HitDetector: colisiones partícula-target
└── viewers/
    ├── __init__.py
    ├── base_viewer.py       # Contrato BaseViewer + eventos normalizados
    └── pygame_viewer.py     # Implementación Pygame: render, sidebar, HUD, framebuffer
```
---

## 🧪 Los tres estudios
**Estudio 1 — Partículas base**\
Clase `Particle` con ciclo de vida (nacer → vivir → morir), `ParticleSystem` desacoplado y contrato `Effect` con `NullEffect`. Renderizado simple con Pygame. Sin efectos reales todavía; el objetivo era validar la arquitectura.

**Estudio 2 — Efectos y UI**\
Efectos reales: `Gravity`, `Drag`, `ColorFade`, `TrailEffect`. Pipeline de color RGBA con transparencia. UI interactiva propia: sliders, toggles, selector de color HSV/Alpha con popover, panel lateral (sidebar) separado del viewport. Presets de emisión (`1/2/3`).

**Estudio 3 — Particle Life, impactos y pulido**
- **Estela real** con framebuffer persistente y velo semitransparente.
- **Particle Life**: 4 tipos de partícula (`kind 0..3`) con matriz de interacción 4×4 y *spatial hashing* para `O(N)` en vez de `O(N²)`.
- **Atractor/repulsor** con click derecho mantenido y feedback visual.
- **BoundaryEffect** con rebote y restitución.
- **Presets de matriz** (4/5/6/7/8).
- **Entidades de juego:** Target (HP, flash) y HitDetector (colisiones partícula-target, mini-explosiones, contador).
- **4 ColorButton** para editar el color de cada tipo, con popover HSV/Alpha compartido y sincronización en vivo.
- **Persistencia JSON** (S/L), reset (Backspace o botón), pausa + step (.), scroll en el sidebar.
- **HUD con FPS**, N, preset de emisión, matriz activa, estado del atractor, hits y HP del target.

---

## 🎯 Qué demuestra este proyecto
- **Arquitectura OOP escalable**: cada estudio se añadió sin refactorizar los anteriores. `ParticleSystem` no conoce Pygame; `BaseViewer` no conoce partículas.
- **Contratos explícitos**: `Effect.apply(particle, dt)` y los métodos de `BaseViewer`. Cualquier efecto o viewer nuevo se enchufa sin tocar el resto.
- **Diseño de UI sin dependencias**: widgets propios con estado, hit-test, scroll y popover.
- **Optimización pragmática**: __slots__ en Particle, Surface reutilizable en render, spatial hashing para interacción, framebuffer para estelas.

    Depuración interactiva: pausa + avance frame a frame.
---

## 🧭 Notas de diseño
- **macOS Tahoe 26.5**: `pygame_viewer.py` fuerza `SDL_VIDEODRIVER=cocoa` y `SDL_RENDER_DRIVER=opengl` antes de importar Pygame, para evitar un crash conocido con el backend Metal en Tahoe.
- **RGBA en todo el pipeline**: color de partícula como tupla `(r, g, b, a)`; el render usa `SRCALPHA` solo cuando hace falta (alpha < 250).
- **Spatial hashing** en `InteractionForce`: divide el espacio en celdas del tamaño del radio y compara cada partícula solo con sus 8 vecinas.
- **Framebuffer de estela**: una `Surface` persistente con velo semitransparente cada frame; las partículas se dibujan encima. El HUD/sidebar se dibujan en `_screen` para no dejar rastro.
---

## 🚧 Futuras líneas (Estudio 4+)

Cada una de estas ideas merece su propio proyecto por la profundidad que requiere:
- Fluidos reales (SPH, metaballs, curl noise).
- IA de enemigos (patrullas, huida, oleadas).
- Power-ups como entidades recogibles.
- Migración a Vispy para miles de partículas a 60 FPS con OpenGL.

---

## 📄 Licencia

Uso personal / educativo. Siéntete libre de usarlo como referencia o base para tus propios experimentos.