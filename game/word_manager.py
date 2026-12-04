# -*- coding: utf-8 -*-
"""
📚 word_manager.py — مدیریت دیکشنری کلمات
==========================================
این فایل کلاس WordManager را تعریف می‌کند که مسئول:

    ۱) خواندن فایل دیکشنری (فارسی یا انگلیسی)
    ۲) دسته‌بندی کلمات بر اساس طول (سطح دشواری)
    ۳) برگرداندن یک کلمه تصادفی با توجه به دشواری درخواستی
    ۴) پشتیبانی از تغییر زبان در حین اجرا

نکته مهم درباره فیلتر:
    فقط فیلتر سطح دشواری (طول کلمه) اعمال می‌شود.
    هیچ فیلتر معنایی یا فنی (عدد، فاصله، علامت) وجود ندارد.
    یعنی هر خط از فایل دیکشنری که خالی نباشد، وارد بازی می‌شود.
"""

import random

from config import (
    DEFAULT_WORD_LANGUAGE,
    ENGLISH_WORD_FILE,
    PERSIAN_WORD_FILE,
)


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
    # ۱) سازنده
    # ========================================================

    def __init__(self, language: str = DEFAULT_WORD_LANGUAGE):
        """
        پارامترها:
            language : زبان دیکشنری ("persian" یا "english")
        """
        # زبان فعلی
        self.language = language

        # سه لیست جداگانه برای سه سطح دشواری
        self.easy_words = []  # کلمات ۳ حرف یا کمتر
        self.medium_words = []  # کلمات ۴ تا ۸ حرف
        self.hard_words = []  # کلمات ۹ حرف یا بیشتر

        # بارگذاری اولیه
        self.load_words()

    # ========================================================
    # ۲) بارگذاری کلمات
    # ========================================================

    def load_words(self) -> None:
        """
        خواندن فایل دیکشنری و دسته‌بندی کلمات بر اساس طول.

        اگر فایل پیدا نشود، از کلمات پیش‌فرض استفاده می‌کند.
        """
        # انتخاب مسیر فایل بر اساس زبان
        path = self._get_word_file_path()

        try:
            with open(path, "r", encoding="utf-8") as f:
                # هر خط یک کلمه؛ خطوط خالی نادیده گرفته می‌شوند
                all_words = [line.strip() for line in f if line.strip()]

            # دسته‌بندی بر اساس طول
            for word in all_words:
                self._add_word(word)

            # چاپ آمار برای دیباگ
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

        قاعده:
            len(word) <= 3   → easy
            len(word) <= 8   → medium
            len(word) > 8    → hard
        """
        length = len(word)
        if length <= 3:
            self.easy_words.append(word)
        elif length <= 8:
            self.medium_words.append(word)
        else:
            self.hard_words.append(word)

    # ========================================================
    # ۳) تغییر زبان
    # ========================================================

    def set_language(self, language: str) -> None:
        """
        تغییر زبان دیکشنری و بارگذاری مجدد کلمات.

        پارامترها:
            language : "persian" یا "english"

        نکته:
            اگر زبان جدید همان زبان فعلی باشد، کاری نمی‌کند.
        """
        if language == self.language:
            return

        if language not in ("persian", "english"):
            print(f"⚠️ زبان نامعتبر: {language}")
            return

        # پاک کردن لیست‌های قبلی
        self.easy_words.clear()
        self.medium_words.clear()
        self.hard_words.clear()

        # تغییر زبان و بارگذاری مجدد
        self.language = language
        self.load_words()

    # ========================================================
    # ۴) کلمات پیش‌فرض (وقتی فایل پیدا نشود)
    # ========================================================

    def use_default_words(self) -> None:
        """
        استفاده از کلمات پیش‌فرض اگر فایل دیکشنری نبود.

        این کلمات کم هستند ولی بازی را از کار نمی‌اندازند.
        """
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
    # ۵) انتخاب کلمه تصادفی
    # ========================================================

    def get_random_word(self, difficulty: str = "medium"):
        """
        برگرداندن یک کلمه تصادفی با توجه به سطح دشواری.

        پارامترها:
            difficulty : "easy" | "medium" | "hard" | "mix"

        خروجی:
            تاپل (word, level) که:
                word  : کلمه انتخاب‌شده
                level : سطح واقعی کلمه ("easy"/"medium"/"hard")

        نکته درباره "mix":
            یک سطح تصادفی انتخاب می‌شود، بعد از آن سطح کلمه گرفته می‌شود.
            سطح برگشتی، سطح واقعی است (نه "mix").
        """
        # حالت ترکیبی: اول سطح، بعد کلمه
        if difficulty == "mix":
            level = random.choice(["easy", "medium", "hard"])
            words = self._get_list_by_level(level)
            if not words:
                # اگر لیست خالی بود، به کلمه پیش‌فرض برگرد
                return self._fallback_word(level)
            return random.choice(words), level

        # حالت عادی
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
        """
        کلمه جایگزین وقتی لیست خالی است.

        این حالت فقط وقتی پیش می‌آید که فایل دیکشنری خالی باشد
        یا هیچ کلمه‌ای در آن سطح وجود نداشته باشد.
        """
        fallback = "سلام" if self.language == "persian" else "hello"
        print(f"⚠️ لیست {level} خالی است — استفاده از '{fallback}'")
        return fallback, level

    # ========================================================
    # ۶) اطلاعات آماری
    # ========================================================

    def get_counts(self) -> dict:
        """
        برگرداندن تعداد کلمات هر سطح.

        خروجی:
            dict با کلیدهای "easy"، "medium"، "hard"

        کاربرد:
            نمایش در صفحه تنظیمات یا دیباگ.
        """
        return {
            "easy": len(self.easy_words),
            "medium": len(self.medium_words),
            "hard": len(self.hard_words),
        }

    def get_total_count(self) -> int:
        """تعداد کل کلمات بارگذاری‌شده."""
        return len(self.easy_words) + len(self.medium_words) + len(self.hard_words)


# ============================================================
# ۷) تست سریع (فقط هنگام اجرای مستقیم)
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("تست WordManager")
    print("=" * 50)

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
    wm_fa.set_language("french")  # باید رد شود
