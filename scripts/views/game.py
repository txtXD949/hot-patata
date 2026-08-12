import arcade
from pyglet.graphics import Batch

WIDTH = 816
HEIGHT = 600

SPEED = 2


class Player(arcade.Sprite):
    def __init__(self, path_of_texture, x, y, scale=1.0, nick=None, batch=None):
        super().__init__(
            path_or_texture=path_of_texture,
            center_x=x,
            center_y=y,
            scale=scale
        )
        self.is_local = ...

        self.nick = str(nick)
        self.nick_text = arcade.Text(
            text=self.nick,
            x=self.center_x,
            y=self.center_y + 20,
            color=arcade.color.WHITE,
            font_size=16,
            anchor_x='center',
            anchor_y='center',
            batch=batch
        )

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.center_x += self.change_x
        self.center_y += self.change_y

        self.nick_text.x = self.center_x
        self.nick_text.y = self.center_y + 20

class Game(arcade.View):
    def __init__(self, win, nick):
        super().__init__()

        self.win = win
        self.player_nick = nick

        self.background_color = (60, 51, 70)

        self.batch = Batch()

        self.setup()

    def setup(self):
        # карта
        self.tilemap = arcade.load_tilemap('././assets/maps/dungeon.tmx', scaling=1.0)

        self.scene = arcade.Scene.from_tilemap(self.tilemap)

        # игрок
        self.all_sprites = arcade.SpriteList()

        self.local_player = Player(
            '././assets/imgs/sprites/loc/elf_m_idle_anim_f0_loc.png',
            x=WIDTH // 2,
            y=HEIGHT // 2,
            scale=1.7,
            nick=self.player_nick,
            batch=self.batch
        )
        self.all_sprites.append(self.local_player)

        # физ.движок
        self.physical_engine = arcade.PhysicsEngineSimple(
            self.local_player,
            self.scene['collisions']
        )

    def on_draw(self) -> bool | None:
        self.clear()

        self.scene.draw()
        self.all_sprites.draw()

        self.batch.draw()

    def on_update(self, delta_time: float) -> bool | None:
        self.physical_engine.update()

        self.all_sprites.update()

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        if symbol == arcade.key.RIGHT:
            self.local_player.change_x = SPEED
        if symbol == arcade.key.LEFT:
            self.local_player.change_x = -SPEED
        if symbol == arcade.key.UP:
            self.local_player.change_y = SPEED
        if symbol == arcade.key.DOWN:
            self.local_player.change_y = -SPEED

    def on_key_release(self, symbol: int, modifiers: int) -> bool | None:
        if symbol in [arcade.key.RIGHT, arcade.key.LEFT]:
            self.local_player.change_x = 0
        if symbol in [arcade.key.UP, arcade.key.DOWN]:
            self.local_player.change_y = 0

