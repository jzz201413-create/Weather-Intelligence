import tkinter as tk
from ui.main_window import WeatherApp


def main():
    """Create the desktop window and start the Tkinter event loop."""
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
