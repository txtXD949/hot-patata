import arcade


class Bomb(arcade.Sprite):
    def __init__(self, player=None, scale=1.0):
        super().__init__(scale=scale)
        self.texture = arcade.load_texture('./assets/imgs/sprites/bomb_f2.png')

        self._player = player

        self.anim_timer = 0.0
        self.transfer_timer = 0.0

    @property
    def player(self):
        return self._player

    @player.setter
    def player(self, v):
        self._player = v
        self.transfer_timer = 1.0

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        if self.transfer_timer > 0:
            self.transfer_timer -= dt

        if self.player:
            tar_x = self.player.center_x
            tar_y = self.player.center_y - 15

            self.center_x = tar_x
            self.center_y = tar_y

            if self.player.change_x != 0 or self.player.change_y != 0:
                if 0 <= self.anim_timer < 1:
                    self.center_y = tar_y + 0
                elif 1 <= self.anim_timer < 2:
                    self.center_y = tar_y + 3
                elif 2 <= self.anim_timer < 3:
                    self.center_y = tar_y + 0
                elif 3 <= self.anim_timer < 4:
                    self.center_y = tar_y - 3
                if self.anim_timer >= 4:
                    self.anim_timer = 0

                self.anim_timer += dt
        else:
            self.anim_timer = 0