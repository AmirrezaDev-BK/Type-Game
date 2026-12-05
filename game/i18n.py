# -*- coding: utf-8 -*-
"""
🌐 i18n.py — سیستم بین‌المللی‌سازی (Internationalization)
=========================================================
این فایل تمام متن‌های قابل نمایش در رابط کاربری را در دو زبان
فارسی و انگلیسی نگه می‌دارد.

شامل:
    - متن‌های UI (دکمه‌ها، برچسب‌ها، پیام‌ها)
    - محتوای آموزش بازی (۱۰ آیتم)
    - محتوای آموزش تایپ (۱۰ آیتم)

نحوه استفاده:
    from i18n import t

    label = t("new_game")              # → "بازی جدید"
    label = t("new_game", "english")   # → "New Game"
    title = t("game_tut_1_title")      # → "🎯 هدف بازی"
"""

from config import DEFAULT_UI_LANGUAGE

# ============================================================
# ۱) دیکشنری ترجمه‌ها
# ============================================================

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
        # --- تنظیمات سریع ---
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
        # --- صفحه آموزش (عنوان) ---
        "learn_title": "📚  آموزش",
        "learn_game_tab": "🎮 آموزش بازی",
        "learn_typing_tab": "⌨️ آموزش تایپ",
        "prev": "◀  قبلی",
        "next": "بعدی  ▶",
        "random": "🔀 تصادفی",
        "tip_counter": "آموزش {current} از {total}",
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
        # --- پایان بازی ---
        "game_over_title": "بازی تمام شد",
        "final_score": "🏆 امتیاز",
        "final_words": "📝 کلمات",
        "final_wpm": "⚡ WPM",
        "final_accuracy": "✅ دقت",
        "final_best_streak": "🔥 بهترین استریک",
        "final_max_combo": "💎 بیشترین کامبو",
        "final_xp_gained": "⭐ XP کسب‌شده",
        "final_total_xp": "📊 کل XP",
        # ====================================================
        # 🎮 آموزش بازی (۱۰ آیتم)
        # ====================================================
        "game_tut_1_title": "🎯 هدف بازی",
        "game_tut_1_body": (
            "کلمه‌ای که روی صفحه نمایش داده می‌شود را در کادر ورودی "
            "تایپ کنید و Enter بزنید. هر چه سریع‌تر و دقیق‌تر، امتیاز بیشتر."
        ),
        "game_tut_2_title": "🔥 کامبو (Combo)",
        "game_tut_2_body": (
            "اگر پشت سر هم کلمه‌ها را درست تایپ کنید، کامبو افزایش می‌یابد. "
            "هر ۵ کامبو یک صدای تشویقی پخش می‌شود و امتیاز بیشتری می‌گیرید. "
            "با یک اشتباه، کامبو صفر می‌شود."
        ),
        "game_tut_3_title": "⭐ استریک (Streak)",
        "game_tut_3_body": (
            "تعداد کلماتی که پشت سر هم درست تایپ کرده‌اید. "
            "استریک و کامبو تقریباً یکی هستند، ولی استریک در آمار نهایی ذخیره می‌شود."
        ),
        "game_tut_4_title": "⏱️ حالت Timed",
        "game_tut_4_body": (
            "یک زمان مشخص (پیش‌فرض ۶۰ ثانیه) دارید. تا پایان زمان، "
            "بیشترین کلمه را درست تایپ کنید. اشتباه جریمه‌ی امتیازی دارد ولی جان کم نمی‌شود."
        ),
        "game_tut_5_title": "♾️ حالت Endless",
        "game_tut_5_body": (
            "زمان محدود نیست، ولی ۳ جان دارید. هر اشتباه یک جان کم می‌کند. "
            "وقتی جان‌ها تمام شوند، بازی تمام می‌شود."
        ),
        "game_tut_6_title": "💀 حالت Hardcore",
        "game_tut_6_body": (
            "فقط ۱ جان دارید! اولین اشتباه بازی را تمام می‌کند. برای حرفه‌ای‌ها."
        ),
        "game_tut_7_title": "🎚️ سطح دشواری",
        "game_tut_7_body": (
            "🟢 آسان: کلمات ۳ حرف یا کمتر. "
            "🟠 متوسط: کلمات ۴ تا ۸ حرف. "
            "🔴 سخت: کلمات ۹ حرف یا بیشتر. "
            "🟣 ترکیبی: تصادفی از هر سه سطح."
        ),
        "game_tut_8_title": "🔤 حالت حروف",
        "game_tut_8_body": (
            "در حالت Lowercase کلمه با حروف کوچک نمایش داده می‌شود "
            "(فقط برای انگلیسی معنی دارد). در فارسی این گزینه بی‌اثر است."
        ),
        "game_tut_9_title": "🎵 موسیقی",
        "game_tut_9_body": (
            "می‌توانید فایل‌های MP3/WAV/OGG اضافه کنید و هنگام بازی گوش دهید. "
            "حالت تکرار: Off / One / All."
        ),
        "game_tut_10_title": "🏆 رکوردها",
        "game_tut_10_body": (
            "بهترین WPM، بهترین امتیاز، بیشترین کامبو و بهترین استریک شما "
            "در پنل سمت راست ذخیره می‌شود."
        ),
        # ====================================================
        # ⌨️ آموزش تایپ (۱۰ آیتم)
        # ====================================================
        "typing_tut_1_title": "🖐️ وضعیت دست‌ها",
        "typing_tut_1_body": (
            "انگشتان اشاره روی F و J (که برجستگی دارند) قرار می‌گیرند. "
            "سایر انگشتان روی A S D و K L ; پخش می‌شوند. شست‌ها روی Space."
        ),
        "typing_tut_2_title": "👀 نگاه نکردن به صفحه‌کلید",
        "typing_tut_2_body": (
            "بزرگ‌ترین اشتباه مبتدیان نگاه کردن به دست‌هاست. "
            "با نگاه نکردن، مغز مسیر انگشتان را حفظ می‌کند و سرعت چند برابر می‌شود."
        ),
        "typing_tut_3_title": "🎯 دقت قبل از سرعت",
        "typing_tut_3_body": (
            "اگر با سرعت بالا ولی پرغلط تایپ کنید، در عمل کندتر هستید "
            "چون باید غلط‌ها را پاک کنید. اول دقت را بالا ببرید، سرعت خودش می‌آید."
        ),
        "typing_tut_4_title": "🔁 تمرین تکرار",
        "typing_tut_4_body": (
            "کلمات سخت را بارها تمرین کنید. مغز از طریق تکرار، "
            "الگوهای حرکتی را ذخیره می‌کند (Muscle Memory)."
        ),
        "typing_tut_5_title": "⌨️ استفاده از هر ۱۰ انگشت",
        "typing_tut_5_body": (
            "استفاده از دو انگشت اشاره سرعت را محدود می‌کند. "
            "هر انگشت مسئول چند کلید مشخص است."
        ),
        "typing_tut_6_title": "🧘 آرامش",
        "typing_tut_6_body": (
            "شانه‌ها و مچ‌ها را شل نگه دارید. تنش عضلانی سرعت را کم و خستگی را زیاد می‌کند."
        ),
        "typing_tut_7_title": "⏱️ استراحت منظم",
        "typing_tut_7_body": (
            "هر ۱۵ تا ۲۰ دقیقه یک استراحت کوتاه (۱ تا ۲ دقیقه) بکنید. "
            "چشم‌ها را ببندید و مچ‌ها را بچرخانید."
        ),
        "typing_tut_8_title": "📏 ارگونومی",
        "typing_tut_8_body": (
            "صاف بنشینید، آرنج‌ها ۹۰ درجه، مچ‌ها معلق (نه تکیه‌داده روی میز). "
            "صفحه‌کلید کمی شیب داشته باشد."
        ),
        "typing_tut_9_title": "🎵 موسیقی بی‌کلام",
        "typing_tut_9_body": (
            "موسیقی با کلام تمرکز را کم می‌کند. موسیقی بی‌کلام (مثل لو‌فای) "
            "می‌تواند به تمرکز کمک کند."
        ),
        "typing_tut_10_title": "🌟 انگیزه",
        "typing_tut_10_body": (
            "پیشرفت‌های کوچک را جشن بگیرید. مقایسه با خودتان (نه دیگران) "
            "بهترین معیار است."
        ),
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
        # --- Quick settings ---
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
        # --- Learn page (title) ---
        "learn_title": "📚  LEARN",
        "learn_game_tab": "🎮 How to Play",
        "learn_typing_tab": "⌨️ Typing Lessons",
        "prev": "◀  Prev",
        "next": "Next  ▶",
        "random": "🔀  Random",
        "tip_counter": "Lesson {current} / {total}",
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
        # --- Game over ---
        "game_over_title": "Game Over",
        "final_score": "🏆 Score",
        "final_words": "📝 Words",
        "final_wpm": "⚡ WPM",
        "final_accuracy": "✅ Accuracy",
        "final_best_streak": "🔥 Best Streak",
        "final_max_combo": "💎 Max Combo",
        "final_xp_gained": "⭐ XP Gained",
        "final_total_xp": "📊 Total XP",
        # ====================================================
        # 🎮 How to Play (10 items)
        # ====================================================
        "game_tut_1_title": "🎯 Goal of the Game",
        "game_tut_1_body": (
            "Type the word shown on screen into the input box and press Enter. "
            "The faster and more accurate you are, the more points you earn."
        ),
        "game_tut_2_title": "🔥 Combo",
        "game_tut_2_body": (
            "If you type consecutive words correctly, your combo increases. "
            "Every 5 combos plays a reward sound and gives bonus points. "
            "One mistake resets the combo to zero."
        ),
        "game_tut_3_title": "⭐ Streak",
        "game_tut_3_body": (
            "The number of words you've typed correctly in a row. "
            "Streak and combo are almost the same, but streak is saved in final stats."
        ),
        "game_tut_4_title": "⏱️ Timed Mode",
        "game_tut_4_body": (
            "You have a fixed time (default 60s). Type as many correct words as possible "
            "before time runs out. Mistakes cost points but not lives."
        ),
        "game_tut_5_title": "♾️ Endless Mode",
        "game_tut_5_body": (
            "No time limit, but you have 3 lives. Each mistake costs one life. "
            "When lives run out, the game ends."
        ),
        "game_tut_6_title": "💀 Hardcore Mode",
        "game_tut_6_body": (
            "Only 1 life! The first mistake ends the game. For pros only."
        ),
        "game_tut_7_title": "🎚️ Difficulty Levels",
        "game_tut_7_body": (
            "🟢 Easy: words with 3 letters or fewer. "
            "🟠 Medium: words with 4–8 letters. "
            "🔴 Hard: words with 9+ letters. "
            "🟣 Mix: random from all three levels."
        ),
        "game_tut_8_title": "🔤 Case Mode",
        "game_tut_8_body": (
            "In Lowercase mode, words are shown in lowercase "
            "(only meaningful for English). This option has no effect in Persian."
        ),
        "game_tut_9_title": "🎵 Music",
        "game_tut_9_body": (
            "You can add MP3/WAV/OGG files and listen while playing. "
            "Loop modes: Off / One / All."
        ),
        "game_tut_10_title": "🏆 Records",
        "game_tut_10_body": (
            "Your best WPM, best score, max combo, and best streak "
            "are saved in the right panel."
        ),
        # ====================================================
        # ⌨️ Typing Lessons (10 items)
        # ====================================================
        "typing_tut_1_title": "🖐️ Hand Position",
        "typing_tut_1_body": (
            "Index fingers rest on F and J (which have bumps). "
            "Other fingers rest on A S D and K L ;. Thumbs rest on Space."
        ),
        "typing_tut_2_title": "👀 Don't Look at the Keyboard",
        "typing_tut_2_body": (
            "The biggest beginner mistake is looking at your hands. "
            "By not looking, your brain memorizes finger paths and speed multiplies."
        ),
        "typing_tut_3_title": "🎯 Accuracy Before Speed",
        "typing_tut_3_body": (
            "If you type fast but with many errors, you're actually slower "
            "because you have to delete mistakes. Raise accuracy first; speed follows."
        ),
        "typing_tut_4_title": "🔁 Repetition Practice",
        "typing_tut_4_body": (
            "Practice difficult words repeatedly. Through repetition, "
            "the brain stores movement patterns (Muscle Memory)."
        ),
        "typing_tut_5_title": "⌨️ Use All 10 Fingers",
        "typing_tut_5_body": (
            "Using only two index fingers limits your speed. "
            "Each finger is responsible for specific keys."
        ),
        "typing_tut_6_title": "🧘 Relaxation",
        "typing_tut_6_body": (
            "Keep shoulders and wrists relaxed. Muscle tension reduces speed and increases fatigue."
        ),
        "typing_tut_7_title": "⏱️ Regular Breaks",
        "typing_tut_7_body": (
            "Take a short break (1–2 minutes) every 15–20 minutes. "
            "Close your eyes and rotate your wrists."
        ),
        "typing_tut_8_title": "📏 Ergonomics",
        "typing_tut_8_body": (
            "Sit up straight, elbows at 90 degrees, wrists floating (not resting on desk). "
            "Keyboard should have a slight slope."
        ),
        "typing_tut_9_title": "🎵 Instrumental Music",
        "typing_tut_9_body": (
            "Music with lyrics reduces focus. Instrumental music (like lo-fi) "
            "can help concentration."
        ),
        "typing_tut_10_title": "🌟 Motivation",
        "typing_tut_10_body": (
            "Celebrate small improvements. Comparing yourself to yourself (not others) "
            "is the best measure."
        ),
    },
}

# ============================================================
# ۲) زبان فعلی UI
# ============================================================

_current_language = DEFAULT_UI_LANGUAGE

# ============================================================
# ۳) تابع ترجمه
# ============================================================


def t(key: str, language: str = None, **kwargs) -> str:
    """
    برگرداندن ترجمه‌ی یک کلید در زبان مشخص.

    پارامترها:
        key       : کلید ترجمه
        language  : زبان موردنظر. اگر None باشد، از زبان فعلی UI استفاده می‌شود.
        **kwargs  : مقادیر جایگزین برای placeholderها
    """
    lang = language if language is not None else _current_language

    if lang not in TRANSLATIONS:
        lang = "persian"

    text = TRANSLATIONS[lang].get(key)

    if text is None:
        print(f"⚠️ i18n: missing key '{key}' for language '{lang}'")
        return key

    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass

    return text


# ============================================================
# ۴) مدیریت زبان
# ============================================================


def set_language(language: str) -> None:
    """تغییر زبان فعلی UI."""
    global _current_language
    if language in TRANSLATIONS:
        _current_language = language
    else:
        print(f"⚠️ i18n: invalid language '{language}', keeping '{_current_language}'")


def get_language() -> str:
    """برگرداندن زبان فعلی UI."""
    return _current_language


def is_rtl() -> bool:
    """آیا زبان فعلی راست‌به‌چپ است؟"""
    return _current_language == "persian"


def available_languages() -> list:
    """لیست زبان‌های موجود."""
    return list(TRANSLATIONS.keys())


# ============================================================
# ۵) تست سریع
# ============================================================
if __name__ == "__main__":
    print("🌐 زبان‌های موجود:", available_languages())
    print()

    # تست فارسی
    set_language("persian")
    print("🇮🇷 فارسی:")
    print("  app_title          =", t("app_title"))
    print("  new_game           =", t("new_game"))
    print("  wrong_answer       =", t("wrong_answer", word="کتاب"))
    print("  game_tut_1_title   =", t("game_tut_1_title"))
    print("  game_tut_1_body    =", t("game_tut_1_body")[:50] + "...")
    print("  typing_tut_1_title =", t("typing_tut_1_title"))
    print("  is_rtl             =", is_rtl())
    print()

    # تست انگلیسی
    set_language("english")
    print("🇬🇧 English:")
    print("  app_title          =", t("app_title"))
    print("  new_game           =", t("new_game"))
    print("  wrong_answer       =", t("wrong_answer", word="book"))
    print("  game_tut_1_title   =", t("game_tut_1_title"))
    print("  game_tut_1_body    =", t("game_tut_1_body")[:50] + "...")
    print("  typing_tut_1_title =", t("typing_tut_1_title"))
    print("  is_rtl             =", is_rtl())
