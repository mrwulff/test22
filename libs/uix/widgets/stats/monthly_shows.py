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
        self.group_payroll = True
        super().__init__(**kwargs)
        # Reuse the database connection created by Demo3App.build().
        self.refresh()

    def set_group_payroll(self, grouped):
        self.group_payroll = bool(grouped)
        self.refresh()

    def refresh(self):
        """Combine historical payroll work with future scheduled shows."""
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
            month_keys = [f"{year:04d}-{month:02d}" for month in range(1, 13)]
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

            month_keys = []
            year, month = start_date.year, start_date.month
            while (year, month) <= (end_date.year, end_date.month):
                month_keys.append(f"{year:04d}-{month:02d}")
                month += 1
                if month == 13:
                    month = 1
                    year += 1
        else:
            month_keys = None

        # Payroll time_in is stored as MM/DD/YYYY ... . Convert it to an
        # ISO date for reliable comparisons and month grouping.
        payroll_date = (
            "substr(time_in, 7, 4) || '-' || "
            "substr(time_in, 1, 2) || '-' || "
            "substr(time_in, 4, 2)"
        )
        payroll_month = (
            "substr(time_in, 7, 4) || '-' || "
            "substr(time_in, 1, 2)"
        )

        if self.group_payroll:
            payroll_count = (
                "COUNT(DISTINCT " + payroll_date +
                " || '|' || COALESCE(job_number, ''))"
            )
        else:
            payroll_count = "COUNT(id)"

        sql = f"""
            SELECT month_key, SUM(item_count) AS show_count
            FROM (
                SELECT
                    {payroll_month} AS month_key,
                    {payroll_count} AS item_count
                FROM payroll_items
                WHERE time_in IS NOT NULL
                    AND date({payroll_date}) < date('now', 'localtime')
                GROUP BY month_key

                UNION ALL

                SELECT
                    substr(date, 7, 4) || '-' ||
                    printf('%02d', CAST(substr(date, 1, 2) AS INTEGER))
                        AS month_key,
                    COUNT(DISTINCT id) AS item_count
                FROM shows
                WHERE date IS NOT NULL
                    AND date(
                        substr(date, 7, 4) || '-' ||
                        substr(date, 1, 2) || '-' ||
                        substr(date, 4, 2)
                    ) >= date('now', 'localtime')
                    AND COALESCE(cancelled, 0) = 0
                GROUP BY month_key
            )
            WHERE month_key IS NOT NULL
            GROUP BY month_key
            ORDER BY month_key
        """

        rows = db.db.execute(sql).fetchall()
        counts = {
            row["month_key"]: int(row["show_count"] or 0)
            for row in rows
            if row["month_key"]
        }

        keys = month_keys if month_keys is not None else sorted(counts)

        if period_type == "year":
            self.months = list(self.MONTHS)
        else:
            self.months = [
                datetime.strptime(key, "%Y-%m").strftime("%b %y")
                for key in keys
            ]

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
        ax.set_ylabel("Shows", color="#A0A3B8")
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
        ax.grid(axis="y", color="#343747", linewidth=0.8, zorder=0)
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
