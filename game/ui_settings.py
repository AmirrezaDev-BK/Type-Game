# -*- coding: utf-8 -*-
"""
⚙️ ui_settings.py — صفحه تنظیمات (Settings Page)
=================================================
این فایل کلاس SettingsPage را تعریف می‌کند که همه‌ی تنظیمات
بازی را در یک صفحه جمع می‌کند:

    - 🌐 زبان (رابط + دیکشنری)
    - 🎨 تم رنگی
    - 🔊 صدا
    - 🎵 موسیقی (افزودن/پاک کردن/حجم/لیست)
    - ⏱️ زمان
    - 🎯 دشواری
    - 🔤 حالت حروف
    - 📏 اندازه فونت
    - 🎮 حالت بازی
    - 🗑️ ریست آمار

تنظیمات به‌صورت Combobox / Checkbutton / Scale / Button هستند.
هر تغییر بلافاصله در GameLogic اعمال می‌شود.

این صفحه با app.py ارتباط دارد:
    - تغییر زبان UI → app.set_ui_language()
    - تغییر تم → app.set_theme()
    - تغییر زبان دیکشنری → logic.set_word_language()
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config import (
    TIME_OPTIONS,
    MODE_OPTIONS,
    DIFFICULTY_OPTIONS,
    CASE_OPTIONS,
    FONT_OPTIONS,
    MIN_CUSTOM_TIME,
    MAX_CUSTOM_TIME,
    DEFAULT_DURATION,
    DEFAULT_THEME,
)
from i18n import t, is_rtl, available_languages, get_language
from theme_manager import ThemeManager
from sound import HAS_SOUND
from music_player import HAS_MUSIC


class SettingsPage(tk.Frame):
    """
    صفحه تنظیمات.

    پارامترهای سازنده:
        parent : ویجت والد (app.content)
        app    : نمونه App
    """

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.theme: ThemeManager = app.theme
        self.logic = app.logic
        self.music = app.music

        # ---- متغیرهای محلی ----
        self.ui_lang_var = tk.StringVar()
        self.word_lang_var = tk.StringVar()
        self.theme_var = tk.StringVar()
        self.sound_var = tk.BooleanVar()
        self.mode_var = tk.StringVar()
        self.time_var = tk.StringVar()
        self.diff_var = tk.StringVar()
        self.case_var = tk.StringVar()
        self.font_var = tk.StringVar()

        # ---- ساخت UI ----
        self._setup_ui()
        self._load_current_settings()
        self.apply_theme()
        self.retranslate()

    # ========================================================
    # ۱) ساخت UI
    # ========================================================

    def _setup_ui(self):
        """ساخت ویجت‌های صفحه تنظیمات."""

        # ===== فریم اصلی =====
        self.main = tk.Frame(self)
        self.main.pack(fill="both", expand=True, padx=20, pady=16)

        # ===== عنوان =====
        self.title_label = tk.Label(self.main, text="", font=("Segoe UI", 20, "bold"))
        self.title_label.pack(pady=(0, 14))

        # ===== Canvas اسکرول‌دار =====
        # چون تنظیمات زیاد است، کل محتوا اسکرول‌پذیر است.
        canvas_frame = tk.Frame(self.main)
        canvas_frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_frame, highlightthickness=0, bd=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = ttk.Scrollbar(
            canvas_frame, orient="vertical", command=self.canvas.yview
        )
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.inner = tk.Frame(self.canvas)
        self.inner_window = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.inner_window, width=e.width),
        )

        self._bind_mousewheel(self.canvas)

        # ===== ساخت بخش‌ها =====
        self._build_language_section()
        self._build_appearance_section()
        self._build_sound_section()
        self._build_music_section()
        self._build_game_section()
        self._build_stats_section()

    # --------------------------------------------------------
    # بخش ۱: زبان
    # --------------------------------------------------------

    def _build_language_section(self):
        """بخش زبان (رابط + دیکشنری)."""
        card = self._make_section_card("ui_language")

        # ---- زبان رابط ----
        row1 = self._make_row(card)
        self.ui_lang_label = self._make_row_label(row1, "ui_language")
        self.ui_lang_combo = self._make_combo(
            row1,
            ["persian", "english"],
            self.ui_lang_var,
            self._on_ui_language_change,
        )

        # ---- زبان دیکشنری ----
        row2 = self._make_row(card)
        self.word_lang_label = self._make_row_label(row2, "word_language")
        self.word_lang_combo = self._make_combo(
            row2,
            ["persian", "english"],
            self.word_lang_var,
            self._on_word_language_change,
        )

        self._add_card_spacer(card)

    # --------------------------------------------------------
    # بخش ۲: ظاهر (تم + فونت)
    # --------------------------------------------------------

    def _build_appearance_section(self):
        """بخش ظاهر (تم + فونت)."""
        card = self._make_section_card("appearance_section")

        # ---- تم ----
        row1 = self._make_row(card)
        self.theme_label = self._make_row_label(row1, "theme")
        self.theme_combo = self._make_combo(
            row1,
            ThemeManager.THEME_NAMES,
            self.theme_var,
            self._on_theme_change,
        )

        # ---- فونت ----
        row2 = self._make_row(card)
        self.font_label = self._make_row_label(row2, "font")
        self.font_combo = self._make_combo(
            row2,
            FONT_OPTIONS,
            self.font_var,
            self._on_font_change,
        )

        self._add_card_spacer(card)

    # --------------------------------------------------------
    # بخش ۳: صدا
    # --------------------------------------------------------

    def _build_sound_section(self):
        """بخش صدا (روشن/خاموش)."""
        card = self._make_section_card("sound_section")

        row = self._make_row(card)
        self.sound_check = tk.Checkbutton(
            row,
            text="",
            variable=self.sound_var,
            command=self._on_sound_toggle,
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.sound_check.pack(side="left", padx=6)

        # اگر سیستم صدا ندارد، چک‌باکس خاکستری شود
        if not HAS_SOUND:
            self.sound_check.config(state="disabled")

        self._add_card_spacer(card)

    # --------------------------------------------------------
    # بخش ۴: موسیقی
    # --------------------------------------------------------

    def _build_music_section(self):
        """بخش موسیقی (پخش، لیست، حجم)."""
        card = self._make_section_card("music_section")

        # ---- نام آهنگ فعلی ----
        row1 = self._make_row(card)
        self.track_name_label = tk.Label(
            row1, text="", font=("Segoe UI", 10), anchor="w"
        )
        self.track_name_label.pack(side="left", padx=6, fill="x", expand=True)

        # ---- دکمه‌های کنترل ----
        row2 = self._make_row(card)
        btn_frame = tk.Frame(row2)
        btn_frame.pack(side="left", padx=6)

        self.prev_btn = self._make_icon_btn(btn_frame, "⏮", self._on_music_prev)
        self.prev_btn.pack(side="left", padx=2)

        self.play_btn = self._make_icon_btn(btn_frame, "▶", self._on_music_play)
        self.play_btn.pack(side="left", padx=2)

        self.next_btn = self._make_icon_btn(btn_frame, "⏭", self._on_music_next)
        self.next_btn.pack(side="left", padx=2)

        self.loop_btn = self._make_text_btn(btn_frame, "loop_off", self._on_music_loop)
        self.loop_btn.pack(side="left", padx=(10, 2))

        # ---- حجم صدا ----
        row3 = self._make_row(card)
        self.volume_label = tk.Label(row3, text="", font=("Segoe UI", 9), anchor="w")
        self.volume_label.pack(side="left", padx=6)

        self.volume_var = tk.DoubleVar(value=50)
        self.volume_slider = ttk.Scale(
            row3,
            from_=0,
            to=100,
            orient="horizontal",
            length=160,
            variable=self.volume_var,
            command=self._on_volume_change,
        )
        self.volume_slider.pack(side="left", padx=6)

        # ---- دکمه‌های مدیریت لیست ----
        row4 = self._make_row(card)
        btn_frame2 = tk.Frame(row4)
        btn_frame2.pack(side="left", padx=6)

        self.add_btn = self._make_text_btn(
            btn_frame2, "add_music", self._on_music_add, primary=True
        )
        self.add_btn.pack(side="left", padx=2)

        self.list_btn = self._make_text_btn(btn_frame2, "playlist", self._on_music_list)
        self.list_btn.pack(side="left", padx=2)

        self.clear_btn = self._make_text_btn(
            btn_frame2, "clear_music", self._on_music_clear, danger=True
        )
        self.clear_btn.pack(side="left", padx=2)

        # اگر pygame نیست، همه غیرفعال
        if not HAS_MUSIC:
            for w in (
                self.prev_btn,
                self.play_btn,
                self.next_btn,
                self.loop_btn,
                self.add_btn,
                self.list_btn,
                self.clear_btn,
            ):
                w.config(state="disabled")

        self._add_card_spacer(card)

    # --------------------------------------------------------
    # بخش ۵: تنظیمات بازی
    # --------------------------------------------------------

    def _build_game_section(self):
        """بخش تنظیمات بازی (حالت، زمان، دشواری، حروف)."""
        card = self._make_section_card("game_section")

        # ---- حالت ----
        row1 = self._make_row(card)
        self.mode_label = self._make_row_label(row1, "mode")
        self.mode_combo = self._make_combo(
            row1,
            MODE_OPTIONS,
            self.mode_var,
            self._on_mode_change,
        )

        # ---- زمان ----
        row2 = self._make_row(card)
        self.time_label = self._make_row_label(row2, "time")
        self.time_combo = self._make_combo(
            row2,
            TIME_OPTIONS,
            self.time_var,
            self._on_time_change,
        )

        # ---- دشواری ----
        row3 = self._make_row(card)
        self.diff_label = self._make_row_label(row3, "difficulty")
        self.diff_combo = self._make_combo(
            row3,
            DIFFICULTY_OPTIONS,
            self.diff_var,
            self._on_difficulty_change,
        )

        # ---- حالت حروف ----
        row4 = self._make_row(card)
        self.case_label = self._make_row_label(row4, "case")
        self.case_combo = self._make_combo(
            row4,
            CASE_OPTIONS,
            self.case_var,
            self._on_case_change,
        )

        self._add_card_spacer(card)

    # --------------------------------------------------------
    # بخش ۶: آمار
    # --------------------------------------------------------

    def _build_stats_section(self):
        """بخش آمار (ریست)."""
        card = self._make_section_card("stats_section")

        row = self._make_row(card)
        self.reset_btn = self._make_text_btn(
            row, "reset_stats", self._on_reset_stats, danger=True
        )
        self.reset_btn.pack(side="left", padx=6)

        self._add_card_spacer(card)

    # ========================================================
    # ۲) کمک‌کننده‌های ساخت ویجت
    # ========================================================

    def _make_section_card(self, title_key: str) -> tk.Frame:
        """
        ساخت یک کارت بخش (با عنوان).

        خروجی:
            Frame داخلی که باید ویجت‌ها را در آن pack کنی.
        """
        # ---- کارت بیرونی ----
        card = tk.Frame(self.inner, relief="flat", highlightthickness=1)
        card.pack(fill="x", padx=10, pady=(0, 12))

        # ---- عنوان بخش ----
        title = tk.Label(card, text="", font=("Segoe UI", 11, "bold"), anchor="w")
        title.pack(fill="x", padx=14, pady=(12, 6))
        title._text_key = title_key
        title._is_section_title = True

        return card

    def _make_row(self, parent) -> tk.Frame:
        """ساخت یک ردیف داخل کارت."""
        row = tk.Frame(parent)
        row.pack(fill="x", padx=14, pady=4)
        return row

    def _make_row_label(self, parent, text_key: str) -> tk.Label:
        """ساخت برچسب ردیف."""
        label = tk.Label(parent, text="", font=("Segoe UI", 10), anchor="w", width=18)
        label.pack(side="left", padx=(0, 8))
        label._text_key = text_key
        return label

    def _make_combo(self, parent, options, var, callback):
        """ساخت Combobox."""
        combo = ttk.Combobox(
            parent,
            textvariable=var,
            values=options,
            state="readonly",
            width=18,
            font=("Segoe UI", 9),
        )
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", callback)
        return combo

    def _make_text_btn(self, parent, text_key, command, primary=False, danger=False):
        """ساخت دکمه متنی."""
        btn = tk.Button(
            parent,
            text="",
            command=command,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            bd=0,
            padx=12,
            pady=5,
            relief="flat",
        )
        btn._text_key = text_key
        btn._kind = "danger" if danger else ("primary" if primary else "secondary")
        return btn

    def _make_icon_btn(self, parent, text, command):
        """ساخت دکمه آیکونی."""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            bd=0,
            padx=8,
            pady=4,
            relief="flat",
            width=3,
        )
        btn._kind = "secondary"
        return btn

    def _add_card_spacer(self, card):
        """فاصله انتهای کارت."""
        tk.Frame(card, height=10).pack()

    def _bind_mousewheel(self, widget):
        """اتصال اسکرول ماوس."""

        def on_wheel(event):
            if event.delta:
                widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                widget.yview_scroll(-1, "units")
            elif event.num == 5:
                widget.yview_scroll(1, "units")

        widget.bind("<MouseWheel>", on_wheel)
        widget.bind("<Button-4>", on_wheel)
        widget.bind("<Button-5>", on_wheel)

    # ========================================================
    # ۳) بارگذاری تنظیمات فعلی
    # ========================================================

    def _load_current_settings(self):
        """پر کردن ویجت‌ها با مقادیر فعلی از logic و app."""
        # ---- زبان رابط ----
        self.ui_lang_var.set(get_language())

        # ---- زبان دیکشنری ----
        self.word_lang_var.set(self.logic.word_manager.language)

        # ---- تم ----
        self.theme_var.set(self.theme.current_name())

        # ---- صدا ----
        self.sound_var.set(self.logic.sound_enabled)

        # ---- حالت ----
        self.mode_var.set(self._mode_to_display(self.logic.mode))

        # ---- زمان ----
        self.time_var.set(f"{self.logic.game_duration}s")

        # ---- دشواری ----
        self.diff_var.set(self.logic.difficulty.capitalize())

        # ---- حروف ----
        self.case_var.set(self.logic.case_mode.capitalize())

        # ---- فونت ----
        self.font_var.set(self.app.font_size_var.get())

        # ---- موسیقی ----
        self.volume_var.set(self.music.volume * 100)
        self._refresh_music_ui()

    def _mode_to_display(self, mode: str) -> str:
        """تبدیل mode داخلی به متن نمایشی."""
        return {"timed": "Timed", "endless": "Endless", "hardcore": "Hardcore"}.get(
            mode, "Timed"
        )

    # ========================================================
    # ۴) ترجمه مجدد
    # ========================================================

    def retranslate(self):
        """به‌روزرسانی همه‌ی متن‌ها."""
        self.title_label.config(text=t("settings_title"))

        # ---- عنوان بخش‌ها ----
        for card in self.inner.winfo_children():
            if isinstance(card, tk.Frame):
                for child in card.winfo_children():
                    if isinstance(child, tk.Label) and hasattr(
                        child, "_is_section_title"
                    ):
                        child.config(text=t(child._text_key))

        # ---- برچسب ردیف‌ها ----
        for label in (
            self.ui_lang_label,
            self.word_lang_label,
            self.theme_label,
            self.font_label,
            self.mode_label,
            self.time_label,
            self.diff_label,
            self.case_label,
        ):
            label.config(text=t(label._text_key))

        # ---- دکمه‌ها ----
        for btn in (
            self.loop_btn,
            self.add_btn,
            self.list_btn,
            self.clear_btn,
            self.reset_btn,
        ):
            btn.config(text=t(btn._text_key))

        # ---- چک‌باکس صدا ----
        self.sound_check.config(text=t("sound"))

        # ---- برچسب حجم ----
        self.volume_label.config(text=t("volume"))

        # ---- نام آهنگ ----
        self._refresh_music_ui()

        # ---- جهت ----
        self._apply_direction()

    def _apply_direction(self):
        """تنظیم جهت RTL/LTR."""
        anchor = "e" if is_rtl() else "w"

        self.title_label.config(anchor="center")
        for label in (
            self.ui_lang_label,
            self.word_lang_label,
            self.theme_label,
            self.font_label,
            self.mode_label,
            self.time_label,
            self.diff_label,
            self.case_label,
        ):
            label.config(anchor=anchor)

    # ========================================================
    # ۵) اعمال تم
    # ========================================================

    def apply_theme(self):
        """اعمال رنگ‌های تم فعلی."""
        t_ = self.theme.get_theme_dict()

        # ---- فریم‌ها ----
        self.configure(bg=t_["bg"])
        self.main.configure(bg=t_["bg"])
        self.canvas.configure(bg=t_["bg"])
        self.inner.configure(bg=t_["bg"])

        # ---- عنوان ----
        self.title_label.configure(bg=t_["bg"], fg=t_["title"])

        # ---- کارت‌ها ----
        for card in self.inner.winfo_children():
            if isinstance(card, tk.Frame):
                card.configure(bg=t_["panel"], highlightbackground=t_["border"])
                for child in card.winfo_children():
                    if isinstance(child, tk.Label):
                        child.configure(bg=t_["panel"], fg=t_["fg"])
                    elif isinstance(child, tk.Frame):
                        child.configure(bg=t_["panel"])
                        for sub in child.winfo_children():
                            if isinstance(sub, tk.Label):
                                sub.configure(bg=t_["panel"], fg=t_["fg"])
                            elif isinstance(sub, tk.Checkbutton):
                                sub.configure(
                                    bg=t_["panel"],
                                    fg=t_["fg"],
                                    activebackground=t_["panel"],
                                    activeforeground=t_["fg"],
                                    selectcolor=t_["input_bg"],
                                )
                            elif isinstance(sub, tk.Frame):
                                sub.configure(bg=t_["panel"])

        # ---- برچسب‌ها ----
        self.track_name_label.configure(bg=t_["panel"], fg=t_["fg"])
        self.volume_label.configure(bg=t_["panel"], fg=t_["muted"])

        # ---- دکمه‌ها ----
        for btn in (
            self.loop_btn,
            self.add_btn,
            self.list_btn,
            self.clear_btn,
            self.reset_btn,
        ):
            self._style_text_button(btn, btn._kind)

        for btn in (self.prev_btn, self.play_btn, self.next_btn):
            self._style_icon_button(btn)

    def _style_text_button(self, btn, kind):
        """اعمال رنگ دکمه متنی."""
        t_ = self.theme.get_theme_dict()
        if kind == "primary":
            bg, fg = t_["btn_primary"], t_["btn_primary_fg"]
        elif kind == "danger":
            bg, fg = t_["btn_danger"], t_["btn_danger_fg"]
        else:
            bg, fg = t_["btn_secondary"], t_["btn_secondary_fg"]
        btn.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    def _style_icon_button(self, btn):
        """اعمال رنگ دکمه آیکونی."""
        t_ = self.theme.get_theme_dict()
        btn.configure(
            bg=t_["btn_secondary"],
            fg=t_["btn_secondary_fg"],
            activebackground=t_["btn_secondary"],
            activeforeground=t_["btn_secondary_fg"],
        )

    # ========================================================
    # ۶) رویدادها — زبان
    # ========================================================

    def _on_ui_language_change(self, event=None):
        """تغییر زبان رابط."""
        new_lang = self.ui_lang_var.get()
        self.app.set_ui_language(new_lang)

    def _on_word_language_change(self, event=None):
        """تغییر زبان دیکشنری."""
        new_lang = self.word_lang_var.get()
        self.logic.set_word_language(new_lang)
        self.app.home_page._refresh_word_display()

    # ========================================================
    # ۷) رویدادها — ظاهر
    # ========================================================

    def _on_theme_change(self, event=None):
        """تغییر تم."""
        self.app.set_theme(self.theme_var.get())

    def _on_font_change(self, event=None):
        """تغییر فونت."""
        self.app.font_size_var.set(self.font_var.get())
        self.app.home_page._on_font_change()

    # ========================================================
    # ۸) رویدادها — صدا
    # ========================================================

    def _on_sound_toggle(self):
        """روشن/خاموش کردن صدا."""
        enabled = self.sound_var.get()
        self.logic.set_sound_enabled(enabled)
        self.app.sound_enabled = enabled
        self.app._update_sound_button()

    # ========================================================
    # ۹) رویدادها — موسیقی
    # ========================================================

    def _on_music_play(self):
        if not HAS_MUSIC:
            messagebox.showwarning(t("pygame_not_installed"), "pip install pygame")
            return
        if not self.music.playlist:
            self.app.set_status_message(t("playlist_empty"))
            return
        self.music.toggle_play_pause()
        self._refresh_music_ui()

    def _on_music_next(self):
        if HAS_MUSIC and self.music.playlist:
            self.music.next_track()
            self._refresh_music_ui()

    def _on_music_prev(self):
        if HAS_MUSIC and self.music.playlist:
            self.music.prev_track()
            self._refresh_music_ui()

    def _on_music_loop(self):
        mode = self.music.cycle_loop()
        # به‌روزرسانی متن دکمه
        loop_keys = {
            "Off": "loop_off",
            "One": "loop_one",
            "All": "loop_all",
        }
        self.loop_btn._text_key = loop_keys.get(mode, "loop_off")
        self.loop_btn.config(text=t(self.loop_btn._text_key))

    def _on_volume_change(self, value):
        self.music.set_volume(float(value) / 100.0)

    def _on_music_add(self):
        if not HAS_MUSIC:
            messagebox.showwarning(t("pygame_not_installed"), "pip install pygame")
            return

        paths = filedialog.askopenfilenames(
            title=t("select_music_files"),
            filetypes=[
                (t("audio_files"), "*.mp3 *.wav *.ogg *.flac *.m4a"),
                (t("all_files"), "*.*"),
            ],
        )
        if paths:
            added = self.music.add_tracks(list(paths))
            self.app.set_status_message(t("added_tracks", count=added))
            self._refresh_music_ui()

    def _on_music_clear(self):
        if not self.music.playlist:
            return
        if messagebox.askyesno(t("clear_music"), t("clear_playlist_confirm")):
            self.music.clear_playlist()
            self.app.set_status_message(t("playlist_cleared"))
            self._refresh_music_ui()

    def _on_music_list(self):
        """نمایش لیست پخش."""
        if not self.music.playlist:
            messagebox.showinfo(t("playlist"), t("playlist_empty"))
            return

        win = tk.Toplevel(self)
        win.title(t("playlist"))
        win.geometry("420x400")
        win.configure(bg=self.theme.get("bg"))
        win.transient(self)

        tk.Label(
            win,
            text=f"🎵  {t('playlist')}",
            font=("Segoe UI", 14, "bold"),
            bg=self.theme.get("bg"),
            fg=self.theme.get("title"),
        ).pack(pady=10)

        list_frame = tk.Frame(win, bg=self.theme.get("bg"))
        list_frame.pack(fill="both", expand=True, padx=14, pady=6)

        listbox = tk.Listbox(
            list_frame,
            font=("Consolas", 9),
            bg=self.theme.get("panel"),
            fg=self.theme.get("fg"),
            selectbackground=self.theme.get("title"),
            selectforeground="#ffffff",
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.theme.get("border"),
        )
        listbox.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
        scroll.pack(side="right", fill="y")
        listbox.configure(yscrollcommand=scroll.set)

        for i, path in enumerate(self.music.playlist):
            name = __import__("os").path.basename(path)
            prefix = "▶ " if i == self.music.current_index else "   "
            listbox.insert(tk.END, f"{prefix}{i + 1}. {name}")

        def play_selected():
            sel = listbox.curselection()
            if sel:
                self.music.play(sel[0])
                self._refresh_music_ui()
                win.destroy()

        def remove_selected():
            sel = listbox.curselection()
            if sel:
                self.music.remove_track(sel[0])
                listbox.delete(sel[0])
                self._refresh_music_ui()

        btns = tk.Frame(win, bg=self.theme.get("bg"))
        btns.pack(fill="x", padx=14, pady=10)

        tk.Button(
            btns,
            text=t("play_selected"),
            command=play_selected,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_primary"),
            fg="#ffffff",
            bd=0,
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left", padx=4)

        tk.Button(
            btns,
            text=t("remove_selected"),
            command=remove_selected,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_danger"),
            fg="#ffffff",
            bd=0,
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left", padx=4)

        tk.Button(
            btns,
            text=t("close"),
            command=win.destroy,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_secondary"),
            fg=self.theme.get("btn_secondary_fg"),
            bd=0,
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="right", padx=4)

    def _refresh_music_ui(self):
        """به‌روزرسانی نام آهنگ و دکمه پخش."""
        name = self.music.get_current_track_name()
        if len(name) > 40:
            name = name[:37] + "..."
        self.track_name_label.config(text=f"🎵 {name}")

        if self.music.is_playing and not self.music.is_paused:
            self.play_btn.config(text="⏸")
        else:
            self.play_btn.config(text="▶")

    # ========================================================
    # ۱۰) رویدادها — بازی
    # ========================================================

    def _on_mode_change(self, event=None):
        mode = self.mode_var.get().lower()
        self.logic.set_mode(mode)

        if mode in ("endless", "hardcore"):
            self.time_combo.config(state="disabled")
        else:
            self.time_combo.config(state="readonly")

        self.app.home_page._on_mode_change()

    def _on_time_change(self, event=None):
        value = self.time_var.get()
        if value == "Custom...":
            self.app.home_page._open_custom_time_dialog()
            return
        try:
            seconds = int(value.replace("s", ""))
        except ValueError:
            seconds = DEFAULT_DURATION
        self.logic.set_duration(seconds)
        self.app.home_page.time_var.set(value)

    def _on_difficulty_change(self, event=None):
        difficulty = self.diff_var.get().lower()
        self.logic.set_difficulty(difficulty)
        self.app.home_page.diff_var.set(self.diff_var.get())
        self.app.home_page._on_difficulty_change()

    def _on_case_change(self, event=None):
        self.logic.set_case_mode(self.case_var.get().lower())
        self.app.home_page.case_var.set(self.case_var.get())
        self.app.home_page._on_case_change()

    # ========================================================
    # ۱۱) رویدادها — آمار
    # ========================================================

    def _on_reset_stats(self):
        if not messagebox.askyesno(t("reset_stats"), t("reset_stats_confirm")):
            return

        self.logic.reset_stats()
        self.app.home_page._refresh_stats()
        self.app.home_page._refresh_history()
        self.app.set_status_message(t("stats_reset"))
