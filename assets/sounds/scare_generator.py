
import numpy as np
import pygame
import time

def generate_scare_sound():
    """Генерирует реально пугающий звук"""
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        sample_rate = 22050

        # Параметры звука
        duration = 0.8
        t = np.linspace(0, duration, int(sample_rate * duration))

        # ОСНОВНОЙ ПУГАЮЩИЙ ЗВУК - комбинация частот
        # 1. Низкий гул (страх)
        low_freq = 150 * np.exp(-t * 3)  # затухающий
        low_wave = 0.5 * np.sin(2 * np.pi * low_freq * t)

        # 2. Высокий визг (тревога)
        high_freq = 800 + 200 * np.sin(2 * np.pi * 20 * t)  # модуляция
        high_wave = 0.8 * np.sin(2 * np.pi * high_freq * t)

        # 3. Резкий старт (вздрагивание)
        attack = np.exp(-t * 20)  # быстрый спад
        attack_wave = 0.3 * attack * np.sin(2 * np.pi * 1200 * t)

        # 4. Шум (ужас)
        noise = 0.2 * np.random.normal(0, 1, len(t)) * np.exp(-t * 5)

        # Комбинируем
        wave = low_wave + high_wave + attack_wave + noise

        # Нормализуем
        wave = wave / np.max(np.abs(wave))
        wave = (wave * 32767).astype(np.int16)

        # Делаем стерео
        stereo = np.array([wave, wave]).T

        return pygame.sndarray.make_sound(stereo)

    except Exception as e:
        print(f"Ошибка генерации: {e}")
        return None
