import tkinter as tk
from tkinter import ttk
from ui.theme import BG, WHITE, INK, MUTED, BLUE, PALE, GREEN, ORANGE, RED, BORDER
from storage.storage_manager import save_settings, load_history
from utils.validators import validate_city


class PersonalPagesMixin:
    def render_favorites(self):
            page = self.pages["favorites"]
            self.clear_page(page)
            favorites = self.settings.get("favorites", [])
            intro = tk.Frame(page, bg=BG)
            intro.pack(fill="x", pady=(5, 22))
            self.label(intro, "常去的城市，随时切换。", 11, MUTED).pack(side="left", pady=(8, 0))
            self.action_button(intro, "＋  收藏当前城市", self.add_favorite).pack(side="right")
            tk.Frame(page, bg=BORDER, height=1).pack(fill="x")
            if not favorites:
                empty = tk.Frame(page, bg=BG, padx=26, pady=44)
                empty.pack(anchor="w")
                self.label(empty, "还没有收藏地点", 16, INK, True).pack(anchor="w")
                self.label(empty, "先查询一个城市，再把它加入常用地点。", 10, MUTED).pack(anchor="w", pady=(7, 15))
                self.action_button(empty, "收藏当前城市", self.add_favorite).pack(anchor="w")
                return
            for index, city in enumerate(favorites):
                row = tk.Frame(page, bg=BG, padx=6, pady=15, cursor="hand2")
                row.pack(fill="x")
                marker = tk.Canvas(row, width=38, height=38, bg=BG, highlightthickness=0)
                marker.pack(side="left", padx=(0, 15))
                marker.create_oval(1, 1, 37, 37, fill="#EEF4FC", outline="")
                marker.create_text(19, 19, text=f"{index + 1:02d}", fill="#5B6B80", font=("Segoe UI", 9, "bold"))
                details = tk.Frame(row, bg=BG, cursor="hand2")
                details.pack(side="left", fill="x", expand=True)
                self.label(details, city, 15, INK, True, bg=BG).pack(anchor="w")
                is_current = self.report and self.report.get("location", {}).get("name", "").casefold() == city.casefold()
                self.label(details, "正在查看" if is_current else "收藏地点 · 点击查看天气", 9, BLUE if is_current else MUTED, bg=BG).pack(anchor="w", pady=(4, 0))
                view = tk.Button(row, text=self.tr("查看天气  →"), command=lambda selected=city: self.use_favorite(selected), bg=BG, fg=BLUE, activebackground=BG, activeforeground="#005FCC", relief="flat", bd=0, padx=10, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold"))
                view.pack(side="right", padx=(10, 4))
                remove = tk.Button(row, text=self.tr("移除"), command=lambda selected=city: self.remove_favorite(selected), bg=BG, fg=MUTED, activebackground=BG, activeforeground=RED, relief="flat", bd=0, padx=8, cursor="hand2", font=("Microsoft YaHei UI", 9))
                remove.pack(side="right")
                for widget in (row, marker, details):
                    widget.bind("<Button-1>", lambda event, selected=city: self.use_favorite(selected))
                tk.Frame(page, bg="#EDF0F4", height=1).pack(fill="x", padx=58)

    def add_favorite(self):
            city = self.city_var.get().strip()
            if not city:
                self.set_status("请先输入城市名称。", True)
                return
            favorites = self.settings.get("favorites", [])
            if city.lower() in [item.lower() for item in favorites]:
                self.set_status("该城市已经收藏。")
                return
            favorites.append(city)
            self.settings["favorites"] = favorites
            save_settings(self.settings)
            self.render_favorites()
            self.set_status(("Saved " if self.language == "en" else "已收藏 ") + city)

    def remove_favorite(self, city=None):
            if city is None:
                self.set_status("请先选择要删除的城市。", True)
                return
            self.settings["favorites"] = [item for item in self.settings.get("favorites", []) if item.casefold() != city.casefold()]
            save_settings(self.settings)
            self.render_favorites()
            self.set_status(("Removed " if self.language == "en" else "已删除 ") + city)

    def use_favorite(self, city=None):
            if city is None:
                self.set_status("请先选择一个城市。", True)
                return
            self.city_var.set(city)
            self.show_page("overview")
            self.refresh_weather()

    def render_history(self):
            page = self.pages["history"]
            self.clear_page(page)
            history = load_history(100)
            header = tk.Frame(page, bg=BG, pady=5)
            header.pack(fill="x", pady=(5, 17))
            self.label(header, "最近查询", 15, INK, True).pack(side="left")
            self.label(header, (f"{len(history)} records" if self.language == "en" else f"{len(history)} 条"), 9, MUTED).pack(side="right", pady=(4, 0))
            tk.Frame(page, bg=BORDER, height=1).pack(fill="x")
            if not history:
                self.label(page, "查询过的城市和天气会显示在这里。", 10, MUTED).pack(anchor="w", pady=24)
                return
            for index, record in enumerate(history):
                row = tk.Frame(page, bg=BG, pady=10)
                row.pack(fill="x")
                queried = str(record.get("queried_at", ""))
                try:
                    from datetime import datetime
                    queried_dt = datetime.fromisoformat(queried.replace("Z", "+00:00"))
                    clock_label = queried_dt.strftime("%H:%M")
                    date_label = queried_dt.strftime("%m/%d")
                except (TypeError, ValueError):
                    date_part, _, time_part = queried.replace("T", " ").partition(" ")
                    clock_label = time_part[:5] if len(time_part) >= 5 else "--:--"
                    date_label = date_part[-5:].replace("-", "/") if date_part else "--/--"
                time_block = tk.Frame(row, bg=BG, width=78, height=42)
                time_block.pack(side="left", padx=(4, 18))
                time_block.pack_propagate(False)
                self.label(time_block, clock_label, 13, INK, True, bg=BG).pack(anchor="w")
                self.label(time_block, date_label, 9, MUTED, bg=BG).pack(anchor="w", pady=(3, 0))
                location = tk.Frame(row, bg=BG)
                location.pack(side="left", fill="x", expand=True)
                city = str(record.get("city", "未知地点"))
                country = str(record.get("country", ""))
                self.label(location, city + ("  /  " + country if country else ""), 12, INK, True, bg=BG).pack(anchor="w")
                self.label(location, self.tr(str(record.get("condition", "天气记录"))), 9, MUTED, bg=BG).pack(anchor="w", pady=(3, 0))
                self.label(row, self.value(record.get("temperature"), "°", 1), 16, INK, True, bg=BG).pack(side="right", padx=(12, 0))
                open_button = tk.Button(row, text=self.tr("查看  →"), command=lambda selected=city: self.use_favorite(selected), bg=BG, fg=BLUE, activebackground=BG, activeforeground=BLUE, relief="flat", bd=0, padx=12, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold"))
                open_button.pack(side="right", padx=(0, 15))
                tk.Frame(page, bg="#EDF0F4", height=1).pack(fill="x", padx=18)

    def render_settings(self):
            page = self.pages["settings"]
            self.clear_page(page)
            intro = tk.Frame(page, bg=BG, pady=5)
            intro.pack(fill="x", pady=(5, 18))
            self.label(intro, "设置天气应用的常用地点与定位方式。", 10, MUTED).pack(anchor="w")
            self.label(page, "常用地点", 10, BLUE, True).pack(anchor="w", pady=(5, 9))
            tk.Frame(page, bg=BORDER, height=1).pack(fill="x")
            city_row = tk.Frame(page, bg=BG, pady=18)
            city_row.pack(fill="x")
            city_info = tk.Frame(city_row, bg=BG)
            city_info.pack(side="left", fill="x", expand=True)
            self.label(city_info, "默认城市", 12, INK, True, bg=BG).pack(anchor="w")
            self.label(city_info, "自动定位不可用时，用这个城市加载天气。", 9, MUTED, bg=BG).pack(anchor="w", pady=(4, 0))
            city = self.settings.get("default_city", "Cyberjaya")
            valid, city = validate_city(city)
            self.default_city_var = tk.StringVar(value=city if valid else "Cyberjaya")
            editor = tk.Frame(city_row, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            editor.pack(side="right")
            entry = tk.Entry(editor, textvariable=self.default_city_var, width=20, relief="flat", bg=WHITE, fg=INK, insertbackground=INK, font=("Microsoft YaHei UI", 10))
            entry.pack(side="left", padx=11, ipady=8)
            self.action_button(editor, "保存", self.save_preferences).pack(side="left", padx=4, pady=4)

            tk.Frame(page, bg=BORDER, height=1).pack(fill="x")
            self.label(page, "位置与隐私", 10, BLUE, True).pack(anchor="w", pady=(18, 9))
            location_row = tk.Frame(page, bg=BG, pady=13)
            location_row.pack(fill="x")
            location_info = tk.Frame(location_row, bg=BG)
            location_info.pack(side="left", fill="x", expand=True)
            self.label(location_info, "自动识别当前位置", 12, INK, True, bg=BG).pack(anchor="w")
            self.label(location_info, "通过公网 IP 估算城市级位置；不读取 GPS，结果可能受网络出口影响。", 9, MUTED, bg=BG).pack(anchor="w", pady=(4, 0))
            self.action_button(location_row, "重新定位", self.locate_current, secondary=True).pack(side="right")

            tk.Frame(page, bg=BORDER, height=1).pack(fill="x", pady=(4, 0))
            self.label(page, "数据与说明", 10, BLUE, True).pack(anchor="w", pady=(18, 9))
            self.label(page, "天气数据由 Open-Meteo 提供。", 9, MUTED).pack(anchor="w", pady=3)
            self.label(page, "天气风险与穿衣建议由本地规则生成，仅供日常参考，不属于官方预警。", 9, MUTED, wraplength=850, justify="left").pack(anchor="w", pady=3)

    def save_preferences(self):
            valid, city = validate_city(self.default_city_var.get())
            if not valid:
                self.set_status(city, True)
                return
            self.settings["default_city"] = city
            save_settings(self.settings)
            self.city_var.set(city)
            self.set_status("偏好设置已保存。")

