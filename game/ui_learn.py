# -*- coding: utf-8 -*-
"""
📚 ui_learn.py — صفحه آموزش (Learn Page)
==========================================
این فایل کلاس LearnPage را تعریف می‌کند که صفحه آموزش است و
دو تب دارد:

    ۱) 🎮 آموزش بازی (GAME_TUTORIAL_KEYS از config)
    ۲) ⌨️ آموزش تایپ (TYPING_TUTORIAL_KEYS از config)

هر تب یک «کارت» دارد که یک آیتم (عنوان + توضیح) را نشان می‌دهد.
عنوان و توضیح با t() از i18n.py ترجمه می‌شوند.

نکته مهم:
    در config.py فقط کلیدها هستند (مثل "game_tut_1_title").
    متن کامل در i18n.py است.
    این فایل با t() کلیدها را به متن ترجمه‌شده تبدیل می‌کند.
"""

import tkinter as tk
from tkinter import ttk
import random

from config import GAME_TUTORIAL_KEYS, TYPING_TUTORIAL_KEYS
from i18n import t, is_rtl
from theme_manager import ThemeManager


class LearnPage(tk.Frame):
    """
    صفحه آموزش.

    پارامترهای سازنده:
        parent : ویجت والد (app.content)
        app    : نمونه App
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
        self.bind_all("<Left>", self._on_key_prev)
        self.bind_all("<Right>", self._on_key_next)
        self.bind_all("<space>", self._on_key_next)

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
    # ۲) کلیدهای میانبر (فقط وقتی صفحه فعال است)
    # ========================================================

    def _is_active_page(self) -> bool:
        """آیا این صفحه الان نمایش داده شده است؟"""
        return self.app.current_page == "learn"

    def _on_key_prev(self, event=None):
        if self._is_active_page():
            self._on_prev()

    def _on_key_next(self, event=None):
        if self._is_active_page():
            self._on_next()

    # ========================================================
    # ۳) ترجمه مجدد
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
        self.title_label.config(anchor="center")
        self.counter_label.config(anchor="center")
        self.item_title.config(anchor="center", justify="center")
        self.item_body.config(anchor="center", justify="center")

    # ========================================================
    # ۴) اعمال تم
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
    # ۵) تغییر تب
    # ========================================================

    def _switch_tab(self, tab_index: int):
        """جابه‌جایی بین تب بازی و تایپ."""
        if tab_index == self.active_tab:
            return

        self.active_tab = tab_index

        self._style_tab_button(self.game_tab_btn, tab_index == 0)
        self._style_tab_button(self.typing_tab_btn, tab_index == 1)

        self._show_current_item()

    # ========================================================
    # ۶) نمایش آیتم فعلی
    # ========================================================

    def _get_current_keys(self) -> list:
        """
        برگرداندن لیست کلیدهای تب فعال.

        خروجی:
            لیستی از تاپل‌های (کلید عنوان, کلید متن)
        """
        return GAME_TUTORIAL_KEYS if self.active_tab == 0 else TYPING_TUTORIAL_KEYS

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
        keys = self._get_current_keys()
        if not keys:
            return

        index = self._get_current_index()
        if not (0 <= index < len(keys)):
            index = 0
            self._set_current_index(0)

        title_key, body_key = keys[index]

        # ترجمه با t()
        title_text = t(title_key)
        body_text = t(body_key)

        self.item_title.config(text=title_text)
        self.item_body.config(text=body_text)

        self.counter_label.config(
            text=t("tip_counter", current=index + 1, total=len(keys))
        )

    # ========================================================
    # ۷) ناوبری
    # ========================================================

    def _on_prev(self):
        """آیتم قبلی."""
        keys = self._get_current_keys()
        if not keys:
            return

        index = self._get_current_index()
        new_index = (index - 1) % len(keys)
        self._set_current_index(new_index)
        self._show_current_item()

    def _on_next(self):
        """آیتم بعدی."""
        keys = self._get_current_keys()
        if not keys:
            return

        index = self._get_current_index()
        new_index = (index + 1) % len(keys)
        self._set_current_index(new_index)
        self._show_current_item()

    def _on_random(self):
        """آیتم تصادفی."""
        keys = self._get_current_keys()
        if not keys:
            return

        new_index = random.randint(0, len(keys) - 1)
        self._set_current_index(new_index)
        self._show_current_item()
