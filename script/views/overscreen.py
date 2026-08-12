import arcade
from pyglet.graphics import Batch

from main import Window


class OverScreen(arcade.View):
    def __init__(self, is_win, win):
        super().__init__()

        self.game_background_sound = None

        self.background_color = arcade.color.BLACK

        self.win: Window = win
        self.mode = ('LOST! :(', 'WIN! :)')[is_win]

        self.setup()

    def setup(self):
        self.batch = Batch()

        self.text1 = arcade.Text(
            text=f'You {self.mode}',
            x=self.center_x,
            y=self.center_y,
            font_size=32,
            anchor_x='center',
            anchor_y='bottom',
            batch=self.batch,
            font_name='Press Start 2P'
        )

        self.text2 = arcade.Text(
            text=f'Press any key to return to the menu',
            x=self.center_x,
            y=self.center_y,
            font_size=16,
            anchor_x='center',
            anchor_y='top',
            batch=self.batch,
            font_name='Press Start 2P'
        )

    def on_draw(self) -> bool | None:
        self.clear()

        self.batch.draw()

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        self.game_background_sound.pause()
        from .entrymenu import EntryMenu
        menu = EntryMenu(self.win)
        self.win.show_view(menu)

    def on_hide_view(self):
        if hasattr(self, 'game_background_sound') and self.game_background_sound:
            self.game_background_sound.pause()
