# -*- coding: utf-8 -*-
"""
📚 ui_learn.py — صفحه آموزش (Learn Page)
==========================================
این فایل کلاس LearnPage را تعریف می‌کند که صفحه آموزش است و
دو تب دارد:

    ۱) 🎮 آموزش بازی (GAME_TUTORIAL از config)
    — توضیح می‌دهد بازی چطور کار می‌کند: هدف، کامبو، استریک،
        حالت‌ها، دشواری، موسیقی، رکوردها

    ۲) ⌨️ آموزش تایپ (TYPING_TUTORIAL از config)
    — نکات و تمرین‌های تایپ: وضعیت دست، نگاه نکردن، دقت،
        تکرار، ارگونومی و ...

هر تب یک «کارت» دارد که یک آیتم (عنوان + توضیح) را نشان می‌دهد
و کاربر با دکمه‌های قبلی/بعدی/تصادفی بین آیتم‌ها حرکت می‌کند.

این صفحه فقط نمایش است. هیچ منطق بازی‌ای ندارد.
"""

import tkinter as tk
from tkinter import ttk

from config import GAME_TUTORIAL, TYPING_TUTORIAL
from i18n import is_rtl, t
from theme_manager import ThemeManager


class LearnPage(tk.Frame):
    """
    صفحه آموزش.

    پارامترهای سازنده:
        parent : ویجت والد (app.content)
        app    : نمونه App (برای دسترسی به theme و تغییر صفحه)
    """

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.theme: ThemeManager = app.theme

        # ---- اندیس فعلی در هر تب ----
        self.game_index = 0
        self.typing_index = 0

        # ---- تب فعال (0 = بازی، 1 = تایپ) ----
        self.active_tab = 0

        # ---- ساخت UI ----
        self._setup_ui()
        self.apply_theme()
        self.retranslate()

        # ---- نمایش اولین آیتم ----
        self._show_current_item()

    # ========================================================
    # ۱) ساخت UI
    # ========================================================

    def _setup_ui(self):
        """ساخت ویجت‌های صفحه آموزش."""

        # ===== فریم اصلی =====
        self.main = tk.Frame(self)
        self.main.pack(fill="both", expand=True, padx=20, pady=16)

        # ===== عنوان صفحه =====
        self.title_label = tk.Label(self.main, text="", font=("Segoe UI", 20, "bold"))
        self.title_label.pack(pady=(0, 14))

        # ===== نوار تب =====
        self.tab_frame = tk.Frame(self.main)
        self.tab_frame.pack(fill="x", pady=(0, 12))

        self.game_tab_btn = self._make_tab_btn(
            self.tab_frame,
            "learn_game_tab",
            lambda: self._switch_tab(0),
        )
        self.game_tab_btn.pack(side="left", padx=(0, 8))

        self.typing_tab_btn = self._make_tab_btn(
            self.tab_frame,
            "learn_typing_tab",
            lambda: self._switch_tab(1),
        )
        self.typing_tab_btn.pack(side="left")

        # ===== کارت محتوا =====
        self.card = tk.Frame(self.main, relief="flat", highlightthickness=2)
        self.card.pack(fill="both", expand=True, pady=(0, 14))

        # ---- شمارنده ----
        self.counter_label = tk.Label(self.card, text="", font=("Segoe UI", 9, "bold"))
        self.counter_label.pack(pady=(20, 6))

        # ---- عنوان آیتم ----
        self.item_title = tk.Label(
            self.card,
            text="",
            font=("Segoe UI", 16, "bold"),
            wraplength=700,
            justify="center",
        )
        self.item_title.pack(pady=(6, 12), padx=30)

        # ---- متن آیتم ----
        self.item_body = tk.Label(
            self.card,
            text="",
            font=("Segoe UI", 12),
            wraplength=700,
            justify="center",
        )
        self.item_body.pack(pady=(0, 20), padx=30, expand=True)

        # ===== دکمه‌های ناوبری =====
        self.nav_frame = tk.Frame(self.main)
        self.nav_frame.pack(pady=(0, 6))

        self.prev_btn = self._make_nav_btn(
            self.nav_frame, "prev", self._on_prev, primary=False
        )
        self.prev_btn.pack(side="left", padx=6)

        self.random_btn = self._make_nav_btn(
            self.nav_frame, "random", self._on_random, primary=False
        )
        self.random_btn.pack(side="left", padx=6)

        self.next_btn = self._make_nav_btn(
            self.nav_frame, "next", self._on_next, primary=True
        )
        self.next_btn.pack(side="left", padx=6)

        # ===== راهنمای کلیدهای میانبر =====
        self.hint_label = tk.Label(
            self.main,
            text="← / →  ·  Space",
            font=("Segoe UI", 8),
        )
        self.hint_label.pack(pady=(8, 0))

        # ===== اتصال کلیدهای میانبر =====
        self.bind_all(
            "<Left>", lambda e: self._on_prev() if self.winfo_ismapped() else None
        )
        self.bind_all(
            "<Right>", lambda e: self._on_next() if self.winfo_ismapped() else None
        )
        self.bind_all(
            "<space>", lambda e: self._on_next() if self.winfo_ismapped() else None
        )

    def _make_tab_btn(self, parent, text_key, command):
        """ساخت دکمه تب."""
        btn = tk.Button(
            parent,
            text="",
            command=command,
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            bd=0,
            padx=20,
            pady=8,
            relief="flat",
        )
        btn._text_key = text_key
        return btn

    def _make_nav_btn(self, parent, text_key, command, primary=False):
        """ساخت دکمه ناوبری."""
        btn = tk.Button(
            parent,
            text="",
            command=command,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            bd=0,
            padx=18,
            pady=7,
            relief="flat",
        )
        btn._text_key = text_key
        btn._kind = "primary" if primary else "secondary"
        return btn

    # ========================================================
    # ۲) ترجمه مجدد
    # ========================================================

    def retranslate(self):
        """به‌روزرسانی متن‌ها با زبان فعلی."""
        self.title_label.config(text=t("learn_title"))

        self.game_tab_btn.config(text=t("learn_game_tab"))
        self.typing_tab_btn.config(text=t("learn_typing_tab"))

        self.prev_btn.config(text=t("prev"))
        self.random_btn.config(text=t("random"))
        self.next_btn.config(text=t("next"))

        # به‌روزرسانی محتوای کارت (چون عنوان/متن عوض می‌شود)
        self._show_current_item()

        # جهت
        self._apply_direction()

    def _apply_direction(self):
        """تنظیم جهت ویجت‌ها برای RTL/LTR."""
        anchor = "e" if is_rtl() else "w"

        self.title_label.config(anchor="center")  # همیشه وسط
        self.counter_label.config(anchor="center")
        self.item_title.config(anchor="center", justify="center")
        self.item_body.config(anchor="center", justify="center")

    # ========================================================
    # ۳) اعمال تم
    # ========================================================

    def apply_theme(self):
        """اعمال رنگ‌های تم فعلی."""
        t_ = self.theme.get_theme_dict()

        # ---- فریم‌ها ----
        for w in (self, self.main, self.tab_frame, self.nav_frame):
            w.configure(bg=t_["bg"])

        # ---- کارت ----
        self.card.configure(bg=t_["panel"], highlightbackground=t_["border"])

        # ---- برچسب‌ها ----
        self.title_label.configure(bg=t_["bg"], fg=t_["title"])
        self.counter_label.configure(bg=t_["panel"], fg=t_["muted"])
        self.item_title.configure(bg=t_["panel"], fg=t_["title"])
        self.item_body.configure(bg=t_["panel"], fg=t_["fg"])
        self.hint_label.configure(bg=t_["bg"], fg=t_["muted"])

        # ---- دکمه‌های تب ----
        self._style_tab_button(self.game_tab_btn, self.active_tab == 0)
        self._style_tab_button(self.typing_tab_btn, self.active_tab == 1)

        # ---- دکمه‌های ناوبری ----
        self._style_nav_button(self.prev_btn, "secondary")
        self._style_nav_button(self.random_btn, "secondary")
        self._style_nav_button(self.next_btn, "primary")

    def _style_tab_button(self, btn, active):
        """اعمال رنگ دکمه تب (فعال یا غیرفعال)."""
        t_ = self.theme.get_theme_dict()
        if active:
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

    def _style_nav_button(self, btn, kind):
        """اعمال رنگ دکمه ناوبری."""
        t_ = self.theme.get_theme_dict()
        if kind == "primary":
            bg, fg = t_["btn_primary"], t_["btn_primary_fg"]
        else:
            bg, fg = t_["btn_secondary"], t_["btn_secondary_fg"]
        btn.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    # ========================================================
    # ۴) تغییر تب
    # ========================================================

    def _switch_tab(self, tab_index: int):
        """جابه‌جایی بین تب بازی و تایپ."""
        if tab_index == self.active_tab:
            return

        self.active_tab = tab_index

        # به‌روزرسانی رنگ دکمه‌های تب
        self._style_tab_button(self.game_tab_btn, tab_index == 0)
        self._style_tab_button(self.typing_tab_btn, tab_index == 1)

        # نمایش آیتم فعلی تب جدید
        self._show_current_item()

    # ========================================================
    # ۵) نمایش آیتم فعلی
    # ========================================================

    def _get_current_list(self) -> list:
        """برگرداندن لیست آیتم‌های تب فعال."""
        return GAME_TUTORIAL if self.active_tab == 0 else TYPING_TUTORIAL

    def _get_current_index(self) -> int:
        """برگرداندن اندیس فعلی تب فعال."""
        return self.game_index if self.active_tab == 0 else self.typing_index

    def _set_current_index(self, index: int):
        """تنظیم اندیس تب فعال."""
        if self.active_tab == 0:
            self.game_index = index
        else:
            self.typing_index = index

    def _show_current_item(self):
        """نمایش آیتم فعلی در کارت."""
        items = self._get_current_list()
        if not items:
            return

        index = self._get_current_index()
        if not (0 <= index < len(items)):
            index = 0
            self._set_current_index(0)

        title, body = items[index]

        # عنوان و متن
        self.item_title.config(text=title)
        self.item_body.config(text=body)

        # شمارنده
        self.counter_label.config(
            text=t("tip_counter", current=index + 1, total=len(items))
        )

    # ========================================================
    # ۶) ناوبری
    # ========================================================

    def _on_prev(self):
        """آیتم قبلی."""
        items = self._get_current_list()
        if not items:
            return

        index = self._get_current_index()
        new_index = (index - 1) % len(items)
        self._set_current_index(new_index)
        self._show_current_item()

    def _on_next(self):
        """آیتم بعدی."""
        items = self._get_current_list()
        if not items:
            return

        index = self._get_current_index()
        new_index = (index + 1) % len(items)
        self._set_current_index(new_index)
        self._show_current_item()

    def _on_random(self):
        """آیتم تصادفی."""
        import random

        items = self._get_current_list()
        if not items:
            return

        new_index = random.randint(0, len(items) - 1)
        self._set_current_index(new_index)
        self._show_current_item()
