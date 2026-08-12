import enum
import math
import random

import arcade

SPEED = 2


class FootParticle(arcade.SpriteSolidColor):
    def __init__(self, x, y):
        width = random.randint(2, 4)
        height = random.randint(2, 4)

        color = (150, 138, 163, 100)

        super().__init__(width, height, color)

        self.color = color

        self.center_x = x
        self.center_y = y

        self.change_x = random.uniform(-0.1, 0.1)
        self.change_y = random.uniform(-0.1, 0.1)

        self.change_angle = random.uniform(-20, 20)

        self.alpha = 180
        self.lifetime = random.uniform(0.2, 0.4)
        self.time_alive = 0

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.center_x += self.change_x
        self.center_y += self.change_y

        self.angle += self.change_angle * dt

        self.change_x *= 0.9
        self.change_y *= 0.9
        self.change_angle *= 0.95

        self.alpha = max(0, self.alpha - 3)
        self.scale_x *= 0.98
        self.scale_y *= 0.98

        self.color = (150, 138, 163, int(self.alpha))

        self.time_alive += dt
        if self.time_alive >= self.lifetime or self.alpha <= 10:
            self.remove_from_sprite_lists()


class Direction(enum.Enum):
    RIGHT = 0
    LEFT = 1


class Player(arcade.Sprite):
    LOCAL_TEXTURES_IDLE = [
        [arcade.load_texture(f'./assets/imgs/sprites/loc/elf_m_idle_anim_f{i}_loc.png') for i in range(3)],
        [arcade.load_texture(f'./assets/imgs/sprites/loc/elf_m_idle_anim_f{i}_loc.png').flip_horizontally() for i in
         range(3)]
    ]
    LOCAL_TEXTURES_RUN = [
        [arcade.load_texture(f'./assets/imgs/sprites/loc/elf_m_run_anim_f{i}_loc.png') for i in range(3)],
        [arcade.load_texture(f'./assets/imgs/sprites/loc/elf_m_run_anim_f{i}_loc.png').flip_horizontally() for i in
         range(3)]
    ]
    OTHER_TEXTURES_IDLE = [
        [arcade.load_texture(f'./assets/imgs/sprites/oth/elf_m_idle_anim_f{i}_oth.png') for i in range(3)],
        [arcade.load_texture(f'./assets/imgs/sprites/oth/elf_m_idle_anim_f{i}_oth.png').flip_horizontally() for i in
         range(3)]
    ]
    OTHER_TEXTURES_RUN = [
        [arcade.load_texture(f'./assets/imgs/sprites/oth/elf_m_run_anim_f{i}_oth.png') for i in range(3)],
        [arcade.load_texture(f'./assets/imgs/sprites/oth/elf_m_run_anim_f{i}_oth.png').flip_horizontally() for i in
         range(3)]
    ]

    def __init__(self, path_of_texture, x, y, scale=1.0, nick=None, batch=None):
        super().__init__(
            path_or_texture=path_of_texture,
            center_x=x,
            center_y=y,
            scale=scale
        )
        self.is_local = True
        self.player_id = None

        self.nick = nick

        self.textures = []
        self.anim_i = 0
        self.anim_timer = 0.0
        self.anim_mode = self.set_mode('idle')

        self.direction = Direction.RIGHT

        self.target_x = x
        self.target_y = y
        self.interpolation_speed = 0.3

        self.footsteps_particles = arcade.SpriteList()
        self.last_step_particle_time = 0
        self.step_particle_interval = 0.15

        self.game = None

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.update_animation()

        if not self.is_local:
            old_x = self.center_x
            old_y = self.center_y

            self.center_x += (self.target_x - self.center_x) * 0.3
            self.center_y += (self.target_y - self.center_y) * 0.3

            dist = math.sqrt((self.center_x - old_x) ** 2 + (self.center_y - old_y) ** 2)
            if dist > 0.5:
                self.set_mode('run')
                self.last_step_particle_time += dt
                if self.last_step_particle_time >= self.step_particle_interval:
                    self.create_footstep_particle()
                    self.last_step_particle_time = 0
            else:
                self.set_mode('idle')

            self.footsteps_particles.update()
            return

        if self.game.game_over:
            self.change_x = self.change_y = 0
            self.set_mode('idle')
            return

        moving_vec_len = math.sqrt(self.change_x ** 2 + self.change_y ** 2)
        if not moving_vec_len:
            moving_vec_len = 1

        self.center_x += (self.change_x / moving_vec_len) * SPEED * dt * 60
        self.center_y += (self.change_y / moving_vec_len) * SPEED * dt * 60

        if self.change_x == 0 and self.change_y == 0:
            self.set_mode('idle')
        else:
            self.set_mode('run')

        is_moving = self.change_x != 0 or self.change_y != 0
        if is_moving:
            self.last_step_particle_time += dt
            if self.last_step_particle_time >= self.step_particle_interval:
                self.create_footstep_particle()
                self.last_step_particle_time = 0

        self.footsteps_particles.update()

    def update_animation(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        if 0 <= self.anim_timer < 0.3:
            self.anim_i = 0
        if 0.3 <= self.anim_timer < 0.6:
            self.anim_i = 1
        elif 0.6 <= self.anim_timer:
            self.anim_i = 2

        self.texture = self.textures[self.direction.value][self.anim_i]
        self.anim_timer += dt

        if self.anim_timer >= 0.9:
            self.anim_timer = 0

    def set_mode(self, mode):
        self.anim_mode = mode

        if self.is_local:
            if self.anim_mode == 'idle':
                self.textures = self.LOCAL_TEXTURES_IDLE
            elif self.anim_mode == 'run':
                self.textures = self.LOCAL_TEXTURES_RUN
        else:
            if self.anim_mode == 'idle':
                self.textures = self.OTHER_TEXTURES_IDLE
            elif self.anim_mode == 'run':
                self.textures = self.OTHER_TEXTURES_RUN

    def create_footstep_particle(self):
        x = self.center_x + random.uniform(-5, 5)
        y = self.bottom - 1
        for _ in range(random.randint(1, 2)):
            p = FootParticle(x, y)
            self.footsteps_particles.append(p)
