import math
import random

import arcade

from script.player import Player


class Explosion(arcade.Sprite):
    def __init__(self):
        super().__init__(scale=2.0)

        self.textures = [arcade.load_texture(f'./assets/imgs/sprites/exlosion/l0_sprite_{i}.png') for i in range(1, 11)]
        self.texture = self.textures[0]

        self.start_explode = False
        self.exp_timer = 0.0

    def update_animation(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        if not self.start_explode:
            return

        if self.exp_timer <= 0.2:
            self.texture = self.textures[0]
        elif self.exp_timer <= 0.4:
            self.texture = self.textures[1]
        elif self.exp_timer <= 0.6:
            self.texture = self.textures[2]
        elif self.exp_timer <= 0.8:
            self.texture = self.textures[3]
        elif self.exp_timer <= 1.0:
            self.texture = self.textures[4]
        elif self.exp_timer <= 1.2:
            self.texture = self.textures[5]
        elif self.exp_timer <= 1.4:
            self.texture = self.textures[6]
        elif self.exp_timer <= 1.6:
            self.texture = self.textures[7]
        elif self.exp_timer <= 1.8:
            self.texture = self.textures[8]
        elif self.exp_timer <= 2.0:
            self.texture = self.textures[9]

        if self.exp_timer > 2.0:
            self.alpha = 0

        self.exp_timer += dt

    def update(self, delta_time: float = 1 / 60, *args, **kwargs) -> None:
        self.update_animation()


class ExplodeParticles(arcade.SpriteSolidColor):
    def __init__(self, x, y):
        width = random.randint(6, 12)
        height = random.randint(6, 12)

        color = (128, 0, 28, 100)

        super().__init__(width, height, color)

        self.color = color

        self.center_x = x
        self.center_y = y

        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.0, 4.0)

        self.change_x = speed * math.cos(angle)
        self.change_y = speed * math.sin(angle)

        self.change_angle = random.uniform(-20, 20)

        self.alpha = 255
        self.lifetime = random.uniform(2.0, 4.4)
        self.time_alive = 0

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.center_x += self.change_x
        self.center_y += self.change_y

        self.angle += self.change_angle * dt

        self.change_x *= 0.96
        self.change_y *= 0.96
        self.change_angle *= 0.98

        self.alpha = max(0, self.alpha - random.randint(3, 8))
        self.scale_x *= 0.99
        self.scale_y *= 0.99

        self.time_alive += dt
        if self.time_alive >= self.lifetime or self.alpha <= 10:
            self.remove_from_sprite_lists()


class Bomb(arcade.Sprite):
    def __init__(self, player=None, scale=1.0):
        super().__init__(scale=scale)
        self.texture = arcade.load_texture('./assets/imgs/sprites/bomb_f2.png')

        self._player: Player = player

        self.expl = Explosion()
        self.expl.visible = False

        self.is_explosion = False
        self.exploded = False

        self.anim_timer = 0.0
        self.transfer_timer = 0.0
        self.last_player = None

        self.exp_timer = 10 ** 10

        self.explosion_particles = arcade.SpriteList()
        self.last_exp_particle_time = 0
        self.exp_particle_interval = 0.15

        self.explode_blood = arcade.load_sound('././assets/snds/explode_blood.wav')
        self.explode_sound = arcade.load_sound('././assets/snds/explode.wav')

    @property
    def player(self):
        return self._player

    @player.setter
    def player(self, v):
        self._player = v
        self.transfer_timer = 1.5
        self.last_player = v

    def stop_timer(self):
        if self.is_explosion:
            self.exp_timer = 1.0

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.stop_timer()

        self.explosion_particles.update()

        if self.transfer_timer > 0:
            self.transfer_timer -= dt

        if self.last_player is not None and self.transfer_timer <= 0.5:
            self.last_player = None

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

    def explode(self):
        self.alpha = 0
        self.player.alpha = 0

        self.expl.visible = True
        self.expl.start_explode = True
        self.expl.center_x = self.center_x
        self.expl.center_y = self.center_y

        self.create_explode_particles()

        if not self.exploded:
            self.explode_sound.play(volume=0.8)
            self.explode_blood.play(volume=0.9)
            self.exploded = True

    def create_explode_particles(self):
        x = self.center_x
        y = self.center_y
        for _ in range(random.randint(350, 400)):
            p = ExplodeParticles(x, y)
            self.explosion_particles.append(p)
