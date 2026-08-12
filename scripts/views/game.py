import random

import arcade
from pyglet.graphics import Batch

from ..bomb import Bomb
from ..player import Player
from ..player import Direction

WIDTH = 816
HEIGHT = 600

SPEED = 2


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

        # TODO: потом перенести
        self.other_player = Player(
            '././assets/imgs/sprites/oth/elf_m_idle_anim_f0_oth.png',
            x=WIDTH // 4,
            y=HEIGHT // 2,
            scale=1.7,
            nick='None',
            batch=self.batch
        )
        self.other_player.is_local = False
        self.other_player.set_mode('idle')
        self.all_sprites.append(self.other_player)

        # TODO: а это оставить
        self.bomb = Bomb(
            scale=1.9
        )
        self.all_sprites.append(self.bomb)

        self.players = [self.local_player]

        self.players_spritelist = arcade.SpriteList()
        self.players_spritelist.append(self.local_player)
        self.players_spritelist.append(self.other_player)

        self.give_bomb_init()

    def on_draw(self) -> bool | None:
        self.clear()

        self.scene.draw()
        self.all_sprites.draw()
        self.local_player.footsteps_particles.draw()

        self.batch.draw()

    def on_update(self, delta_time: float) -> bool | None:
        self.physical_engine.update()

        self.all_sprites.update()

        hit = arcade.check_for_collision_with_list(self.bomb, self.players_spritelist)
        if self.bomb.transfer_timer <= 0:
            for pl in hit:
                if self.bomb.player != pl:
                    self.bomb.player = pl
                    break

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        if symbol == arcade.key.RIGHT:
            self.local_player.change_x = SPEED
            self.local_player.direction = Direction.RIGHT
        if symbol == arcade.key.LEFT:
            self.local_player.change_x = -SPEED
            self.local_player.direction = Direction.LEFT
        if symbol == arcade.key.UP:
            self.local_player.change_y = SPEED
        if symbol == arcade.key.DOWN:
            self.local_player.change_y = -SPEED

    def on_key_release(self, symbol: int, modifiers: int) -> bool | None:
        if symbol in [arcade.key.RIGHT, arcade.key.LEFT]:
            self.local_player.change_x = 0
        if symbol in [arcade.key.UP, arcade.key.DOWN]:
            self.local_player.change_y = 0

    def give_bomb_init(self):
        pl = random.choice(self.players)
        self.bomb.player = pl

    def give_bomb_game(self, pl):
        self.bomb.player = pl
