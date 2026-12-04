# -*- coding: utf-8 -*-
"""
🌐 i18n.py — سیستم بین‌المللی‌سازی (Internationalization)
=========================================================
این فایل تمام متن‌های قابل نمایش در رابط کاربری را در دو زبان
فارسی و انگلیسی نگه می‌دارد. هر جای برنامه که متنی به کاربر
نمایش داده می‌شود، باید از تابع t() استفاده کند تا با تغییر
زبان UI، آن متن هم عوض شود.

نحوه استفاده:
    from i18n import t

    # فرض کن زبان فعلی "persian" است
    label = t("new_game")        # → "بازی جدید"

    # یا با زبان صریح
    label = t("new_game", "english")  # → "New Game"

نکته مهم:
    این فایل به هیچ فایل دیگری وابسته نیست.
    فقط از config برای زبان پیش‌فرض استفاده می‌کند (اختیاری).
"""

from config import DEFAULT_UI_LANGUAGE

# ============================================================
# ۱) دیکشنری ترجمه‌ها
# ============================================================
# ساختار: { "persian": {کلید: متن}, "english": {کلید: متن} }
#
# هر کلید باید در هر دو زبان وجود داشته باشد.
# اگر کلیدی در یک زبان نبود، تابع t() خود کلید را برمی‌گرداند
# تا سریع متوجه کمبود ترجمه بشوی.

TRANSLATIONS = {
    # --------------------------------------------------------
    # 🇮🇷 فارسی
    # --------------------------------------------------------
    "persian": {
        # --- عنوان و منوها ---
        "app_title": "⌨️ بازی تایپ حرفه‌ای",
        "home": "🏠 خانه",
        "learn": "📚 آموزش",
        "settings": "⚙️ تنظیمات",
        # --- صفحه بازی ---
        "play": "بازی",
        "new_game": "▶  بازی جدید",
        "pause": "⏸  توقف",
        "resume": "▶  ادامه",
        "type_the_words": "🎯 کلمه‌ها را تایپ کنید!",
        "start": "شروع",
        "game_over": "🏁 بازی تمام شد!",
        "paused": "⏸️ متوقف شد — تایپ غیرفعال است",
        "resumed": "▶️ ادامه یافت",
        "last_words": "📝  آخرین کلمات",
        # --- آمار ---
        "statistics": "📊  آمار",
        "total_xp": "⚡  کل XP",
        "best_records": "🏆  رکوردها",
        "best_wpm": "⚡ بهترین WPM",
        "best_score": "🎯 بهترین امتیاز",
        "max_combo": "🔥 بیشترین کامبو",
        "best_streak": "⭐ بهترین استریک",
        "all_time": "📈  کل زمان",
        "games": "🎮 بازی‌ها",
        "words_typed": "📝 کلمات تایپ‌شده",
        "time_played": "⏱️ زمان بازی",
        "avg_wpm": "⚡ میانگین WPM",
        "recent_games": "📋  بازی‌های اخیر",
        "no_games_yet": "هنوز بازی‌ای نکرده‌اید!",
        # --- تنظیمات سریع در صفحه بازی ---
        "mode": "حالت",
        "time": "زمان",
        "difficulty": "دشواری",
        "case": "حروف",
        "font": "فونت",
        "language": "زبان",
        "sound": "🔊 صدا",
        "mute": "🔇 بی‌صدا",
        "fullscreen": "⛶ تمام‌صفحه",
        "exit_fullscreen": "⛶ خروج",
        "tips": "💡 نکات",
        # --- حالت‌ها ---
        "mode_timed": "زمان‌دار",
        "mode_endless": "بی‌پایان",
        "mode_hardcore": "حرفه‌ای",
        "difficulty_easy": "آسان",
        "difficulty_medium": "متوسط",
        "difficulty_hard": "سخت",
        "difficulty_mix": "ترکیبی",
        "case_lowercase": "حروف کوچک",
        "case_uppercase": "حروف بزرگ",
        # --- پیام‌های بازی ---
        "wrong_answer": "❌ اشتباه!  درست: {word}",
        "correct_answer": "✅ +{points}  (+{xp} XP)",
        "combo_message": "🔥 کامبو {combo}x!  +{points}  (+{xp} XP)",
        "hardcore_mode": "💀 حالت حرفه‌ای — ۱ اشتباه!",
        "endless_mode": "♾️ حالت بی‌پایان — ۳ جان!",
        "timed_mode": "⏱️ حالت زمان‌دار",
        "duration_set": "⏱️ مدت: {seconds} ثانیه",
        "custom_duration": "⏱️ مدت دلخواه: {seconds} ثانیه",
        "difficulty_set": "🎯 دشواری: {level}",
        "case_set": "🔤 حروف: {mode}",
        "theme_set": "🎨 تم: {name}",
        "language_set": "🌐 زبان: {name}",
        "stats_reset": "🗑️ آمار پاک شد!",
        "sound_not_supported": "🔇 صدا در این سیستم پشتیبانی نمی‌شود",
        # --- موسیقی ---
        "no_track": "بدون آهنگ",
        "playlist_empty": "🎵 لیست پخش خالی است",
        "pygame_not_installed": "🎵 pygame نصب نیست",
        "added_tracks": "🎵 {count} آهنگ اضافه شد",
        "playlist_cleared": "🎵 لیست پخش پاک شد",
        "add_music": "➕ افزودن",
        "clear_music": "🗑 پاک کردن",
        "playlist": "📋 لیست",
        "loop_off": "🔁 خاموش",
        "loop_one": "🔂 یکی",
        "loop_all": "🔁 همه",
        "volume": "🔊",
        # --- دیالوگ‌ها ---
        "ok": "✓  تایید",
        "cancel": "✕  لغو",
        "close": "بستن",
        "play_selected": "▶ پخش",
        "remove_selected": "🗑 حذف",
        "reset_stats": "🗑  پاک کردن آمار",
        "reset_stats_confirm": "همه آمار و XP پاک شود؟",
        "clear_playlist_confirm": "همه آهنگ‌ها حذف شوند؟",
        "custom_time_title": "زمان دلخواه",
        "custom_time_prompt": "⏱️  مدت را وارد کنید (ثانیه)",
        "select_music_files": "انتخاب فایل‌های موسیقی",
        "audio_files": "فایل‌های صوتی",
        "all_files": "همه فایل‌ها",
        # --- صفحه آموزش ---
        "learn_title": "📚  آموزش",
        "learn_game_tab": "🎮 آموزش بازی",
        "learn_typing_tab": "⌨️ آموزش تایپ",
        "learn_game_intro": "با این بازی چطور کار کنیم؟",
        "learn_typing_intro": "چطور سریع‌تر و دقیق‌تر تایپ کنیم؟",
        "prev": "◀  قبلی",
        "next": "بعدی  ▶",
        "random": "🔀 تصادفی",
        # --- صفحه تنظیمات ---
        "settings_title": "⚙️  تنظیمات",
        "ui_language": "زبان رابط",
        "word_language": "زبان کلمات",
        "theme": "تم رنگی",
        "sound_section": "صدا",
        "music_section": "موسیقی",
        "game_section": "تنظیمات بازی",
        "appearance_section": "ظاهر",
        "stats_section": "آمار",
        "persian": "فارسی",
        "english": "انگلیسی",
        # --- نکات تایپ (عنوان) ---
        "tip_counter": "نکته {current} از {total}",
        # --- پایان بازی (پیام باکس) ---
        "game_over_title": "بازی تمام شد",
        "final_score": "🏆 امتیاز",
        "final_words": "📝 کلمات",
        "final_wpm": "⚡ WPM",
        "final_accuracy": "✅ دقت",
        "final_best_streak": "🔥 بهترین استریک",
        "final_max_combo": "💎 بیشترین کامبو",
        "final_xp_gained": "⭐ XP کسب‌شده",
        "final_total_xp": "📊 کل XP",
    },
    # --------------------------------------------------------
    # 🇬🇧 English
    # --------------------------------------------------------
    "english": {
        # --- Title & menus ---
        "app_title": "⌨️ Typing Game Pro",
        "home": "🏠 Home",
        "learn": "📚 Learn",
        "settings": "⚙️ Settings",
        # --- Game page ---
        "play": "Play",
        "new_game": "▶  New Game",
        "pause": "⏸  Pause",
        "resume": "▶  Resume",
        "type_the_words": "🎯 Type the words!",
        "start": "Start",
        "game_over": "🏁 Game Over!",
        "paused": "⏸️ Paused — typing disabled",
        "resumed": "▶️ Resumed",
        "last_words": "📝  Last Words",
        # --- Stats ---
        "statistics": "📊  STATISTICS",
        "total_xp": "⚡  TOTAL XP",
        "best_records": "🏆  BEST RECORDS",
        "best_wpm": "⚡ Best WPM",
        "best_score": "🎯 Best Score",
        "max_combo": "🔥 Max Combo",
        "best_streak": "⭐ Best Streak",
        "all_time": "📈  ALL TIME",
        "games": "🎮 Games",
        "words_typed": "📝 Words Typed",
        "time_played": "⏱️ Time Played",
        "avg_wpm": "⚡ Avg WPM",
        "recent_games": "📋  RECENT GAMES",
        "no_games_yet": "No games yet!",
        # --- Quick settings on game page ---
        "mode": "Mode",
        "time": "Time",
        "difficulty": "Difficulty",
        "case": "Case",
        "font": "Font",
        "language": "Language",
        "sound": "🔊 Sound",
        "mute": "🔇 Mute",
        "fullscreen": "⛶ Full",
        "exit_fullscreen": "⛶ Exit",
        "tips": "💡 Tips",
        # --- Modes ---
        "mode_timed": "Timed",
        "mode_endless": "Endless",
        "mode_hardcore": "Hardcore",
        "difficulty_easy": "Easy",
        "difficulty_medium": "Medium",
        "difficulty_hard": "Hard",
        "difficulty_mix": "Mix",
        "case_lowercase": "Lowercase",
        "case_uppercase": "Uppercase",
        # --- Game messages ---
        "wrong_answer": "❌ Wrong!  Correct: {word}",
        "correct_answer": "✅ +{points}  (+{xp} XP)",
        "combo_message": "🔥 {combo}x Combo!  +{points}  (+{xp} XP)",
        "hardcore_mode": "💀 Hardcore Mode — 1 mistake!",
        "endless_mode": "♾️ Endless Mode — 3 lives!",
        "timed_mode": "⏱️ Timed Mode",
        "duration_set": "⏱️ Duration: {seconds}s",
        "custom_duration": "⏱️ Custom duration: {seconds}s",
        "difficulty_set": "🎯 Difficulty: {level}",
        "case_set": "🔤 Case: {mode}",
        "theme_set": "🎨 Theme: {name}",
        "language_set": "🌐 Language: {name}",
        "stats_reset": "🗑️ Stats reset!",
        "sound_not_supported": "🔇 Sound not supported on this system",
        # --- Music ---
        "no_track": "No track",
        "playlist_empty": "🎵 Playlist is empty",
        "pygame_not_installed": "🎵 pygame not installed",
        "added_tracks": "🎵 Added {count} track(s)",
        "playlist_cleared": "🎵 Playlist cleared",
        "add_music": "➕ Add",
        "clear_music": "🗑 Clear",
        "playlist": "📋 List",
        "loop_off": "🔁 Off",
        "loop_one": "🔂 One",
        "loop_all": "🔁 All",
        "volume": "🔊",
        # --- Dialogs ---
        "ok": "✓  OK",
        "cancel": "✕  Cancel",
        "close": "Close",
        "play_selected": "▶ Play",
        "remove_selected": "🗑 Remove",
        "reset_stats": "🗑  Reset Stats",
        "reset_stats_confirm": "Reset all statistics and XP?",
        "clear_playlist_confirm": "Remove all tracks?",
        "custom_time_title": "Custom Time",
        "custom_time_prompt": "⏱️  Enter duration (seconds)",
        "select_music_files": "Select music files",
        "audio_files": "Audio files",
        "all_files": "All files",
        # --- Learn page ---
        "learn_title": "📚  LEARN",
        "learn_game_tab": "🎮 How to Play",
        "learn_typing_tab": "⌨️ Typing Lessons",
        "learn_game_intro": "How does this game work?",
        "learn_typing_intro": "How to type faster and more accurately?",
        "prev": "◀  Prev",
        "next": "Next  ▶",
        "random": "🔀  Random",
        # --- Settings page ---
        "settings_title": "⚙️  SETTINGS",
        "ui_language": "UI Language",
        "word_language": "Word Language",
        "theme": "Theme",
        "sound_section": "Sound",
        "music_section": "Music",
        "game_section": "Game Settings",
        "appearance_section": "Appearance",
        "stats_section": "Statistics",
        "persian": "Persian",
        "english": "English",
        # --- Typing tips (title) ---
        "tip_counter": "Tip {current} / {total}",
        # --- Game over (message box) ---
        "game_over_title": "Game Over",
        "final_score": "🏆 Score",
        "final_words": "📝 Words",
        "final_wpm": "⚡ WPM",
        "final_accuracy": "✅ Accuracy",
        "final_best_streak": "🔥 Best Streak",
        "final_max_combo": "💎 Max Combo",
        "final_xp_gained": "⭐ XP Gained",
        "final_total_xp": "📊 Total XP",
    },
}

# ============================================================
# ۲) زبان فعلی UI
# ============================================================
# این متغیر سراسری، زبان فعلی رابط کاربری را نگه می‌دارد.
# با تابع set_language() تغییر می‌کند.
# همه‌ی ماژول‌های UI باید از طریق تابع t() این مقدار را بخوانند.

_current_language = DEFAULT_UI_LANGUAGE

# ============================================================
# ۳) تابع ترجمه
# ============================================================


def t(key: str, language: str = None, **kwargs) -> str:
    """
    برگرداندن ترجمه‌ی یک کلید در زبان مشخص.

    پارامترها:
        key       : کلید ترجمه (مثلاً "new_game")
        language  : زبان موردنظر ("persian" یا "english").
                    اگر None باشد، از زبان فعلی UI استفاده می‌شود.
        **kwargs  : مقادیر جایگزین برای placeholderها.
                    مثلاً t("wrong_answer", word="کتاب")
                    → "❌ اشتباه!  درست: کتاب"

    خروجی:
        رشته‌ی ترجمه‌شده. اگر کلید پیدا نشود، خود key برگردانده می‌شود
        تا در حین توسعه سریع متوجه اشتباه شوی.
    """
    # اگر زبان صریح داده نشده، از زبان فعلی استفاده کن
    lang = language if language is not None else _current_language

    # اگر زبان نامعتبر بود، به فارسی برگرد (پیش‌فرض)
    if lang not in TRANSLATIONS:
        lang = "persian"

    # جستجوی کلید در دیکشنری زبان
    text = TRANSLATIONS[lang].get(key)

    # اگر کلید نبود، خود کلید را برگردان (برای دیباگ)
    if text is None:
        # در حالت توسعه، هشدار بده
        # (در حالت production می‌توان این print را حذف کرد)
        print(f"⚠️ i18n: missing key '{key}' for language '{lang}'")
        return key

    # جایگزینی placeholderها با مقادیر
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            # اگر placeholder اشتباه بود، متن خام برگردان
            pass

    return text


# ============================================================
# ۴) مدیریت زبان
# ============================================================


def set_language(language: str) -> None:
    """
    تغییر زبان فعلی UI.

    پارامترها:
        language : "persian" یا "english"

    نکته:
        این تابع فقط متغیر سراسری را عوض می‌کند.
        برای اعمال تغییر به ویجت‌ها، باید توابع retranslate()
        در هر صفحه UI صدا زده شوند (که در app.py مدیریت می‌شود).
    """
    global _current_language
    if language in TRANSLATIONS:
        _current_language = language
    else:
        print(f"⚠️ i18n: invalid language '{language}', keeping '{_current_language}'")


def get_language() -> str:
    """برگرداندن زبان فعلی UI."""
    return _current_language


def is_rtl() -> bool:
    """
    آیا زبان فعلی راست‌به‌چپ است؟

    خروجی:
        True اگر زبان فعلی فارسی باشد، وگرنه False.

    کاربرد:
        برای تنظیم جهت ویجت‌ها (anchor، justify، pack side).
        در ui_home.py و ui_settings.py استفاده می‌شود.
    """
    return _current_language == "persian"


def available_languages() -> list:
    """لیست زبان‌های موجود."""
    return list(TRANSLATIONS.keys())


# ============================================================
# ۵) تست سریع (فقط هنگام اجرای مستقیم)
# ============================================================
if __name__ == "__main__":
    print("🌐 زبان‌های موجود:", available_languages())
    print()

    # تست فارسی
    set_language("persian")
    print("🇮🇷 فارسی:")
    print("  app_title     =", t("app_title"))
    print("  new_game      =", t("new_game"))
    print("  wrong_answer  =", t("wrong_answer", word="کتاب"))
    print("  combo_message =", t("combo_message", combo=5, points=12, xp=3))
    print("  is_rtl        =", is_rtl())
    print()

    # تست انگلیسی
    set_language("english")
    print("🇬🇧 English:")
    print("  app_title     =", t("app_title"))
    print("  new_game      =", t("new_game"))
    print("  wrong_answer  =", t("wrong_answer", word="book"))
    print("  combo_message =", t("combo_message", combo=5, points=12, xp=3))
    print("  is_rtl        =", is_rtl())
