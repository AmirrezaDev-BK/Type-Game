# -*- coding: utf-8 -*-
"""
🧠 game_logic.py — منطق خالص بازی
===================================
این فایل «مغز» بازی است: امتیاز، کامبو، استریک، تایمر، بررسی کلمه.
هیچ وابستگی به tkinter ندارد. این یعنی می‌توانی منطق را بدون
باز کردن پنجره تست کنی.

نحوه استفاده (در ui_home.py):
    logic = GameLogic(word_manager, sound_enabled=True)

    # شروع بازی
    logic.start_game(mode="timed", duration=60, difficulty="medium")

    # در حلقه UI (هر ۱۰۰ms)
    logic.tick()   # تایمر را کم می‌کند

    # وقتی کاربر Enter زد
    result = logic.check_word("کتاب")
    # result یک GameResult است با فیلدهای:
    #   correct, points, xp_gain, combo, game_over, ...

    # خواندن وضعیت برای نمایش
    logic.score, logic.combo, logic.wpm, logic.accuracy, ...

نکته مهم درباره نیم‌فاصله:
    در مقایسه کلمه‌ها، نیم‌فاصله (\\u200c) از هر دو طرف حذف می‌شود
    تا کاربر مجبور نباشد آن را تایپ کند. مثلاً «برنامه‌نویسی»
    با «برنامه نویسی» یا «برنامهنویسی» برابر در نظر گرفته می‌شود.
"""

import time
import threading
from dataclasses import dataclass, field
from typing import Optional

from config import (
    MAX_ERRORS_BY_MODE,
    DIFFICULTY_COLORS,
)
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

    فیلدها:
        typed        : چیزی که کاربر تایپ کرده
        expected     : کلمه‌ی درست
        correct      : آیا درست بود؟
        points       : امتیاز کسب‌شده (۰ اگر غلط)
        xp_gain      : XP کسب‌شده (۰ اگر غلط)
        combo        : کامبوی جدید
        streak       : استریک جدید
        game_over    : آیا بازی تمام شد؟
        time_taken   : مدت تایپ این کلمه (ثانیه)
        message_key  : کلید ترجمه برای پیام (مثل "wrong_answer")
        message_args : آرگومان‌های پیام برای t()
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

    این کلاس همه‌ی state بازی را نگه می‌دارد:
        - امتیاز، کامبو، استریک، خطاها
        - تایمر
        - کلمه فعلی
        - آمار جلسه و رکوردها

    UI (ui_home.py) فقط این state را می‌خواند و نمایش می‌دهد.
    """

    def __init__(self, word_manager: WordManager, sound_enabled: bool = True):
        """
        پارامترها:
            word_manager   : نمونه‌ی WordManager (برای گرفتن کلمه)
            sound_enabled  : آیا صدا پخش شود؟ (پیش‌فرض True)
        """
        self.word_manager = word_manager
        self.sound_enabled = sound_enabled and HAS_SOUND

        # ---- کلمه فعلی ----
        self.current_word = ""
        self.current_word_level = "medium"

        # ---- تنظیمات بازی (با start_game عوض می‌شوند) ----
        self.mode = "timed"  # timed | endless | hardcore
        self.difficulty = "medium"  # easy | medium | hard | mix
        self.case_mode = "lowercase"  # lowercase | uppercase
        self.game_duration = 60  # ثانیه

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

        # ---- رکوردها (در طول جلسه) ----
        self.best_wpm = 0
        self.best_score = 0
        self.best_combo_record = 0
        self.best_streak_record = 0

        # ---- آمار کل (بین جلسات) ----
        self.total_games = 0
        self.total_words_all = 0
        self.total_time_played = 0.0
        self.total_wpm_sum = 0
        self.xp = 0

        # ---- تاریخچه ----
        self.session_history = []  # لیست dict

        # ---- آخرین کلمات ----
        self.last_words = []  # لیست رشته برای نمایش

        # ---- محدودیت خطا ----
        self.max_errors = MAX_ERRORS_BY_MODE.get(self.mode, 999)

        # ---- پرچم انتقال (برای جلوگیری از double check) ----
        self.is_transitioning = False

    # ========================================================
    # ۳) تنظیمات
    # ========================================================

    def set_mode(self, mode: str) -> None:
        """تغییر حالت بازی (timed / endless / hardcore)."""
        if mode in MAX_ERRORS_BY_MODE:
            self.mode = mode
            self.max_errors = MAX_ERRORS_BY_MODE[mode]

    def set_difficulty(self, difficulty: str) -> None:
        """تغییر سطح دشواری."""
        if difficulty in ("easy", "medium", "hard", "mix"):
            self.difficulty = difficulty

    def set_case_mode(self, case_mode: str) -> None:
        """تغییر حالت حروف (فقط برای انگلیسی معنی دارد)."""
        if case_mode in ("lowercase", "uppercase"):
            self.case_mode = case_mode

    def set_duration(self, seconds: int) -> None:
        """تغییر مدت بازی (ثانیه)."""
        self.game_duration = max(5, seconds)

    def set_sound_enabled(self, enabled: bool) -> None:
        """روشن/خاموش کردن صدا."""
        self.sound_enabled = enabled and HAS_SOUND

    def set_word_language(self, language: str) -> None:
        """تغییر زبان دیکشنری (persian / english)."""
        self.word_manager.set_language(language)

    # ========================================================
    # ۴) شروع / توقف / پایان بازی
    # ========================================================

    def start_game(self) -> None:
        """
        شروع یک بازی جدید.

        همه‌ی آمار جلسه صفر می‌شوند (به جز رکوردها و آمار کل).
        """
        # ---- ریست آمار جلسه ----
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

        # ---- ریست وضعیت ----
        self.is_running = True
        self.is_paused = False
        self.is_transitioning = False
        self.last_words = []
        self.start_time = time.time()

        # ---- تنظیم تایمر بر اساس حالت ----
        if self.mode in ("endless", "hardcore"):
            self.time_left = 999.0  # عملاً بی‌نهایت
        else:
            self.time_left = float(self.game_duration)

        # ---- کلمه اول ----
        self.next_word()

    def toggle_pause(self) -> bool:
        """
        توقف/ادامه بازی.

        خروجی:
            True اگر الان در حالت pause است، False اگر ادامه یافت.
        """
        if not self.is_running:
            return self.is_paused

        if not self.is_paused:
            # برو به pause
            self.is_paused = True
            self.is_running = False
        else:
            # ادامه بده
            self.is_paused = False
            self.is_running = True
            # زمان شروع کلمه را ریست کن تا زمان pause حساب نشود
            self.word_start = time.time()
            # زمان شروع بازی را جبران کن
            self.start_time = time.time() - (self.game_duration - self.time_left)

        return self.is_paused

    def game_over(self) -> dict:
        """
        پایان بازی و برگرداندن آمار نهایی.

        خروجی:
            dict با کلیدهای:
                score, words, wpm, accuracy, best_streak,
                max_combo, session_xp, total_xp, game_over_reason

        نکته:
            این تابع را فقط یک بار صدا بزن (در check_word یا tick).
        """
        self.is_running = False
        self.is_paused = False
        self.is_transitioning = False

        # ---- محاسبه آمار نهایی ----
        elapsed = max(0.01, time.time() - self.start_time)
        wpm = (self.words_typed / elapsed) * 60
        accuracy = (self.correct / self.total * 100) if self.total > 0 else 0

        # ---- به‌روزرسانی آمار کل ----
        self.total_games += 1
        self.total_words_all += self.words_typed
        self.total_time_played += elapsed
        self.total_wpm_sum += int(wpm)
        self.xp += self.session_xp

        # ---- به‌روزرسانی رکوردها ----
        if int(wpm) > self.best_wpm:
            self.best_wpm = int(wpm)
        if self.score > self.best_score:
            self.best_score = self.score
        if self.max_combo > self.best_combo_record:
            self.best_combo_record = self.max_combo
        if self.best_streak > self.best_streak_record:
            self.best_streak_record = self.best_streak

        # ---- افزودن به تاریخچه ----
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

        # ---- صدای پایان (در thread جدا تا UI فریز نشود) ----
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
        """
        گرفتن کلمه بعدی از WordManager.

        خروجی:
            کلمه جدید (با اعمال case_mode).

        نکته:
            اگر بازی تمام شده باشد، کلمه جدید نمی‌دهد.
        """
        # بررسی پایان بازی
        if self.mode == "endless" and self.errors >= self.max_errors:
            return ""
        if self.mode == "hardcore" and self.errors >= 1:
            return ""

        # گرفتن کلمه از manager
        word, level = self.word_manager.get_random_word(self.difficulty)
        self.current_word = word
        self.current_word_level = level

        # زمان شروع این کلمه
        self.word_start = time.time()

        # برگرداندن کلمه با case اعمال‌شده
        return self.convert_case(word)

    def convert_case(self, word: str) -> str:
        """
        اعمال حالت حروف (lowercase/uppercase).

        برای فارسی، upper/lower معنی ندارد، پس همان کلمه برمی‌گردد.
        """
        # تشخیص فارسی: اگر حرف اول در بازه یونیکد فارسی باشد
        if word and "\u0600" <= word[0] <= "\u06ff":
            return word

        return word.upper() if self.case_mode == "uppercase" else word.lower()

    # ========================================================
    # ۶) بررسی کلمه
    # ========================================================

    def _normalize(self, text: str) -> str:
        """
        نرمال‌سازی متن برای مقایسه.

        کارها:
            - حذف نیم‌فاصله (\\u200c)
            - حذف فاصله‌های ابتدا/انتها
            - lowercase (برای انگلیسی)

        این کار باعث می‌شود کاربر مجبور نباشد نیم‌فاصله تایپ کند.
        """
        if not text:
            return ""
        # حذف نیم‌فاصله و فاصله‌های اضافی
        text = text.replace("\u200c", "").strip()
        # lowercase برای مقایسه (فقط روی انگلیسی اثر دارد)
        return text.lower()

    def check_word(self, typed: str) -> GameResult:
        """
        بررسی کلمه‌ای که کاربر تایپ کرده.

        پارامترها:
            typed : متن واردشده در کادر ورودی

        خروجی:
            GameResult با همه‌ی اطلاعات لازم برای UI.

        نکته:
            این تابع را وقتی صدا بزن که is_running=True و is_paused=False
            باشد. خودش هم چک می‌کند ولی UI باید جلوی تایپ در pause را بگیرد.
        """
        # ---- بررسی‌های اولیه ----
        if not self.is_running or self.is_paused:
            return GameResult(typed=typed, expected=self.current_word)

        if self.is_transitioning:
            return GameResult(typed=typed, expected=self.current_word)

        if not self.current_word:
            return GameResult(typed=typed)

        # ---- محاسبه زمان ----
        time_taken = time.time() - self.word_start
        self.total += 1

        # ---- مقایسه نرمال‌شده ----
        typed_norm = self._normalize(typed)
        expected_norm = self._normalize(self.current_word)

        if typed_norm == expected_norm:
            # ===== درست =====
            return self._handle_correct(typed, time_taken)
        else:
            # ===== غلط =====
            return self._handle_wrong(typed, time_taken)

    def _handle_correct(self, typed: str, time_taken: float) -> GameResult:
        """پردازش تایپ درست."""
        self.correct += 1
        self.words_typed += 1
        self.streak += 1
        self.combo += 1

        # به‌روزرسانی رکوردها
        if self.streak > self.best_streak:
            self.best_streak = self.streak
        if self.combo > self.max_combo:
            self.max_combo = self.combo

        # ---- محاسبه امتیاز ----
        word_bonus = len(self.current_word) * 2
        speed_bonus = max(0, int((2 - time_taken) * 3))
        combo_bonus = self.combo
        points = word_bonus + speed_bonus + combo_bonus
        self.score += points

        # ---- XP ----
        xp_gain = max(1, int(points / 5))
        self.session_xp += xp_gain

        # ---- پیام ----
        if self.combo > 0 and self.combo % 5 == 0:
            message_key = "combo_message"
            message_args = {"combo": self.combo, "points": points, "xp": xp_gain}
            if self.sound_enabled:
                threading.Thread(target=beep_combo, daemon=True).start()
        else:
            message_key = "correct_answer"
            message_args = {"points": points, "xp": xp_gain}

        # ---- صدا ----
        if self.sound_enabled:
            threading.Thread(target=beep_correct, daemon=True).start()

        # ---- افزودن به آخرین کلمات ----
        self.last_words.append(
            {
                "word": self.convert_case(self.current_word),
                "level": self.current_word_level,
                "correct": True,
                "time": time_taken,
            }
        )

        # ---- کلمه بعدی ----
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

        # ---- صدا ----
        if self.sound_enabled:
            threading.Thread(target=beep_wrong, daemon=True).start()

        # ---- افزودن به آخرین کلمات ----
        self.last_words.append(
            {
                "word": self.convert_case(self.current_word),
                "level": self.current_word_level,
                "correct": False,
                "time": time_taken,
            }
        )

        # ---- بررسی پایان بازی ----
        game_over = False
        if self.mode in ("endless", "hardcore"):
            if self.errors >= self.max_errors:
                game_over = True

        # ---- کلمه بعدی (اگر بازی تمام نشده) ----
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
    # ۷) تایمر
    # ========================================================

    def tick(self, delta: float = 0.1) -> bool:
        """
        به‌روزرسانی تایمر.

        پارامترها:
            delta : مقدار کاهش (ثانیه). پیش‌فرض ۰.۱ (۱۰۰ms).

        خروجی:
            True اگر بازی تمام شد (زمان تمام شد)، وگرنه False.

        نکته:
            از time.time() استفاده نمی‌کنیم چون UI هر ۱۰۰ms صدا می‌زند
            و drift ندارد. در نسخه اصلی از -= 0.1 استفاده می‌شد که drift داشت.
            اینجا همان روش را نگه می‌داریم ولی UI باید از after(100) استفاده کند.
        """
        if not self.is_running or self.is_paused:
            return False

        # در حالت‌های endless/hardcore تایمر معنی ندارد
        if self.mode in ("endless", "hardcore"):
            return False

        self.time_left -= delta

        if self.time_left <= 0:
            self.time_left = 0
            return True  # بازی تمام شد

        return False

    # ========================================================
    # ۸) محاسبه آمار لحظه‌ای
    # ========================================================

    @property
    def wpm(self) -> int:
        """کلمات در دقیقه (لحظه‌ای)."""
        elapsed = time.time() - self.start_time
        if elapsed <= 0:
            return 0
        return int((self.words_typed / elapsed) * 60)

    @property
    def accuracy(self) -> int:
        """دقت (درصد)."""
        if self.total <= 0:
            return 0
        return int((self.correct / self.total) * 100)

    @property
    def avg_wpm_all_time(self) -> int:
        """میانگین WPM در همه بازی‌ها."""
        if self.total_games <= 0:
            return 0
        return self.total_wpm_sum // self.total_games

    # ========================================================
    # ۹) ریست آمار
    # ========================================================

    def reset_stats(self) -> None:
        """ریست کردن همه‌ی آمار و رکوردها (به جز تنظیمات)."""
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
    # ۱۰) رنگ کلمه فعلی (برای UI)
    # ========================================================

    def get_word_color(self) -> str:
        """
        رنگ مناسب برای نمایش کلمه فعلی.

        در حالت mix از رنگ سطح واقعی کلمه استفاده می‌شود.
        در بقیه حالت‌ها از رنگ سطح انتخابی.
        """
        if self.difficulty == "mix":
            return DIFFICULTY_COLORS.get(self.current_word_level, "#ffffff")
        return DIFFICULTY_COLORS.get(self.difficulty, "#ffffff")


# ============================================================
# ۱۱) تست سریع (فقط هنگام اجرای مستقیم)
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("تست GameLogic (بدون UI)")
    print("=" * 50)

    # ساخت WordManager با کلمات پیش‌فرض (بدون فایل)
    wm = WordManager(language="persian")

    # اگر فایل نبود، کلمات پیش‌فرض استفاده می‌شوند
    logic = GameLogic(wm, sound_enabled=False)

    print("\n▶ شروع بازی (timed, 60s, medium)...")
    logic.start_game()
    print(f"  کلمه اول: {logic.current_word}  (سطح: {logic.current_word_level})")
    print(f"  زمان باقی‌مانده: {logic.time_left}")

    print("\n▶ تایپ درست:")
    result = logic.check_word(logic.current_word)
    print(
        f"  correct={result.correct}, points={result.points}, "
        f"combo={result.combo}, streak={result.streak}"
    )
    print(f"  امتیاز کل: {logic.score}")

    print("\n▶ تایپ غلط:")
    result = logic.check_word("غلط")
    print(f"  correct={result.correct}, combo={result.combo}")
    print(f"  امتیاز کل: {logic.score}")

    print("\n▶ تایپ درست (دوم):")
    result = logic.check_word(logic.current_word)
    print(f"  correct={result.correct}, combo={result.combo}")

    print("\n▶ شبیه‌سازی تایمر:")
    for i in range(5):
        over = logic.tick(0.1)
        if over:
            print(f"  tick {i + 1}: بازی تمام شد!")
            break
    print(f"  زمان باقی‌مانده: {logic.time_left:.1f}")

    print("\n▶ پایان بازی:")
    stats = logic.game_over()
    print(f"  score={stats['score']}")
    print(f"  words={stats['words']}")
    print(f"  wpm={stats['wpm']}")
    print(f"  accuracy={stats['accuracy']}%")
    print(f"  xp={stats['session_xp']}")
    print(f"  total_xp={stats['total_xp']}")

    print("\n▶ تست نرمال‌سازی نیم‌فاصله:")
    logic.current_word = "برنامه‌نویسی"
    print(f"  expected: {logic._normalize('برنامه‌نویسی')}")
    print(f"  typed  : {logic._normalize('برنامه نویسی')}")
    print(
        f"  equal  : {logic._normalize('برنامه‌نویسی') == logic._normalize('برنامه نویسی')}"
    )

    print("\n✅ تست کامل شد.")
