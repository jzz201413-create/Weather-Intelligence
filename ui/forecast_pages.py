import tkinter as tk
from tkinter import ttk
from ui.theme import BG, WHITE, INK, MUTED, BLUE, PALE, GREEN, ORANGE, RED, BORDER
from analysis.daily_guide import build_daily_guide
from ui.charts import create_forecast_chart


class ForecastPagesMixin:
    def render_hourly(self):
            page = self.pages["hourly"]
            self.clear_page(page)
            hourly = self.report["hourly"]
            temperatures = [item.get("temperature") for item in hourly if item.get("temperature") is not None]
            rain_hours = sum(1 for item in hourly if (item.get("rain_probability") or 0) >= 40)
            summary = tk.Frame(page, bg=BG)
            summary.pack(fill="x", pady=(2, 14))
            self.label(summary, "未来 24 小时", 18, INK, True).pack(side="left")
            if temperatures:
                low, high = min(temperatures), max(temperatures)
                self.label(summary, f"{low:.0f}° – {high:.0f}°", 13, INK, True).pack(side="right", padx=(18, 0))
                rain_summary = f"{rain_hours} periods with elevated rain chance" if self.language == "en" else f"{rain_hours} 个时段降雨概率较高"
                self.label(summary, rain_summary, 9, MUTED).pack(side="right", pady=(4, 0))
            chart_card = tk.Frame(page, bg=WHITE, padx=0, pady=0)
            chart_card.pack(fill="x", padx=0, pady=(0, 12))
            self.label(chart_card, "气温变化", 11, MUTED, True).pack(anchor="w", pady=(0, 5))
            chart = create_forecast_chart(chart_card, hourly, self.language)
            chart.configure(height=200, width=900, bg=WHITE)
            chart.pack(fill="x")
            tk.Frame(page, bg=BORDER, height=1).pack(fill="x", pady=(0, 8))
            timeline = tk.Frame(page, bg=BG)
            timeline.pack(fill="both", expand=True)
            canvas = tk.Canvas(timeline, bg=BG, highlightthickness=0)
            scrollbar = ttk.Scrollbar(timeline, orient="vertical", command=canvas.yview)
            rows = tk.Frame(canvas, bg=BG)
            rows.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=rows, anchor="nw", tags="rows")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.bind("<Configure>", lambda event: canvas.itemconfigure("rows", width=event.width))
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            for index, item in enumerate(hourly):
                row = tk.Frame(rows, bg=BG, pady=7)
                row.pack(fill="x")
                time = str(item.get("time", "")).replace("T", " ")
                self.label(row, time[-5:] if len(time) >= 5 else time, 10, INK if index == 0 else MUTED, index == 0, bg=BG, width=7).pack(side="left", anchor="w")
                icon = tk.Canvas(row, width=28, height=28, bg=BG, highlightthickness=0)
                icon.pack(side="left", padx=(12, 8))
                self.draw_weather_icon(icon, self.weather_code_from_condition(item.get("condition", "")))
                self.label(row, item.get("condition", "—"), 10, INK, bg=BG, width=12, anchor="w").pack(side="left")
                self.label(row, self.value(item.get("temperature"), "°", 1), 12, INK, True, bg=BG).pack(side="left", padx=(14, 18))
                self.label(row, self.tr("降雨") + " " + self.value(item.get("rain_probability"), "%"), 9, BLUE if (item.get("rain_probability") or 0) >= 40 else MUTED, bg=BG).pack(side="left")
                self.label(row, self.tr("风") + " " + self.value(item.get("wind_speed"), " km/h", 1), 9, MUTED, bg=BG).pack(side="right", padx=12)
                tk.Frame(rows, bg="#EDF0F4", height=1).pack(fill="x", padx=5)

    def render_daily(self):
            page = self.pages["daily"]
            self.clear_page(page)
            forecast = self.report["daily"]
            if not forecast:
                return
            today = forecast[0]
            hero = tk.Frame(page, bg="#F4F8FE", padx=22, pady=18)
            hero.pack(fill="x", pady=(3, 17))
            top = tk.Frame(hero, bg="#F4F8FE")
            top.pack(fill="x")
            self.label(top, "今天", 12, BLUE, True, bg="#F4F8FE").pack(side="left")
            self.label(top, today.get("date", ""), 10, MUTED, bg="#F4F8FE").pack(side="left", padx=10)
            icon = tk.Canvas(hero, width=48, height=48, bg="#F4F8FE", highlightthickness=0)
            icon.pack(side="left", pady=(8, 0))
            self.draw_weather_icon(icon, self.weather_code_from_condition(today.get("condition", "")))
            self.label(hero, today.get("condition", "—"), 16, INK, True, bg="#F4F8FE").pack(side="left", padx=(12, 0), pady=(7, 0))
            temps = tk.Frame(hero, bg="#F4F8FE")
            temps.pack(side="right", pady=(8, 0))
            self.label(temps, self.value(today.get("max"), "°", 1), 24, INK, True, bg="#F4F8FE").pack(side="left")
            self.label(temps, " /  " + self.value(today.get("min"), "°", 1), 14, MUTED, bg="#F4F8FE").pack(side="left", pady=(7, 0))
            self.label(hero, self.tr("降雨概率") + "  " + self.value(today.get("rain_probability"), "%"), 9, BLUE, bg="#F4F8FE").pack(anchor="w", padx=(60, 0), pady=(4, 0))
            self.label(page, "接下来 6 天", 12, INK, True).pack(anchor="w", pady=(0, 4))
            for item in forecast[1:]:
                row = tk.Frame(page, bg=BG, pady=8)
                row.pack(fill="x")
                self.label(row, item.get("date", ""), 10, INK, True, bg=BG, width=13, anchor="w").pack(side="left")
                icon = tk.Canvas(row, width=28, height=28, bg=BG, highlightthickness=0)
                icon.pack(side="left", padx=(2, 10))
                self.draw_weather_icon(icon, self.weather_code_from_condition(item.get("condition", "")))
                self.label(row, item.get("condition", "—"), 10, MUTED, bg=BG).pack(side="left", fill="x", expand=True, anchor="w")
                self.label(row, self.tr("降雨") + " " + self.value(item.get("rain_probability"), "%"), 9, BLUE, bg=BG).pack(side="right", padx=(10, 22))
                self.label(row, self.value(item.get("max"), "°", 1) + "  /  " + self.value(item.get("min"), "°", 1), 11, INK, True, bg=BG).pack(side="right")
                tk.Frame(page, bg="#EDF0F4", height=1).pack(fill="x", padx=2)

    def render_insights(self):
            page = self.pages["insights"]
            self.clear_page(page)
            current = self.report["current"]
            daily = self.report["daily"]
            guide = build_daily_guide(self.report)
            metrics = tk.Frame(page, bg=BG, pady=4)
            metrics.pack(fill="x", pady=(0, 14))
            high = daily[0].get("max") if daily else None
            low = daily[0].get("min") if daily else None
            temp_range = self.value(high, "°C", 1) + "  /  " + self.value(low, "°C", 1)
            values = [("今日温度", temp_range), ("降雨概率", self.value(daily[0].get("rain_probability") if daily else None, "%")), ("气压", self.value(guide["pressure"], " hPa", 0))]
            for index, item in enumerate(values):
                box = tk.Frame(metrics, bg=BG, padx=18, pady=4)
                box.grid(row=0, column=index, sticky="nsew")
                metrics.columnconfigure(index, weight=1)
                if index:
                    tk.Frame(box, bg=BORDER, width=1).pack(side="left", fill="y", padx=(0, 16))
                detail = tk.Frame(box, bg=BG)
                detail.pack(side="left", fill="y")
                self.label(detail, item[0], 9, MUTED).pack(anchor="w")
                self.label(detail, item[1], 19, INK, True).pack(anchor="w", pady=(6, 0))

            hero = tk.Frame(page, bg="#EEF5FF", padx=24, pady=20)
            hero.pack(fill="x", pady=(0, 17))
            headline = tk.Frame(hero, bg="#EEF5FF")
            headline.pack(fill="x")
            icon = tk.Canvas(headline, width=58, height=58, bg="#EEF5FF", highlightthickness=0)
            icon.pack(side="left", padx=(0, 15))
            self.draw_weather_icon(icon, current.get("weather_code"))
            title_block = tk.Frame(headline, bg="#EEF5FF")
            title_block.pack(side="left", fill="x", expand=True)
            self.label(title_block, "今天怎么出门", 11, BLUE, True, bg="#EEF5FF").pack(anchor="w")
            self.label(title_block, guide["clothing"], 16, INK, True, bg="#EEF5FF", wraplength=860, justify="left").pack(anchor="w", pady=(5, 0))
            gear = "  ·  ".join(self.tr(item) for item in guide["gear"])
            tk.Frame(hero, bg="#D8E5F7", height=1).pack(fill="x", pady=(15, 11))
            self.label(hero, "随身带  " + gear, 10, INK, bg="#EEF5FF", wraplength=920, justify="left").pack(anchor="w")

            details = tk.Frame(page, bg=BG)
            details.pack(fill="x", pady=(0, 13))
            places = tk.Frame(details, bg=BG)
            places.pack(side="left", fill="both", expand=True, padx=(2, 25))
            notes = tk.Frame(details, bg=BG)
            notes.pack(side="left", fill="both", expand=True, padx=(25, 2))
            tk.Frame(details, bg=BORDER, width=1).place(relx=0.5, rely=0.05, relheight=0.9)
            self.label(places, "适合去", 10, BLUE, True).pack(anchor="w")
            self.label(places, "  ·  ".join(self.tr(item) for item in guide["activities"]), 11, INK, wraplength=410, justify="left").pack(anchor="w", pady=(6, 0))
            self.label(notes, "出门留意", 10, BLUE, True).pack(anchor="w")
            self.label(notes, "  ·  ".join(self.tr(item) for item in guide["precautions"]), 11, INK, wraplength=410, justify="left").pack(anchor="w", pady=(6, 0))

            mood = tk.Frame(page, bg=BG, highlightbackground=BORDER, highlightthickness=1, padx=15, pady=11)
            mood.pack(fill="x", pady=(8, 0))
            mood_line = tk.Frame(mood, bg=BG)
            mood_line.pack(fill="x")
            self.label(mood_line, "天气心情", 9, BLUE, True, bg=BG).pack(side="left")
            self.label(mood_line, guide["mood_tag"], 9, MUTED, bg=BG).pack(side="left", padx=(10, 0))
            self.label(mood, self.tr(guide["mood"]) + "  ·  " + self.tr("心情提示仅作轻松陪伴。"), 9, INK, bg=BG, wraplength=920, justify="left").pack(anchor="w", pady=(5, 0))

