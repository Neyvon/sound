"""
Таймер Помодоро с управлением и звуковыми уведомлениями
"""

import time
import winsound
from typing import Tuple


class PomodoroTimer:
    def __init__(self, work_time: int = 25 * 60, break_time: int = 5 * 60):
        """
        Инициализация таймера Помодоро

        Args:
            work_time: Время работы в секундах (по умолчанию 25 минут)
            break_time: Время перерыва в секундах (по умолчанию 5 минут)
        """
        self.work_time = work_time
        self.break_time = break_time
        self.total_time = work_time
        self.remaining_time = work_time
        self.is_running = False
        self.is_break = False
        self.start_time = None
        self.pomodoro_count = 0
        self.last_sound_time = 0

        print(f"🆕 Таймер Помодоро создан: {self.get_formatted_time()}")

    def start(self) -> None:
        """Запуск таймера"""
        if not self.is_running:
            self.is_running = True
            self.start_time = time.time()
            print(f"▶ ТАЙМЕР ЗАПУЩЕН в {time.strftime('%H:%M:%S')}")

    def pause(self) -> None:
        """Приостановка таймера"""
        if self.is_running:
            self.is_running = False
            elapsed = time.time() - self.start_time
            self.remaining_time = max(0, self.remaining_time - elapsed)
            print(f"⏸ ТАЙМЕР НА ПАУЗЕ: {self.get_formatted_time()} осталось")

    def reset(self) -> None:
        """Сброс таймера"""
        was_running = self.is_running
        self.is_running = False
        self.is_break = False
        self.remaining_time = self.work_time
        self.total_time = self.work_time
        self.start_time = None

        print(f"🔄 ТАЙМЕР СБРОШЕН: {self.get_formatted_time()}")
        if was_running:
            print("   (таймер был остановлен)")

    def switch_to_break(self) -> None:
        """Переключение на перерыв"""
        if not self.is_break:
            self.is_break = True
            self.total_time = self.break_time
            self.remaining_time = self.break_time
            self.start_time = time.time()
            print(f"☕ ПЕРЕРЫВ: {self.get_formatted_time()}")

    def switch_to_work(self) -> None:
        """Переключение на работу"""
        if self.is_break:
            self.is_break = False
            self.total_time = self.work_time
            self.remaining_time = self.work_time
            self.start_time = time.time()
            print(f"💼 РАБОТА: {self.get_formatted_time()}")

    def update(self) -> bool:
        """
        Обновление состояния таймера

        Returns:
            True если таймер завершился, иначе False
        """
        if not self.is_running:
            return False

        current_time = time.time()
        elapsed = current_time - self.start_time

        self.remaining_time = max(0, self.total_time - elapsed)

        if self.remaining_time <= 0:
            self.timer_complete()
            return True

        return False

    def timer_complete(self) -> None:
        """Обработка завершения таймера"""
        if not self.is_break:
            # Завершилась работа
            self.pomodoro_count += 1
            print(f"\n{'=' * 60}")
            print(f"🎉 ПОМОДОРО #{self.pomodoro_count} ЗАВЕРШЕНО!")
            print(f"{'=' * 60}")
            self.play_completion_sound()
            self.switch_to_break()
        else:
            # Завершился перерыв
            print(f"\n{'=' * 60}")
            print(f"🏁 ПЕРЕРЫВ ЗАКОНЧЕН!")
            print(f"{'=' * 60}")
            self.play_break_end_sound()
            self.switch_to_work()

    def play_warning_sound(self) -> None:
        """Воспроизведение предупреждающего звука"""
        current_time = time.time()
        if current_time - self.last_sound_time > 2:  # Защита от спама
            try:
                frequency = 800
                duration = 500
                winsound.Beep(frequency, duration)
                self.last_sound_time = current_time
            except:
                pass

    def play_completion_sound(self) -> None:
        """Воспроизведение звука завершения работы"""
        try:
            for i in range(3):
                frequency = 1000
                duration = 300
                winsound.Beep(frequency, duration)
                time.sleep(0.1)
        except:
            pass

    def play_break_end_sound(self) -> None:
        """Воспроизведение звука завершения перерыва"""
        try:
            for i in range(2):
                frequency = 1200
                duration = 200
                winsound.Beep(frequency, duration)
                time.sleep(0.1)
        except:
            pass

    def get_formatted_time(self) -> str:
        """Получение форматированного времени (MM:SS)"""
        minutes = int(self.remaining_time) // 60
        seconds = int(self.remaining_time) % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_progress(self) -> float:
        """Получение прогресса таймера (0.0 - 1.0)"""
        if not self.is_running or self.start_time is None:
            return 0.0

        elapsed = time.time() - self.start_time
        progress = min(1.0, elapsed / self.total_time)
        return progress

    def get_elapsed_time(self) -> float:
        """Получение прошедшего времени в секундах"""
        if not self.is_running or self.start_time is None:
            return 0.0
        return time.time() - self.start_time

    def get_status_text(self) -> str:
        """Получение текстового статуса таймера"""
        if not self.is_running:
            return "ТАЙМЕР ОСТАНОВЛЕН"

        if self.is_break:
            return "ПЕРЕРЫВ"

        elapsed = self.get_elapsed_time()
        if elapsed < 60:
            return "ТАЙМЕР ЗАПУЩЕН"
        elif elapsed < 300:  # 5 минут
            return "РАБОТА В ПРОЦЕССЕ"
        elif elapsed < 600:  # 10 минут
            return "ПРОДОЛЖАЙТЕ РАБОТУ"
        elif elapsed < 1200:  # 20 минут
            return "ОСТАЛОСЬ МАЛО ВРЕМЕНИ"
        else:
            return "ЗАВЕРШАЙТЕ РАБОТУ"

    def get_mode_text(self) -> str:
        """Получение текста режима"""
        if self.is_break:
            return "ПЕРЕРЫВ"
        return "РАБОТА"