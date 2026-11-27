from datetime import datetime

from kivy.app import App
from matplotlib.ticker import MaxNLocator

from libs.uix.widgets.stats.base_chart import BaseChart


class MonthlyShowsChart(BaseChart):

    MONTHS = (
        "Jan", "Feb", "Mar", "Apr",
        "May", "Jun", "Jul", "Aug",
        "Sep", "Oct", "Nov", "Dec",
    )

    def __init__(self, **kwargs):
        self.months = list(self.MONTHS)
        self.values = [0] * 12
        super().__init__(**kwargs)

        # The database is created once by Demo3App.build().
        # Reuse that connection; don't open a second SQLite connection.
        self.refresh()

    def refresh(self):
        """Load show counts for the currently selected period."""
        app = App.get_running_app()
        db = getattr(app, "db", None)

        if db is None:
            self.months = list(self.MONTHS)
            self.values = [0] * 12
            super().refresh()
            return

        period_type = self.period.get("type", "year")

        if period_type == "year":
            year = int(self.period.get("year", datetime.now().year))
            start = f"{year:04d}-01"
            end = f"{year:04d}-12"
            month_keys = [
                f"{year:04d}-{month:02d}"
                for month in range(1, 13)
            ]

        elif period_type == "range":
            try:
                start_date = datetime.strptime(
                    self.period["start"], "%Y-%m-%d"
                ).date()
                end_date = datetime.strptime(
                    self.period["end"], "%Y-%m-%d"
                ).date()
            except (KeyError, TypeError, ValueError):
                self.months = list(self.MONTHS)
                self.values = [0] * 12
                super().refresh()
                return

            if start_date > end_date:
                self.months = list(self.MONTHS)
                self.values = [0] * 12
                super().refresh()
                return

            start = start_date.strftime("%Y-%m")
            end = end_date.strftime("%Y-%m")
            month_keys = []
            year, month = start_date.year, start_date.month
            while (year, month) <= (end_date.year, end_date.month):
                month_keys.append(f"{year:04d}-{month:02d}")
                month += 1
                if month == 13:
                    month = 1
                    year += 1

        else:  # all time
            start = None
            end = None
            month_keys = None

        # Stored show dates are MM/DD/YYYY (see RhinoDatabase).
        # Count distinct show IDs so a show is counted once.
        sql = """
            SELECT
                substr(date, 7, 4) || '-' ||
                printf('%02d', CAST(substr(date, 1, 2) AS INTEGER))
                    AS month_key,
                COUNT(DISTINCT id) AS show_count
            FROM shows
            WHERE
                date IS NOT NULL
                AND date GLOB '[0-1][0-9]/[0-3][0-9]/[1-2][0-9][0-9][0-9]'
                AND COALESCE(cancelled, 0) = 0
        """
        params = []

        if period_type in ("year", "range"):
            sql += """
                AND (
                    substr(date, 7, 4) || '-' ||
                    printf('%02d', CAST(substr(date, 1, 2) AS INTEGER))
                ) BETWEEN ? AND ?
            """
            params.extend((start, end))

        sql += " GROUP BY month_key ORDER BY month_key"

        rows = db.db.execute(sql, params).fetchall()
        counts = {
            row["month_key"]: int(row["show_count"])
            for row in rows
            if row["month_key"]
        }

        if period_type == "year":
            self.months = list(self.MONTHS)
            self.values = [
                counts.get(key, 0) for key in month_keys
            ]
        else:
            self.months = [
                datetime.strptime(key, "%Y-%m").strftime("%b %y")
                for key in (month_keys if month_keys is not None else sorted(counts))
            ]
            keys = month_keys if month_keys is not None else sorted(counts)
            self.values = [counts.get(key, 0) for key in keys]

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

        ax.yaxis.set_major_locator(MaxNLocator(integer=True))

        if any(self.values):
            ax.bar_label(
                bars,
                padding=4,
                color="#FFFFFF",
                fontsize=9,
            )

        ax.tick_params(
            colors="#A0A3B8",
            length=0,
            labelrotation=35 if len(self.months) > 12 else 0,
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

        if not any(self.values):
            ax.text(
                0.5, 0.5, "No shows in this period",
                transform=ax.transAxes,
                ha="center", va="center",
                color="#A0A3B8",
                fontsize=11,
            )


#lol