#!/usr/bin/env python3
"""
Скачивание реального звука скримера (сирена/сигнализация)
"""

import urllib.request
import os
import sys


def download_file(url, filename):
    """Скачивает файл с прогресс-баром"""
    print(f"📥 Скачиваю {filename}...")

    def progress(count, block_size, total_size):
        if total_size > 0:
            percent = int(count * block_size * 100 / total_size)
            sys.stdout.write(f"\rПрогресс: {percent}%")
            sys.stdout.flush()

    try:
        urllib.request.urlretrieve(url, filename, progress)
        print(f"\n✅ {filename} успешно скачан!")
        return True
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        return False


def main():
    # Создаем папку
    os.makedirs("assets/sounds", exist_ok=True)

    # РЕАЛЬНЫЕ звуки скримеров (короткие, пугающие)
    sounds = [
        {
            "name": "airhorn.wav",  # МАШИННЫЙ ГУДОК - ПУГАЮЩИЙ!
            "url": "https://www.myinstants.com/media/sounds/air-horn-sound-effect.mp3"
        },
        {
            "name": "alarm.wav",  # СИРЕНА - ТРЕВОГА!
            "url": "https://www.myinstants.com/media/sounds/alarm-sound-effect.mp3"
        },
        {
            "name": "scare.wav",  # СКРИМЕР ХОРОР
            "url": "https://www.myinstants.com/media/sounds/scare-sound-effect.mp3"
        }
    ]

    print("=" * 60)
    print("🔊 ЗАГРУЗКА РЕАЛЬНЫХ ЗВУКОВ СКРИМЕРА")
    print("=" * 60)

    downloaded = False
    for sound in sounds:
        filename = f"assets/sounds/{sound['name']}"
        if not os.path.exists(filename):
            if download_file(sound['url'], filename):
                downloaded = True
                break  # Скачали первый успешный
        else:
            print(f"✅ {filename} уже существует")
            downloaded = True
            break

    if not downloaded:
        # Создаем заглушку - генератор пугающего звука
        print("\n⚠ Не удалось скачать, создаю генератор...")
        create_scare_generator()

    print("\n" + "=" * 60)
    print("✅ Скример готов к использованию!")
    print("=" * 60)


def create_scare_generator():
    """Создает Python-генератор пугающего звука на случай отсутствия файлов"""
    with open("assets/sounds/scare_generator.py", "w") as f:
        f.write('''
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
''')
    print("✅ Генератор пугающего звука создан!")


if __name__ == "__main__":
    main()