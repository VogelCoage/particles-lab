class Target:
    """ Blanco (dummy enemy) al que las partículas pueden impactar.
    tiene hitbox circular, hp y estado alive.
    - pos: (x, y) centro del target en coordenadas de pantalla.
    - radius: radio del hitbox.
    - hp: vida actual; se reduce con cada impacto.
    - hit_flash: segundos restantes de 'parpadeo' tras impacto (feedback visual).
    """

    def __init__(self, pos, radius: float = 40.0, hp: int = 10):
        self.pos = pos
        self.radius = radius
        self.hp = hp
        self.max_hp = hp
        self.alive = True
        self.hit_flash = 0.0

    def hit(self, damage: int = 1) -> None:
        """ Aplica daño al target. Activa flash; si hp <= 0, muere. """
        self.hp -= damage
        self.hit_flash = 0.15
        if self.hp <= 0:
            self.alive = False

    def revive(self, hp: int | None = None) -> None:
        """ Reinicia el target (usado por la tecla R o al terminar la partida). """
        self.hp = hp if hp is not None else self.max_hp
        self.alive = True
        self.hit_flash = 0.0