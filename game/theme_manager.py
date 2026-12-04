# -*- coding: utf-8 -*-
"""
🎨 theme_manager.py — مدیریت تم‌های رنگی
=========================================
این فایل کلاس ThemeManager را تعریف می‌کند که مسئول نگهداری
و تغییر بین ۶ تم رنگی است.

هر تم یک دیکشنری از کلیدهای رنگی است. ویجت‌های UI (در ui_home.py،
ui_learn.py، ui_settings.py) با پرسیدن کلید از ThemeManager.get()
رنگ خود را می‌گیرند.

نکته مهم:
    این فایل به هیچ فایل دیگری وابسته نیست (فقط از config
    برای تم پیش‌فرض استفاده می‌کند).
"""

from config import DEFAULT_THEME


class ThemeManager:
    """
    مدیر تم‌های رنگی.

    استفاده:
        theme = ThemeManager()
        theme.get("bg")           # → "#0d1117" (در تم dark)
        theme.set_theme("light")  # تغییر به تم روشن
        theme.next_theme()        # چرخش به تم بعدی
    """

    # ========================================================
    # ۱) لیست نام تم‌ها (برای Combobox در تنظیمات)
    # ========================================================
    # ترتیب این لیست همان ترتیب چرخش با next_theme() است.
    THEME_NAMES = ["Dark", "Light", "Ocean", "Sakura", "Forest", "Dracula"]

    # ========================================================
    # ۲) سازنده
    # ========================================================

    def __init__(self):
        # تم فعلی (همیشه با حروف کوچک ذخیره می‌شود)
        self.current_theme = DEFAULT_THEME

        # ----------------------------------------------------
        # دیکشنری همه‌ی تم‌ها
        # ----------------------------------------------------
        # هر تم شامل ۲۳ کلید رنگی است:
        #   bg              : پس‌زمینه‌ی اصلی پنجره
        #   fg              : متن اصلی
        #   panel           : پس‌زمینه‌ی پنل‌ها/کارت‌ها
        #   word_bg         : پس‌زمینه‌ی کادر نمایش کلمه
        #   input_bg        : پس‌زمینه‌ی کادر ورودی
        #   input_fg        : رنگ متن ورودی
        #   btn_primary     : پس‌زمینه‌ی دکمه‌ی اصلی (سبز)
        #   btn_primary_fg  : متن دکمه‌ی اصلی
        #   btn_secondary   : پس‌زمینه‌ی دکمه‌ی ثانویه (خاکستری)
        #   btn_secondary_fg: متن دکمه‌ی ثانویه
        #   btn_danger      : پس‌زمینه‌ی دکمه‌ی خطر (قرمز)
        #   btn_danger_fg   : متن دکمه‌ی خطر
        #   title           : رنگ عنوان/تیتر
        #   combo           : رنگ نمایش کامبو
        #   streak          : رنگ نمایش استریک
        #   correct         : رنگ تایپ درست
        #   wrong           : رنگ تایپ غلط
        #   muted           : رنگ متن کم‌رنگ (راهنما)
        #   border          : رنگ حاشیه‌ها

        self.themes = {
            # --------------------------------------------------
            # 🌑 Dark — تم تاریک پیش‌فرض (شبیه GitHub Dark)
            # --------------------------------------------------
            "dark": {
                "bg": "#0d1117",
                "fg": "#e6edf3",
                "panel": "#161b22",
                "word_bg": "#161b22",
                "input_bg": "#21262d",
                "input_fg": "#58a6ff",
                "btn_primary": "#238636",
                "btn_primary_fg": "#ffffff",
                "btn_secondary": "#21262d",
                "btn_secondary_fg": "#e6edf3",
                "btn_danger": "#da3633",
                "btn_danger_fg": "#ffffff",
                "title": "#58a6ff",
                "combo": "#f0883e",
                "streak": "#e3b341",
                "correct": "#3fb950",
                "wrong": "#f85149",
                "muted": "#8b949e",
                "border": "#30363d",
            },
            # --------------------------------------------------
            # ☀️ Light — تم روشن (شبیه GitHub Light)
            # --------------------------------------------------
            "light": {
                "bg": "#ffffff",
                "fg": "#1f2328",
                "panel": "#f6f8fa",
                "word_bg": "#f6f8fa",
                "input_bg": "#ffffff",
                "input_fg": "#0969da",
                "btn_primary": "#1f883d",
                "btn_primary_fg": "#ffffff",
                "btn_secondary": "#f6f8fa",
                "btn_secondary_fg": "#1f2328",
                "btn_danger": "#cf222e",
                "btn_danger_fg": "#ffffff",
                "title": "#0969da",
                "combo": "#bc4c00",
                "streak": "#9a6700",
                "correct": "#1a7f37",
                "wrong": "#cf222e",
                "muted": "#656d76",
                "border": "#d0d7de",
            },
            # --------------------------------------------------
            # 🌊 Ocean — تم اقیانوسی (آبی تیره)
            # --------------------------------------------------
            "ocean": {
                "bg": "#0a1929",
                "fg": "#c7e5f7",
                "panel": "#0f2942",
                "word_bg": "#0f2942",
                "input_bg": "#153a5c",
                "input_fg": "#4dd0e1",
                "btn_primary": "#00838f",
                "btn_primary_fg": "#ffffff",
                "btn_secondary": "#153a5c",
                "btn_secondary_fg": "#c7e5f7",
                "btn_danger": "#c62828",
                "btn_danger_fg": "#ffffff",
                "title": "#4dd0e1",
                "combo": "#ffa726",
                "streak": "#ffee58",
                "correct": "#26c6da",
                "wrong": "#ef5350",
                "muted": "#78909c",
                "border": "#1c4966",
            },
            # --------------------------------------------------
            # 🌸 Sakura — تم شکوفه گیلاس (صورتی تیره)
            # --------------------------------------------------
            "sakura": {
                "bg": "#1a1015",
                "fg": "#ffe4ec",
                "panel": "#2d1b24",
                "word_bg": "#2d1b24",
                "input_bg": "#3d2530",
                "input_fg": "#ff8fab",
                "btn_primary": "#d6336c",
                "btn_primary_fg": "#ffffff",
                "btn_secondary": "#3d2530",
                "btn_secondary_fg": "#ffe4ec",
                "btn_danger": "#e63946",
                "btn_danger_fg": "#ffffff",
                "title": "#ff8fab",
                "combo": "#ffb3c6",
                "streak": "#ffd166",
                "correct": "#95d5b2",
                "wrong": "#ff5c8a",
                "muted": "#a67c8a",
                "border": "#4d3340",
            },
            # --------------------------------------------------
            # 🌲 Forest — تم جنگلی (سبز تیره)
            # --------------------------------------------------
            "forest": {
                "bg": "#0b1a0f",
                "fg": "#d8f3dc",
                "panel": "#132a1a",
                "word_bg": "#132a1a",
                "input_bg": "#1e3d28",
                "input_fg": "#95d5b2",
                "btn_primary": "#2d6a4f",
                "btn_primary_fg": "#ffffff",
                "btn_secondary": "#1e3d28",
                "btn_secondary_fg": "#d8f3dc",
                "btn_danger": "#9d0208",
                "btn_danger_fg": "#ffffff",
                "title": "#95d5b2",
                "combo": "#ffb703",
                "streak": "#ffd60a",
                "correct": "#52b788",
                "wrong": "#e63946",
                "muted": "#6a994e",
                "border": "#2d6a4f",
            },
            # --------------------------------------------------
            # 🧛 Dracula — تم دراکولا (بنفش تیره)
            # --------------------------------------------------
            "dracula": {
                "bg": "#282a36",
                "fg": "#f8f8f2",
                "panel": "#343746",
                "word_bg": "#343746",
                "input_bg": "#44475a",
                "input_fg": "#8be9fd",
                "btn_primary": "#50fa7b",
                "btn_primary_fg": "#282a36",
                "btn_secondary": "#44475a",
                "btn_secondary_fg": "#f8f8f2",
                "btn_danger": "#ff5555",
                "btn_danger_fg": "#ffffff",
                "title": "#bd93f9",
                "combo": "#ffb86c",
                "streak": "#f1fa8c",
                "correct": "#50fa7b",
                "wrong": "#ff5555",
                "muted": "#6272a4",
                "border": "#44475a",
            },
        }

    # ========================================================
    # ۳) دسترسی به رنگ‌ها
    # ========================================================

    def get(self, key: str) -> str:
        """
        برگرداندن رنگ یک کلید در تم فعلی.

        پارامترها:
            key : کلید رنگ (مثلاً "bg"، "fg"، "btn_primary")

        خروجی:
            کد رنگ هگز (مثل "#0d1117").
            اگر کلید پیدا نشود، "#ffffff" برمی‌گردد (سفید).
        """
        return self.themes[self.current_theme].get(key, "#ffffff")

    # ========================================================
    # ۴) تغییر تم
    # ========================================================

    def set_theme(self, name: str) -> None:
        """
        تغییر تم فعلی به تم مشخص.

        پارامترها:
            name : نام تم (case-insensitive). مثلاً "Dark" یا "dark".

        نکته:
            اگر نام نامعتبر باشد، تم فعلی تغییر نمی‌کند.
        """
        name = name.lower()
        if name in self.themes:
            self.current_theme = name

    def next_theme(self) -> str:
        """
        چرخش به تم بعدی در لیست THEME_NAMES.

        خروجی:
            نام تم جدید (با حروف کوچک).

        مثال:
            اگر تم فعلی "dark" باشد، next_theme() آن را "light" می‌کند.
            اگر تم فعلی آخرین تم باشد، به اولی برمی‌گردد (چرخه).
        """
        keys = list(self.themes.keys())
        idx = keys.index(self.current_theme)
        self.current_theme = keys[(idx + 1) % len(keys)]
        return self.current_theme

    # ========================================================
    # ۵) اطلاعات تم
    # ========================================================

    def current_name(self) -> str:
        """
        نام نمایشی تم فعلی (با حرف اول بزرگ).

        مثال:
            اگر current_theme = "dark" باشد، "Dark" برمی‌گرداند.
        """
        return self.current_theme.title()

    def is_dark(self) -> bool:
        """
        آیا تم فعلی تاریک است؟

        خروجی:
            True اگر تم یکی از "dark"، "ocean"، "sakura"، "forest"،
            "dracula" باشد. فقط "light" روشن است.

        کاربرد:
            در animate_word() (در game_logic.py) برای تصمیم‌گیری
            درباره‌ی انیمیشن درخشش حاشیه.
        """
        return self.current_theme in ("dark", "ocean", "sakura", "forest", "dracula")

    def get_theme_dict(self) -> dict:
        """
        برگرداندن کل دیکشنری تم فعلی.

        خروجی:
            dict با همه‌ی کلیدهای رنگی.

        کاربرد:
            وقتی می‌خواهی همه‌ی رنگ‌ها را یک‌جا اعمال کنی
            (مثلاً در apply_theme در ui_home.py).
        """
        return self.themes[self.current_theme]


# ============================================================
# ۶) تست سریع (فقط هنگام اجرای مستقیم)
# ============================================================
if __name__ == "__main__":
    theme = ThemeManager()

    print("🎨 تم‌های موجود:", ThemeManager.THEME_NAMES)
    print()

    # تست تم پیش‌فرض
    print(f"▶ تم فعلی: {theme.current_name()}")
    print(f"  bg  = {theme.get('bg')}")
    print(f"  fg  = {theme.get('fg')}")
    print(f"  is_dark = {theme.is_dark()}")
    print()

    # تست چرخش تم
    for _ in range(6):
        new = theme.next_theme()
        print(f"  next → {new:8s}  (is_dark={theme.is_dark()})")
    print()

    # تست set_theme
    theme.set_theme("LIGHT")
    print(f"▶ set_theme('LIGHT') → {theme.current_theme}")
    print(f"  is_dark = {theme.is_dark()}")

    # تست تم نامعتبر
    theme.set_theme("nonexistent")
    print(f"▶ set_theme('nonexistent') → {theme.current_theme} (تغییر نکرد)")
