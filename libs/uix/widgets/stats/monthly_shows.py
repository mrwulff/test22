
from libs.uix.widgets.stats.base_chart import BaseChart
from matplotlib.ticker import MaxNLocator


class MonthlyShowsChart(BaseChart):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Temporary demo data.
        # This chart will eventually load its own database results.
        self.months = [
            "Jan", "Feb", "Mar", "Apr",
            "May", "Jun", "Jul", "Aug",
            "Sep", "Oct", "Nov", "Dec",
        ]

        self.values = [
            8, 12, 10, 15, 11, 14,
            18, 13, 16, 20, 12, 17,
        ]

    def refresh(self):
        # TODO: Load this chart's data for self.period.
        super().refresh()

    def draw_chart(self, ax):

        bars = ax.bar(
            self.months,
            self.values,
            color="#8582D6",
            width=0.62,
            edgecolor="none",
            zorder=3,
        )

        ax.set_title(
            "Shows Per Month",
            color="#FFFFFF",
            fontsize=15,
            fontweight="bold",
            loc="left",
            pad=18,
        )

        ax.set_ylabel(
            "Shows",
            color="#A0A3B8",
        )

        ax.yaxis.set_major_locator(
            MaxNLocator(integer=True)
        )

        ax.bar_label(
            bars,
            padding=4,
            color="#FFFFFF",
            fontsize=9,
        )

        ax.tick_params(
            colors="#A0A3B8",
            length=0,
        )

        ax.grid(
            axis="y",
            color="#343747",
            linewidth=0.8,
            zorder=0,
        )

        ax.grid(axis="x", visible=False)

        for spine in ax.spines.values():
            spine.set_visible(False)
