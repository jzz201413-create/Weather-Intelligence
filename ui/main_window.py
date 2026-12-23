import tkinter as tk
from tkinter import ttk
import threading
from services.location_service import geocode_city, locate_current_device, LocationError
from services.weather_api import fetch_weather, WeatherAPIError
from services.cache_manager import save_cache, load_cache
from analysis.forecast_processor import build_report
from storage.storage_manager import load_settings, save_settings, append_history
from utils.validators import validate_city



from ui.weather_page import WeatherPageMixin
from ui.forecast_pages import ForecastPagesMixin
from ui.personal_pages import PersonalPagesMixin
from ui.theme import BG, WHITE, INK, MUTED, BLUE, NAVY, PALE, GREEN, ORANGE, RED, BORDER, SIDEBAR_TEXT
from ui.i18n import translate

class WeatherApp(WeatherPageMixin, ForecastPagesMixin, PersonalPagesMixin):
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.language = "en" if self.settings.get("language") == "en" else "zh"
        self.status_message = "准备就绪"
        self.report = None
        self.loading = False
        self.pages = {}
        self.nav_buttons = {}
        self.nav_labels = {}
        self.sidebar_collapsed = False
        self.active_page = None
        self.nav_sections = []
        self.nav_section_labels = []
        self.root.title("Weather Intelligence")
        self.root.geometry("1380x900")
        self.root.minsize(1080, 720)
        self.root.configure(bg=BG)
        self.configure_styles()
        self.build_shell()
        default_city = self.settings.get("default_city", "Cyberjaya")
        valid_default, normalized_default = validate_city(default_city)
        self.city_var.set(normalized_default if valid_default else "Cyberjaya")
        self.show_page("overview")
        self.root.after(350, self.auto_locate)

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=WHITE, foreground=INK, fieldbackground=WHITE, rowheight=40, borderwidth=0, font=("Microsoft YaHei UI", 10))
        style.configure("Treeview.Heading", background="#F4F6F9", foreground="#546174", relief="flat", font=("Microsoft YaHei UI", 9, "bold"), padding=11)
        style.map("Treeview", background=[("selected", "#E8F1FF")], foreground=[("selected", INK)])
        style.configure("Vertical.TScrollbar", background="#E5E9EF", troughcolor=BG, bordercolor=BG, arrowcolor=MUTED)

    def build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=NAVY, width=274)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        brand = tk.Frame(self.sidebar, bg=NAVY)
        brand.pack(fill="x", padx=25, pady=(27, 39))
        mark = tk.Canvas(brand, width=42, height=42, bg=NAVY, highlightthickness=0)
        mark.pack(side="left", padx=(0, 13))
        mark.create_oval(1, 1, 41, 41, fill="#E5F0FF", outline="")
        mark.create_oval(10, 17, 26, 31, fill=BLUE, outline="")
        mark.create_oval(18, 11, 34, 31, fill=BLUE, outline="")
        self.brand_mark = mark
        self.sidebar_brand = brand
        self.brand_label = tk.Label(brand, text="Weather\nIntelligence", bg=NAVY, fg=INK, justify="left", font=("Segoe UI", 13, "bold"))
        self.brand_label.pack(side="left", anchor="center")
        self.sidebar_toggle = tk.Button(brand, text="‹", command=self.toggle_sidebar, bg=NAVY, fg=MUTED, activebackground=PALE, activeforeground=BLUE, relief="flat", bd=0, padx=7, pady=4, cursor="hand2", font=("Segoe UI", 16))
        self.sidebar_toggle.pack(side="right")
        section = tk.Label(self.sidebar, text=self.tr("工作台"), bg=NAVY, fg="#8A94A4", font=("Microsoft YaHei UI", 8, "bold"))
        section.pack(anchor="w", padx=26, pady=(0, 10))
        self.nav_sections.append(section)
        self.nav_section_labels.append("工作台")
        items = [("overview", "home", "天气总览"), ("hourly", "clock", "逐小时预报"), ("daily", "calendar", "七日预报"), ("insights", "chart", "天气洞察")]
        for key, symbol, label in items:
            self.add_nav(key, symbol, label)
        section = tk.Label(self.sidebar, text=self.tr("个人"), bg=NAVY, fg="#8A94A4", font=("Microsoft YaHei UI", 8, "bold"))
        section.pack(anchor="w", padx=26, pady=(27, 10))
        self.nav_sections.append(section)
        self.nav_section_labels.append("个人")
        self.add_nav("favorites", "star", "收藏地点")
        self.add_nav("history", "history", "查询历史")
        self.add_nav("settings", "settings", "偏好设置")
        self.footer = tk.Frame(self.sidebar, bg=NAVY, padx=25, pady=15)
        footer = self.footer
        footer.pack(side="bottom", fill="x")
        self.footer_rule = tk.Frame(footer, bg=BORDER, height=1)
        self.footer_rule.pack(fill="x", pady=(0, 15))
        self.footer_title = tk.Label(footer, text=self.tr("实时天气数据"), bg=NAVY, fg="#738096", font=("Microsoft YaHei UI", 8, "bold"))
        self.footer_title.pack(anchor="w")
        self.footer_source = tk.Label(footer, text=self.tr("由 Open-Meteo 提供"), bg=NAVY, fg=SIDEBAR_TEXT, font=("Microsoft YaHei UI", 9))
        self.footer_source.pack(anchor="w", pady=(5, 0))

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        top = tk.Frame(self.main, bg=BG, padx=32, pady=22)
        top.pack(fill="x")
        self.page_title = tk.Label(top, text=self.tr("天气总览"), bg=BG, fg=INK, font=("Microsoft YaHei UI", 18, "bold"))
        self.page_title.pack(side="left")
        self.status_var = tk.StringVar(value=self.tr(self.status_message))
        self.status_label = tk.Label(top, textvariable=self.status_var, bg=BG, fg=MUTED, font=("Microsoft YaHei UI", 9))
        self.status_label.pack(side="left", padx=(18, 0), pady=(8, 0))
        search = tk.Frame(top, bg=BG)
        search.pack(side="right")
        self.city_var = tk.StringVar()
        search_group = tk.Frame(search, bg="#F3F6FA", padx=4, pady=4)
        search_group.pack(side="left")
        entry_frame = tk.Frame(search_group, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        entry_frame.pack(side="left", padx=(0, 5))
        self.city_entry = tk.Entry(entry_frame, textvariable=self.city_var, width=21, relief="flat", bg=WHITE, fg=INK, insertbackground=INK, font=("Microsoft YaHei UI", 10))
        self.city_entry.pack(side="left", padx=11, ipady=8)
        self.city_entry.bind("<Return>", self.search_by_enter)
        self.language_button = tk.Button(search_group, text="中文" if self.language == "en" else "EN", command=self.toggle_language, bg=WHITE, fg=BLUE, activebackground=PALE, activeforeground=BLUE, relief="flat", bd=0, padx=10, pady=9, cursor="hand2", font=("Segoe UI", 9, "bold"))
        self.language_button.pack(side="left", padx=(0, 5))
        self.location_button = tk.Button(search_group, text="⌖  " + self.tr("定位"), command=self.locate_current, bg=WHITE, fg=BLUE, activebackground=PALE, activeforeground=BLUE, relief="flat", bd=0, padx=12, pady=9, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold"))
        self.location_button.pack(side="left", padx=(0, 5))
        self.search_button = tk.Button(search_group, text=self.tr("查询天气  →"), command=self.refresh_weather, bg=BLUE, fg=WHITE, activebackground="#0068DF", activeforeground=WHITE, relief="flat", bd=0, padx=16, pady=9, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold"))
        self.search_button.pack(side="left")
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        self.build_pages()

    def toggle_sidebar(self):
        self.sidebar_collapsed = not self.sidebar_collapsed
        self.sidebar.configure(width=76 if self.sidebar_collapsed else 274)
        self.apply_sidebar_layout()

    def apply_sidebar_layout(self):
        self.sidebar_toggle.configure(text="›" if self.sidebar_collapsed else "‹")
        if self.sidebar_collapsed:
            self.brand_label.pack_forget()
            self.brand_mark.pack_configure(padx=0)
            self.sidebar_brand.pack_configure(padx=4, pady=(16, 24))
            for section in self.nav_sections:
                section.pack_forget()
            self.footer_title.pack_forget()
            self.footer_source.pack_forget()
            self.footer_rule.pack_forget()
            self.footer.pack_configure(padx=7, pady=13)
        else:
            self.brand_mark.pack(side="left", padx=(0, 13))
            self.brand_label.pack(side="left", anchor="center")
            self.sidebar_brand.pack_configure(padx=25, pady=(27, 39))
            self.nav_sections[0].pack(anchor="w", padx=26, pady=(0, 10), before=self.nav_buttons["overview"][0])
            self.nav_sections[1].pack(anchor="w", padx=26, pady=(27, 10), before=self.nav_buttons["favorites"][0])
            self.footer.pack_configure(padx=25, pady=15)
            self.footer_rule.pack(fill="x", pady=(0, 15))
            self.footer_source.pack(anchor="w", pady=(5, 0))
            self.footer_title.pack(anchor="w", before=self.footer_source)
        for name, (item, rail, row, icon, label, symbol) in self.nav_buttons.items():
            if self.sidebar_collapsed:
                label.pack_forget()
                item.pack_configure(padx=0)
                item.configure(padx=0)
                row.configure(padx=0, pady=12)
                icon.pack_configure(padx=(0, 0))
            else:
                label.pack(side="left")
                item.pack_configure(padx=(0, 14))
                item.configure(padx=0)
                row.configure(padx=15, pady=11)
                icon.pack_configure(padx=(0, 13))

    def add_nav(self, key, symbol, label):
        item = tk.Frame(self.sidebar, bg=NAVY, cursor="hand2")
        item.pack(fill="x", padx=(0, 14), pady=2)
        rail = tk.Frame(item, bg=NAVY, width=3)
        rail.pack(side="left", fill="y")
        row = tk.Frame(item, bg=NAVY, padx=15, pady=11, cursor="hand2")
        row.pack(side="left", fill="x", expand=True)
        icon = tk.Canvas(row, width=22, height=22, bg=NAVY, highlightthickness=0)
        icon.pack(side="left", padx=(0, 13))
        self.draw_nav_icon(icon, symbol, MUTED)
        text = tk.Label(row, text=self.tr(label), bg=NAVY, fg=SIDEBAR_TEXT, font=("Microsoft YaHei UI", 10), cursor="hand2")
        text.pack(side="left")
        for widget in (item, rail, row, icon, text):
            widget.bind("<Button-1>", lambda event, page=key: self.show_page(page))
        self.nav_buttons[key] = (item, rail, row, icon, text, symbol)
        self.nav_labels[key] = label

    def draw_nav_icon(self, canvas, kind, color):
        canvas.delete("all")
        if kind == "home":
            canvas.create_line(3, 10, 11, 3, 19, 10, fill=color, width=1.8, joinstyle="round")
            canvas.create_line(5, 9, 5, 19, 17, 19, 17, 9, fill=color, width=1.8)
            canvas.create_rectangle(9, 13, 13, 19, outline=color, width=1.5)
        elif kind == "clock":
            canvas.create_oval(3, 3, 19, 19, outline=color, width=1.6)
            canvas.create_line(11, 6, 11, 11, 15, 13, fill=color, width=1.6, capstyle="round")
        elif kind == "calendar":
            canvas.create_rectangle(3, 5, 19, 19, outline=color, width=1.5)
            canvas.create_line(3, 9, 19, 9, fill=color, width=1.5)
            canvas.create_line(7, 3, 7, 7, fill=color, width=1.5)
            canvas.create_line(15, 3, 15, 7, fill=color, width=1.5)
            for x in (7, 11, 15):
                canvas.create_oval(x-1, 12, x+1, 14, fill=color, outline=color)
        elif kind == "chart":
            canvas.create_line(3, 19, 19, 19, fill=color, width=1.4)
            for x, height in ((6, 6), (11, 11), (16, 15)):
                canvas.create_line(x, 18, x, 18-height, fill=color, width=2.2, capstyle="round")
        elif kind == "star":
            points = []
            for index in range(10):
                import math
                radius = 8 if index % 2 == 0 else 3.5
                angle = -math.pi / 2 + index * math.pi / 5
                points.extend((11 + radius * math.cos(angle), 11 + radius * math.sin(angle)))
            canvas.create_polygon(points, outline=color, fill="", width=1.5, joinstyle="round")
        elif kind == "history":
            canvas.create_arc(3, 3, 19, 19, start=35, extent=300, style="arc", outline=color, width=1.6)
            canvas.create_line(3, 8, 3, 4, 7, 4, fill=color, width=1.5)
            canvas.create_line(11, 6, 11, 11, 15, 13, fill=color, width=1.5)
        else:
            canvas.create_oval(4, 4, 18, 18, outline=color, width=1.5)
            canvas.create_oval(9, 9, 13, 13, outline=color, width=1.4)
            for x1, y1, x2, y2 in ((11, 1, 11, 5), (11, 17, 11, 21), (1, 11, 5, 11), (17, 11, 21, 11), (4, 4, 7, 7), (15, 15, 18, 18), (4, 18, 7, 15), (15, 7, 18, 4)):
                canvas.create_line(x1, y1, x2, y2, fill=color, width=1.5)

    def auto_locate(self):
        self.start_location_lookup(automatic=True)

    def locate_current(self):
        self.start_location_lookup(automatic=False)

    def start_location_lookup(self, automatic):
        if self.loading:
            return
        self.loading = True
        self.location_button.configure(state="disabled", text="⌖  " + self.tr("正在定位…"))
        self.search_button.configure(state="disabled")
        self.set_status("正在根据网络位置识别城市…")
        worker = threading.Thread(target=self.fetch_current_report, args=(automatic,), daemon=True)
        worker.start()

    def fetch_current_report(self, automatic):
        try:
            location = locate_current_device()
            raw = fetch_weather(location)
            report = build_report(location, raw)
            city = location.get("name", "当前位置")
            self.root.after(0, lambda: self.finish_success(report, city, location_detected=True))
        except (LocationError, WeatherAPIError, ValueError) as error:
            message = str(error)
            self.root.after(0, lambda: self.finish_location_error(message, automatic))
        except Exception as error:
            message = "定位或天气数据处理失败：" + str(error)
            self.root.after(0, lambda: self.finish_location_error(message, automatic))

    def finish_location_error(self, message, automatic):
        self.loading = False
        self.location_button.configure(state="normal", text="⌖  " + self.tr("定位"))
        self.search_button.configure(state="normal", text=self.tr("查询天气  →"))
        if automatic:
            self.set_status("自动定位不可用，正在使用默认城市。", True)
            self.refresh_weather()
        else:
            self.set_status(message, True)

    def build_pages(self):
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        for key in ["overview", "hourly", "daily", "insights", "favorites", "history", "settings"]:
            page = tk.Frame(self.content, bg=BG)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page

    def show_page(self, key):
        names = {"overview": "天气总览", "hourly": "逐小时预报", "daily": "未来七天", "insights": "天气洞察", "favorites": "收藏地点", "history": "查询历史", "settings": "偏好设置"}
        self.page_title.configure(text="" if key == "overview" else self.tr(names[key]))
        for name, (item, rail, row, icon, label, symbol) in self.nav_buttons.items():
            active = name == key
            color = BLUE if active else "#5F6B7B"
            item.configure(bg=NAVY)
            rail.configure(bg=BLUE if active else NAVY)
            row.configure(bg="#E5F0FF" if active else NAVY)
            label.configure(bg="#E5F0FF" if active else NAVY, fg=BLUE if active else SIDEBAR_TEXT, font=("Microsoft YaHei UI", 10, "bold" if active else "normal"))
            self.draw_nav_icon(icon, symbol, color)
        if key == "favorites":
            self.render_favorites()
        elif key == "history":
            self.render_history()
        elif key == "settings":
            self.render_settings()
        elif self.report is not None:
            if key == "overview":
                self.render_overview()
            elif key == "hourly":
                self.render_hourly()
            elif key == "daily":
                self.render_daily()
            elif key == "insights":
                self.render_insights()
        # Keep every page in the same grid cell and switch the visible layer.
        # This avoids a blank frame while geometry managers detach and re-add
        # widgets during navigation.
        self.pages[key].tkraise()
        self.active_page = key

    def search_by_enter(self, event):
        self.refresh_weather()

    def set_status(self, message, error=False):
        self.status_message = message
        self.status_var.set(self.tr(message))
        self.status_label.configure(fg=RED if error else MUTED)

    def tr(self, text):
        return translate(text, self.language)

    def toggle_language(self):
        self.language = "zh" if self.language == "en" else "en"
        self.settings["language"] = self.language
        save_settings(self.settings)
        self.apply_language()

    def apply_language(self):
        self.language_button.configure(text="中文" if self.language == "en" else "EN")
        self.location_button.configure(text="⌖  " + self.tr("定位"))
        self.search_button.configure(text=self.tr("查询天气  →"))
        self.status_var.set(self.tr(self.status_message))
        for section, source_text in zip(self.nav_sections, self.nav_section_labels):
            section.configure(text=self.tr(source_text))
        for key, (item, rail, row, icon, label, symbol) in self.nav_buttons.items():
            label.configure(text=self.tr(self.nav_labels[key]))
        self.footer_title.configure(text=self.tr("实时天气数据"))
        self.footer_source.configure(text=self.tr("由 Open-Meteo 提供"))
        self.show_page(self.active_page or "overview")

    # Validate the input before starting a background request.
    def refresh_weather(self):
        if self.loading:
            return
        valid, city = validate_city(self.city_var.get())
        if not valid:
            self.set_status(city, True)
            self.city_entry.focus_set()
            return
        self.loading = True
        self.search_button.configure(state="disabled", text=self.tr("正在获取…"))
        status = f"Fetching weather for {city}…" if self.language == "en" else "正在获取 " + city + " 的天气数据…"
        self.set_status(status)
        worker = threading.Thread(target=self.fetch_report, args=(city,), daemon=True)
        worker.start()

    # Network work runs outside Tkinter; results return through root.after on the UI thread.
    def fetch_report(self, city):
        try:
            location = geocode_city(city)
            raw = fetch_weather(location)
            report = build_report(location, raw)
            self.root.after(0, lambda: self.finish_success(report, city))
        except (LocationError, WeatherAPIError, ValueError) as error:
            message = str(error)
            self.root.after(0, lambda: self.finish_error(message, city))
        except Exception as error:
            message = "程序处理天气数据时发生错误：" + str(error)
            self.root.after(0, lambda: self.finish_error(message, city))

    # Save a successful response once, then redraw only the page currently being viewed.
    def finish_success(self, report, city, location_detected=False):
        self.loading = False
        self.search_button.configure(state="normal", text=self.tr("查询天气  →"))
        self.location_button.configure(state="normal", text="⌖  " + self.tr("定位"))
        self.report = report
        if location_detected:
            self.city_var.set(city)
        try:
            save_cache(report)
            append_history(report)
            self.settings["default_city"] = city
            save_settings(self.settings)
        except OSError:
            self.set_status("天气已更新，但本地记录保存失败。", True)
        else:
            source = ("IP-estimated · " if self.language == "en" else "公网 IP 估算 · ") if location_detected else ""
            updated = report.get("updated_at", "").replace("T", " ")
            if self.language == "en":
                self.set_status(source + "Updated · " + report["location"].get("name", city) + " · " + updated)
            else:
                self.set_status(source + "数据已更新 · " + report["location"].get("name", city) + " · " + updated)
        self.refresh_visible_page()

    def finish_error(self, message, city):
        self.loading = False
        self.search_button.configure(state="normal", text=self.tr("查询天气  →"))
        self.location_button.configure(state="normal", text="⌖  " + self.tr("定位"))
        cached, saved = load_cache(24 * 60, city)
        if cached is not None:
            self.report = cached
            if self.language == "en":
                self.set_status("Network lookup failed. Showing cached data from " + saved.strftime("%m-%d %H:%M") + ".", True)
            else:
                self.set_status("网络查询失败，当前显示 " + saved.strftime("%m-%d %H:%M") + " 的缓存数据。", True)
            self.refresh_visible_page()
        else:
            self.set_status(message, True)
            self.show_error(message)

    def refresh_visible_page(self):
        self.show_page(self.active_page or "overview")

    def show_error(self, message):
        self.show_page("overview")
        page = self.pages["overview"]
        self.clear_page(page)
        card = self.card(page)
        card.pack(fill="x", padx=8, pady=8)
        self.label(card, "暂时无法获取天气", 18, INK, True)
        self.label(card, message, 10, MUTED)
        self.action_button(card, "重新尝试", self.refresh_weather).pack(anchor="w", pady=(14, 0))

    def clear_page(self, page):
        for child in page.winfo_children():
            child.destroy()

    def card(self, parent, padding=18):
        return tk.Frame(parent, bg=WHITE, padx=padding, pady=padding, highlightbackground=BORDER, highlightthickness=1)

    def label(self, parent, text, size=10, color=INK, bold=False, **kwargs):
        font = ("Microsoft YaHei UI", size, "bold" if bold else "normal")
        widget = tk.Label(parent, text=self.tr(text), bg=kwargs.pop("bg", WHITE), fg=color, font=font, **kwargs)
        return widget

    def action_button(self, parent, text, command, secondary=False):
        return tk.Button(parent, text=self.tr(text), command=command, bg="#EDF2FA" if secondary else BLUE, fg=INK if secondary else WHITE, activebackground=PALE, activeforeground=BLUE, relief="flat", bd=0, padx=14, pady=9, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold"))

    def value(self, value, suffix="", digits=0):
        if value is None:
            return "—"
        try:
            return str(round(float(value), digits)) + suffix
        except (ValueError, TypeError):
            return "—"

    def symbol(self, code):
        try:
            code = int(code)
        except (TypeError, ValueError):
            return "☁"
        if code == 0:
            return "☀"
        if code in [1, 2]:
            return "◐"
        if code in [3, 45, 48]:
            return "☁"
        if code in [95, 96, 99]:
            return "ϟ"
        if code >= 51:
            return "☂"
        return "☁"

    def render_report(self, report):
        self.report = report
        self.refresh_visible_page()













