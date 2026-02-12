"""
ПРЯМОЙ СКРИМЕР - БЕЗ УСЛОВИЙ, БЕЗ СОСТОЯНИЙ, ПРОСТО ОР!
"""

import time
from utils.sound import play_scare_sound


class ScareDirect:
    def __init__(self):
        self.last_scare_time = 0
        self.scare_cooldown = 3.0  # Секунд между скримерами
        self.distraction_threshold = 0.45

    def update(self, concentration_score, timer_running):
        """
        ЕБАШИМ СКРИМЕР ЕСЛИ КОНЦЕНТРАЦИЯ УПАЛА
        Без условий, без флагов, без хуйни
        """
        current_time = time.time()

        # Проверяем таймер и концентрацию
        if not timer_running:
            return

        if concentration_score >= self.distraction_threshold:
            return

        # Анти-спам
        if current_time - self.last_scare_time < self.scare_cooldown:
            return

        # **ОРЁМ!**
        print(f"\n🔴🔴🔴 ПРЯМОЙ СКРИМЕР! Конц: {concentration_score:.2f}")
        play_scare_sound(force=True)

        self.last_scare_time = current_time