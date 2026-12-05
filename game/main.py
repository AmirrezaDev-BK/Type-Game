# -*- coding: utf-8 -*-
"""
🚀 main.py — نقطه ورود برنامه
================================
این فایل فقط پنجره اصلی tkinter را می‌سازد، App را راه‌اندازی می‌کند
و حلقه اصلی را اجرا می‌کند. همه‌ی منطق در app.py و بقیه ماژول‌هاست.

نحوه اجرا:
    python main.py

پیش‌نیازها (اختیاری):
    pip install pygame    # برای پخش موسیقی
"""

import tkinter as tk

from app import App


def main():
    """ساخت پنجره، راه‌اندازی App و شروع حلقه اصلی."""
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
