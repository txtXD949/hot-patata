import math
import random

import arcade
import enum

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

        self.textures = []
        self.anim_i = 0
        self.anim_timer = 0.0
        self.anim_mode = self.set_mode('idle')

        self.direction = Direction.RIGHT

        self.nick = str(nick)
        self.nick_text = arcade.Text(
            text=self.nick,
            x=self.center_x,
            y=self.center_y + 20,
            color=arcade.color.WHITE,
            font_size=10,
            anchor_x='center',
            anchor_y='center',
            font_name='Press Start 2P',
            batch=batch
        )

        self.footsteps_particles = arcade.SpriteList()
        self.last_step_particle_time = 0
        self.step_particle_interval = 0.15

        self.game = None

    def update(self, dt: float = 1 / 60, *args, **kwargs) -> None:
        self.update_animation()
        if self.game.game_over:
            self.change_x = self.change_y = 0
            self.set_mode('idle')
            return

        moving_vec_len = math.sqrt(self.change_x ** 2 + self.change_y ** 2)
        if not moving_vec_len:
            moving_vec_len = 1

        self.center_x += (self.change_x / moving_vec_len) * SPEED
        self.center_y += (self.change_y / moving_vec_len) * SPEED

        self.nick_text.x = self.center_x
        self.nick_text.y = self.center_y + 20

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
