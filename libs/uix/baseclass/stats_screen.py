from datetime import datetime
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty


class StatsScreen(Screen):

    filter_mode = StringProperty("year")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_pre_enter(self, *args):
        self.filter_mode = "year"

        current_year = str(datetime.now().year)
        self.ids.year_spinner.text = current_year

        self.apply_filter()

    def set_filter_mode(self, mode):
        self.filter_mode = mode
        self.apply_filter()

    def set_group_payroll(self, grouped):
        if hasattr(self, "ids") and "monthly_chart" in self.ids:
            self.ids.monthly_chart.set_group_payroll(grouped)

    def apply_filter(self):

        if not hasattr(self, "ids") or "monthly_chart" not in self.ids:
            return

        if self.filter_mode == "year":
            period = {
                "type": "year",
                "year": int(self.ids.year_spinner.text),
            }

        elif self.filter_mode == "all":
            period = {"type": "all"}

        elif self.filter_mode == "custom":
            start = self.ids.start_date.text.strip()
            end = self.ids.end_date.text.strip()

            try:
                start_date = datetime.strptime(start, "%Y-%m-%d").date()
                end_date = datetime.strptime(end, "%Y-%m-%d").date()

                if start_date > end_date:
                    print("[STATS] Start date must be before end date")
                    return

            except ValueError:
                print("[STATS] Enter dates as YYYY-MM-DD")
                return

            period = {
                "type": "range",
                "start": start,
                "end": end,
            }

        else:
            return

        self.ids.monthly_chart.set_period(period)
