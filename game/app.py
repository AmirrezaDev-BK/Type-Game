# -*- coding: utf-8 -*-
"""
🧩 app.py — مدیر اصلی برنامه (Application Manager)
====================================================
این فایل کلاس App را تعریف می‌کند که:

    ۱) پنجره اصلی را می‌سازد
    ۲) نوار بالا (عنوان + دکمه‌های Home/Learn/Settings + زبان + تم) را می‌سازد
    ۳) سه صفحه (HomePage, LearnPage, SettingsPage) را می‌سازد
    ۴) بین صفحه‌ها سوییچ می‌کند
    ۵) زبان UI را عوض می‌کند و همه صفحه‌ها را retranslate می‌کند
    ۶) تم را عوض می‌کند و به همه صفحه‌ها اطلاع می‌دهد
    ۷) موسیقی را در پس‌زمینه چک می‌کند (پایان آهنگ)
    ۸) کلیدهای میانبر را مدیریت می‌کند

این فایل نقطه اتصال همه ماژول‌هاست. main.py فقط App را می‌سازد.
"""

import tkinter as tk
from tkinter import ttk

from config import (
    DEFAULT_CASE_MODE,
    DEFAULT_DIFFICULTY,
    DEFAULT_DURATION,
    DEFAULT_FONT_SIZE,
    DEFAULT_MODE,
    DEFAULT_THEME,
    DEFAULT_UI_LANGUAGE,
    DEFAULT_WORD_LANGUAGE,
    SHORTCUT_EXIT_FULLSCREEN,
    SHORTCUT_FULLSCREEN,
    SHORTCUT_SOUND,
    SHORTCUT_THEME,
    WINDOW_HEIGHT,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from game_logic import GameLogic
from i18n import get_language, set_language, t
from music_player import HAS_MUSIC, MusicPlayer
from sound import HAS_SOUND
from theme_manager import ThemeManager
from ui_home import HomePage
from ui_learn import LearnPage
from ui_settings import SettingsPage
from word_manager import WordManager


class App:
    """
    مدیر اصلی برنامه.

    استفاده (در main.py):
        root = tk.Tk()
        app = App(root)
        root.mainloop()
    """

    def __init__(self, root: tk.Tk):
        """
        پارامترها:
            root : پنجره اصلی tkinter
        """
        self.root = root

        # ---- تنظیم پنجره ----
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # ---- وضعیت ----
        self.is_fullscreen = False
        self.current_page = "home"  # home | learn | settings

        # ---- زبان UI ----
        set_language(DEFAULT_UI_LANGUAGE)

        # ---- مدیرها ----
        self.theme = ThemeManager()
        self.theme.set_theme(DEFAULT_THEME)

        self.word_manager = WordManager(language=DEFAULT_WORD_LANGUAGE)
        self.music = MusicPlayer()

        # ---- منطق بازی ----
        self.logic = GameLogic(
            word_manager=self.word_manager,
            sound_enabled=HAS_SOUND,
        )
        self.logic.set_mode(DEFAULT_MODE)
        self.logic.set_difficulty(DEFAULT_DIFFICULTY)
        self.logic.set_case_mode(DEFAULT_CASE_MODE)
        self.logic.set_duration(DEFAULT_DURATION)

        # ---- تنظیمات ظاهری ----
        self.sound_enabled = HAS_SOUND
        self.font_size_var = tk.StringVar(value=DEFAULT_FONT_SIZE)

        # ---- شناسه‌های حلقه‌های پس‌زمینه ----
        self._music_check_id = None

        # ---- ساخت UI ----
        self._setup_topbar()
        self._setup_content()
        self._setup_pages()

        # ---- نمایش صفحه اول ----
        self.show_page("home")

        # ---- اعمال تم اولیه ----
        self.apply_theme()

        # ---- کلیدهای میانبر ----
        self._bind_shortcuts()

        # ---- شروع حلقه بررسی موسیقی ----
        self._start_music_check()

    # ========================================================
    # ۱) نوار بالا
    # ========================================================

    def _setup_topbar(self):
        """ساخت نوار بالا (عنوان + دکمه‌های ناوبری)."""
        self.topbar = tk.Frame(self.root)
        self.topbar.pack(fill="x", padx=14, pady=(14, 0))

        # ---- عنوان برنامه ----
        self.title_label = tk.Label(self.topbar, text="", font=("Segoe UI", 18, "bold"))
        self.title_label.pack(side="left", padx=(0, 20))

        # ---- دکمه‌های ناوبری ----
        self.nav_frame = tk.Frame(self.topbar)
        self.nav_frame.pack(side="left")

        self.home_btn = self._make_nav_btn("home", lambda: self.show_page("home"))
        self.home_btn.pack(side="left", padx=2)

        self.learn_btn = self._make_nav_btn("learn", lambda: self.show_page("learn"))
        self.learn_btn.pack(side="left", padx=2)

        self.settings_btn = self._make_nav_btn(
            "settings", lambda: self.show_page("settings")
        )
        self.settings_btn.pack(side="left", padx=2)

        # ---- کنترل‌های سمت راست ----
        right_frame = tk.Frame(self.topbar)
        right_frame.pack(side="right")

        # دکمه صدا
        self.sound_btn = self._make_top_btn("sound", self.toggle_sound, width=10)
        self.sound_btn.pack(side="left", padx=3)

        # دکمه تمام‌صفحه
        self.fullscreen_btn = self._make_top_btn(
            "fullscreen", self.toggle_fullscreen, width=8
        )
        self.fullscreen_btn.pack(side="left", padx=3)

        # Combobox زبان UI
        self.lang_var = tk.StringVar(value=DEFAULT_UI_LANGUAGE)
        self.lang_combo = ttk.Combobox(
            right_frame,
            textvariable=self.lang_var,
            values=["persian", "english"],
            state="readonly",
            width=8,
            font=("Segoe UI", 9),
        )
        self.lang_combo.pack(side="left", padx=3)
        self.lang_combo.bind("<<ComboboxSelected>>", self._on_topbar_language_change)

        # Combobox تم
        self.theme_var = tk.StringVar(value=self.theme.current_name())
        self.theme_combo = ttk.Combobox(
            right_frame,
            textvariable=self.theme_var,
            values=ThemeManager.THEME_NAMES,
            state="readonly",
            width=10,
            font=("Segoe UI", 9),
        )
        self.theme_combo.pack(side="left", padx=3)
        self.theme_combo.bind("<<ComboboxSelected>>", self._on_topbar_theme_change)

    def _make_nav_btn(self, text_key, command):
        """ساخت دکمه ناوبری (Home/Learn/Settings)."""
        btn = tk.Button(
            self.nav_frame,
            text="",
            command=command,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            bd=0,
            padx=14,
            pady=5,
            relief="flat",
        )
        btn._text_key = text_key
        return btn

    def _make_top_btn(self, text_key, command, width=None):
        """ساخت دکمه نوار بالا."""
        btn = tk.Button(
            self.topbar,
            text="",
            command=command,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            bd=0,
            padx=8,
            pady=4,
            relief="flat",
        )
        if width:
            btn.config(width=width)
        btn._text_key = text_key
        return btn

    # ========================================================
    # ۲) محتوای اصلی
    # ========================================================

    def _setup_content(self):
        """ساخت فریم محتوای اصلی (جایی که صفحه‌ها قرار می‌گیرند)."""
        self.content = tk.Frame(self.root)
        self.content.pack(fill="both", expand=True, padx=14, pady=14)

    def _setup_pages(self):
        """ساخت سه صفحه (Home/Learn/Settings)."""
        self.home_page = HomePage(self.content, self)
        self.learn_page = LearnPage(self.content, self)
        self.settings_page = SettingsPage(self.content, self)

    # ========================================================
    # ۳) سوییچ صفحه
    # ========================================================

    def show_page(self, page_name: str):
        """
        نمایش یکی از سه صفحه.

        پارامترها:
            page_name : "home" | "learn" | "settings"
        """
        if page_name not in ("home", "learn", "settings"):
            return

        # ---- مخفی کردن همه ----
        for page in (self.home_page, self.learn_page, self.settings_page):
            page.pack_forget()

        # ---- نمایش صفحه انتخابی ----
        if page_name == "home":
            self.home_page.pack(fill="both", expand=True)
            self.home_page.input_entry.focus_set()
        elif page_name == "learn":
            self.learn_page.pack(fill="both", expand=True)
        elif page_name == "settings":
            self.settings_page.pack(fill="both", expand=True)
            self.settings_page._load_current_settings()

        self.current_page = page_name

        # ---- به‌روزرسانی رنگ دکمه‌های ناوبری ----
        self._update_nav_buttons()

    def _update_nav_buttons(self):
        """رنگ دکمه فعال در نوار ناوبری را برجسته می‌کند."""
        t_ = self.theme.get_theme_dict()
        for btn, name in (
            (self.home_btn, "home"),
            (self.learn_btn, "learn"),
            (self.settings_btn, "settings"),
        ):
            if name == self.current_page:
                btn.configure(
                    bg=t_["btn_primary"],
                    fg=t_["btn_primary_fg"],
                    activebackground=t_["btn_primary"],
                    activeforeground=t_["btn_primary_fg"],
                )
            else:
                btn.configure(
                    bg=t_["btn_secondary"],
                    fg=t_["btn_secondary_fg"],
                    activebackground=t_["btn_secondary"],
                    activeforeground=t_["btn_secondary_fg"],
                )

    # ========================================================
    # ۴) زبان UI
    # ========================================================

    def set_ui_language(self, language: str):
        """
        تغییر زبان رابط کاربری.

        پارامترها:
            language : "persian" | "english"
        """
        if language == get_language():
            return

        set_language(language)
        self.lang_var.set(language)

        # ---- retranslate همه ----
        self._retranslate_all()

    def _on_topbar_language_change(self, event=None):
        """تغییر زبان از Combobox نوار بالا."""
        self.set_ui_language(self.lang_var.get())

    def _retranslate_all(self):
        """به‌روزرسانی همه متن‌ها در همه صفحه‌ها."""
        # ---- نوار بالا ----
        self.title_label.config(text=t("app_title"))
        self.sound_btn.config(text=t("sound") if self.sound_enabled else t("mute"))
        self.fullscreen_btn.config(
            text=t("exit_fullscreen") if self.is_fullscreen else t("fullscreen")
        )
        for btn in (self.home_btn, self.learn_btn, self.settings_btn):
            btn.config(text=t(btn._text_key))

        # ---- صفحه‌ها ----
        self.home_page.retranslate()
        self.learn_page.retranslate()
        self.settings_page.retranslate()

        # ---- رنگ دکمه‌های ناوبری ----
        self._update_nav_buttons()

    # ========================================================
    # ۵) تم
    # ========================================================

    def set_theme(self, theme_name: str):
        """
        تغییر تم رنگی.

        پارامترها:
            theme_name : نام تم (مثل "Dark" یا "light")
        """
        self.theme.set_theme(theme_name)
        self.theme_var.set(self.theme.current_name())
        self.apply_theme()

    def _on_topbar_theme_change(self, event=None):
        """تغییر تم از Combobox نوار بالا."""
        self.set_theme(self.theme_var.get())

    def apply_theme(self):
        """اعمال تم فعلی به همه ویجت‌ها."""
        t_ = self.theme.get_theme_dict()

        # ---- پنجره و فریم‌ها ----
        self.root.configure(bg=t_["bg"])
        self.topbar.configure(bg=t_["bg"])
        self.content.configure(bg=t_["bg"])
        self.nav_frame.configure(bg=t_["bg"])

        # ---- عنوان ----
        self.title_label.configure(bg=t_["bg"], fg=t_["title"])

        # ---- دکمه‌های نوار بالا ----
        for btn in (self.sound_btn, self.fullscreen_btn):
            btn.configure(
                bg=t_["btn_secondary"],
                fg=t_["btn_secondary_fg"],
                activebackground=t_["btn_secondary"],
                activeforeground=t_["btn_secondary_fg"],
            )

        # ---- صفحه‌ها ----
        self.home_page.apply_theme()
        self.learn_page.apply_theme()
        self.settings_page.apply_theme()

        # ---- نوار ناوبری ----
        self._update_nav_buttons()

    # ========================================================
    # ۶) صدا
    # ========================================================

    def toggle_sound(self):
        """روشن/خاموش کردن صدا."""
        if not HAS_SOUND:
            self.set_status_message(t("sound_not_supported"))
            return

        self.sound_enabled = not self.sound_enabled
        self.logic.set_sound_enabled(self.sound_enabled)
        self._update_sound_button()

    def _update_sound_button(self):
        """به‌روزرسانی متن دکمه صدا."""
        self.sound_btn.config(text=t("sound") if self.sound_enabled else t("mute"))
        self.settings_page.sound_var.set(self.sound_enabled)
        self.settings_page.sound_check.config(
            text=t("sound") if self.sound_enabled else t("mute")
        )

    # ========================================================
    # ۷) تمام‌صفحه
    # ========================================================

    def toggle_fullscreen(self):
        """رفت/برگشت به حالت تمام‌صفحه."""
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        self.fullscreen_btn.config(
            text=t("exit_fullscreen") if self.is_fullscreen else t("fullscreen")
        )

    def exit_fullscreen(self):
        """خروج از حالت تمام‌صفحه."""
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.fullscreen_btn.config(text=t("fullscreen"))

    # ========================================================
    # ۸) کلیدهای میانبر
    # ========================================================

    def _bind_shortcuts(self):
        """اتصال کلیدهای میانبر سراسری."""
        self.root.bind(SHORTCUT_SOUND, lambda e: self.toggle_sound())
        self.root.bind(SHORTCUT_THEME, lambda e: self._cycle_theme())
        self.root.bind(SHORTCUT_FULLSCREEN, lambda e: self.toggle_fullscreen())
        self.root.bind(SHORTCUT_EXIT_FULLSCREEN, lambda e: self.exit_fullscreen())

    def _cycle_theme(self):
        """چرخش به تم بعدی با Ctrl+T."""
        self.theme.next_theme()
        self.theme_var.set(self.theme.current_name())
        self.apply_theme()
        self.set_status_message(t("theme_set", name=self.theme.current_name()))

    # ========================================================
    # ۹) حلقه بررسی موسیقی
    # ========================================================

    def _start_music_check(self):
        """شروع حلقه بررسی پایان آهنگ (هر ۵۰۰ms)."""
        self.music.check_track_end()
        self.settings_page._refresh_music_ui()
        self._music_check_id = self.root.after(500, self._start_music_check)

    # ========================================================
    # ۱۰) پیام وضعیت
    # ========================================================

    def set_status_message(self, message: str, color: str = None):
        """
        نمایش پیام کوتاه در پایین صفحه بازی.

        پارامترها:
            message : متن پیام
            color   : رنگ (پیش‌فرض: correct)
        """
        if color is None:
            color = self.theme.get("correct")

        # پیام در صفحه Home نمایش داده می‌شود
        self.home_page.msg_label.config(text=message, fg=color)
