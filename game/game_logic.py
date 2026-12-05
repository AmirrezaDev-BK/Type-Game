# -*- coding: utf-8 -*-
"""
🧠 game_logic.py — منطق خالص بازی
===================================
این فایل «مغز» بازی است: امتیاز، کامبو، استریک، تایمر، بررسی کلمه.
هیچ وابستگی به tkinter ندارد.

نکته مهم درباره یکسان‌سازی حروف:
    در فارسی، بعضی حروف دو شکل دارند (فارسی و عربی) که ظاهرشان
    یکسان است ولی کد یونیکد متفاوتی دارند:
        ی (U+06CC)  vs  ي (U+064A)
        ک (U+06A9)  vs  ك (U+0643)
        ه (U+0647)  vs  ة (U+0629)
    اگر کاربر «ی» تایپ کند و کلمه با «ي» نوشته شده باشد، مقایسه
    ساده اشتباه می‌شود. برای همین در _normalize() همه را به شکل
    فارسی یکسان می‌کنیم.
"""

import time
import threading
from dataclasses import dataclass, field

from config import MAX_ERRORS_BY_MODE, DIFFICULTY_COLORS
from word_manager import WordManager
from sound import (
    HAS_SOUND,
    beep_correct,
    beep_wrong,
    beep_combo,
    beep_game_over,
)


# ============================================================
# ۱) ساختار نتیجه‌ی بررسی کلمه
# ============================================================


@dataclass
class GameResult:
    """
    نتیجه‌ی یک بار بررسی کلمه (وقتی کاربر Enter می‌زند).
    """

    typed: str = ""
    expected: str = ""
    correct: bool = False
    points: int = 0
    xp_gain: int = 0
    combo: int = 0
    streak: int = 0
    game_over: bool = False
    time_taken: float = 0.0
    message_key: str = ""
    message_args: dict = field(default_factory=dict)


# ============================================================
# ۲) کلاس اصلی منطق بازی
# ============================================================


class GameLogic:
    """
    منطق خالص بازی — بدون UI.
    """

    def __init__(self, word_manager: WordManager, sound_enabled: bool = True):
        self.word_manager = word_manager
        self.sound_enabled = sound_enabled and HAS_SOUND

        # ---- کلمه فعلی ----
        self.current_word = ""
        self.current_word_level = "medium"

        # ---- تنظیمات بازی ----
        self.mode = "timed"
        self.difficulty = "medium"
        self.case_mode = "lowercase"
        self.game_duration = 60

        # ---- وضعیت ----
        self.is_running = False
        self.is_paused = False
        self.time_left = 60.0
        self.start_time = 0.0
        self.word_start = 0.0

        # ---- آمار جلسه ----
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

        # ---- رکوردها ----
        self.best_wpm = 0
        self.best_score = 0
        self.best_combo_record = 0
        self.best_streak_record = 0

        # ---- آمار کل ----
        self.total_games = 0
        self.total_words_all = 0
        self.total_time_played = 0.0
        self.total_wpm_sum = 0
        self.xp = 0

        # ---- تاریخچه ----
        self.session_history = []

        # ---- آخرین کلمات ----
        self.last_words = []

        # ---- محدودیت خطا ----
        self.max_errors = MAX_ERRORS_BY_MODE.get(self.mode, 999)

        # ---- پرچم انتقال ----
        self.is_transitioning = False

    # ========================================================
    # ۳) تنظیمات
    # ========================================================

    def set_mode(self, mode: str) -> None:
        if mode in MAX_ERRORS_BY_MODE:
            self.mode = mode
            self.max_errors = MAX_ERRORS_BY_MODE[mode]

    def set_difficulty(self, difficulty: str) -> None:
        if difficulty in ("easy", "medium", "hard", "mix"):
            self.difficulty = difficulty

    def set_case_mode(self, case_mode: str) -> None:
        if case_mode in ("lowercase", "uppercase"):
            self.case_mode = case_mode

    def set_duration(self, seconds: int) -> None:
        self.game_duration = max(5, seconds)

    def set_sound_enabled(self, enabled: bool) -> None:
        self.sound_enabled = enabled and HAS_SOUND

    def set_word_language(self, language: str) -> None:
        self.word_manager.set_language(language)

    # ========================================================
    # ۴) شروع / توقف / پایان
    # ========================================================

    def start_game(self) -> None:
        """شروع یک بازی جدید."""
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

        self.is_running = True
        self.is_paused = False
        self.is_transitioning = False
        self.last_words = []
        self.start_time = time.time()

        if self.mode in ("endless", "hardcore"):
            self.time_left = 999.0
        else:
            self.time_left = float(self.game_duration)

        self.next_word()

    def toggle_pause(self) -> bool:
        """توقف/ادامه بازی."""
        if not self.is_running:
            return self.is_paused

        if not self.is_paused:
            self.is_paused = True
            self.is_running = False
        else:
            self.is_paused = False
            self.is_running = True
            self.word_start = time.time()
            # جبران زمان pause
            self.start_time = time.time() - (self.game_duration - self.time_left)

        return self.is_paused

    def game_over(self) -> dict:
        """پایان بازی و برگرداندن آمار نهایی."""
        self.is_running = False
        self.is_paused = False
        self.is_transitioning = False

        elapsed = max(0.01, time.time() - self.start_time)
        wpm = (self.words_typed / elapsed) * 60
        accuracy = (self.correct / self.total * 100) if self.total > 0 else 0

        self.total_games += 1
        self.total_words_all += self.words_typed
        self.total_time_played += elapsed
        self.total_wpm_sum += int(wpm)
        self.xp += self.session_xp

        if int(wpm) > self.best_wpm:
            self.best_wpm = int(wpm)
        if self.score > self.best_score:
            self.best_score = self.score
        if self.max_combo > self.best_combo_record:
            self.best_combo_record = self.max_combo
        if self.best_streak > self.best_streak_record:
            self.best_streak_record = self.best_streak

        from datetime import datetime

        self.session_history.append(
            {
                "date": datetime.now().strftime("%m-%d %H:%M"),
                "score": self.score,
                "wpm": int(wpm),
                "accuracy": int(accuracy),
                "mode": self.mode,
                "difficulty": self.difficulty,
            }
        )

        if self.sound_enabled:
            threading.Thread(target=beep_game_over, daemon=True).start()

        return {
            "score": self.score,
            "words": self.words_typed,
            "wpm": int(wpm),
            "accuracy": int(accuracy),
            "best_streak": self.best_streak,
            "max_combo": self.max_combo,
            "session_xp": self.session_xp,
            "total_xp": self.xp,
        }

    # ========================================================
    # ۵) کلمه بعدی
    # ========================================================

    def next_word(self) -> str:
        """گرفتن کلمه بعدی از WordManager."""
        if self.mode == "endless" and self.errors >= self.max_errors:
            return ""
        if self.mode == "hardcore" and self.errors >= 1:
            return ""

        word, level = self.word_manager.get_random_word(self.difficulty)
        self.current_word = word
        self.current_word_level = level
        self.word_start = time.time()

        return self.convert_case(word)

    def convert_case(self, word: str) -> str:
        """اعمال حالت حروف (برای فارسی بی‌اثر است)."""
        if word and "\u0600" <= word[0] <= "\u06ff":
            return word
        return word.upper() if self.case_mode == "uppercase" else word.lower()

    # ========================================================
    # ۶) نرمال‌سازی (اصلاح ی/ي، ک/ك، ة/ه + نیم‌فاصله)
    # ========================================================

    def _normalize(self, text: str) -> str:
        """
        نرمال‌سازی متن برای مقایسه.

        کارها:
            ۱) حذف نیم‌فاصله
            ۲) یکسان‌سازی حروف عربی به فارسی
            ۳) lowercase برای انگلیسی

        این کار باعث می‌شود:
            - «ی» و «ي» یکسان در نظر گرفته شوند
            - «ک» و «ك» یکسان در نظر گرفته شوند
            - «ه» و «ة» یکسان در نظر گرفته شوند
            - کاربر مجبور نباشد نیم‌فاصله تایپ کند
        """
        if not text:
            return ""

        # حذف نیم‌فاصله و فاصله‌های اضافی
        text = text.replace("\u200c", "").strip()

        # یکسان‌سازی حروف عربی به فارسی
        text = text.replace("ي", "ی")  # ي عربی → ی فارسی
        text = text.replace("ك", "ک")  # ك عربی → ک فارسی
        text = text.replace("ة", "ه")  # ة عربی → ه فارسی

        # lowercase برای انگلیسی
        return text.lower()

    # ========================================================
    # ۷) بررسی کلمه
    # ========================================================

    def check_word(self, typed: str) -> GameResult:
        """بررسی کلمه‌ای که کاربر تایپ کرده."""
        if not self.is_running or self.is_paused:
            return GameResult(typed=typed, expected=self.current_word)

        if self.is_transitioning:
            return GameResult(typed=typed, expected=self.current_word)

        if not self.current_word:
            return GameResult(typed=typed)

        time_taken = time.time() - self.word_start
        self.total += 1

        typed_norm = self._normalize(typed)
        expected_norm = self._normalize(self.current_word)

        if typed_norm == expected_norm:
            return self._handle_correct(typed, time_taken)
        else:
            return self._handle_wrong(typed, time_taken)

    def _handle_correct(self, typed: str, time_taken: float) -> GameResult:
        """پردازش تایپ درست."""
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
            message_key = "combo_message"
            message_args = {"combo": self.combo, "points": points, "xp": xp_gain}
            if self.sound_enabled:
                threading.Thread(target=beep_combo, daemon=True).start()
        else:
            message_key = "correct_answer"
            message_args = {"points": points, "xp": xp_gain}

        if self.sound_enabled:
            threading.Thread(target=beep_correct, daemon=True).start()

        self.last_words.append(
            {
                "word": self.convert_case(self.current_word),
                "level": self.current_word_level,
                "correct": True,
                "time": time_taken,
            }
        )

        self.next_word()

        return GameResult(
            typed=typed,
            expected=self.current_word,
            correct=True,
            points=points,
            xp_gain=xp_gain,
            combo=self.combo,
            streak=self.streak,
            game_over=False,
            time_taken=time_taken,
            message_key=message_key,
            message_args=message_args,
        )

    def _handle_wrong(self, typed: str, time_taken: float) -> GameResult:
        """پردازش تایپ غلط."""
        self.errors += 1
        self.combo = 0
        self.streak = 0
        self.score = max(0, self.score - 3)

        if self.sound_enabled:
            threading.Thread(target=beep_wrong, daemon=True).start()

        self.last_words.append(
            {
                "word": self.convert_case(self.current_word),
                "level": self.current_word_level,
                "correct": False,
                "time": time_taken,
            }
        )

        game_over = False
        if self.mode in ("endless", "hardcore"):
            if self.errors >= self.max_errors:
                game_over = True

        if not game_over:
            self.next_word()

        return GameResult(
            typed=typed,
            expected=self.current_word,
            correct=False,
            points=0,
            xp_gain=0,
            combo=0,
            streak=0,
            game_over=game_over,
            time_taken=time_taken,
            message_key="wrong_answer",
            message_args={"word": self.convert_case(self.current_word)},
        )

    # ========================================================
    # ۸) تایمر
    # ========================================================

    def tick(self, delta: float = 0.1) -> bool:
        """به‌روزرسانی تایمر. True اگر بازی تمام شد."""
        if not self.is_running or self.is_paused:
            return False

        if self.mode in ("endless", "hardcore"):
            return False

        self.time_left -= delta

        if self.time_left <= 0:
            self.time_left = 0
            return True

        return False

    # ========================================================
    # ۹) آمار لحظه‌ای
    # ========================================================

    @property
    def wpm(self) -> int:
        elapsed = time.time() - self.start_time
        if elapsed <= 0:
            return 0
        return int((self.words_typed / elapsed) * 60)

    @property
    def accuracy(self) -> int:
        if self.total <= 0:
            return 0
        return int((self.correct / self.total) * 100)

    @property
    def avg_wpm_all_time(self) -> int:
        if self.total_games <= 0:
            return 0
        return self.total_wpm_sum // self.total_games

    # ========================================================
    # ۱۰) ریست
    # ========================================================

    def reset_stats(self) -> None:
        """ریست همه‌ی آمار و رکوردها."""
        self.best_wpm = 0
        self.best_score = 0
        self.best_combo_record = 0
        self.best_streak_record = 0
        self.total_games = 0
        self.total_words_all = 0
        self.total_time_played = 0.0
        self.total_wpm_sum = 0
        self.xp = 0
        self.session_xp = 0
        self.session_history.clear()

    # ========================================================
    # ۱۱) رنگ کلمه
    # ========================================================

    def get_word_color(self) -> str:
        """رنگ مناسب برای نمایش کلمه فعلی."""
        if self.difficulty == "mix":
            return DIFFICULTY_COLORS.get(self.current_word_level, "#ffffff")
        return DIFFICULTY_COLORS.get(self.difficulty, "#ffffff")


# ============================================================
# ۱۲) تست سریع
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("تست GameLogic")
    print("=" * 50)

    wm = WordManager(language="persian")
    logic = GameLogic(wm, sound_enabled=False)

    print("\n▶ تست نرمال‌سازی ی/ي:")
    print(f"  normalize('ي') = {logic._normalize('ي')!r}")
    print(f"  normalize('ی') = {logic._normalize('ی')!r}")
    print(f"  برابر؟ {logic._normalize('ي') == logic._normalize('ی')}")

    print("\n▶ تست ک/ك:")
    print(f"  normalize('ك') = {logic._normalize('ك')!r}")
    print(f"  normalize('ک') = {logic._normalize('ک')!r}")
    print(f"  برابر؟ {logic._normalize('ك') == logic._normalize('ک')}")

    print("\n▶ تست نیم‌فاصله:")
    print(f"  normalize('برنامه‌نویسی') = {logic._normalize('برنامه‌نویسی')!r}")
    print(f"  normalize('برنامه نویسی') = {logic._normalize('برنامه نویسی')!r}")

    print("\n▶ شروع بازی و تایپ درست:")
    logic.start_game()
    word = logic.current_word
    print(f"  کلمه: {word}")
    result = logic.check_word(word)
    print(f"  correct={result.correct}, points={result.points}, combo={result.combo}")

    print("\n✅ تست کامل شد.")
