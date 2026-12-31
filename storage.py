import json
import os

PRESET_FILE = "preset.json"

def save_preset(path: str, system, effects: list, matrix_preset_name: str) -> None:
    """ Guarda el estado actual de la simulación en un archivo JSON. 
    Guarda:
    - Parámetros del ParticleSystem (color, life, speed_min/max, size_min/max,
    burst_count, preset de emisión). 
    - Por cada efecto: enabled + atributos numéricos/booleanos relevantes.
    - Nombre del preset de matriz de interacción activo.
    """
    data = {
        "system": {
            "color": list(system.color),
            "burst_count": system.burst_count,
            "life": system.life,
            "speed_min": system.speed_min,
            "speed_max": system.speed_max,
            "size_min": system.size_min,
            "size_max": system.size_max,
            "size_scale": system.size_scale,
            "palete_kinds": [list(c) for c in system.palette_kinds],
            "preset": system.preset,
        },
        "effects": {},
        "matrix_preset": matrix_preset_name,
    }

    for eff in effects:
        entry = {"enabled": eff.enabled}
        # Atributos numéricos/booleanos típicos de cada efecto
        for attr in ("g", "k", "length", "strength", "radius", "restitution", "repel", "active"):
            if hasattr(eff, attr):
                val = getattr(eff, attr)
                if isinstance(val, (int, float, bool)):
                    entry[attr] = val
        data["effects"][eff.name] = entry

    with open(path, "w", encoding = "utf-8") as f:
        json.dump(data, f, indent = 2, ensure_ascii = False)

def load_preset(path: str, system, effects: list, matrix_presets: dict) -> str | None:
    """ Carga el estado desde un JSON. Aplica valores a 'system' y 'effects' in
    situ. Devuelve el nombre del preset de matriz cargado, o None si no existe el
    archivo.
    """
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding = "utf-8") as f:
        data = json.load(f)

    # ---- ParticleSystem ----
    sysdata = data.get("system", {})
    if "palette_kinds" in sysdata:
        system.palette_kinds = [tuple(c) for c in sysdata["palette_kinds"]]
    if "color" in sysdata:
        system.color = tuple(sysdata["color"])
    for attr in ("burst_count", "life", "speed_min", "speed_max", "size_min", "size_max", "size_scale", "preset"):
        if attr in sysdata:
            setattr(system, attr, sysdata[attr])

    # ---- Efectos ----
    effects_data = data.get("effects", {})
    for eff in effects:
        if eff.name in effects_data:
            entry = effects_data[eff.name]
            if "enabled" in entry:
                eff.enabled = bool(entry["enabled"])
            for attr, val in entry.items():
                if attr == "enabled":
                    continue
                if hasattr(eff, attr):
                    setattr(eff, attr, val)

    # ---- Matriz de interacción ----
    matrix_name = data.get("matrix_preset")
    if matrix_name and matrix_name in matrix_presets:
        for eff in effects:
            if hasattr(eff, "matrix"):
                eff.matrix = matrix_presets[matrix_name]
        return matrix_name
    return None