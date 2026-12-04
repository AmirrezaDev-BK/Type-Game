# -*- coding: utf-8 -*-
"""
🏠 ui_home.py — صفحه بازی (Home Page)
=======================================
این فایل کلاس HomePage را تعریف می‌کند که صفحه اصلی بازی است:
    - نمایش کلمه
    - کادر ورودی
    - آمار لحظه‌ای (امتیاز، WPM، دقت، کامبو، استریک، تایمر)
    - تنظیمات سریع (حالت، زمان، دشواری، حروف، فونت)
    - دکمه‌های شروع/توقف
    - لیست آخرین کلمات
    - پنل آمار (XP، رکوردها، کل زمان، بازی‌های اخیر)

این صفحه فقط «نمایش» است. منطق در game_logic.py است و
این فایل فقط state را می‌خواند و ویجت‌ها را به‌روز می‌کند.

ارتباط با app.py:
    app.py یک نمونه HomePage می‌سازد و به آن:
        - theme (ThemeManager)
        - logic (GameLogic)
        - on_settings_change (callback برای تغییر تنظیمات)
    می‌دهد.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    TIME_OPTIONS,
    MODE_OPTIONS,
    DIFFICULTY_OPTIONS,
    CASE_OPTIONS,
    FONT_OPTIONS,
    FONT_SIZE_MAP,
    MIN_CUSTOM_TIME,
    MAX_CUSTOM_TIME,
    DIFFICULTY_COLORS,
    WORD_LEVEL_EMOJIS,
)
from i18n import t, is_rtl, get_language
from theme_manager import ThemeManager
from game_logic import GameLogic, GameResult


class HomePage(tk.Frame):
    """
    صفحه بازی.

    پارامترهای سازنده:
        parent  : ویجت والد (معمولاً app.content)
        app     : نمونه App (برای دسترسی به theme، logic، music)
    """

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.theme: ThemeManager = app.theme
        self.logic: GameLogic = app.logic

        # ---- تنظیمات محلی (آینه‌ی مقادیر Comboboxها) ----
        self.mode_var = tk.StringVar(value="Timed")
        self.time_var = tk.StringVar(value="60s")
        self.diff_var = tk.StringVar(value="Medium")
        self.case_var = tk.StringVar(value="Lowercase")
        self.font_var = tk.StringVar(value="M")

        # ---- شناسه تایمر ----
        self.timer_id = None

        # ---- ساخت UI ----
        self._setup_ui()
        self.apply_theme()
        self.retranslate()

        # ---- شروع خودکار اولین بازی ----
        self.logic.start_game()
        self._refresh_word_display()
        self._refresh_stats()
        self._start_timer()

        # ---- انیمیشن ----
        self.animation_running = True
        self.animation_phase = 0.0
        self.last_color_change = 0.0
        self._animate_word()

    # ========================================================
    # ۱) ساخت UI
    # ========================================================

    def _setup_ui(self):
        """ساخت همه‌ی ویجت‌های صفحه بازی."""

        # ===== فریم اصلی =====
        self.main = tk.Frame(self)
        self.main.pack(fill="both", expand=True, padx=14, pady=14)

        # ===== نوار اطلاعات بالا =====
        self.info_frame = tk.Frame(self.main)
        self.info_frame.pack(fill="x", pady=(0, 6))

        self.time_label = self._make_stat(self.info_frame, "⏱️ 60s", width=8)
        self.time_label.pack(side="left", padx=3)

        self.score_label = self._make_stat(self.info_frame, "🎯 0", width=8)
        self.score_label.pack(side="left", padx=3)

        self.wpm_label = self._make_stat(self.info_frame, "⚡ 0 WPM", width=10)
        self.wpm_label.pack(side="left", padx=3)

        self.acc_label = self._make_stat(self.info_frame, "✅ 0%", width=8)
        self.acc_label.pack(side="left", padx=3)

        self.combo_label = self._make_stat(self.info_frame, "🔥 0x", width=7)
        self.combo_label.pack(side="left", padx=3)

        self.streak_label = self._make_stat(self.info_frame, "⭐ 0", width=7)
        self.streak_label.pack(side="left", padx=3)

        # ===== محتوای دو ستونه =====
        self.content = tk.Frame(self.main)
        self.content.pack(fill="both", expand=True)

        # ---- ستون چپ: بازی ----
        self.game_frame = tk.Frame(self.content)
        self.game_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self._setup_game_area()

        # ---- ستون راست: آمار ----
        self.side_frame = tk.Frame(self.content, width=320)
        self.side_frame.pack(side="right", fill="y")
        self.side_frame.pack_propagate(False)

        self._setup_stats_panel()

    def _setup_game_area(self):
        """ساخت ناحیه بازی (کلمه، ورودی، دکمه‌ها)."""

        # ===== نمایش کلمه =====
        self.word_outer = tk.Frame(self.game_frame)
        self.word_outer.pack(pady=18)

        self.level_indicator = tk.Label(self.word_outer, text="", font=("Segoe UI", 22))
        self.level_indicator.pack(side="left", padx=6)

        self.word_frame = tk.Frame(
            self.word_outer, relief="flat", bd=0, highlightthickness=2
        )
        self.word_frame.pack(side="left", padx=6)

        self.word_display = tk.Label(
            self.word_frame,
            text="Start",
            font=("Segoe UI", 50, "bold"),
            padx=40,
            pady=20,
        )
        self.word_display.pack()

        # ===== کادر ورودی =====
        self.input_entry = tk.Entry(
            self.game_frame,
            font=("Segoe UI", 20),
            width=28,
            justify="center",
            relief="flat",
            highlightthickness=2,
        )
        self.input_entry.pack(pady=14, ipady=8)
        self.input_entry.bind("<Return>", self._on_enter)
        self.input_entry.bind("<Key>", self._on_key_press)
        self.input_entry.focus_set()

        # ===== نوار پیشرفت =====
        style = ttk.Style()
        try:
            style.theme_use("default")
        except tk.TclError:
            pass

        self.progress = ttk.Progressbar(self.game_frame, length=500, mode="determinate")
        self.progress.pack(pady=(4, 10))

        # ===== پیام =====
        self.msg_label = tk.Label(
            self.game_frame, text="", font=("Segoe UI", 12, "bold")
        )
        self.msg_label.pack(pady=(0, 8))

        # ===== تنظیمات سریع =====
        self.settings_frame = tk.Frame(self.game_frame)
        self.settings_frame.pack(pady=6)

        self._make_combo(
            self.settings_frame,
            "mode",
            MODE_OPTIONS,
            self.mode_var,
            self._on_mode_change,
            width=10,
        )
        self.time_combo = self._make_combo(
            self.settings_frame,
            "time",
            TIME_OPTIONS,
            self.time_var,
            self._on_time_change,
            width=10,
        )
        self._make_combo(
            self.settings_frame,
            "difficulty",
            DIFFICULTY_OPTIONS,
            self.diff_var,
            self._on_difficulty_change,
            width=9,
        )
        self.case_combo = self._make_combo(
            self.settings_frame,
            "case",
            CASE_OPTIONS,
            self.case_var,
            self._on_case_change,
            width=11,
        )
        self._make_combo(
            self.settings_frame,
            "font",
            FONT_OPTIONS,
            self.font_var,
            self._on_font_change,
            width=5,
        )

        # ===== دکمه‌های عمل =====
        self.action_frame = tk.Frame(self.game_frame)
        self.action_frame.pack(pady=10)

        self.start_btn = self._make_btn(
            self.action_frame,
            "new_game",
            self._on_new_game,
            primary=True,
            width=14,
        )
        self.start_btn.pack(side="left", padx=5)

        self.pause_btn = self._make_btn(
            self.action_frame,
            "pause",
            self._on_toggle_pause,
            primary=False,
            width=12,
        )
        self.pause_btn.pack(side="left", padx=5)
        self.pause_btn.config(state="disabled")

        # ===== آخرین کلمات =====
        self.last_frame = tk.Frame(
            self.game_frame, relief="flat", bd=0, highlightthickness=1
        )
        self.last_frame.pack(pady=(10, 0), fill="x", padx=4)

        self.last_title = tk.Label(
            self.last_frame, text="", font=("Segoe UI", 10, "bold")
        )
        self.last_title.pack(anchor="w", padx=10, pady=(6, 0))

        self.last_text = tk.Text(
            self.last_frame,
            height=3,
            font=("Consolas", 9),
            relief="flat",
            wrap="word",
            bd=0,
            state="disabled",
        )
        self.last_text.pack(fill="x", padx=10, pady=(2, 8))

    def _setup_stats_panel(self):
        """ساخت پنل آمار سمت راست."""

        # ===== عنوان =====
        header = tk.Frame(self.side_frame)
        header.pack(fill="x", padx=14, pady=(4, 8))

        self.stats_title = tk.Label(header, text="", font=("Segoe UI", 15, "bold"))
        self.stats_title.pack(side="left")

        # ===== Canvas اسکرول‌دار =====
        self.stats_canvas = tk.Canvas(self.side_frame, highlightthickness=0, bd=0)
        self.stats_canvas.pack(side="left", fill="both", expand=True, padx=(4, 0))

        self.stats_scroll = ttk.Scrollbar(
            self.side_frame, orient="vertical", command=self.stats_canvas.yview
        )
        self.stats_scroll.pack(side="right", fill="y", padx=(0, 4))

        self.stats_canvas.configure(yscrollcommand=self.stats_scroll.set)

        self.stats_inner = tk.Frame(self.stats_canvas)
        self.stats_window = self.stats_canvas.create_window(
            (0, 0), window=self.stats_inner, anchor="nw"
        )

        self.stats_inner.bind(
            "<Configure>",
            lambda e: self.stats_canvas.configure(
                scrollregion=self.stats_canvas.bbox("all")
            ),
        )
        self.stats_canvas.bind(
            "<Configure>",
            lambda e: self.stats_canvas.itemconfig(self.stats_window, width=e.width),
        )

        self._bind_mousewheel(self.stats_canvas)

        # ===== کارت XP =====
        self.xp_card = self._make_card(self.stats_inner)
        self.xp_title = tk.Label(self.xp_card, text="", font=("Segoe UI", 10, "bold"))
        self.xp_title.pack(anchor="w", padx=14, pady=(12, 0))

        self.xp_label = tk.Label(self.xp_card, text="0", font=("Segoe UI", 28, "bold"))
        self.xp_label.pack(anchor="w", padx=14, pady=(2, 12))

        # ===== کارت رکوردها =====
        self.best_card = self._make_card(self.stats_inner)
        self.best_title = tk.Label(
            self.best_card, text="", font=("Segoe UI", 10, "bold")
        )
        self.best_title.pack(anchor="w", padx=14, pady=(12, 8))

        self.best_wpm_label = self._stat_row(self.best_card, "best_wpm", "0")
        self.best_score_label = self._stat_row(self.best_card, "best_score", "0")
        self.best_combo_label = self._stat_row(self.best_card, "max_combo", "0")
        self.best_streak_label = self._stat_row(self.best_card, "best_streak", "0")

        tk.Frame(self.best_card, height=8).pack()

        # ===== کارت کل زمان =====
        self.total_card = self._make_card(self.stats_inner)
        self.total_title = tk.Label(
            self.total_card, text="", font=("Segoe UI", 10, "bold")
        )
        self.total_title.pack(anchor="w", padx=14, pady=(12, 8))

        self.total_games_label = self._stat_row(self.total_card, "games", "0")
        self.total_words_label = self._stat_row(self.total_card, "words_typed", "0")
        self.total_time_label = self._stat_row(self.total_card, "time_played", "0m")
        self.total_avg_wpm_label = self._stat_row(self.total_card, "avg_wpm", "0")

        tk.Frame(self.total_card, height=8).pack()

        # ===== کارت بازی‌های اخیر =====
        self.history_card = self._make_card(self.stats_inner)
        self.history_title = tk.Label(
            self.history_card, text="", font=("Segoe UI", 10, "bold")
        )
        self.history_title.pack(anchor="w", padx=14, pady=(12, 6))

        self.history_text = tk.Text(
            self.history_card,
            height=10,
            font=("Consolas", 8),
            relief="flat",
            bd=0,
            wrap="word",
            padx=10,
            pady=6,
            state="disabled",
        )
        self.history_text.pack(fill="x", padx=14, pady=(0, 12))

    # ========================================================
    # ۲) کمک‌کننده‌های ساخت ویجت
    # ========================================================

    def _make_btn(
        self, parent, text_key, command, primary=False, danger=False, width=None
    ):
        """ساخت دکمه با کلید ترجمه (به جای متن ثابت)."""
        btn = tk.Button(
            parent,
            text="",  # متن در retranslate پر می‌شود
            command=command,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            bd=0,
            padx=10,
            pady=5,
            relief="flat",
        )
        if width:
            btn.config(width=width)
        btn._kind = "danger" if danger else ("primary" if primary else "secondary")
        btn._text_key = text_key
        return btn

    def _make_stat(self, parent, text, width=8):
        """ساخت برچسب آمار."""
        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            width=width,
            anchor="center",
        )

    def _make_combo(self, parent, label_key, options, var, callback, width=10):
        """ساخت Combobox با برچسب ترجمه‌شده."""
        frame = tk.Frame(parent)
        frame.pack(side="left", padx=6)

        label = tk.Label(frame, text="", font=("Segoe UI", 9, "bold"))
        label.pack(side="left", padx=(0, 4))
        label._text_key = label_key

        combo = ttk.Combobox(
            frame,
            textvariable=var,
            values=options,
            state="readonly",
            width=width,
            font=("Segoe UI", 9),
        )
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", callback)
        return combo

    def _make_card(self, parent):
        """ساخت کارت آمار."""
        card = tk.Frame(parent, relief="flat", highlightthickness=1)
        card.pack(fill="x", padx=10, pady=(0, 10))
        return card

    def _stat_row(self, parent, label_key, value):
        """ساخت یک ردیف آمار (برچسب + مقدار)."""
        row = tk.Frame(parent)
        row.pack(fill="x", padx=14, pady=3)

        label = tk.Label(row, text="", font=("Segoe UI", 9), anchor="w")
        label.pack(side="left")
        label._text_key = label_key

        value_lbl = tk.Label(row, text=value, font=("Consolas", 11, "bold"), anchor="e")
        value_lbl.pack(side="right")
        return value_lbl

    def _bind_mousewheel(self, widget):
        """اتصال اسکرول ماوس به canvas."""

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
    # ۳) ترجمه مجدد (وقتی زبان UI عوض می‌شود)
    # ========================================================

    def retranslate(self):
        """به‌روزرسانی همه‌ی متن‌های صفحه با زبان فعلی."""

        # ---- عنوان‌ها ----
        self.last_title.config(text=t("last_words"))
        self.stats_title.config(text=t("statistics"))
        self.xp_title.config(text=t("total_xp"))
        self.best_title.config(text=t("best_records"))
        self.total_title.config(text=t("all_time"))
        self.history_title.config(text=t("recent_games"))

        # ---- دکمه‌ها ----
        for btn in (self.start_btn, self.pause_btn):
            btn.config(text=t(btn._text_key))

        # ---- برچسب Comboboxها ----
        for frame in self.settings_frame.winfo_children():
            if isinstance(frame, tk.Frame):
                for sub in frame.winfo_children():
                    if isinstance(sub, tk.Label) and hasattr(sub, "_text_key"):
                        sub.config(text=t(sub._text_key) + ":")

        # ---- ردیف‌های آمار ----
        for card in (self.best_card, self.total_card):
            for child in card.winfo_children():
                if isinstance(child, tk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, tk.Label) and hasattr(sub, "_text_key"):
                            sub.config(text=t(sub._text_key))

        # ---- جهت راست‌به‌چپ ----
        self._apply_direction()

        # ---- به‌روزرسانی آمار ----
        self._refresh_stats()

    def _apply_direction(self):
        """تنظیم جهت ویجت‌ها بر اساس زبان (RTL/LTR)."""
        direction = "right" if is_rtl() else "left"
        anchor = "e" if is_rtl() else "w"

        # برچسب‌های آمار
        self.last_title.config(anchor=anchor)
        self.stats_title.config(anchor=anchor)
        self.xp_title.config(anchor=anchor)
        self.best_title.config(anchor=anchor)
        self.total_title.config(anchor=anchor)
        self.history_title.config(anchor=anchor)

        # کادر ورودی
        self.input_entry.config(justify="center")  # همیشه وسط

    # ========================================================
    # ۴) اعمال تم
    # ========================================================

    def apply_theme(self):
        """اعمال رنگ‌های تم فعلی به همه‌ی ویجت‌ها."""
        t_ = self.theme.get_theme_dict()

        # ---- فریم‌های اصلی ----
        for w in (
            self,
            self.main,
            self.info_frame,
            self.content,
            self.game_frame,
            self.word_outer,
            self.settings_frame,
            self.action_frame,
            self.side_frame,
            self.stats_inner,
        ):
            w.configure(bg=t_["bg"])

        self.stats_canvas.configure(bg=t_["bg"])

        # ---- کارت‌ها ----
        for panel in (
            self.last_frame,
            self.xp_card,
            self.best_card,
            self.total_card,
            self.history_card,
        ):
            panel.configure(bg=t_["panel"], highlightbackground=t_["border"])

        # ---- کلمه ----
        self.word_frame.configure(bg=t_["word_bg"], highlightbackground=t_["border"])
        self.word_display.configure(bg=t_["word_bg"], fg=self._current_word_color())
        self.level_indicator.configure(bg=t_["bg"])

        # ---- ورودی ----
        self.input_entry.configure(
            bg=t_["input_bg"],
            fg=t_["input_fg"],
            insertbackground=t_["input_fg"],
            highlightbackground=t_["border"],
            highlightcolor=t_["title"],
        )

        # ---- برچسب‌های آمار بالا ----
        self.time_label.configure(bg=t_["bg"], fg=t_["fg"])
        self.score_label.configure(bg=t_["bg"], fg=t_["fg"])
        self.wpm_label.configure(bg=t_["bg"], fg=t_["fg"])
        self.acc_label.configure(bg=t_["bg"], fg=t_["fg"])
        self.combo_label.configure(bg=t_["bg"], fg=t_["combo"])
        self.streak_label.configure(bg=t_["bg"], fg=t_["streak"])

        # ---- برچسب‌های Combobox ----
        for frame in self.settings_frame.winfo_children():
            if isinstance(frame, tk.Frame):
                frame.configure(bg=t_["bg"])
                for sub in frame.winfo_children():
                    if isinstance(sub, tk.Label):
                        sub.configure(bg=t_["bg"], fg=t_["fg"])

        # ---- کارت‌ها و ردیف‌ها ----
        for card in (self.xp_card, self.best_card, self.total_card, self.history_card):
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=t_["panel"], fg=t_["fg"])
                elif isinstance(child, tk.Frame):
                    child.configure(bg=t_["panel"])
                    for sub in child.winfo_children():
                        if isinstance(sub, tk.Label):
                            sub.configure(bg=t_["panel"], fg=t_["fg"])

        # ---- رنگ‌های خاص کارت‌ها ----
        self.xp_label.configure(bg=t_["panel"], fg=t_["title"])
        self.best_wpm_label.configure(bg=t_["panel"], fg=t_["title"])
        self.best_score_label.configure(bg=t_["panel"], fg=t_["correct"])
        self.best_combo_label.configure(bg=t_["panel"], fg=t_["combo"])
        self.best_streak_label.configure(bg=t_["panel"], fg=t_["streak"])

        # ---- متن‌ها ----
        self.history_text.configure(bg=t_["panel"], fg=t_["muted"])
        self.last_title.configure(bg=t_["panel"], fg=t_["muted"])
        self.last_text.configure(bg=t_["panel"], fg=t_["fg"])
        self.msg_label.configure(bg=t_["bg"], fg=t_["correct"])

        # ---- دکمه‌ها ----
        self._style_button(self.start_btn, "primary")
        self._style_button(self.pause_btn, "secondary")

        # ---- نوار پیشرفت ----
        style = ttk.Style()
        try:
            style.configure(
                "TProgressbar",
                troughcolor=t_["panel"],
                background=t_["title"],
                bordercolor=t_["border"],
                lightcolor=t_["title"],
                darkcolor=t_["title"],
                thickness=8,
            )
        except tk.TclError:
            pass

    def _style_button(self, btn, kind):
        """اعمال رنگ دکمه بر اساس نوع آن."""
        t_ = self.theme.get_theme_dict()
        if kind == "primary":
            bg, fg = t_["btn_primary"], t_["btn_primary_fg"]
        elif kind == "danger":
            bg, fg = t_["btn_danger"], t_["btn_danger_fg"]
        else:
            bg, fg = t_["btn_secondary"], t_["btn_secondary_fg"]
        btn.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    def _current_word_color(self):
        """رنگ کلمه فعلی بر اساس دشواری."""
        return self.logic.get_word_color()

    # ========================================================
    # ۵) رویدادها — تنظیمات
    # ========================================================

    def _on_mode_change(self, event=None):
        mode = self.mode_var.get().lower()
        self.logic.set_mode(mode)

        if mode == "hardcore":
            msg_key = "hardcore_mode"
            col = self.theme.get("wrong")
        elif mode == "endless":
            msg_key = "endless_mode"
            col = self.theme.get("title")
        else:
            msg_key = "timed_mode"
            col = self.theme.get("correct")

        # فعال/غیرفعال کردن Combobox زمان
        if mode in ("endless", "hardcore"):
            self.time_combo.config(state="disabled")
        else:
            self.time_combo.config(state="readonly")

        self.msg_label.config(text=t(msg_key), fg=col)

    def _on_time_change(self, event=None):
        value = self.time_var.get()

        if value == "Custom...":
            self._open_custom_time_dialog()
            return

        try:
            seconds = int(value.replace("s", ""))
        except ValueError:
            seconds = 60

        self.logic.set_duration(seconds)
        self.msg_label.config(
            text=t("duration_set", seconds=seconds),
            fg=self.theme.get("correct"),
        )

    def _open_custom_time_dialog(self):
        """دیالوگ زمان دلخواه."""
        dialog = tk.Toplevel(self)
        dialog.title(t("custom_time_title"))
        dialog.geometry("320x170")
        dialog.configure(bg=self.theme.get("bg"))
        dialog.transient(self)
        dialog.grab_set()
        dialog.resizable(False, False)

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 320) // 2
        y = (dialog.winfo_screenheight() - 170) // 2
        dialog.geometry(f"+{x}+{y}")

        tk.Label(
            dialog,
            text=t("custom_time_prompt"),
            font=("Segoe UI", 11, "bold"),
            bg=self.theme.get("bg"),
            fg=self.theme.get("fg"),
        ).pack(pady=(20, 10))

        entry_var = tk.StringVar(value=str(self.logic.game_duration))
        entry = tk.Entry(
            dialog,
            textvariable=entry_var,
            font=("Segoe UI", 14),
            width=10,
            justify="center",
            bg=self.theme.get("input_bg"),
            fg=self.theme.get("input_fg"),
            insertbackground=self.theme.get("input_fg"),
            relief="flat",
            highlightthickness=2,
            highlightbackground=self.theme.get("border"),
        )
        entry.pack(pady=6, ipady=6)
        entry.focus_set()
        entry.select_range(0, tk.END)

        def cancel():
            self.time_var.set(f"{self.logic.game_duration}s")
            dialog.destroy()

        def apply_custom():
            try:
                seconds = int(entry_var.get())
                seconds = max(MIN_CUSTOM_TIME, min(MAX_CUSTOM_TIME, seconds))
            except ValueError:
                seconds = 60

            self.logic.set_duration(seconds)

            # به‌روزرسانی گزینه‌های Combobox
            new_values = []
            for v in self.time_combo["values"]:
                if v == "Custom...":
                    continue
                if v.endswith("s") and v[:-1].isdigit():
                    new_values.append(v)
            new_values.append(f"{seconds}s")
            new_values = sorted(set(new_values), key=lambda x: int(x.replace("s", "")))
            new_values.append("Custom...")
            self.time_combo["values"] = new_values
            self.time_var.set(f"{seconds}s")

            self.msg_label.config(
                text=t("custom_duration", seconds=seconds),
                fg=self.theme.get("correct"),
            )
            dialog.destroy()

        btn_frame = tk.Frame(dialog, bg=self.theme.get("bg"))
        btn_frame.pack(pady=14)

        tk.Button(
            btn_frame,
            text=t("ok"),
            command=apply_custom,
            font=("Segoe UI", 10, "bold"),
            bg=self.theme.get("btn_primary"),
            fg=self.theme.get("btn_primary_fg"),
            bd=0,
            padx=20,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=6)

        tk.Button(
            btn_frame,
            text=t("cancel"),
            command=cancel,
            font=("Segoe UI", 10, "bold"),
            bg=self.theme.get("btn_secondary"),
            fg=self.theme.get("btn_secondary_fg"),
            bd=0,
            padx=20,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=6)

        entry.bind("<Return>", lambda e: apply_custom())
        dialog.bind("<Escape>", lambda e: cancel())

    def _on_difficulty_change(self, event=None):
        difficulty = self.diff_var.get().lower()
        self.logic.set_difficulty(difficulty)
        self.word_display.config(fg=self._current_word_color())

        label_key = f"difficulty_{difficulty}"
        self.msg_label.config(
            text=t("difficulty_set", level=t(label_key)),
            fg=self.theme.get("correct"),
        )

    def _on_case_change(self, event=None):
        self.logic.set_case_mode(self.case_var.get().lower())
        self.msg_label.config(
            text=t("case_set", mode=t(f"case_{self.case_var.get().lower()}")),
            fg=self.theme.get("correct"),
        )
        if self.logic.is_running and self.logic.current_word:
            self._refresh_word_display()

    def _on_font_change(self, event=None):
        size = FONT_SIZE_MAP.get(self.font_var.get(), 50)
        self.word_display.configure(font=("Segoe UI", size, "bold"))

    # ========================================================
    # ۶) رویدادها — بازی
    # ========================================================

    def _on_new_game(self):
        """شروع بازی جدید."""
        self.logic.start_game()
        self._refresh_word_display()
        self._refresh_stats()
        self._clear_input()
        self.input_entry.config(state="normal")
        self.input_entry.focus_set()
        self.pause_btn.config(state="normal")

        self.msg_label.config(text=t("type_the_words"), fg=self.theme.get("correct"))
        self._start_timer()

    def _on_toggle_pause(self):
        """توقف/ادامه بازی."""
        paused = self.logic.toggle_pause()

        if paused:
            self.pause_btn.config(text=t("resume"))
            self.msg_label.config(text=t("paused"), fg=self.theme.get("streak"))
            self.input_entry.config(state="disabled")
            self._stop_timer()
            self.animation_running = False
        else:
            self.pause_btn.config(text=t("pause"))
            self.msg_label.config(text=t("resumed"), fg=self.theme.get("correct"))
            self.input_entry.config(state="normal")
            self.input_entry.focus_set()
            self._start_timer()
            self.animation_running = True
            self._animate_word()

    def _on_key_press(self, event):
        """جلوگیری از تایپ در حالت pause."""
        if self.logic.is_paused or not self.logic.is_running:
            return "break"
        return None

    def _on_enter(self, event=None):
        """پردازش Enter (بررسی کلمه)."""
        if not self.logic.is_running or self.logic.is_paused:
            self._clear_input()
            return

        typed = self.input_entry.get().strip()
        if not typed:
            return

        result = self.logic.check_word(typed)
        self._handle_result(result)

    def _handle_result(self, result: GameResult):
        """پردازش نتیجه‌ی بررسی کلمه."""

        # ---- پیام ----
        if result.message_key:
            msg = t(result.message_key, **result.message_args)
            if result.correct:
                color = self.theme.get("combo" if result.combo % 5 == 0 else "correct")
            else:
                color = self.theme.get("wrong")
            self.msg_label.config(text=msg, fg=color)

        # ---- رنگ کلمه ----
        if result.correct:
            self.word_display.config(fg=self.theme.get("correct"))
        else:
            self.word_display.config(fg=self.theme.get("wrong"))

        # ---- به‌روزرسانی آمار ----
        self._refresh_stats()
        self._refresh_last_words()

        # ---- پاک کردن ورودی ----
        self._clear_input()

        # ---- پایان بازی؟ ----
        if result.game_over:
            self._on_game_over()
            return

        # ---- نمایش کلمه بعدی ----
        self._refresh_word_display()

    def _on_game_over(self):
        """پایان بازی."""
        stats = self.logic.game_over()

        self.input_entry.config(state="disabled")
        self.pause_btn.config(state="disabled")
        self.msg_label.config(text=t("game_over"), fg=self.theme.get("wrong"))

        self._stop_timer()
        self.animation_running = False

        # ---- به‌روزرسانی آمار ----
        self._refresh_stats()
        self._refresh_history()

        # ---- پیام پایان ----
        message = (
            f"{t('final_score')}: {stats['score']}\n"
            f"{t('final_words')}: {stats['words']}\n"
            f"{t('final_wpm')}: {stats['wpm']}\n"
            f"{t('final_accuracy')}: {stats['accuracy']}%\n"
            f"{t('final_best_streak')}: {stats['best_streak']}\n"
            f"{t('final_max_combo')}: {stats['max_combo']}\n"
            f"{t('final_xp_gained')}: {stats['session_xp']}\n"
            f"{t('final_total_xp')}: {stats['total_xp']}"
        )
        messagebox.showinfo(t("game_over_title"), message)

    # ========================================================
    # ۷) تایمر
    # ========================================================

    def _start_timer(self):
        """شروع حلقه تایمر."""
        self._stop_timer()
        self._tick()

    def _stop_timer(self):
        """توقف حلقه تایمر."""
        if self.timer_id is not None:
            try:
                self.after_cancel(self.timer_id)
            except Exception:
                pass
            self.timer_id = None

    def _tick(self):
        """یک قدم تایمر (هر ۱۰۰ms)."""
        if not self.logic.is_running or self.logic.is_paused:
            return

        # بررسی پایان زمان
        over = self.logic.tick(delta=0.1)

        # به‌روزرسانی نمایش
        if self.logic.mode not in ("endless", "hardcore"):
            self.time_label.config(text=f"⏱️ {max(0, int(self.logic.time_left))}s")
            self.progress["value"] = (
                (self.logic.game_duration - self.logic.time_left)
                / self.logic.game_duration
            ) * 100
        else:
            # حالت‌های جان‌دار
            remaining = self.logic.max_errors - self.logic.errors
            if self.logic.mode == "hardcore":
                self.time_label.config(text="💀 1 HP")
            else:
                self.time_label.config(text=f"❤️ {remaining}")

        if over:
            self._on_game_over()
            return

        # برنامه‌ریزی قدم بعدی
        self.timer_id = self.after(100, self._tick)

    # ========================================================
    # ۸) به‌روزرسانی نمایش
    # ========================================================

    def _refresh_word_display(self):
        """نمایش کلمه فعلی با رنگ مناسب."""
        word = self.logic.convert_case(self.logic.current_word)
        self.word_display.config(text=word, fg=self._current_word_color())

        if self.logic.difficulty == "mix":
            emoji = WORD_LEVEL_EMOJIS.get(self.logic.current_word_level, "")
            self.level_indicator.config(text=emoji)
        else:
            self.level_indicator.config(text="")

    def _refresh_stats(self):
        """به‌روزرسانی برچسب‌های آمار."""
        logic = self.logic

        self.score_label.config(text=f"🎯 {logic.score}")
        self.wpm_label.config(text=f"⚡ {logic.wpm} WPM")
        self.acc_label.config(text=f"✅ {logic.accuracy}%")
        self.combo_label.config(text=f"🔥 {logic.combo}x")
        self.streak_label.config(text=f"⭐ {logic.streak}")

        # کارت XP
        self.xp_label.config(text=str(logic.xp + logic.session_xp))

        # رکوردها
        self.best_wpm_label.config(text=str(logic.best_wpm))
        self.best_score_label.config(text=str(logic.best_score))
        self.best_combo_label.config(text=str(logic.best_combo_record))
        self.best_streak_label.config(text=str(logic.best_streak_record))

        # کل زمان
        self.total_games_label.config(text=str(logic.total_games))
        self.total_words_label.config(text=str(logic.total_words_all))
        minutes = int(logic.total_time_played // 60)
        self.total_time_label.config(text=f"{minutes}m")
        self.total_avg_wpm_label.config(text=str(logic.avg_wpm_all_time))

    def _refresh_last_words(self):
        """به‌روزرسانی لیست آخرین کلمات."""
        self.last_text.config(state="normal")
        self.last_text.delete(1.0, tk.END)

        for i, item in enumerate(self.logic.last_words[-8:], 1):
            emoji = WORD_LEVEL_EMOJIS.get(item["level"], "🟣")
            mark = "✅" if item["correct"] else "❌"
            self.last_text.insert(
                tk.END,
                f"{i}. {emoji} {item['word']} {mark}  ({item['time']:.1f}s)\n",
            )

        self.last_text.config(state="disabled")

    def _refresh_history(self):
        """به‌روزرسانی لیست بازی‌های اخیر."""
        self.history_text.config(state="normal")
        self.history_text.delete(1.0, tk.END)

        if self.logic.session_history:
            for s in self.logic.session_history[-10:][::-1]:
                self.history_text.insert(
                    tk.END,
                    f"{s['date']}  {s['mode'][:4]:<4}  "
                    f"{s['wpm']:>3} WPM  {s['accuracy']:>3}%\n",
                )
        else:
            self.history_text.insert(tk.END, t("no_games_yet") + "\n")

        self.history_text.config(state="disabled")

    def _clear_input(self):
        """پاک کردن کادر ورودی."""
        self.input_entry.delete(0, tk.END)

    # ========================================================
    # ۹) انیمیشن حاشیه کلمه
    # ========================================================

    def _animate_word(self):
        """انیمیشن درخشش حاشیه کلمه (فقط در تم‌های تاریک)."""
        if not self.logic.is_running or not self.animation_running:
            return

        import time as _time
        import math

        now = _time.time()
        if self.theme.is_dark() and (now - self.last_color_change) > 0.2:
            self.last_color_change = now
            self.animation_phase += 0.15
            intensity = 0.5 + 0.5 * math.sin(self.animation_phase)

            base = self._current_word_color()
            try:
                r = int(base[1:3], 16)
                g = int(base[3:5], 16)
                b = int(base[5:7], 16)
                brighten = int(60 * intensity)
                r = min(255, r + brighten)
                g = min(255, g + brighten)
                b = min(255, b + brighten)
                border = f"#{r:02x}{g:02x}{b:02x}"
            except Exception:
                border = self.theme.get("border")

            self.word_frame.configure(highlightbackground=border)

        self.after(100, self._animate_word)
