# -*- coding: utf-8 -*-
"""
📚 word_manager.py — مدیریت دیکشنری کلمات
==========================================
این فایل کلاس WordManager را تعریف می‌کند که مسئول:

    ۱) خواندن فایل دیکشنری (فارسی یا انگلیسی)
    ۲) یکسان‌سازی حروف عربی به فارسی (ي→ی، ك→ک، ة→ه)
    ۳) دسته‌بندی کلمات بر اساس طول (سطح دشواری)
    ۴) برگرداندن یک کلمه تصادفی با توجه به دشواری
    ۵) پشتیبانی از تغییر زبان در حین اجرا

نکته مهم درباره فیلتر:
    فقط فیلتر سطح دشواری (طول کلمه) اعمال می‌شود.
    هیچ فیلتر معنایی یا فنی وجود ندارد.

نکته مهم درباره یکسان‌سازی:
    در فارسی، بعضی حروف دو شکل دارند (فارسی و عربی) که ظاهرشان
    یکسان است ولی کد یونیکد متفاوتی دارند:
        ی (U+06CC)  vs  ي (U+064A)
        ک (U+06A9)  vs  ك (U+0643)
        ه (U+0647)  vs  ة (U+0629)
    اگر فایل دیکشنری با «ي» عربی نوشته شده باشد، کلمه نمایش‌داده‌شده
    هم عربی می‌شود. برای همین هنگام خواندن فایل، همه را به فارسی
    یکسان می‌کنیم.
"""

import random

from config import (
    PERSIAN_WORD_FILE,
    ENGLISH_WORD_FILE,
    DEFAULT_WORD_LANGUAGE,
)


# ============================================================
# ۱) تابع یکسان‌سازی حروف
# ============================================================


def normalize_persian(word: str) -> str:
    """
    یکسان‌سازی حروف عربی به فارسی.

    این تابع هم در WordManager و هم در GameLogic استفاده می‌شود.
    (در GameLogic به عنوان بخشی از _normalize).

    پارامترها:
        word : کلمه‌ای که ممکن است حروف عربی داشته باشد

    خروجی:
        کلمه با حروف فارسی یکسان‌شده

    مثال:
        normalize_persian("كتابي") → "کتابی"
    """
    if not word:
        return ""

    # ي عربی → ی فارسی
    word = word.replace("ي", "ی")
    # ك عربی → ک فارسی
    word = word.replace("ك", "ک")
    # ة عربی → ه فارسی
    word = word.replace("ة", "ه")

    return word


class WordManager:
    """
    مدیر کلمات بازی.

    استفاده:
        wm = WordManager()                    # پیش‌فرض: فارسی
        wm = WordManager(language="english")  # انگلیسی
        wm.set_language("english")            # تغییر در حین اجرا

        word, level = wm.get_random_word("medium")
    """

    # ========================================================
    # ۲) سازنده
    # ========================================================

    def __init__(self, language: str = DEFAULT_WORD_LANGUAGE):
        """
        پارامترها:
            language : زبان دیکشنری ("persian" یا "english")
        """
        self.language = language

        # سه لیست جداگانه برای سه سطح دشواری
        self.easy_words = []  # کلمات ۳ حرف یا کمتر
        self.medium_words = []  # کلمات ۴ تا ۸ حرف
        self.hard_words = []  # کلمات ۹ حرف یا بیشتر

        self.load_words()

    # ========================================================
    # ۳) بارگذاری کلمات
    # ========================================================

    def load_words(self) -> None:
        """خواندن فایل دیکشنری و دسته‌بندی کلمات بر اساس طول."""
        path = self._get_word_file_path()

        try:
            with open(path, "r", encoding="utf-8") as f:
                all_words = [line.strip() for line in f if line.strip()]

            for word in all_words:
                self._add_word(word)

            print(
                f"✅ Loaded ({self.language}): "
                f"Easy={len(self.easy_words)}, "
                f"Medium={len(self.medium_words)}, "
                f"Hard={len(self.hard_words)}"
            )

        except FileNotFoundError:
            print(f"❌ فایل دیکشنری پیدا نشد: {path}")
            print("   از کلمات پیش‌فرض استفاده می‌شود.")
            self.use_default_words()

    def _get_word_file_path(self) -> str:
        """برگرداندن مسیر فایل دیکشنری بر اساس زبان فعلی."""
        if self.language == "persian":
            return PERSIAN_WORD_FILE
        else:
            return ENGLISH_WORD_FILE

    def _add_word(self, word: str) -> None:
        """
        افزودن یک کلمه به لیست مناسب بر اساس طول آن.

        نکته:
            قبل از افزودن، حروف عربی به فارسی یکسان می‌شوند.
            (فقط برای زبان فارسی)
        """
        # یکسان‌سازی حروف برای فارسی
        if self.language == "persian":
            word = normalize_persian(word)

        length = len(word)
        if length <= 3:
            self.easy_words.append(word)
        elif length <= 8:
            self.medium_words.append(word)
        else:
            self.hard_words.append(word)

    # ========================================================
    # ۴) تغییر زبان
    # ========================================================

    def set_language(self, language: str) -> None:
        """تغییر زبان دیکشنری و بارگذاری مجدد کلمات."""
        if language == self.language:
            return

        if language not in ("persian", "english"):
            print(f"⚠️ زبان نامعتبر: {language}")
            return

        self.easy_words.clear()
        self.medium_words.clear()
        self.hard_words.clear()

        self.language = language
        self.load_words()

    # ========================================================
    # ۵) کلمات پیش‌فرض
    # ========================================================

    def use_default_words(self) -> None:
        """استفاده از کلمات پیش‌فرض اگر فایل دیکشنری نبود."""
        defaults = {
            "persian": [
                "آب",
                "نان",
                "دل",
                "کم",
                "بد",
                "خوب",
                "کتاب",
                "خانه",
                "مدرسه",
                "دانشجو",
                "کامپیوتر",
                "برنامه",
                "نویسی",
                "ایران",
            ],
            "english": [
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
            ],
        }

        for word in defaults.get(self.language, defaults["english"]):
            self._add_word(word)

        print(
            f"✅ Default words ({self.language}): "
            f"Easy={len(self.easy_words)}, "
            f"Medium={len(self.medium_words)}, "
            f"Hard={len(self.hard_words)}"
        )

    # ========================================================
    # ۶) انتخاب کلمه تصادفی
    # ========================================================

    def get_random_word(self, difficulty: str = "medium"):
        """برگرداندن یک کلمه تصادفی با توجه به سطح دشواری."""
        if difficulty == "mix":
            level = random.choice(["easy", "medium", "hard"])
            words = self._get_list_by_level(level)
            if not words:
                return self._fallback_word(level)
            return random.choice(words), level

        words = self._get_list_by_level(difficulty)
        if not words:
            return self._fallback_word(difficulty)
        return random.choice(words), difficulty

    def _get_list_by_level(self, level: str) -> list:
        """برگرداندن لیست کلمات یک سطح مشخص."""
        return {
            "easy": self.easy_words,
            "medium": self.medium_words,
            "hard": self.hard_words,
        }.get(level, self.medium_words)

    def _fallback_word(self, level: str):
        """کلمه جایگزین وقتی لیست خالی است."""
        fallback = "سلام" if self.language == "persian" else "hello"
        print(f"⚠️ لیست {level} خالی است — استفاده از '{fallback}'")
        return fallback, level

    # ========================================================
    # ۷) آمار
    # ========================================================

    def get_counts(self) -> dict:
        """برگرداندن تعداد کلمات هر سطح."""
        return {
            "easy": len(self.easy_words),
            "medium": len(self.medium_words),
            "hard": len(self.hard_words),
        }

    def get_total_count(self) -> int:
        """تعداد کل کلمات بارگذاری‌شده."""
        return len(self.easy_words) + len(self.medium_words) + len(self.hard_words)


# ============================================================
# ۸) تست سریع
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("تست WordManager")
    print("=" * 50)

    # تست یکسان‌سازی
    print("\n▶ تست normalize_persian:")
    print(f"  'كتابي' → {normalize_persian('كتابي')!r}")
    print(f"  'کتابی' → {normalize_persian('کتابی')!r}")
    print(f"  برابر؟ {normalize_persian('كتابي') == normalize_persian('کتابی')}")

    # تست فارسی
    print("\n🇮🇷 فارسی:")
    wm_fa = WordManager(language="persian")
    print("  تعداد:", wm_fa.get_counts())
    print("  جمع:", wm_fa.get_total_count())

    for diff in ["easy", "medium", "hard", "mix"]:
        word, level = wm_fa.get_random_word(diff)
        print(f"  {diff:8s} → {word:20s} (سطح: {level})")

    # تست انگلیسی
    print("\n🇬🇧 انگلیسی:")
    wm_en = WordManager(language="english")
    print("  تعداد:", wm_en.get_counts())
    print("  جمع:", wm_en.get_total_count())

    for diff in ["easy", "medium", "hard", "mix"]:
        word, level = wm_en.get_random_word(diff)
        print(f"  {diff:8s} → {word:20s} (سطح: {level})")

    # تست تغییر زبان
    print("\n🔄 تغییر زبان از فارسی به انگلیسی:")
    wm_fa.set_language("english")
    print("  زبان فعلی:", wm_fa.language)
    print("  تعداد:", wm_fa.get_counts())

    # تست زبان نامعتبر
    print("\n⚠️ تست زبان نامعتبر:")
    wm_fa.set_language("french")
