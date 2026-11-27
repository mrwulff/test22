
from kivy.uix.image import Image
from kivy.graphics.texture import Texture
from kivy.clock import Clock

from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
import logging
logging.getLogger("matplotlib").setLevel(logging.WARNING)

class BaseChart(Image):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.period = {"type": "year"}
        self.selected_item = None

        self.bind(size=self.redraw)

    def set_period(self, period):
        self.period = period
        self.refresh()

    def refresh(self):
        """Override in individual charts to load their own data."""
        Clock.schedule_once(self.redraw, 0)

    def draw_chart(self, ax):
        """Override this in individual charts."""
        raise NotImplementedError

    def redraw(self, *args):

        if self.width <= 0 or self.height <= 0:
            return

        figure = Figure(
            figsize=(7, 3.2),
            dpi=120,
            facecolor="#171923",
        )

        ax = figure.add_subplot(111)
        ax.set_facecolor("#171923")

        self.draw_chart(ax)

        figure.tight_layout(pad=2)

        canvas = FigureCanvasAgg(figure)
        canvas.draw()

        width, height = canvas.get_width_height()

        texture = Texture.create(
            size=(width, height),
            colorfmt="rgba",
        )

        texture.blit_buffer(
            bytes(canvas.buffer_rgba()),
            colorfmt="rgba",
            bufferfmt="ubyte",
        )

        texture.flip_vertical()
        self.texture = texture

        figure.clear()
