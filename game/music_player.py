# -*- coding: utf-8 -*-
"""
🎵 music_player.py — پخش‌کننده موسیقی پس‌زمینه
==============================================
این فایل کلاس MusicPlayer را تعریف می‌کند که مسئول:

    ۱) نگهداری لیست پخش (Playlist)
    ۲) پخش / توقف / مکث / ادامه
    ۳) آهنگ بعدی / قبلی
    ۴) حالت تکرار (Off / One / All)
    ۵) تنظیم حجم صدا

نکته مهم:
    این فایل به pygame وابسته است، ولی اختیاری.
    اگر pygame نصب نباشد، HAS_MUSIC = False می‌شود و
    بازی بدون موسیقی کار می‌کند (فقط دکمه‌ها پیام خطا می‌دهند).

این فایل به هیچ فایل دیگری وابسته نیست (فقط os و pygame).
"""

import os

# ============================================================
# ۱) تلاش برای import pygame
# ============================================================
try:
    import pygame

    HAS_MUSIC = True
except ImportError:
    HAS_MUSIC = False


class MusicPlayer:
    """
    پخش‌کننده موسیقی پس‌زمینه.

    استفاده:
        player = MusicPlayer()
        player.add_tracks(["/path/to/song.mp3"])
        player.play()
        player.set_volume(0.5)
        player.cycle_loop()
    """

    # ========================================================
    # ۲) ثابت‌های حالت تکرار
    # ========================================================
    LOOP_OFF = "Off"  # بدون تکرار (بعد از آخرین آهنگ متوقف شود)
    LOOP_ONE = "One"  # تکرار همان آهنگ
    LOOP_ALL = "All"  # تکرار کل لیست

    # ========================================================
    # ۳) سازنده
    # ========================================================

    def __init__(self):
        # آیا pygame در دسترس است؟
        self.available = HAS_MUSIC

        # لیست مسیر فایل‌های موسیقی
        self.playlist = []

        # ایندکس آهنگ فعلی (-1 یعنی هیچ آهنگی انتخاب نشده)
        self.current_index = -1

        # وضعیت پخش
        self.is_playing = False
        self.is_paused = False

        # حالت تکرار (پیش‌فرض: خاموش)
        self.loop_mode = self.LOOP_OFF

        # حجم صدا (۰ تا ۱)
        self.volume = 0.5

        # راه‌اندازی pygame.mixer
        if self.available:
            try:
                pygame.mixer.init()
                pygame.mixer.music.set_volume(self.volume)
            except Exception as e:
                print(f"⚠️ pygame.mixer failed: {e}")
                self.available = False

    # ========================================================
    # ۴) مدیریت لیست پخش
    # ========================================================

    def add_tracks(self, paths: list) -> int:
        """
        افزودن چند فایل به لیست پخش.

        پارامترها:
            paths : لیست مسیر فایل‌های صوتی

        خروجی:
            تعداد فایل‌هایی که واقعاً اضافه شدند
            (فایل تکراری اضافه نمی‌شود).

        نکته:
            اگر لیست قبلاً خالی بود، ایندکس روی ۰ تنظیم می‌شود.
        """
        added = 0
        for path in paths:
            if path and path not in self.playlist:
                self.playlist.append(path)
                added += 1

        # اگر اولین بار است و لیست خالی بود، ایندکس را روی ۰ بگذار
        if self.current_index < 0 and self.playlist:
            self.current_index = 0

        return added

    def remove_track(self, index: int) -> None:
        """
        حذف یک آهنگ از لیست پخش.

        پارامترها:
            index : ایندکس آهنگ در لیست

        نکته:
            اگر آهنگ در حال پخش باشد، اول متوقف می‌شود.
            اگر ایندکس آخرین آهنگ بود، به آهنگ قبلی تنظیم می‌شود.
        """
        if not (0 <= index < len(self.playlist)):
            return

        # اگر همین آهنگ در حال پخش است، اول متوقف کن
        if index == self.current_index:
            self.stop()

        self.playlist.pop(index)

        # تنظیم مجدد ایندکس
        if self.current_index >= len(self.playlist):
            self.current_index = len(self.playlist) - 1
        if not self.playlist:
            self.current_index = -1

    def clear_playlist(self) -> None:
        """پاک کردن کل لیست پخش (و توقف پخش)."""
        self.stop()
        self.playlist.clear()
        self.current_index = -1

    # ========================================================
    # ۵) اطلاعات آهنگ
    # ========================================================

    def get_current_track_name(self) -> str:
        """
        نام فایل آهنگ فعلی (بدون مسیر).

        خروجی:
            نام فایل، یا "—" اگر آهنگی انتخاب نشده باشد.
        """
        if 0 <= self.current_index < len(self.playlist):
            return os.path.basename(self.playlist[self.current_index])
        return "—"

    def get_current_track_path(self) -> str:
        """مسیر کامل آهنگ فعلی (یا رشته خالی)."""
        if 0 <= self.current_index < len(self.playlist):
            return self.playlist[self.current_index]
        return ""

    # ========================================================
    # ۶) کنترل پخش
    # ========================================================

    def play(self, index: int = None) -> None:
        """
        پخش آهنگ (فعلی یا آهنگ مشخص).

        پارامترها:
            index : اگر داده شود، اول به آن آهنگ می‌رود.

        نکته:
            اگر pygame در دسترس نباشد یا لیست خالی باشد، کاری نمی‌کند.
        """
        # بررسی‌های اولیه
        if not self.available or not self.playlist:
            return

        # اگر ایندکس مشخص داده شد، برو روی آن
        if index is not None and 0 <= index < len(self.playlist):
            self.current_index = index

        # بررسی معتبر بودن ایندکس فعلی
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

    def pause(self) -> None:
        """مکث پخش (اگر در حال پخش باشد)."""
        if self.available and self.is_playing and not self.is_paused:
            try:
                pygame.mixer.music.pause()
                self.is_paused = True
            except Exception:
                pass

    def resume(self) -> None:
        """ادامه پخش بعد از مکث."""
        if self.available and self.is_playing and self.is_paused:
            try:
                pygame.mixer.music.unpause()
                self.is_paused = False
            except Exception:
                pass

    def toggle_play_pause(self) -> None:
        """
        تغییر وضعیت بین پخش/مکث/ادامه.

        منطق:
            - اگر در حال پخش است → مکث
            - اگر مکث است → ادامه
            - اگر متوقف است → از اول پخش
        """
        if self.is_playing and not self.is_paused:
            self.pause()
        elif self.is_playing and self.is_paused:
            self.resume()
        else:
            self.play()

    def stop(self) -> None:
        """توقف کامل پخش."""
        if not self.available:
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.is_playing = False
        self.is_paused = False

    # ========================================================
    # ۷) ناوبری بین آهنگ‌ها
    # ========================================================

    def next_track(self) -> None:
        """
        رفتن به آهنگ بعدی.

        منطق:
            - اگر حالت تکرار "One" است → همان آهنگ را دوباره پخش کن
            - اگر به آخر لیست رسیدیم و حالت "Off" است → متوقف شو
            - وگرنه آهنگ بعدی (با چرخش به اول)
        """
        if not self.playlist:
            return

        # حالت تکرار یکی: همان آهنگ
        if self.loop_mode == self.LOOP_ONE:
            self.play(self.current_index)
            return

        # آهنگ بعدی با چرخش
        next_idx = (self.current_index + 1) % len(self.playlist)

        # اگر به اول برگشتیم و حالت Off است → متوقف شو
        if next_idx == 0 and self.loop_mode == self.LOOP_OFF:
            self.stop()
            return

        self.play(next_idx)

    def prev_track(self) -> None:
        """رفتن به آهنگ قبلی (با چرخش)."""
        if not self.playlist:
            return
        prev_idx = (self.current_index - 1) % len(self.playlist)
        self.play(prev_idx)

    # ========================================================
    # ۸) حالت تکرار
    # ========================================================

    def cycle_loop(self) -> str:
        """
        چرخش بین حالت‌های تکرار: Off → One → All → Off ...

        خروجی:
            حالت جدید ("Off" / "One" / "All")
        """
        order = [self.LOOP_OFF, self.LOOP_ONE, self.LOOP_ALL]
        idx = order.index(self.loop_mode)
        self.loop_mode = order[(idx + 1) % len(order)]
        return self.loop_mode

    # ========================================================
    # ۹) حجم صدا
    # ========================================================

    def set_volume(self, value: float) -> None:
        """
        تنظیم حجم صدا.

        پارامترها:
            value : عدد بین ۰ (بی‌صدا) تا ۱ (حداکثر)
        """
        # محدود کردن به بازه ۰..۱
        self.volume = max(0.0, min(1.0, value))

        if self.available:
            try:
                pygame.mixer.music.set_volume(self.volume)
            except Exception:
                pass

    # ========================================================
    # ۱۰) بررسی پایان آهنگ (برای حالت تکرار)
    # ========================================================

    def check_track_end(self) -> None:
        """
        بررسی اینکه آیا آهنگ فعلی تمام شده است یا نه.

        این تابع باید به‌طور دوره‌ای (مثلاً هر ۵۰۰ms) از app.py
        صدا زده شود تا حالت تکرار اعمال شود.

        منطق:
            - حالت One  → همان آهنگ را دوباره پخش کن
            - حالت All  → برو آهنگ بعدی
            - حالت Off  → اگر آهنگ بعدی هست، پخش کن؛ وگرنه متوقف شو
        """
        if not self.available or not self.is_playing:
            return

        try:
            # اگر آهنگ در حال پخش نیست و مکث هم نیست → تمام شده
            if not pygame.mixer.music.get_busy() and not self.is_paused:
                if self.loop_mode == self.LOOP_ONE:
                    self.play(self.current_index)
                elif self.loop_mode == self.LOOP_ALL:
                    self.next_track()
                else:
                    # حالت Off
                    if self.current_index + 1 < len(self.playlist):
                        self.play(self.current_index + 1)
                    else:
                        self.is_playing = False
        except Exception:  # noqa: S110
            pass


# ============================================================
# ۱۱) تست سریع (فقط هنگام اجرای مستقیم)
# ============================================================
if __name__ == "__main__":
    print("🎵 HAS_MUSIC =", HAS_MUSIC)

    player = MusicPlayer()
    print("  available =", player.available)

    if not player.available:
        print("⚠️ pygame نصب نیست یا mixer راه‌اندازی نشد.")
        print("   بازی بدون موسیقی کار می‌کند.")
    else:
        print("\n▶ تست لیست پخش:")
        print("  افزودن ۳ آهنگ فرضی...")
        added = player.add_tracks(
            [
                "/tmp/song1.mp3",
                "/tmp/song2.mp3",
                "/tmp/song3.mp3",
            ]
        )
        print(f"  {added} آهنگ اضافه شد.")
        print(f"  نام آهنگ فعلی: {player.get_current_track_name()}")

        print("\n▶ تست چرخش حالت تکرار:")
        for _ in range(4):
            mode = player.cycle_loop()
            print(f"  loop_mode = {mode}")

        print("\n▶ تست حجم صدا:")
        player.set_volume(0.8)
        print(f"  volume = {player.volume}")
        player.set_volume(1.5)  # باید به ۱ محدود شود
        print(f"  volume (بعد از 1.5) = {player.volume}")

        print("\n▶ تست حذف آهنگ:")
        player.remove_track(0)
        print(f"  تعداد آهنگ‌ها: {len(player.playlist)}")

        print("\n▶ تست پاک کردن:")
        player.clear_playlist()
        print(f"  تعداد آهنگ‌ها: {len(player.playlist)}")
        print(f"  ایندکس فعلی: {player.current_index}")
