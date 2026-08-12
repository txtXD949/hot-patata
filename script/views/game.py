import asyncio
import json
import queue
import threading
import traceback

import arcade
from pyglet.graphics import Batch

from main import Window
from ..bomb import Bomb
from ..player import Direction
from ..player import Player

WIDTH = 816
HEIGHT = 600

SPEED = 2

HOST = '26.74.233.2'
# HOST = 'localhost'
PORT = 5555


class Game(arcade.View):
    def __init__(self, win, nick):
        super().__init__()
        self.player_updates = queue.Queue()
        self.bomb_updates = queue.Queue()

        self.player_nick = nick

        self.nicks_texts = []
        self.nicks_batch = Batch()

        self.reader = None
        self.writer = None
        self.loop = None
        self._loop_thread = None

        self.last_bomb_state = None

        self.win: Window = win
        self.player_nick = nick

        self.other_players = {}

        self.background_color = (60, 51, 70)
        self.batch = Batch()

        self.waiting_game = False
        self.waiting_timer = 0.0
        self.waiting_batch = Batch()
        self.waiting_text = arcade.Text(
            text='Watching for free room',
            x=self.width // 2,
            y=self.height // 2,
            font_size=20,
            width=300,
            anchor_x='center',
            font_name='Press Start 2P',
            batch=self.waiting_batch
        )

        self.is_ready = False

        self.room_closed = False

        self.game_started = False

        self.game_over = False
        self.game_over_timer = 5.0
        self._closed = False

        self.give_bomb_sound = arcade.load_sound('././assets/snds/give_bomb.wav')
        self.background_sound = arcade.load_sound('././assets/snds/background_game.wav')
        self.background_player = arcade.play_sound(self.background_sound, volume=0.4, loop=True)

        self.setup()
        self.setup_connection()

    def setup_connection(self):
        self.loop = asyncio.new_event_loop()
        self._loop_thread = threading.Thread(target=self._run_loop, daemon=True)
        self._loop_thread.start()

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self.connect_listen())
        except Exception as e:
            print(f"Loop error: {e}")
        finally:
            self.loop.close()

    async def connect_listen(self):
        try:
            self.reader, self.writer = await asyncio.open_connection(HOST, PORT)
            print('Successfully connected')

            nick_msg = {
                'type': 'nick',
                'nick': self.player_nick
            }
            self.writer.write((json.dumps(nick_msg) + '\n').encode())
            await self.writer.drain()

            while True:
                if self._closed:
                    return

                try:
                    data = await self.reader.readline()
                    if data:
                        cmd = data.decode().strip()
                        cmd = json.loads(cmd)

                        cmd_type = cmd.get('type')

                        if cmd_type == 'waiting':
                            self.waiting_game = True
                            continue

                        if cmd_type == 'player_disconnected':
                            self.room_closed = True

                        if cmd_type == 'room_closed':
                            self.room_closed = True

                        if cmd_type == 'init':
                            self.local_player.player_id = cmd['id']
                            self.local_player.nick = self.player_nick
                            for sock_id, player_data in cmd['players'].items():
                                if player_data['id'] == self.local_player.player_id:
                                    self.local_player.center_x = player_data['x']
                                    self.local_player.center_y = player_data['y']
                                    break
                            self.waiting_game = False

                        if cmd_type == 'state':
                            bomb_data = cmd.get('bomb')
                            if bomb_data:
                                self.bomb_updates.put(bomb_data)

                            game_over = cmd.get('game_over', False)
                            if game_over and not self.game_over:
                                self.game_over = True
                                self.game_over_timer = 3.0

                        if cmd_type in ('init', 'state'):
                            self.game_started = cmd.get('game_started', False)
                            for sock_id, player_data in cmd['players'].items():
                                player_id = player_data['id']
                                if player_id != self.local_player.player_id:
                                    self.player_updates.put({
                                        'action': 'add_or_update',
                                        'player_id': player_id,
                                        'x': player_data['x'],
                                        'y': player_data['y'],
                                        'direction': player_data['direction'],
                                        'nick': player_data.get('nick', f'Player {player_id}')
                                    })

                            curr_ids = {data['id'] for data in cmd['players'].values()}
                            for pid in list(self.other_players.keys()):
                                if pid not in curr_ids and pid != self.local_player.player_id:
                                    self.player_updates.put({
                                        'action': 'remove',
                                        'player_id': pid
                                    })

                except asyncio.TimeoutError:
                    continue
                except ConnectionResetError:
                    print('Server disconnected')
                    break
                except json.JSONDecodeError:
                    print('Invalid JSON')
                except Exception as e:
                    print(f'Receive error: {e}')
                    break

        except ConnectionRefusedError:
            print('Failed to connect to server. Is server running?')
        except Exception as e:
            print(f'Connection failed: {e}')
            traceback.print_exc()
        finally:
            self._closed = True
            if self.writer and not self.writer.is_closing():
                try:
                    self.writer.close()
                    await self.writer.wait_closed()
                except Exception:
                    pass
            if self.loop and self.loop.is_running():
                self.loop.stop()

    def _safe_drain(self):
        if self.writer and not self.writer.is_closing():
            try:
                asyncio.create_task(self.writer.drain())
            except Exception as e:
                print(f'Drain error: {e}')

    def sync_bomb(self, bomb_data):
        player_id = bomb_data.get('player_id')

        if player_id is None:
            return

        player = None
        if self.local_player.player_id == player_id:
            player = self.local_player
        else:
            for p in self.other_players.values():
                if p.player_id == player_id:
                    player = p
                    break

        if player:
            self.bomb._player = player
        else:
            return

        self.bomb.exp_timer = bomb_data.get('exp_timer', 0)

        if bomb_data.get('is_explosion', False) and not self.bomb.is_explosion:
            self.bomb.is_explosion = True

    def setup(self):
        # карта
        self.tilemap = arcade.load_tilemap('././assets/maps/dungeon.tmx', scaling=1.0)

        self.scene = arcade.Scene.from_tilemap(self.tilemap)

        # игрок
        self.players_spritelist = arcade.SpriteList()

        self.local_player = Player(
            '././assets/imgs/sprites/loc/elf_m_idle_anim_f0_loc.png',
            x=WIDTH // 2,
            y=HEIGHT // 2,
            scale=1.7,
            nick=self.player_nick,
            batch=self.batch
        )
        self.local_player.game = self
        self.players_spritelist.append(self.local_player)

        # физ.движок
        self.physical_engine = arcade.PhysicsEngineSimple(
            self.local_player,
            self.scene['collisions']
        )
        self.bomb_spritelist = arcade.SpriteList()
        self.bomb = Bomb(
            scale=1.9
        )
        self.bomb_spritelist.append(self.bomb)

    def on_draw(self) -> bool | None:
        if self.waiting_game:
            self.clear((60, 51, 70))
            self.waiting_batch.draw()
            return

        self.clear()

        self.scene.draw()
        self.players_spritelist.draw()

        for player in self.players_spritelist:
            if hasattr(player, 'footsteps_particles'):
                player.footsteps_particles.draw()

        self.bomb_spritelist.draw()
        self.bomb.explosion_particles.draw()

        self.nicks_batch.draw()

        if not self.is_ready:
            self.ready_batch = Batch()
            text = arcade.Text(
                text='Press R to ready',
                x=self.center_x,
                y=self.center_y,
                color=(255, 255, 255),
                font_size=20,
                anchor_x='center',
                anchor_y='center',
                font_name='Press Start 2P',
                batch=self.ready_batch
            )
            self.ready_batch.draw()
        self.batch.draw()

    def on_update(self, dt: float) -> bool | None:
        if self._closed:
            return

        if self.waiting_game:
            self.waiting_text.batch = self.waiting_batch
            self.update_waiting_screen(dt)
            return
        else:
            self.waiting_text.batch = None

        if self.room_closed:
            self.close_game()
            return

        while not self.player_updates.empty():
            update = self.player_updates.get()
            if update['action'] == 'add_or_update':
                self.update_other_players(
                    update['player_id'],
                    update['x'],
                    update['y'],
                    update['direction'],
                    update.get('nick', 'Player')
                )
            elif update['action'] == 'remove':
                self.remove_other_player(update['player_id'])

        while not self.bomb_updates.empty():
            bomb_data = self.bomb_updates.get()
            self.sync_bomb(bomb_data)

        self.nicks_batch = Batch()

        if self.local_player and self.local_player.nick:
            text = arcade.Text(
                text=self.local_player.nick,
                x=self.local_player.center_x,
                y=self.local_player.center_y + 30,
                color=(0, 255, 0),
                font_size=10,
                anchor_x='center',
                font_name='Press Start 2P',
                batch=self.nicks_batch
            )
            self.nicks_texts.append(text)

        for player in self.other_players.values():
            if player.nick:
                text = arcade.Text(
                    text=player.nick,
                    x=player.center_x,
                    y=player.center_y + 30,
                    color=(255, 255, 0),
                    font_size=10,
                    anchor_x='center',
                    font_name='Press Start 2P',
                    batch=self.nicks_batch
                )
                self.nicks_texts.append(text)

        if self.writer and not self.writer.is_closing():
            try:
                msg = {
                    'type': 'move',
                    'x': self.local_player.center_x,
                    'y': self.local_player.center_y,
                    'direction': self.local_player.direction.value
                }
                msg = json.dumps(msg) + '\n'
                self.writer.write(msg.encode())

                if self.bomb.player is not None and hasattr(self.bomb.player, 'player_id'):
                    cur_bomb_state = (self.bomb.player.player_id if self.bomb.player else None, self.bomb.is_explosion)
                    if cur_bomb_state != self.last_bomb_state:
                        self.last_bomb_state = cur_bomb_state
                        msg = {
                            'type': 'bomb_state',
                            'player_id': self.bomb.player.player_id,
                            'is_explosion': self.bomb.is_explosion
                        }
                        msg = json.dumps(msg) + '\n'
                        self.writer.write(msg.encode())

                if self.loop:
                    self.loop.call_soon_threadsafe(self._safe_drain)
            except Exception:
                pass

        self.physical_engine.update()

        self.players_spritelist.update()
        self.bomb_spritelist.update()

        hit = arcade.check_for_collision_with_list(self.bomb, self.players_spritelist)

        if self.bomb.transfer_timer <= 0:
            for pl in hit:
                if self.bomb.player != pl and self.bomb.last_player != pl:
                    self.bomb.player = pl
                    arcade.play_sound(self.give_bomb_sound, volume=0.5)
                    break

        if self.bomb.is_explosion:
            self.explode_bomb()

        if self.game_over:
            self.over_game(dt)
            return

    def update_other_players(self, player_id, x, y, d, nick='Player'):
        from ..player import Direction
        if self.local_player.player_id is None:
            return

        if player_id == self.local_player.player_id:
            return

        if player_id not in self.other_players:
            player = Player(
                '././assets/imgs/sprites/oth/elf_m_idle_anim_f0_oth.png',
                x=x,
                y=y,
                scale=1.7,
                nick=nick
            )
            player.game = self
            player.is_local = False
            player.set_mode('idle')
            player.player_id = player_id
            player.nick = nick

            self.other_players[player_id] = player
            self.players_spritelist.append(player)
        else:
            player = self.other_players[player_id]
            player.target_x = x
            player.target_y = y
            player.direction = (Direction.RIGHT, Direction.LEFT)[d]

    def remove_other_player(self, player_id):
        if player_id == self.local_player.player_id:
            return

        if player_id in self.other_players:
            self.other_players[player_id].remove_from_sprite_lists()
            del self.other_players[player_id]

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        if self.game_over:
            return

        if symbol == arcade.key.R:
            self.is_ready = True
            if self.writer and not self.writer.is_closing():
                msg = {
                    'type': 'ready'
                }
                msg = json.dumps(msg) + '\n'
                self.writer.write(msg.encode())
                if self.loop: self.loop.call_soon_threadsafe(self._safe_drain)

        if not self.game_started:
            return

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
        if self.game_over:
            return

        if symbol in [arcade.key.RIGHT, arcade.key.LEFT]:
            self.local_player.change_x = 0
        if symbol in [arcade.key.UP, arcade.key.DOWN]:
            self.local_player.change_y = 0

    def explode_bomb(self):
        if self.bomb.expl in self.players_spritelist:
            return
        self.bomb.explode()
        self.players_spritelist.append(self.bomb.expl)
        self.game_over = True

    def over_game(self, dt):
        self.game_over_timer -= dt

        if self.game_over_timer <= 0:
            self.open_over_view()

    def open_over_view(self):
        self._closed = True

        if self.writer and not self.writer.is_closing():
            try:
                self.writer.close()
            except Exception:
                pass

        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(self.loop.stop)

        is_win = not self.local_player == self.bomb.player

        from .overscreen import OverScreen
        over_screen = OverScreen(is_win, self.win)
        over_screen.game_background_sound = self.background_player
        self.win.show_view(over_screen)

    def update_waiting_screen(self, dt):
        if self.waiting_timer < 0.6:
            self.waiting_text.text = 'Watching for free room'
        elif self.waiting_timer < 0.8:
            self.waiting_text.text = 'Watching for free room.'
        elif self.waiting_timer < 1.0:
            self.waiting_text.text = 'Watching for free room..'
        elif self.waiting_timer < 1.2:
            self.waiting_text.text = 'Watching for free room...'

        if self.waiting_timer >= 1.2:
            self.waiting_timer = 0.0

        self.waiting_timer += dt

    def close_game(self):
        self._closed = True
        self.background_player.pause()

        if self.writer and not self.writer.is_closing():
            try:
                self.writer.close()
            except Exception:
                pass

        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(self.loop.stop)

        self.players_spritelist.clear()
        self.bomb_spritelist.clear()

        from .entrymenu import EntryMenu
        entry_menu = EntryMenu(self.win)
        self.win.show_view(entry_menu)
