# -*- coding: utf-8 -*-
"""
⌨️ Typing Game Pro
------------------
A feature-rich English typing game with music player.
Cross-platform: Windows / Linux / macOS
"""

import math
import os
import random
import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

# ============================================================
# SOUND (اختیاری / Optional)
# ============================================================
try:
    import winsound

    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False


def play_beep(freq: int, duration: int):
    """پخش بیپ اگر سیستم پشتیبانی کنه / Play a beep if supported."""
    if not HAS_SOUND:
        return
    try:
        winsound.Beep(freq, duration)
    except Exception:
        pass


# ============================================================
# MUSIC (اختیاری / Optional)
# ============================================================
try:
    import pygame

    HAS_MUSIC = True
except ImportError:
    HAS_MUSIC = False


# ============================================================
# FILE PATHS
# ============================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORD_FILE = os.path.join(SCRIPT_DIR, "GAME.txt")


# ============================================================
# THEME MANAGER
# ============================================================


class ThemeManager:
    """مدیریت ۶ تم رنگی / Manages 6 color themes."""

    THEME_NAMES = ["Dark", "Light", "Ocean", "Sakura", "Forest", "Dracula"]

    def __init__(self):
        self.current_theme = "dark"
        self.themes = {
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

    def get(self, key: str) -> str:
        return self.themes[self.current_theme].get(key, "#ffffff")

    def set_theme(self, name: str):
        name = name.lower()
        if name in self.themes:
            self.current_theme = name

    def next_theme(self) -> str:
        keys = list(self.themes.keys())
        idx = keys.index(self.current_theme)
        self.current_theme = keys[(idx + 1) % len(keys)]
        return self.current_theme

    def current_name(self) -> str:
        return self.current_theme.title()

    def is_dark(self) -> bool:
        return self.current_theme in ("dark", "ocean", "sakura", "forest", "dracula")


# ============================================================
# CONSTANTS
# ============================================================

DIFFICULTY_COLORS = {
    "easy": "#3fb950",
    "medium": "#e3b341",
    "hard": "#f85149",
    "mix": "#a371f7",
}

DIFFICULTY_LABELS = {
    "easy": "🟢 Easy",
    "medium": "🟠 Medium",
    "hard": "🔴 Hard",
    "mix": "🟣 Mix",
}

WORD_LEVEL_EMOJIS = {"easy": "🟢", "medium": "🟠", "hard": "🔴"}


# ============================================================
# WORD MANAGER
# ============================================================


class WordManager:
    """بارگذاری و دستهبندی کلمات / Loads and categorizes words."""

    def __init__(self):
        self.easy_words = []
        self.medium_words = []
        self.hard_words = []
        self.load_words()

    def load_words(self):
        try:
            with open(WORD_FILE, "r", encoding="utf-8") as f:
                all_words = [line.strip() for line in f if line.strip()]
            for word in all_words:
                length = len(word)
                if length <= 3:
                    self.easy_words.append(word)
                elif length <= 8:
                    self.medium_words.append(word)
                else:
                    self.hard_words.append(word)
            print(
                f"✅ Loaded: Easy={len(self.easy_words)}, "
                f"Medium={len(self.medium_words)}, Hard={len(self.hard_words)}"
            )
        except FileNotFoundError:
            print("❌ GAME.txt not found! Using default words.")
            self.use_default_words()

    def use_default_words(self):
        default = [
            "a",
            "an",
            "at",
            "be",
            "by",
            "do",
            "go",
            "he",
            "if",
            "in",
            "is",
            "it",
            "me",
            "my",
            "no",
            "of",
            "on",
            "or",
            "so",
            "to",
            "cat",
            "dog",
            "run",
            "big",
            "red",
            "blue",
            "code",
            "game",
            "key",
            "type",
            "word",
            "python",
            "computer",
            "keyboard",
        ]
        for word in default:
            length = len(word)
            if length <= 3:
                self.easy_words.append(word)
            elif length <= 8:
                self.medium_words.append(word)
            else:
                self.hard_words.append(word)

    def get_random_word(self, difficulty: str = "medium"):
        if difficulty == "mix":
            level = random.choice(["easy", "medium", "hard"])
            words = {
                "easy": self.easy_words,
                "medium": self.medium_words,
                "hard": self.hard_words,
            }[level]
            if not words:
                return "hello", "easy"
            return random.choice(words), level

        words = {
            "easy": self.easy_words,
            "medium": self.medium_words,
            "hard": self.hard_words,
        }.get(difficulty, self.medium_words)

        if not words:
            return "hello", "medium"
        return random.choice(words), difficulty


# ============================================================
# MUSIC PLAYER
# ============================================================


class MusicPlayer:
    """پخشکننده موسیقی پسزمینه / Background music player."""

    LOOP_OFF = "Off"
    LOOP_ONE = "One"
    LOOP_ALL = "All"

    def __init__(self):
        self.available = HAS_MUSIC
        self.playlist = []
        self.current_index = -1
        self.is_playing = False
        self.is_paused = False
        self.loop_mode = self.LOOP_OFF
        self.volume = 0.5

        if self.available:
            try:
                pygame.mixer.init()
                pygame.mixer.music.set_volume(self.volume)
            except Exception as e:
                print(f"⚠️ pygame.mixer failed: {e}")
                self.available = False

    def add_tracks(self, paths: list) -> int:
        added = 0
        for path in paths:
            if path and path not in self.playlist:
                self.playlist.append(path)
                added += 1
        if self.current_index < 0 and self.playlist:
            self.current_index = 0
        return added

    def remove_track(self, index: int):
        if 0 <= index < len(self.playlist):
            if index == self.current_index:
                self.stop()
            self.playlist.pop(index)
            if self.current_index >= len(self.playlist):
                self.current_index = len(self.playlist) - 1
            if not self.playlist:
                self.current_index = -1

    def clear_playlist(self):
        self.stop()
        self.playlist.clear()
        self.current_index = -1

    def get_current_track_name(self) -> str:
        if 0 <= self.current_index < len(self.playlist):
            return os.path.basename(self.playlist[self.current_index])
        return "—"

    def play(self, index: int = None):
        if not self.available or not self.playlist:
            return
        if index is not None and 0 <= index < len(self.playlist):
            self.current_index = index
        if not (0 <= self.current_index < len(self.playlist)):
            return
        try:
            path = self.playlist[self.current_index]
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            self.is_playing = True
            self.is_paused = False
        except Exception as e:
            print(f"⚠️ Play error: {e}")
            self.is_playing = False

    def pause(self):
        if self.available and self.is_playing and not self.is_paused:
            try:
                pygame.mixer.music.pause()
                self.is_paused = True
            except Exception:
                pass

    def resume(self):
        if self.available and self.is_playing and self.is_paused:
            try:
                pygame.mixer.music.unpause()
                self.is_paused = False
            except Exception:
                pass

    def toggle_play_pause(self):
        if self.is_playing and not self.is_paused:
            self.pause()
        elif self.is_playing and self.is_paused:
            self.resume()
        else:
            self.play()

    def stop(self):
        if not self.available:
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.is_playing = False
        self.is_paused = False

    def next_track(self):
        if not self.playlist:
            return
        if self.loop_mode == self.LOOP_ONE:
            self.play(self.current_index)
            return
        next_idx = (self.current_index + 1) % len(self.playlist)
        if next_idx == 0 and self.loop_mode == self.LOOP_OFF:
            self.stop()
            return
        self.play(next_idx)

    def prev_track(self):
        if not self.playlist:
            return
        prev_idx = (self.current_index - 1) % len(self.playlist)
        self.play(prev_idx)

    def cycle_loop(self) -> str:
        order = [self.LOOP_OFF, self.LOOP_ONE, self.LOOP_ALL]
        idx = order.index(self.loop_mode)
        self.loop_mode = order[(idx + 1) % len(order)]
        return self.loop_mode

    def set_volume(self, value: float):
        self.volume = max(0.0, min(1.0, value))
        if self.available:
            try:
                pygame.mixer.music.set_volume(self.volume)
            except Exception:
                pass

    def check_track_end(self):
        if not self.available or not self.is_playing:
            return
        try:
            if not pygame.mixer.music.get_busy() and not self.is_paused:
                if self.loop_mode == self.LOOP_ONE:
                    self.play(self.current_index)
                elif self.loop_mode == self.LOOP_ALL:
                    self.next_track()
                else:
                    if self.current_index + 1 < len(self.playlist):
                        self.play(self.current_index + 1)
                    else:
                        self.is_playing = False
        except Exception:
            pass


# ============================================================
# MAIN GAME
# ============================================================


class TypingGame:
    """کلاس اصلی بازی / Main game class."""

    session_history = []

    # ========================================================
    # TYPING TIPS (نکات تایپ)
    # ========================================================
    TYPING_TIPS = [
        "🖐️ Keep your fingers on the home row (ASDF JKL;).",
        "👀 Don't look at the keyboard — trust your muscle memory.",
        "🎯 Accuracy first, speed second. Speed follows accuracy.",
        "🧘 Relax your shoulders and wrists while typing.",
        "⌨️ Use all 10 fingers — not just your index fingers.",
        "🔁 Practice the same words repeatedly to build speed.",
        "⏱️ Take short breaks every 15–20 minutes.",
        "🎵 Listen to instrumental music for better focus.",
        "💧 Stay hydrated — dehydration slows reaction time.",
        "📏 Sit up straight, elbows at 90 degrees.",
        "👁️ Look at the screen, not at your hands.",
        "🚀 Start slow, then gradually increase your speed.",
        "🎯 Focus on problem keys (Q, Z, P) with extra practice.",
        "🔄 Use both Shift keys — left for right hand, right for left.",
        "💪 Build rhythm, not just raw speed.",
        "🧠 Visualize the word before typing it.",
        "⏸️ Pause when frustrated — frustration causes errors.",
        "🎮 Play daily for 10–15 minutes, not 2 hours once a week.",
        "✍️ Keep your wrists floating, not resting on the desk.",
        "🌟 Celebrate small improvements — motivation matters!",
    ]

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("⌨️ Typing Game Pro")
        self.root.geometry("1150x880")
        self.root.minsize(1050, 720)
        self.root.resizable(True, True)

        # Managers
        self.word_manager = WordManager()
        self.theme = ThemeManager()
        self.music = MusicPlayer()

        # Sound
        self.sound_enabled = HAS_SOUND

        # Current word
        self.current_word = ""
        self.current_word_level = "medium"

        # Game stats
        self.score = 0
        self.total = 0
        self.correct = 0
        self.words_typed = 0
        self.time_left = 60
        self.game_duration = 60
        self.is_running = False
        self.is_paused = False
        self.difficulty = "medium"
        self.mode = "timed"
        self.case_mode = "lowercase"
        self.start_time = 0
        self.word_start = 0
        self.last_words = []

        # Combo & streak
        self.combo = 0
        self.max_combo = 0
        self.streak = 0
        self.best_streak = 0
        self.errors = 0
        self.max_errors = 3

        # XP
        self.xp = 0
        self.session_xp = 0

        # Best records
        self.best_wpm = 0
        self.best_score = 0
        self.best_combo_record = 0

        # All-time totals
        self.total_games = 0
        self.total_words_all = 0
        self.total_time_played = 0
        self.total_wpm_sum = 0

        # UI
        self.font_size = 50
        self.is_fullscreen = False
        self.animation_phase = 0
        self.animation_running = False
        self.last_color_change = 0

        # Tips state
        self._tip_index = 0

        # Build UI
        self.setup_ui()
        self.apply_theme()
        self.update_stats_display()
        self.start_game()

        # Shortcuts
        self.root.bind("<Control-s>", lambda e: self.toggle_sound())
        self.root.bind("<Control-t>", lambda e: self.toggle_theme())
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen())

        # Music end check loop
        self._check_music_end()

    # --------------------------------------------------------
    # UI SETUP
    # --------------------------------------------------------

    def setup_ui(self):
        """ساخت همه اجزای رابط / Build all UI widgets."""

        # ===== MAIN FRAME =====
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=14, pady=14)

        # ===== TOP BAR =====
        self.top_frame = tk.Frame(self.main_frame)
        self.top_frame.pack(fill="x", pady=(0, 8))

        self.title_label = tk.Label(
            self.top_frame,
            text="⌨️  TYPING GAME PRO",
            font=("Segoe UI", 22, "bold"),
        )
        self.title_label.pack(side="left", padx=4)

        btn_bar = tk.Frame(self.top_frame)
        btn_bar.pack(side="right")

        self.sound_btn = self._make_btn(
            btn_bar, "🔊 Sound", self.toggle_sound, width=10
        )
        self.sound_btn.pack(side="left", padx=4)

        self.fullscreen_btn = self._make_btn(
            btn_bar, "⛶ Full", self.toggle_fullscreen, width=8
        )
        self.fullscreen_btn.pack(side="left", padx=4)

        self.tips_btn = self._make_btn(btn_bar, "💡 Tips", self.show_tips, width=8)
        self.tips_btn.pack(side="left", padx=4)

        self.theme_var = tk.StringVar(value=self.theme.current_name())
        self.theme_combo = ttk.Combobox(
            btn_bar,
            textvariable=self.theme_var,
            values=ThemeManager.THEME_NAMES,
            state="readonly",
            width=10,
            font=("Segoe UI", 9, "bold"),
        )
        self.theme_combo.pack(side="left", padx=4)
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_change)

        # ===== CONTENT =====
        self.content = tk.Frame(self.main_frame)
        self.content.pack(fill="both", expand=True)

        # ---- LEFT: GAME ----
        self.game_frame = tk.Frame(self.content)
        self.game_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Info bar
        self.info_frame = tk.Frame(self.game_frame)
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

        # Word display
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
            font=("Segoe UI", self.font_size, "bold"),
            padx=40,
            pady=20,
        )
        self.word_display.pack()

        # Input
        self.input_entry = tk.Entry(
            self.game_frame,
            font=("Segoe UI", 20),
            width=28,
            justify="center",
            relief="flat",
            highlightthickness=2,
        )
        self.input_entry.pack(pady=14, ipady=8)
        self.input_entry.bind("<Return>", self.check_word)
        self.input_entry.bind("<Key>", self.on_key_press)

        # Progress bar
        style = ttk.Style()
        try:
            style.theme_use("default")
        except tk.TclError:
            pass

        self.progress = ttk.Progressbar(self.game_frame, length=500, mode="determinate")
        self.progress.pack(pady=(4, 10))

        # Message
        self.msg_label = tk.Label(
            self.game_frame, text="", font=("Segoe UI", 12, "bold")
        )
        self.msg_label.pack(pady=(0, 8))

        # ===== SETTINGS =====
        self.settings_frame = tk.Frame(self.game_frame)
        self.settings_frame.pack(pady=6)

        self.mode_var = tk.StringVar(value="Timed")
        self._make_combo(
            self.settings_frame,
            "Mode",
            ["Timed", "Endless", "Hardcore"],
            self.mode_var,
            self.on_mode_change,
            width=10,
        )

        self.time_var = tk.StringVar(value="60s")
        self.time_combo = self._make_combo(
            self.settings_frame,
            "Time",
            ["30s", "60s", "90s", "120s", "180s", "Custom..."],
            self.time_var,
            self.on_time_change,
            width=10,
        )

        self.diff_var = tk.StringVar(value="Medium")
        self._make_combo(
            self.settings_frame,
            "Difficulty",
            ["Easy", "Medium", "Hard", "Mix"],
            self.diff_var,
            self.on_difficulty_change,
            width=9,
        )

        self.case_var = tk.StringVar(value="Lowercase")
        self._make_combo(
            self.settings_frame,
            "Case",
            ["Lowercase", "Uppercase"],
            self.case_var,
            self.on_case_change,
            width=11,
        )

        self.font_var = tk.StringVar(value="M")
        self._make_combo(
            self.settings_frame,
            "Font",
            ["S", "M", "L", "XL"],
            self.font_var,
            self.on_font_change,
            width=5,
        )

        # ===== ACTION BUTTONS =====
        self.action_frame = tk.Frame(self.game_frame)
        self.action_frame.pack(pady=10)

        self.start_btn = self._make_btn(
            self.action_frame, "▶  New Game", self.start_game, primary=True, width=14
        )
        self.start_btn.pack(side="left", padx=5)

        self.pause_btn = self._make_btn(
            self.action_frame, "⏸  Pause", self.toggle_pause, primary=False, width=12
        )
        self.pause_btn.pack(side="left", padx=5)
        self.pause_btn.config(state="disabled")

        # Last words
        self.last_frame = tk.Frame(
            self.game_frame, relief="flat", bd=0, highlightthickness=1
        )
        self.last_frame.pack(pady=(10, 0), fill="x", padx=4)

        self.last_title = tk.Label(
            self.last_frame, text="📝  Last Words", font=("Segoe UI", 10, "bold")
        )
        self.last_title.pack(anchor="w", padx=10, pady=(6, 0))

        self.last_text = tk.Text(
            self.last_frame,
            height=3,
            font=("Consolas", 9),
            relief="flat",
            wrap="word",
            bd=0,
        )
        self.last_text.pack(fill="x", padx=10, pady=(2, 8))

        # ===== RIGHT: STATS =====
        self.side_frame = tk.Frame(self.content, width=320)
        self.side_frame.pack(side="right", fill="y")
        self.side_frame.pack_propagate(False)

        header = tk.Frame(self.side_frame)
        header.pack(fill="x", padx=14, pady=(4, 8))

        tk.Label(header, text="📊  STATISTICS", font=("Segoe UI", 15, "bold")).pack(
            side="left"
        )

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

        self._bind_mousewheel(self.stats_canvas, self.stats_canvas)

        # XP card
        self.xp_card = self._make_card(self.stats_inner)
        tk.Label(self.xp_card, text="⚡  TOTAL XP", font=("Segoe UI", 10, "bold")).pack(
            anchor="w", padx=14, pady=(12, 0)
        )
        self.xp_label = tk.Label(self.xp_card, text="0", font=("Segoe UI", 28, "bold"))
        self.xp_label.pack(anchor="w", padx=14, pady=(2, 12))

        # Best records
        self.best_card = self._make_card(self.stats_inner)
        tk.Label(
            self.best_card, text="🏆  BEST RECORDS", font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.best_wpm_label = self._stat_row(self.best_card, "⚡ Best WPM", "0")
        self.best_score_label = self._stat_row(self.best_card, "🎯 Best Score", "0")
        self.best_combo_label = self._stat_row(self.best_card, "🔥 Max Combo", "0")
        self.best_streak_label = self._stat_row(self.best_card, "⭐ Best Streak", "0")

        tk.Frame(self.best_card, height=8).pack()

        # All-time
        self.total_card = self._make_card(self.stats_inner)
        tk.Label(
            self.total_card, text="📈  ALL TIME", font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.total_games_label = self._stat_row(self.total_card, "🎮 Games", "0")
        self.total_words_label = self._stat_row(self.total_card, "📝 Words Typed", "0")
        self.total_time_label = self._stat_row(self.total_card, "⏱️ Time Played", "0m")
        self.total_avg_wpm_label = self._stat_row(self.total_card, "⚡ Avg WPM", "0")

        tk.Frame(self.total_card, height=8).pack()

        # Recent games
        self.history_card = self._make_card(self.stats_inner)
        tk.Label(
            self.history_card, text="📋  RECENT GAMES", font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=14, pady=(12, 6))

        self.history_text = tk.Text(
            self.history_card,
            height=10,
            font=("Consolas", 8),
            relief="flat",
            bd=0,
            wrap="word",
            padx=10,
            pady=6,
        )
        self.history_text.pack(fill="x", padx=14, pady=(0, 12))

        # ===== BOTTOM: MUSIC =====
        self.music_frame = tk.Frame(
            self.main_frame, relief="flat", bd=0, highlightthickness=1
        )
        self.music_frame.pack(fill="x", pady=(10, 0))

        music_left = tk.Frame(self.music_frame)
        music_left.pack(side="left", padx=10, pady=8)

        tk.Label(music_left, text="🎵", font=("Segoe UI", 14)).pack(
            side="left", padx=(0, 6)
        )

        self.track_label = tk.Label(
            music_left, text="No track", font=("Segoe UI", 9), width=28, anchor="w"
        )
        self.track_label.pack(side="left")

        music_btns = tk.Frame(self.music_frame)
        music_btns.pack(side="left", padx=10, pady=8)

        self.prev_btn = self._make_btn(music_btns, "⏮", self.music_prev, width=3)
        self.prev_btn.pack(side="left", padx=2)

        self.play_btn = self._make_btn(music_btns, "▶", self.music_play_pause, width=3)
        self.play_btn.pack(side="left", padx=2)

        self.next_btn = self._make_btn(music_btns, "⏭", self.music_next, width=3)
        self.next_btn.pack(side="left", padx=2)

        self.loop_btn = self._make_btn(
            music_btns, "🔁 Off", self.music_cycle_loop, width=8
        )
        self.loop_btn.pack(side="left", padx=(8, 2))

        vol_frame = tk.Frame(self.music_frame)
        vol_frame.pack(side="left", padx=10, pady=8)

        tk.Label(vol_frame, text="🔊", font=("Segoe UI", 11)).pack(
            side="left", padx=(0, 4)
        )

        self.volume_var = tk.DoubleVar(value=50)
        self.volume_slider = ttk.Scale(
            vol_frame,
            from_=0,
            to=100,
            orient="horizontal",
            length=100,
            variable=self.volume_var,
            command=self.on_volume_change,
        )
        self.volume_slider.pack(side="left")

        pl_btns = tk.Frame(self.music_frame)
        pl_btns.pack(side="right", padx=10, pady=8)

        self.add_music_btn = self._make_btn(
            pl_btns, "➕ Add", self.music_add_files, width=8
        )
        self.add_music_btn.pack(side="left", padx=2)

        self.clear_music_btn = self._make_btn(
            pl_btns, "🗑 Clear", self.music_clear, danger=True, width=8
        )
        self.clear_music_btn.pack(side="left", padx=2)

        self.playlist_btn = self._make_btn(
            pl_btns, "📋 List", self.music_show_playlist, width=8
        )
        self.playlist_btn.pack(side="left", padx=2)

        # Footer
        footer = tk.Frame(self.side_frame)
        footer.pack(side="bottom", fill="x", padx=14, pady=(6, 10))

        self.reset_btn = self._make_btn(
            footer, "🗑  Reset Stats", self.reset_stats, danger=True, width=22
        )
        self.reset_btn.pack(fill="x", pady=(0, 6))

        tk.Label(
            footer,
            text="Ctrl+S sound · Ctrl+T theme\nF11 fullscreen · Esc exit",
            font=("Segoe UI", 7),
            justify="center",
            wraplength=270,
        ).pack()

    # --------------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------------

    def _make_btn(self, parent, text, command, primary=False, danger=False, width=None):
        btn = tk.Button(
            parent,
            text=text,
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
        return btn

    def _make_stat(self, parent, text, width=8):
        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            width=width,
            anchor="center",
        )

    def _make_combo(self, parent, label, options, var, callback, width=10):
        frame = tk.Frame(parent)
        frame.pack(side="left", padx=6)

        tk.Label(frame, text=f"{label}:", font=("Segoe UI", 9, "bold")).pack(
            side="left", padx=(0, 4)
        )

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
        card = tk.Frame(parent, relief="flat", highlightthickness=1)
        card.pack(fill="x", padx=10, pady=(0, 10))
        return card

    def _stat_row(self, parent, label, value):
        row = tk.Frame(parent)
        row.pack(fill="x", padx=14, pady=3)

        tk.Label(row, text=label, font=("Segoe UI", 9), anchor="w").pack(side="left")

        value_lbl = tk.Label(row, text=value, font=("Consolas", 11, "bold"), anchor="e")
        value_lbl.pack(side="right")
        return value_lbl

    def _bind_mousewheel(self, widget, target):
        def on_wheel(event):
            if event.delta:
                target.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                target.yview_scroll(-1, "units")
            elif event.num == 5:
                target.yview_scroll(1, "units")

        widget.bind_all("<MouseWheel>", on_wheel)
        widget.bind_all("<Button-4>", on_wheel)
        widget.bind_all("<Button-5>", on_wheel)

    # --------------------------------------------------------
    # EVENT HANDLERS — SETTINGS
    # --------------------------------------------------------

    def on_mode_change(self, event=None):
        self.mode = self.mode_var.get().lower()
        if self.mode == "hardcore":
            self.max_errors = 1
            msg, col = "💀 Hardcore Mode — 1 mistake!", "#f85149"
        elif self.mode == "endless":
            self.max_errors = 3
            msg, col = "♾️ Endless Mode — 3 lives!", "#58a6ff"
        else:
            self.max_errors = 999
            msg, col = "⏱️ Timed Mode", "#3fb950"

        if self.mode in ("endless", "hardcore"):
            self.time_combo.config(state="disabled")
        else:
            self.time_combo.config(state="readonly")

        self.msg_label.config(text=msg, fg=col)
        self.update_progress_display()

    def on_time_change(self, event=None):
        value = self.time_var.get()

        if value == "Custom...":
            self._open_custom_time_dialog()
            return

        try:
            seconds = int(value.replace("s", ""))
        except ValueError:
            seconds = 60

        self.game_duration = seconds
        self.msg_label.config(
            text=f"⏱️ Duration: {seconds}s",
            fg=self.theme.get("correct"),
        )

    def _open_custom_time_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Custom Time")
        dialog.geometry("320x170")
        dialog.configure(bg=self.theme.get("bg"))
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 320) // 2
        y = (dialog.winfo_screenheight() - 170) // 2
        dialog.geometry(f"+{x}+{y}")

        tk.Label(
            dialog,
            text="⏱️  Enter duration (seconds)",
            font=("Segoe UI", 11, "bold"),
            bg=self.theme.get("bg"),
            fg=self.theme.get("fg"),
        ).pack(pady=(20, 10))

        entry_var = tk.StringVar(value="60")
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
            self.time_var.set(f"{self.game_duration}s")
            dialog.destroy()

        def apply_custom():
            try:
                seconds = int(entry_var.get())
                seconds = max(5, min(600, seconds))
            except ValueError:
                seconds = 60

            self.game_duration = seconds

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
                text=f"⏱️ Custom duration: {seconds}s",
                fg=self.theme.get("correct"),
            )
            dialog.destroy()

        btn_frame = tk.Frame(dialog, bg=self.theme.get("bg"))
        btn_frame.pack(pady=14)

        tk.Button(
            btn_frame,
            text="✓  OK",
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
            text="✕  Cancel",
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

    def on_difficulty_change(self, event=None):
        self.difficulty = self.diff_var.get().lower()
        self.word_display.config(fg=self._current_word_color())
        self.msg_label.config(
            text=f"🎯 Difficulty: {DIFFICULTY_LABELS[self.difficulty]}",
            fg=self.theme.get("correct"),
        )

    def on_case_change(self, event=None):
        self.case_mode = self.case_var.get().lower()
        self.msg_label.config(
            text=f"🔤 Case: {self.case_mode.title()}",
            fg=self.theme.get("correct"),
        )
        if self.is_running and self.current_word:
            self.update_word_display(self.current_word, self.current_word_level)

    def on_font_change(self, event=None):
        size_map = {"S": 30, "M": 50, "L": 70, "XL": 90}
        size = size_map.get(self.font_var.get(), 50)
        self.font_size = size
        self.word_display.configure(font=("Segoe UI", size, "bold"))

    def on_theme_change(self, event=None):
        name = self.theme_var.get()
        self.theme.set_theme(name)
        self.apply_theme()
        self.msg_label.config(text=f"🎨 Theme: {name}", fg=self.theme.get("correct"))

    # --------------------------------------------------------
    # EVENT HANDLERS — MUSIC
    # --------------------------------------------------------

    def music_play_pause(self):
        if not self.music.available:
            self.msg_label.config(
                text="🎵 pygame not installed", fg=self.theme.get("muted")
            )
            return
        if not self.music.playlist:
            self.msg_label.config(
                text="🎵 Playlist is empty", fg=self.theme.get("muted")
            )
            return
        self.music.toggle_play_pause()
        self._update_music_ui()

    def music_next(self):
        if self.music.available and self.music.playlist:
            self.music.next_track()
            self._update_music_ui()

    def music_prev(self):
        if self.music.available and self.music.playlist:
            self.music.prev_track()
            self._update_music_ui()

    def music_cycle_loop(self):
        mode = self.music.cycle_loop()
        icons = {"Off": "🔁 Off", "One": "🔂 One", "All": "🔁 All"}
        self.loop_btn.config(text=icons.get(mode, "🔁 Off"))

    def music_add_files(self):
        if not self.music.available:
            messagebox.showwarning(
                "Music unavailable",
                "pygame is not installed.\n\nInstall it with:\n    pip install pygame",
            )
            return

        paths = filedialog.askopenfilenames(
            title="Select music files",
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.ogg *.flac *.m4a"),
                ("All files", "*.*"),
            ],
        )
        if paths:
            added = self.music.add_tracks(list(paths))
            self.msg_label.config(
                text=f"🎵 Added {added} track(s)",
                fg=self.theme.get("correct"),
            )
            self._update_music_ui()

    def music_clear(self):
        if not self.music.playlist:
            return
        if messagebox.askyesno("Clear Playlist", "Remove all tracks?"):
            self.music.clear_playlist()
            self._update_music_ui()
            self.msg_label.config(
                text="🎵 Playlist cleared", fg=self.theme.get("muted")
            )

    def music_show_playlist(self):
        if not self.music.playlist:
            messagebox.showinfo("Playlist", "Playlist is empty.")
            return

        win = tk.Toplevel(self.root)
        win.title("🎵 Playlist")
        win.geometry("420x400")
        win.configure(bg=self.theme.get("bg"))
        win.transient(self.root)

        tk.Label(
            win,
            text="🎵  PLAYLIST",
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
            name = os.path.basename(path)
            prefix = "▶ " if i == self.music.current_index else "   "
            listbox.insert(tk.END, f"{prefix}{i + 1}. {name}")

        def on_double_click(event):
            sel = listbox.curselection()
            if sel:
                self.music.play(sel[0])
                self._update_music_ui()
                win.destroy()

        listbox.bind("<Double-Button-1>", on_double_click)

        btns = tk.Frame(win, bg=self.theme.get("bg"))
        btns.pack(fill="x", padx=14, pady=10)

        def play_selected():
            sel = listbox.curselection()
            if sel:
                self.music.play(sel[0])
                self._update_music_ui()
                win.destroy()

        def remove_selected():
            sel = listbox.curselection()
            if sel:
                self.music.remove_track(sel[0])
                listbox.delete(sel[0])
                self._update_music_ui()

        tk.Button(
            btns,
            text="▶ Play",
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
            text="🗑 Remove",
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
            text="Close",
            command=win.destroy,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_secondary"),
            fg=self.theme.get("btn_secondary_fg"),
            bd=0,
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="right", padx=4)

    def on_volume_change(self, value):
        self.music.set_volume(float(value) / 100.0)

    def _update_music_ui(self):
        name = self.music.get_current_track_name()
        if len(name) > 30:
            name = name[:27] + "..."
        self.track_label.config(text=name)

        if self.music.is_playing and not self.music.is_paused:
            self.play_btn.config(text="⏸")
        else:
            self.play_btn.config(text="▶")

        t = self.theme.themes[self.theme.current_theme]
        self.play_btn.configure(bg=t["btn_primary"], fg=t["btn_primary_fg"])
        self.prev_btn.configure(bg=t["btn_secondary"], fg=t["btn_secondary_fg"])
        self.next_btn.configure(bg=t["btn_secondary"], fg=t["btn_secondary_fg"])
        self.loop_btn.configure(bg=t["btn_secondary"], fg=t["btn_secondary_fg"])
        self.add_music_btn.configure(bg=t["btn_primary"], fg=t["btn_primary_fg"])
        self.clear_music_btn.configure(bg=t["btn_danger"], fg=t["btn_danger_fg"])
        self.playlist_btn.configure(bg=t["btn_secondary"], fg=t["btn_secondary_fg"])

    def _check_music_end(self):
        self.music.check_track_end()
        self.root.after(500, self._check_music_end)

    # --------------------------------------------------------
    # TYPING TIPS
    # --------------------------------------------------------

    def show_tips(self):
        win = tk.Toplevel(self.root)
        win.title("💡 Typing Tips")
        win.geometry("460x330")
        win.configure(bg=self.theme.get("bg"))
        win.transient(self.root)
        win.resizable(False, False)

        win.update_idletasks()
        x = (win.winfo_screenwidth() - 460) // 2
        y = (win.winfo_screenheight() - 330) // 2
        win.geometry(f"+{x}+{y}")

        tk.Label(
            win,
            text="💡  TYPING TIPS",
            font=("Segoe UI", 16, "bold"),
            bg=self.theme.get("bg"),
            fg=self.theme.get("title"),
        ).pack(pady=(18, 8))

        card = tk.Frame(
            win,
            relief="flat",
            highlightthickness=1,
            bg=self.theme.get("panel"),
            highlightbackground=self.theme.get("border"),
        )
        card.pack(fill="both", expand=True, padx=20, pady=10)

        index_var = tk.StringVar()
        tk.Label(
            card,
            textvariable=index_var,
            font=("Segoe UI", 8, "bold"),
            bg=self.theme.get("panel"),
            fg=self.theme.get("muted"),
        ).pack(pady=(14, 4))

        text_var = tk.StringVar()
        tk.Label(
            card,
            textvariable=text_var,
            font=("Segoe UI", 12),
            bg=self.theme.get("panel"),
            fg=self.theme.get("fg"),
            wraplength=380,
            justify="center",
        ).pack(expand=True, padx=20, pady=10)

        state = {"idx": self._tip_index}

        def update():
            tip = self.TYPING_TIPS[state["idx"]]
            text_var.set(tip)
            index_var.set(f"Tip {state['idx'] + 1} / {len(self.TYPING_TIPS)}")

        def next_tip():
            state["idx"] = (state["idx"] + 1) % len(self.TYPING_TIPS)
            update()

        def prev_tip():
            state["idx"] = (state["idx"] - 1) % len(self.TYPING_TIPS)
            update()

        def random_tip():
            state["idx"] = random.randint(0, len(self.TYPING_TIPS) - 1)
            update()

        update()

        btn_frame = tk.Frame(win, bg=self.theme.get("bg"))
        btn_frame.pack(pady=14)

        tk.Button(
            btn_frame,
            text="◀  Prev",
            command=prev_tip,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_secondary"),
            fg=self.theme.get("btn_secondary_fg"),
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=4)

        tk.Button(
            btn_frame,
            text="🔀  Random",
            command=random_tip,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_secondary"),
            fg=self.theme.get("btn_secondary_fg"),
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=4)

        tk.Button(
            btn_frame,
            text="Next  ▶",
            command=next_tip,
            font=("Segoe UI", 9, "bold"),
            bg=self.theme.get("btn_primary"),
            fg=self.theme.get("btn_primary_fg"),
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=4)

        win.bind("<Left>", lambda e: prev_tip())
        win.bind("<Right>", lambda e: next_tip())
        win.bind("<space>", lambda e: next_tip())
        win.bind("<Escape>", lambda e: win.destroy())

    # --------------------------------------------------------
    # THEME
    # --------------------------------------------------------

    def apply_theme(self):
        t = self.theme.themes[self.theme.current_theme]

        for w in (
            self.root,
            self.main_frame,
            self.top_frame,
            self.content,
            self.game_frame,
            self.info_frame,
            self.word_outer,
            self.settings_frame,
            self.action_frame,
            self.side_frame,
            self.stats_inner,
        ):
            w.configure(bg=t["bg"])

        self.stats_canvas.configure(bg=t["bg"])

        for panel in (
            self.last_frame,
            self.xp_card,
            self.best_card,
            self.total_card,
            self.history_card,
        ):
            panel.configure(bg=t["panel"], highlightbackground=t["border"])

        self.music_frame.configure(bg=t["panel"], highlightbackground=t["border"])
        for child in self.music_frame.winfo_children():
            if isinstance(child, tk.Frame):
                child.configure(bg=t["panel"])
                for sub in child.winfo_children():
                    if isinstance(sub, tk.Label):
                        sub.configure(bg=t["panel"], fg=t["fg"])

        self.title_label.configure(bg=t["bg"], fg=t["title"])

        self.word_frame.configure(bg=t["word_bg"], highlightbackground=t["border"])
        self.word_display.configure(bg=t["word_bg"], fg=self._current_word_color())
        self.level_indicator.configure(bg=t["bg"])

        self.input_entry.configure(
            bg=t["input_bg"],
            fg=t["input_fg"],
            insertbackground=t["input_fg"],
            highlightbackground=t["border"],
            highlightcolor=t["title"],
        )

        self.time_label.configure(bg=t["bg"], fg=t["fg"])
        self.score_label.configure(bg=t["bg"], fg=t["fg"])
        self.wpm_label.configure(bg=t["bg"], fg=t["fg"])
        self.acc_label.configure(bg=t["bg"], fg=t["fg"])
        self.combo_label.configure(bg=t["bg"], fg=t["combo"])
        self.streak_label.configure(bg=t["bg"], fg=t["streak"])

        self.settings_frame.configure(bg=t["bg"])
        for frame in self.settings_frame.winfo_children():
            if isinstance(frame, tk.Frame):
                frame.configure(bg=t["bg"])
                for sub in frame.winfo_children():
                    if isinstance(sub, tk.Label):
                        sub.configure(bg=t["bg"], fg=t["fg"])

        for card in (self.xp_card, self.best_card, self.total_card, self.history_card):
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=t["panel"], fg=t["fg"])
                elif isinstance(child, tk.Frame):
                    child.configure(bg=t["panel"])
                    for sub in child.winfo_children():
                        if isinstance(sub, tk.Label):
                            sub.configure(bg=t["panel"], fg=t["fg"])

        self.xp_label.configure(bg=t["panel"], fg=t["title"])
        self.best_wpm_label.configure(bg=t["panel"], fg=t["title"])
        self.best_score_label.configure(bg=t["panel"], fg=t["correct"])
        self.best_combo_label.configure(bg=t["panel"], fg=t["combo"])
        self.best_streak_label.configure(bg=t["panel"], fg=t["streak"])
        self.total_games_label.configure(bg=t["panel"], fg=t["fg"])
        self.total_words_label.configure(bg=t["panel"], fg=t["fg"])
        self.total_time_label.configure(bg=t["panel"], fg=t["fg"])
        self.total_avg_wpm_label.configure(bg=t["panel"], fg=t["fg"])

        self.history_text.configure(bg=t["panel"], fg=t["muted"])
        self.last_title.configure(bg=t["panel"], fg=t["muted"])
        self.last_text.configure(bg=t["panel"], fg=t["fg"])
        self.msg_label.configure(bg=t["bg"], fg=t["correct"])

        for child in self.side_frame.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(bg=t["bg"], fg=t["fg"])
            elif isinstance(child, tk.Frame):
                child.configure(bg=t["bg"])
                for sub in child.winfo_children():
                    if isinstance(sub, tk.Label):
                        sub.configure(bg=t["bg"], fg=t["fg"])

        self._style_button(
            self.sound_btn, "primary" if self.sound_enabled else "danger"
        )
        self._style_button(self.fullscreen_btn, "secondary")
        self._style_button(self.tips_btn, "secondary")
        self._style_button(self.start_btn, "primary")
        self._style_button(self.pause_btn, "secondary")
        self._style_button(self.reset_btn, "danger")

        self._update_music_ui()

        style = ttk.Style()
        try:
            style.configure(
                "TProgressbar",
                troughcolor=t["panel"],
                background=t["title"],
                bordercolor=t["border"],
                lightcolor=t["title"],
                darkcolor=t["title"],
                thickness=8,
            )
        except tk.TclError:
            pass

    def _style_button(self, btn, kind):
        t = self.theme.themes[self.theme.current_theme]
        if kind == "primary":
            bg, fg = t["btn_primary"], t["btn_primary_fg"]
        elif kind == "danger":
            bg, fg = t["btn_danger"], t["btn_danger_fg"]
        else:
            bg, fg = t["btn_secondary"], t["btn_secondary_fg"]
        btn.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    def _current_word_color(self) -> str:
        t = self.theme.themes[self.theme.current_theme]
        if self.difficulty == "mix":
            return DIFFICULTY_COLORS.get(self.current_word_level, t["input_fg"])
        return DIFFICULTY_COLORS.get(self.difficulty, t["input_fg"])

    # --------------------------------------------------------
    # SETTINGS — TOGGLES
    # --------------------------------------------------------

    def toggle_sound(self):
        if not HAS_SOUND:
            self.msg_label.config(
                text="🔇 Sound not supported on this system",
                fg=self.theme.get("muted"),
            )
            return
        self.sound_enabled = not self.sound_enabled
        self.sound_btn.config(text="🔊 Sound" if self.sound_enabled else "🔇 Mute")
        self._style_button(
            self.sound_btn, "primary" if self.sound_enabled else "danger"
        )

    def toggle_theme(self):
        self.theme.next_theme()
        self.theme_var.set(self.theme.current_name())
        self.apply_theme()
        self.msg_label.config(
            text=f"🎨 Theme: {self.theme.current_name()}",
            fg=self.theme.get("correct"),
        )

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        self.fullscreen_btn.config(text="⛶ Exit" if self.is_fullscreen else "⛶ Full")

    def exit_fullscreen(self):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.fullscreen_btn.config(text="⛶ Full")

    # --------------------------------------------------------
    # WORD DISPLAY
    # --------------------------------------------------------

    def convert_case(self, word: str) -> str:
        return word.upper() if self.case_mode == "uppercase" else word.lower()

    def update_word_display(self, word: str, level: str):
        self.current_word = word
        self.current_word_level = level
        display_word = self.convert_case(word)

        if self.difficulty == "mix":
            self.word_display.config(text=display_word, fg=DIFFICULTY_COLORS[level])
            self.level_indicator.config(text=WORD_LEVEL_EMOJIS.get(level, ""))
        else:
            self.word_display.config(
                text=display_word, fg=DIFFICULTY_COLORS[self.difficulty]
            )
            self.level_indicator.config(text="")

    # --------------------------------------------------------
    # GAME LOOP
    # --------------------------------------------------------

    def next_word(self):
        if self.mode == "endless" and self.errors >= self.max_errors:
            self.game_over()
            return
        if self.mode == "hardcore" and self.errors >= 1:
            self.game_over()
            return

        word, level = self.word_manager.get_random_word(self.difficulty)
        self.update_word_display(word, level)
        self.input_entry.delete(0, tk.END)
        self.input_entry.focus_set()
        self.word_start = time.time()

    def on_key_press(self, event):
        """جلوگیری از تایپ موقع Pause / Block typing when paused."""
        if self.is_paused or not self.is_running:
            return "break"
        return None

    def check_word(self, event=None):
        # اگه بازی استپ/تمام شده، ورودی پاک شه
        # If paused or not running, clear input
        if not self.is_running or self.is_paused:
            self.input_entry.delete(0, tk.END)
            return

        if not self.current_word:
            return

        typed = self.input_entry.get().strip()
        self.total += 1
        time_taken = time.time() - self.word_start

        if typed.lower() == self.current_word.lower():
            self.correct += 1
            self.words_typed += 1
            self.streak += 1
            self.combo += 1

            if self.streak > self.best_streak:
                self.best_streak = self.streak
            if self.combo > self.max_combo:
                self.max_combo = self.combo

            word_bonus = len(self.current_word) * 2
            speed_bonus = max(0, int((2 - time_taken) * 3))
            combo_bonus = self.combo
            points = word_bonus + speed_bonus + combo_bonus
            self.score += points

            xp_gain = max(1, int(points / 5))
            self.session_xp += xp_gain

            if self.combo > 0 and self.combo % 5 == 0:
                self.play_sound(880, 120)
                self.msg_label.config(
                    text=f"🔥 {self.combo}x Combo!  +{points}  (+{xp_gain} XP)",
                    fg=self.theme.get("combo"),
                )
            else:
                self.msg_label.config(
                    text=f"✅ +{points}  (+{xp_gain} XP)",
                    fg=self.theme.get("correct"),
                )

            self.play_sound(1200, 60)
            self.word_display.config(fg=self.theme.get("correct"))
            self.last_words.append(
                f"{self.get_word_emoji(self.current_word_level)} "
                f"{self.convert_case(self.current_word)} ✅  ({time_taken:.1f}s)"
            )
        else:
            self.errors += 1
            self.combo = 0
            self.streak = 0
            self.score = max(0, self.score - 3)

            self.play_sound(200, 220)
            self.msg_label.config(
                text=f"❌ Wrong!  Correct: {self.convert_case(self.current_word)}",
                fg=self.theme.get("wrong"),
            )
            self.word_display.config(fg=self.theme.get("wrong"))
            self.last_words.append(
                f"{self.get_word_emoji(self.current_word_level)} "
                f"{self.convert_case(self.current_word)} ❌  ({time_taken:.1f}s)"
            )

            if self.mode in ("endless", "hardcore"):
                self.update_progress_display()
                if self.errors >= self.max_errors:
                    self.game_over()
                    return

            self.root.after(700, self.next_word)
            self.update_ui()
            self.update_last_words()
            return

        self.update_ui()
        self.update_last_words()
        self.update_progress_display()
        self.next_word()

    def update_ui(self):
        self.score_label.config(text=f"🎯 {self.score}")

        elapsed = time.time() - self.start_time
        if elapsed > 0:
            wpm = (self.words_typed / elapsed) * 60
            self.wpm_label.config(text=f"⚡ {int(wpm)} WPM")

        if self.total > 0:
            acc = (self.correct / self.total) * 100
            self.acc_label.config(text=f"✅ {int(acc)}%")

        self.combo_label.config(text=f"🔥 {self.combo}x")
        self.streak_label.config(text=f"⭐ {self.streak}")

    def update_last_words(self):
        self.last_text.delete(1.0, tk.END)
        for i, word in enumerate(self.last_words[-8:], 1):
            self.last_text.insert(tk.END, f"{i}. {word}\n")

    def update_progress_display(self):
        if self.mode == "endless":
            remaining = self.max_errors - self.errors
            self.time_label.config(text=f"❤️ {remaining}")
        elif self.mode == "hardcore":
            self.time_label.config(text="💀 1 HP")
        else:
            self.time_label.config(text=f"⏱️ {int(self.time_left)}s")

    def get_word_emoji(self, level: str) -> str:
        return WORD_LEVEL_EMOJIS.get(level, "🟣")

    # --------------------------------------------------------
    # SOUND
    # --------------------------------------------------------

    def play_sound(self, freq: int, duration: int):
        if self.sound_enabled:
            play_beep(freq, duration)

    # --------------------------------------------------------
    # GAME START / PAUSE / OVER
    # --------------------------------------------------------

    def start_game(self):
        if hasattr(self, "timer_id"):
            try:
                self.root.after_cancel(self.timer_id)
            except Exception:
                pass

        self.is_running = True
        self.is_paused = False
        self.score = 0
        self.total = 0
        self.correct = 0
        self.words_typed = 0
        self.errors = 0
        self.combo = 0
        self.max_combo = 0
        self.streak = 0
        self.best_streak = 0
        self.session_xp = 0

        if self.mode == "hardcore":
            self.max_errors = 1
        elif self.mode == "endless":
            self.max_errors = 3
        else:
            self.max_errors = 999

        if self.mode in ("endless", "hardcore"):
            self.time_left = 999
        else:
            self.time_left = self.game_duration

        self.last_words = []
        self.start_time = time.time()
        self.animation_phase = 0
        self.animation_running = True

        self.update_ui()
        self.update_progress_display()
        self.input_entry.config(state="normal")
        self.input_entry.delete(0, tk.END)
        self.input_entry.focus_set()

        self.start_btn.config(text="🔄  New Game")
        self.pause_btn.config(state="normal", text="⏸  Pause")
        self.msg_label.config(text="🎯 Type the words!", fg=self.theme.get("correct"))

        self.next_word()
        self.animate_word()

        if self.mode not in ("endless", "hardcore"):
            self.update_timer()

    def toggle_pause(self):
        if self.is_running:
            self.is_running = False
            self.is_paused = True
            self.pause_btn.config(text="▶  Resume")
            self.msg_label.config(
                text="⏸️ Paused — typing disabled", fg=self.theme.get("streak")
            )
            self.animation_running = False

            self.input_entry.config(state="disabled")

            if hasattr(self, "timer_id"):
                try:
                    self.root.after_cancel(self.timer_id)
                except Exception:
                    pass
        else:
            self.is_running = True
            self.is_paused = False
            self.pause_btn.config(text="⏸  Pause")
            self.msg_label.config(text="▶️ Resumed", fg=self.theme.get("correct"))
            self.animation_running = True

            self.input_entry.config(state="normal")
            self.input_entry.focus_set()

            self.animate_word()
            if self.mode not in ("endless", "hardcore"):
                self.update_timer()

    def update_timer(self):
        if not self.is_running:
            return
        self.time_left -= 0.1
        self.time_label.config(text=f"⏱️ {max(0, int(self.time_left))}s")
        self.progress["value"] = (
            (self.game_duration - self.time_left) / self.game_duration
        ) * 100

        if self.time_left <= 0:
            self.game_over()
        else:
            self.timer_id = self.root.after(100, self.update_timer)

    def game_over(self):
        self.is_running = False
        self.is_paused = False
        self.animation_running = False
        self.input_entry.config(state="disabled")
        self.pause_btn.config(state="disabled")
        self.msg_label.config(text="🏁 Game Over!", fg=self.theme.get("wrong"))

        self.play_sound(500, 250)
        self.play_sound(300, 250)

        elapsed = max(0.01, time.time() - self.start_time)
        wpm = (self.words_typed / elapsed) * 60
        acc = (self.correct / self.total) * 100 if self.total > 0 else 0

        self.total_games += 1
        self.total_words_all += self.words_typed
        self.total_time_played += elapsed
        self.total_wpm_sum += int(wpm)
        self.xp += self.session_xp

        if wpm > self.best_wpm:
            self.best_wpm = int(wpm)
        if self.score > self.best_score:
            self.best_score = self.score
        if self.max_combo > self.best_combo_record:
            self.best_combo_record = self.max_combo

        self.session_history.append(
            {
                "date": datetime.now().strftime("%m-%d %H:%M"),
                "score": self.score,
                "wpm": int(wpm),
                "accuracy": int(acc),
                "mode": self.mode,
                "difficulty": self.difficulty,
            }
        )

        self.update_stats_display()

        messagebox.showinfo(
            "Game Over",
            f"🏆 Score: {self.score}\n"
            f"📝 Words: {self.words_typed}\n"
            f"⚡ WPM: {int(wpm)}\n"
            f"✅ Accuracy: {int(acc)}%\n"
            f"🔥 Best Streak: {self.best_streak}\n"
            f"💎 Max Combo: {self.max_combo}\n"
            f"⭐ XP Gained: {self.session_xp}\n"
            f"📊 Total XP: {self.xp}",
        )

    # --------------------------------------------------------
    # STATS
    # --------------------------------------------------------

    def update_stats_display(self):
        self.xp_label.config(text=str(self.xp))
        self.best_wpm_label.config(text=str(self.best_wpm))
        self.best_score_label.config(text=str(self.best_score))
        self.best_combo_label.config(text=str(self.best_combo_record))
        self.best_streak_label.config(text=str(self.best_streak))
        self.total_games_label.config(text=str(self.total_games))
        self.total_words_label.config(text=str(self.total_words_all))

        minutes = int(self.total_time_played // 60)
        self.total_time_label.config(text=f"{minutes}m")

        avg_wpm = self.total_wpm_sum // self.total_games if self.total_games > 0 else 0
        self.total_avg_wpm_label.config(text=str(avg_wpm))

        self.history_text.delete(1.0, tk.END)
        if self.session_history:
            for s in self.session_history[-10:][::-1]:
                self.history_text.insert(
                    tk.END,
                    f"{s['date']}  {s['mode'][:4]:<4}  "
                    f"{s['wpm']:>3} WPM  {s['accuracy']:>3}%\n",
                )
        else:
            self.history_text.insert(tk.END, "No games yet!\n")

    def reset_stats(self):
        if not messagebox.askyesno("Reset Stats", "Reset all statistics and XP?"):
            return

        self.xp = 0
        self.session_xp = 0
        self.best_wpm = 0
        self.best_score = 0
        self.best_combo_record = 0
        self.best_streak = 0
        self.total_games = 0
        self.total_words_all = 0
        self.total_time_played = 0
        self.total_wpm_sum = 0
        self.session_history.clear()

        self.update_stats_display()
        self.msg_label.config(text="🗑️ Stats reset!", fg=self.theme.get("muted"))

    # --------------------------------------------------------
    # ANIMATION
    # --------------------------------------------------------

    def animate_word(self):
        if not self.is_running or not self.animation_running:
            return

        now = time.time()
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

        self.root.after(100, self.animate_word)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    game = TypingGame(root)
    root.mainloop()
