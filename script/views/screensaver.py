import arcade
from pyglet.graphics import Batch

from ..bomb import Explosion


class Bomb(arcade.Sprite):
    def __init__(self):
        super().__init__()

        self.texture = arcade.load_texture('././assets/imgs/sprites/bomb_f2.png')
        self.scale = 5.0

        self.exploded = False


class Screensaver(arcade.View):
    def __init__(self, win):
        super().__init__()

        self.win = win
        self.exp_timer = 0.0

        self.explode_sound = arcade.load_sound('././assets/snds/explode.wav')

        self.setup()

    def setup(self):
        self.batch = Batch()

        self.text = arcade.Text(
            text='H o t  P a t a t a',
            x=self.center_x,
            y=self.center_y,
            font_size=32,
            anchor_x='center',
            anchor_y='center',
            batch=self.batch,
            font_name='Press Start 2P'
        )

        self.all_sprites = arcade.SpriteList()

        self.bomb1 = Bomb()
        self.bomb1.center_x = 132.0
        self.bomb1.center_y = 310.0

        self.bomb2 = Bomb()
        self.bomb2.center_x = 426.0
        self.bomb2.center_y = 310.0

        self.bomb3 = Bomb()
        self.bomb3.center_x = 595.0
        self.bomb3.center_y = 310.0

        self.bomb4 = Bomb()
        self.bomb4.center_x = 763.0
        self.bomb4.center_y = 310.0

        self.all_sprites.append(self.bomb1)
        self.all_sprites.append(self.bomb2)
        self.all_sprites.append(self.bomb3)
        self.all_sprites.append(self.bomb4)

    def on_update(self, dt: float) -> bool | None:
        # self.open_game()
        self.all_sprites.update()

        t = self.exp_timer
        if 1 < t <= 2 and not self.bomb1.exploded:
            self.explode_bomb(self.bomb1)
            self.bomb1.exploded = True
        elif 2 < t <= 3 and not self.bomb2.exploded:
            self.explode_bomb(self.bomb2)
            self.bomb2.exploded = True
        elif 3 < t <= 4 and not self.bomb3.exploded:
            self.explode_bomb(self.bomb3)
            self.bomb3.exploded = True
        elif 4 < t <= 5 and not self.bomb4.exploded:
            self.explode_bomb(self.bomb4)
            self.bomb4.exploded = True

        if t >= 8:
            self.open_game()

        self.exp_timer += dt

    def on_draw(self) -> bool | None:
        self.clear()

        self.batch.draw()

        self.all_sprites.draw()

    def open_game(self):
        from .entrymenu import EntryMenu
        menu = EntryMenu(self.win)
        self.win.show_view(menu)

    def explode_bomb(self, bomb: Bomb):
        exp = Explosion()
        exp.start_explode = True
        exp.scale = 5.0
        exp.center_x = bomb.center_x
        exp.center_y = bomb.center_y

        bomb.visible = False
        self.all_sprites.append(exp)

        arcade.play_sound(self.explode_sound)
