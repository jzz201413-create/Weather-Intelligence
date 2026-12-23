import tkinter as tk
from ui.i18n import translate


BLUE = "#0878F9"
INK = "#344054"
MUTED = "#8792A2"
GRID = "#E9EDF2"
AREA = "#EEF5FF"


def create_forecast_chart(parent, hourly, language="zh"):
    """Draw a clean, responsive 24-hour temperature chart on a Tk canvas."""
    canvas = tk.Canvas(parent, height=230, bg="#FFFFFF", highlightthickness=0)
    valid = [item for item in hourly if item.get("temperature") is not None][:24]
    if not valid:
        canvas.create_text(18, 60, anchor="w", text=translate("暂无温度趋势数据", language), fill=MUTED, font=("Microsoft YaHei UI", 9))
        return canvas

    temperatures = [float(item["temperature"]) for item in valid]
    low = min(temperatures) - 2
    high = max(temperatures) + 2
    if high <= low:
        high = low + 1
    left, right, top, bottom = 42, 16, 20, 34

    def draw(event=None):
        canvas.delete("chart")
        width = max(canvas.winfo_width(), 560)
        height = max(canvas.winfo_height(), 190)
        plot_width = width - left - right
        plot_height = height - top - bottom
        for step in range(4):
            y = top + step * plot_height / 3
            value = high - step * (high - low) / 3
            canvas.create_line(left, y, width - right, y, fill=GRID, width=1, tags="chart")
            canvas.create_text(left - 10, y, text=f"{value:.0f}°", fill=MUTED, anchor="e", font=("Segoe UI", 8), tags="chart")

        points = []
        for index, temperature in enumerate(temperatures):
            x = left + index * plot_width / max(len(temperatures) - 1, 1)
            y = top + (high - temperature) * plot_height / (high - low)
            points.append((x, y))

        if points:
            area_points = [points[0][0], top + plot_height]
            for x, y in points:
                area_points.extend((x, y))
            area_points.extend((points[-1][0], top + plot_height))
            canvas.create_polygon(area_points, fill=AREA, outline="", tags="chart")

        for index in range(0, len(points), 3):
            x = points[index][0]
            label = valid[index]["time"][11:16]
            canvas.create_text(x, height - 12, text=label, fill=MUTED, font=("Segoe UI", 8), tags="chart")
        if points and (len(points) - 1) % 3:
            canvas.create_text(points[-1][0], height - 12, text=valid[-1]["time"][11:16], fill=MUTED, font=("Segoe UI", 8), tags="chart")
        for index in range(len(points) - 1):
            canvas.create_line(points[index][0], points[index][1], points[index + 1][0], points[index + 1][1], fill=BLUE, width=2.5, capstyle="round", tags="chart")
        for index, point in enumerate(points):
            if index % 6 == 0 or index == len(points) - 1:
                canvas.create_oval(point[0] - 3, point[1] - 3, point[0] + 3, point[1] + 3, fill="#FFFFFF", outline=BLUE, width=1.5, tags="chart")

    canvas.bind("<Configure>", draw)
    canvas.after(80, draw)
    return canvas
