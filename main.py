import arcade

from script.views.screensaver import Screensaver

WIDTH = 816
HEIGHT = 600
TITLE = 'Hot Patata'


class Window(arcade.Window):
    def __init__(self, w, h, t):
        super().__init__(width=w, height=h, title=t)

        self.center_window()

def main():
    win = Window(WIDTH, HEIGHT, TITLE)

    arcade.load_font('assets/fonts/PressStart2P-Regular.ttf')

    screensaver = Screensaver(win)
    win.show_view(screensaver)

    arcade.run()


if __name__ == '__main__':
    main()
