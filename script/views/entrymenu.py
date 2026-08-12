import re

import arcade
from PIL import Image
from arcade.gui import UIManager, UIAnchorLayout, UIBoxLayout, UILabel, UITextureButton, UIInputText, UIOnClickEvent


class CustomInputField(UIInputText):
    def __init__(self, width=100, height=10, font_size=1, text_color=arcade.color.WHITE, caret_color=arcade.color.WHITE,
                 multiline=False):
        super().__init__(
            width=width,
            height=height,
            font_size=font_size,
            text_color=text_color,
            caret_color=caret_color,
            multiline=multiline,
            font_name='Press Start 2P'
        )

        self.click_sound = arcade.load_sound('././assets/snds/click.wav')

        self.max_len = 10
        self.min_len = 4

        self.valid_text = False

    def on_event(self, event):
        super().on_event(event)

        if self.min_len <= len(self.text) <= self.max_len and re.fullmatch(r'[A-Za-z0-9_]+', self.text):
            self.text = self.text
            self.caret.position = len(self.text)
            self.valid_text = True
        else:
            self.valid_text = False

    def on_click(self, event: UIOnClickEvent):
        self.click_sound.play(volume=0.3)


class EntryMenu(arcade.View):
    def __init__(self, win):
        super().__init__()

        self.click_sound = arcade.load_sound('././assets/snds/click.wav')

        background_sound = arcade.load_sound('././assets/snds/background_menu.wav')
        self.background_player = arcade.play_sound(background_sound, volume=0.4, loop=True)

        self.is_name = False

        self.win: arcade.Window = win

        self.ui_manager = UIManager()
        self.ui_manager.enable()

        self.anchor_layout = UIAnchorLayout()
        self.box_layout_top = UIBoxLayout(vertical=True, space_between=20)
        self.box_layout_center = UIBoxLayout(vertical=True, space_between=20)

        self.background_color = (60, 51, 70)

        self.setup()

    def setup(self):
        self.label1 = UILabel(
            text='Welcome',
            font_size=26,
            width=300,
            align='center',
            font_name='Press Start 2P'
        )
        self.box_layout_top.add(self.label1)

        self.label2 = UILabel(
            text='Enter the name',
            font_size=20,
            width=300,
            align='center',
            font_name='Press Start 2P'
        )
        self.box_layout_top.add(self.label2)

        self.input_text = CustomInputField(
            width=300,
            height=40,
            font_size=15,
            text_color=arcade.color.WHITE,
            caret_color=arcade.color.WHITE,
            multiline=False
        )
        self.box_layout_center.add(self.input_text)

        self.button_enter = self.crete_textured_btn('Enter')
        self.button_enter.on_click = self.open_game

        self.box_layout_center.add(self.button_enter)

        self.anchor_layout.add(
            child=self.box_layout_top,
            anchor_x='center',
            anchor_y='top'
        )

        self.anchor_layout.add(
            child=self.box_layout_center,
            anchor_x='center',
            anchor_y='center'
        )

        self.ui_manager.add(self.anchor_layout)

    @staticmethod
    def crete_textured_btn(text):
        texture_normal = arcade.Texture(Image.new('RGBA', (200, 50), (182, 114, 86)))
        texture_hover = arcade.Texture(Image.new('RGBA', (200, 50), (255, 183, 118)))
        texture_pressed = arcade.Texture(Image.new('RGBA', (200, 50), (255, 201, 118)))

        style = {
            'normal': UITextureButton.UIStyle(
                font_name=('Press Start 2P',),
                font_size=14,
                font_color=arcade.color.WHITE
            ),
            'hover': UITextureButton.UIStyle(
                font_name=('Press Start 2P',),
                font_size=15,
                font_color=arcade.color.LIGHT_GRAY
            ),
            'disabled': UITextureButton.UIStyle(
                font_name=('Press Start 2P',),
                font_size=14,
                font_color=arcade.color.GRAY
            ),
            'press': UITextureButton.UIStyle(
                font_name=('Press Start 2P',),
                font_size=15,
                font_color=arcade.color.WHITE
            )
        }

        btn = UITextureButton(
            text=text,
            texture=texture_normal,
            texture_normal=texture_normal,
            texture_hover=texture_hover,
            texture_pressed=texture_pressed,
            width=250,
            height=45,
            style=style
        )
        btn.disabled = True
        return btn

    def on_draw(self) -> bool | None:
        self.clear()

        self.ui_manager.draw()

    def on_update(self, dt: float) -> bool | None:
        self.ui_manager.on_update(dt)

        if self.input_text.valid_text:
            self.button_enter.disabled = False
        else:
            self.button_enter.disabled = True

    def on_hide_view(self):
        if hasattr(self, 'background_player') and self.background_player:
            self.background_player.pause()

    def open_game(self, event):
        self.ui_manager.disable()

        self.click_sound.play(volume=0.5)
        self.background_player.pause()

        from .game import Game
        cm = Game(self.win, self.input_text.text)
        self.win.show_view(cm)
