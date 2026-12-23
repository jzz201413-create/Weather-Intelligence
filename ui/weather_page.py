import tkinter as tk
from tkinter import ttk
from ui.theme import BG, WHITE, INK, MUTED, BLUE, PALE, GREEN, ORANGE, RED, BORDER
from analysis.rainfall_analyzer import analyze_rainfall, umbrella_advice
from analysis.temperature_analyzer import analyze_temperature
from analysis.outfit_advisor import generate_advice
from analysis.weather_alert import generate_alerts
from ui.charts import create_forecast_chart


class WeatherPageMixin:
    def render_overview(self):
            page = self.pages["overview"]
            self.clear_page(page)
            if self.report is None:
                return
            current = self.report["current"]
            location = self.report["location"]
            place = tk.Frame(page, bg=BG)
            place.pack(fill="x", padx=0, pady=(6, 12))
            pin = tk.Canvas(place, width=18, height=22, bg=BG, highlightthickness=0)
            pin.pack(side="left", padx=(2, 10))
            pin.create_oval(3, 1, 15, 13, outline="#667085", width=2)
            pin.create_oval(7, 5, 11, 9, fill="#667085", outline="#667085")
            pin.create_polygon(4, 10, 9, 21, 14, 10, fill="#667085", outline="#667085")
            self.label(place, location.get("name", "") + "  /  " + location.get("country", ""), 19, INK, True).pack(side="left")
            self.label(place, self.tr("当地时间  ") + current.get("time", "—").replace("T", " "), 9, MUTED).pack(side="left", padx=(17, 0), pady=(6, 0))

            climate = tk.Frame(page, bg=BG)
            climate.pack(fill="x", pady=(0, 22))
            condition_block = tk.Frame(climate, bg=BG)
            condition_block.pack(side="left", fill="y", expand=True)
            icon = tk.Canvas(condition_block, width=76, height=76, bg=BG, highlightthickness=0)
            icon.pack(side="left", padx=(8, 16))
            self.draw_weather_icon(icon, current.get("weather_code"))
            self.label(condition_block, self.value(current.get("temperature"), "°", 1), 54, INK, True).pack(side="left", padx=(0, 18))
            descriptor = tk.Frame(condition_block, bg=BG)
            descriptor.pack(side="left", pady=(15, 0))
            self.label(descriptor, current.get("condition", "未知天气"), 17, INK, True).pack(anchor="w")
            self.label(descriptor, self.tr("体感温度  ") + self.value(current.get("feels_like"), "°", 1), 10, MUTED).pack(anchor="w", pady=(7, 0))

            metrics = tk.Frame(climate, bg=BG)
            metrics.pack(side="right", fill="y", expand=True)
            metric_data = [("湿度", self.value(current.get("humidity"), "%"), "相对湿度"), ("风速", self.value(current.get("wind_speed"), " km/h", 1), "近地面风速"), ("降雨概率", self.value(current.get("rain_probability"), "%"), "当前小时预报"), ("降水量", self.value(current.get("precipitation"), " mm", 1), "当前时段")]
            for index, item in enumerate(metric_data):
                box = tk.Frame(metrics, bg=BG, padx=15, pady=4)
                box.grid(row=0, column=index, sticky="nsew")
                metrics.columnconfigure(index, weight=1)
                if index > 0:
                    tk.Frame(box, bg=BORDER, width=1).pack(side="left", fill="y", padx=(0, 14))
                detail = tk.Frame(box, bg=BG)
                detail.pack(side="left", fill="y")
                self.label(detail, item[0], 9, MUTED).pack(anchor="w")
                self.label(detail, item[1], 18, INK, True).pack(anchor="w", pady=(7, 2))
                self.label(detail, item[2], 8, MUTED).pack(anchor="w")

            chart_card = tk.Frame(page, bg=WHITE, padx=0, pady=0)
            chart_card.pack(fill="x", padx=0, pady=(0, 15))
            self.label(chart_card, "未来 24 小时气温", 13, INK, True).pack(anchor="w", pady=(0, 7))
            chart = create_forecast_chart(chart_card, self.report["hourly"], self.language)
            chart.configure(height=240, bg=WHITE)
            chart.pack(fill="x")

            lower = tk.Frame(page, bg=BG)
            lower.pack(fill="both", expand=True)
            analysis = tk.Frame(lower, bg=WHITE, padx=0, pady=2)
            analysis.pack(side="left", fill="both", expand=True, padx=(0, 24))
            tk.Frame(lower, bg=BORDER, width=1).pack(side="left", fill="y", padx=(0, 24), pady=3)
            self.label(analysis, "天气分析", 14, INK, True).pack(anchor="w")
            self.label(analysis, "基于当前观测与未来预报", 8, MUTED).pack(anchor="w", pady=(3, 0))
            rain = current.get("rain_probability")
            risk = analyze_rainfall(rain)
            tk.Frame(analysis, bg=BORDER, height=1).pack(fill="x", pady=(13, 10))
            self.label(analysis, self.tr("降雨风险") + "  ·  " + self.tr(risk), 10, BLUE, True).pack(anchor="w", pady=(0, 6))
            self.label(analysis, umbrella_advice(rain), 9, MUTED, wraplength=440, justify="left").pack(anchor="w")
            self.label(analysis, analyze_temperature(current.get("temperature"), current.get("feels_like")), 9, MUTED, wraplength=440, justify="left").pack(anchor="w", pady=(8, 5))
            alerts = generate_alerts(current, self.report["daily"])
            for alert in alerts:
                self.label(analysis, "·  " + self.tr(alert), 9, ORANGE, wraplength=440, justify="left").pack(anchor="w", pady=3)
            if not alerts:
                self.label(analysis, "暂无特别天气提醒", 9, GREEN).pack(anchor="w", pady=(7, 0))

            advice = generate_advice(current, risk)
            outfit = tk.Frame(lower, bg=WHITE, padx=0, pady=2)
            outfit.pack(side="left", fill="both", expand=True, padx=(0, 0))
            self.label(outfit, "智能出行建议", 13, INK, True).pack(anchor="w")
            tk.Frame(outfit, bg=BORDER, height=1).pack(fill="x", pady=(13, 10))
            self.label(outfit, "穿着建议", 9, MUTED).pack(anchor="w")
            self.label(outfit, self.tr(advice["clothing"]), 13, INK, True, wraplength=440, justify="left").pack(anchor="w", pady=(4, 10))
            umbrella = "建议携带雨伞" if advice["umbrella"] else "通常无需携带雨伞"
            self.label(outfit, umbrella, 10, BLUE, True).pack(anchor="w", pady=(0, 7))
            for note in advice["notes"]:
                self.label(outfit, self.tr(note), 9, MUTED, wraplength=440, justify="left").pack(anchor="w", pady=3)

    def draw_weather_icon(self, canvas, code):
            canvas.delete("all")
            try:
                code = int(code)
            except (TypeError, ValueError):
                code = 3
            if code == 0:
                canvas.create_oval(24, 24, 52, 52, fill="#FFB612", outline="")
                for angle in range(0, 360, 45):
                    import math
                    radians = math.radians(angle)
                    x1, y1 = 38 + math.cos(radians) * 22, 38 + math.sin(radians) * 22
                    x2, y2 = 38 + math.cos(radians) * 29, 38 + math.sin(radians) * 29
                    canvas.create_line(x1, y1, x2, y2, fill="#FFB612", width=3, capstyle="round")
            else:
                canvas.create_oval(14, 30, 44, 56, fill="#DCEAFF", outline=BLUE, width=1.5)
                canvas.create_oval(28, 21, 59, 56, fill="#EAF2FF", outline=BLUE, width=1.5)
                canvas.create_oval(40, 32, 66, 56, fill="#DCEAFF", outline=BLUE, width=1.5)
                canvas.create_line(22, 55, 58, 55, fill=BLUE, width=1.5)
                if code >= 51:
                    for x in (27, 40, 53):
                        canvas.create_line(x, 61, x-3, 70, fill=BLUE, width=2, capstyle="round")
            requested_width = int(canvas.cget("width"))
            if requested_width < 76:
                canvas.scale("all", 0, 0, requested_width / 76, requested_width / 76)

    def weather_code_from_condition(self, condition):
            from config.constants import WEATHER_CODES
            for code, name in WEATHER_CODES.items():
                if name == condition:
                    return code
            return -1

