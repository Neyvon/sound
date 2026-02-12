"""
🔊 РЕАЛЬНЫЙ ЗВУКОВОЙ ДВИЖОК META FOCUS - УСИЛЕННАЯ ВЕРСИЯ
Максимальная громкость, принудительная инициализация, агрессивный анти-спам
"""

import threading
import time
import os
import sys
import random
import platform
from typing import Optional, List
import ctypes

# ===== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ =====
_last_scare_time = 0
_scare_lock = threading.Lock()
_sound_engine = None
_scare_files: List[str] = []
_initialized = False

# ===== ФОРСИРОВАННАЯ ИНИЦИАЛИЗАЦИЯ =====
def init_sound_system(force: bool = False):
    """Инициализация звуковой системы с принудительным режимом"""
    global _sound_engine, _scare_files, _initialized

    if _initialized and not force:
        return _sound_engine

    print("\n🔊 ЗВУКОВАЯ СИСТЕМА META FOCUS")
    print("=" * 60)

    # 1. PyGame - принудительная переинициализация
    try:
        import pygame
        pygame.mixer.quit()  # убиваем старую сессию
        time.sleep(0.1)
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        _sound_engine = 'pygame'
        print("✅ PyGame: инициализирован (44100Hz, стерео)")
    except ImportError:
        print("❌ PyGame: не установлен - pip install pygame")
    except Exception as e:
        print(f"❌ PyGame: ошибка - {e}")

    # 2. Playsound - запасной вариант
    if not _sound_engine:
        try:
            from playsound import playsound
            _sound_engine = 'playsound'
            print("✅ playsound: доступен")
        except ImportError:
            print("❌ playsound: не установлен")

    # 3. ПОИСК ФАЙЛОВ - рекурсивный поиск
    _scare_files = []
    sound_extensions = ['.wav', '.mp3', '.ogg', '.m4a', '.flac', '.aiff']

    # Ищем в assets/sounds и всех подпапках
    sound_dirs = ['assets/sounds', 'sounds', 'audio', 'scare']

    for sound_dir in sound_dirs:
        if os.path.exists(sound_dir):
            print(f"📁 Сканируем: {sound_dir}")
            for root, dirs, files in os.walk(sound_dir):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in sound_extensions:
                        full_path = os.path.join(root, file)
                        _scare_files.append(full_path)
                        print(f"   • {os.path.relpath(full_path)} ({os.path.getsize(full_path)/1024:.0f}KB)")

    if _scare_files:
        print(f"\n✅ ВСЕГО НАЙДЕНО: {len(_scare_files)} звуковых файлов")
    else:
        print(f"\n❌ ЗВУКОВЫХ ФАЙЛОВ НЕ НАЙДЕНО!")
        print("   Создаю папку assets/sounds/")
        os.makedirs('assets/sounds', exist_ok=True)

    _initialized = True
    print("=" * 60 + "\n")
    return _sound_engine

# ===== ГЕНЕРАТОР СТРАШНОГО ЗВУКА =====
def generate_scare_sound_pygame():
    """Генерирует ОЧЕНЬ СТРАШНЫЙ звук"""
    try:
        import numpy as np
        import pygame

        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

        sample_rate = 22050
        duration = 0.9
        t = np.linspace(0, duration, int(sample_rate * duration))

        # СТРАШНЫЙ ЗВУК - КОМБО
        # 1. Низкий удар (испуг)
        bass = 0.7 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 5)

        # 2. Сирена тревоги
        siren_freq = 500 + 400 * np.sin(2 * np.pi * 25 * t)
        siren = 1.0 * np.sin(2 * np.pi * siren_freq * t)

        # 3. Визг
        scream_freq = 1500 * np.exp(-t * 2)
        scream = 0.6 * np.sin(2 * np.pi * scream_freq * t)

        # 4. Шум ужаса
        noise = 0.4 * np.random.normal(0, 1, len(t)) * np.exp(-t * 3)

        # Комбинируем
        wave = bass + siren + scream + noise
        wave = wave / np.max(np.abs(wave))
        wave = (wave * 32767).astype(np.int16)
        stereo = np.array([wave, wave]).T

        print("   🎛 Сгенерирован страшный звук")
        return pygame.sndarray.make_sound(stereo)
    except Exception as e:
        print(f"   ❌ Ошибка генерации: {e}")
        return None

# ===== ОСНОВНЫЕ ФУНКЦИИ =====

def play_scare_sound(force: bool = False):
    """
    🔴 РЕАЛЬНЫЙ СКРИМЕР - МАКСИМАЛЬНАЯ ГРОМКОСТЬ
    force: игнорировать анти-спам
    """

    def _play():
        global _last_scare_time

        # Анти-спам
        with _scare_lock:
            current_time = time.time()
            if not force and current_time - _last_scare_time < 5.0:
                print(f"🔇 [СКРИМЕР] Анти-спам ({current_time - _last_scare_time:.1f}с)")
                return
            _last_scare_time = current_time

        print("\n🔴🔴🔴 [СКРИМЕР] КРИТИЧЕСКОЕ ПАДЕНИЕ КОНЦЕНТРАЦИИ! 🔴🔴🔴")

        # Убеждаемся что звуковая система инициализирована
        if not _initialized:
            init_sound_system()

        # 1. PyGame + реальный файл - ПРИОРИТЕТ!
        if _sound_engine == 'pygame':
            try:
                import pygame

                # Проверяем что миксер жив
                if not pygame.mixer.get_init():
                    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

                # Если есть файлы - играем случайный
                if _scare_files:
                    scare_file = random.choice(_scare_files)
                    print(f"   ▶ Файл: {os.path.basename(scare_file)}")

                    sound = pygame.mixer.Sound(scare_file)
                    sound.set_volume(1.0)  # 100%

                    # Пробуем играть через разные каналы
                    channel = pygame.mixer.find_channel()
                    if channel:
                        channel.play(sound)
                    else:
                        sound.play()

                    print(f"   🔊 Громкость: 100%, Длительность: {sound.get_length():.1f}с")
                    time.sleep(sound.get_length() + 0.1)
                    return

            except Exception as e:
                print(f"   ⚠ PyGame ошибка: {e}")

        # 2. Генерация звука
        if _sound_engine == 'pygame':
            try:
                sound = generate_scare_sound_pygame()
                if sound:
                    sound.set_volume(1.0)
                    sound.play()
                    time.sleep(0.9)
                    return
            except Exception as e:
                print(f"   ⚠ Генерация ошибка: {e}")

        # 3. Playsound
        if _sound_engine == 'playsound' and _scare_files:
            try:
                from playsound import playsound
                scare_file = random.choice(_scare_files)
                print(f"   ▶ Playsound: {os.path.basename(scare_file)}")
                playsound(scare_file)
                return
            except Exception as e:
                print(f"   ⚠ Playsound ошибка: {e}")

        # 4. СИСТЕМНЫЙ БИП - ПОСЛЕДНИЙ ШАНС
        print("   🔊 Системный сигнал (x5)")
        for i in range(5):
            print('\a', end='', flush=True)
            time.sleep(0.15)

        # 5. Консольный крик (хоть что-то)
        print("\n🔥🔥🔥 ВНИМАНИЕ! ОТВЛЕЧЕНИЕ! 🔥🔥🔥")

    # Запускаем с высоким приоритетом
    thread = threading.Thread(target=_play)
    thread.daemon = False  # Не daemon чтобы точно доиграл
    thread.start()
    return thread

def play_fixation_sound():
    """Звук фиксации эталона"""
    def _play():
        try:
            if _sound_engine == 'pygame':
                import pygame
                if not pygame.mixer.get_init():
                    pygame.mixer.init()

                import numpy as np
                sample_rate = 44100
                t = np.linspace(0, 0.15, int(sample_rate * 0.15))

                wave = 0.3 * np.sin(2 * np.pi * 800 * t) * np.exp(-t * 20)
                wave += 0.2 * np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 15)
                wave = (wave * 32767).astype(np.int16)
                stereo = np.array([wave, wave]).T

                sound = pygame.sndarray.make_sound(stereo)
                sound.play()
            else:
                print('\a')
        except:
            pass

    threading.Thread(target=_play, daemon=True).start()

def play_recovery_success_sound():
    """Звук успешного восстановления"""
    def _play():
        try:
            if _sound_engine == 'pygame':
                import pygame
                if not pygame.mixer.get_init():
                    pygame.mixer.init()

                import numpy as np
                sample_rate = 44100
                t = np.linspace(0, 0.3, int(sample_rate * 0.3))

                freqs = [523, 659, 784, 1046]
                wave = np.zeros_like(t)
                seg_len = len(t) // 4

                for i, freq in enumerate(freqs):
                    start = i * seg_len
                    end = (i + 1) * seg_len
                    seg_t = t[start:end] - t[start]
                    wave[start:end] = 0.2 * np.sin(2 * np.pi * freq * seg_t) * np.exp(-seg_t * 8)

                wave = (wave * 32767).astype(np.int16)
                stereo = np.array([wave, wave]).T

                sound = pygame.sndarray.make_sound(stereo)
                sound.play()
            else:
                print('\a')
        except:
            pass

    threading.Thread(target=_play, daemon=True).start()

# ===== ДИАГНОСТИКА =====
def diagnose_sound():
    """Полная диагностика звуковой системы"""
    print("\n🔍 ДИАГНОСТИКА ЗВУКОВОЙ СИСТЕМЫ")
    print("=" * 60)

    # 1. Проверка PyGame
    try:
        import pygame
        print(f"✅ PyGame версия: {pygame.version.ver}")

        pygame.mixer.quit()
        pygame.mixer.init()
        print(f"✅ PyGame миксер: {pygame.mixer.get_init()}")
    except Exception as e:
        print(f"❌ PyGame: {e}")

    # 2. Проверка файлов
    if _scare_files:
        print(f"✅ Звуковых файлов: {len(_scare_files)}")
        for f in _scare_files:
            size = os.path.getsize(f) / 1024
            print(f"   • {os.path.basename(f)} ({size:.0f}KB)")
    else:
        print("❌ Нет звуковых файлов!")

    # 3. Тест воспроизведения
    print("\n🎯 ТЕСТ ВОСПРОИЗВЕДЕНИЯ")
    test_file = None
    if _scare_files:
        test_file = _scare_files[0]
        print(f"   Пробую: {os.path.basename(test_file)}")

    if test_file and _sound_engine == 'pygame':
        try:
            import pygame
            sound = pygame.mixer.Sound(test_file)
            sound.set_volume(1.0)
            sound.play()
            print("   ✅ Звук запущен!")
            time.sleep(0.5)
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
    else:
        print("   ⚠ Невозможно протестировать")

    print("=" * 60 + "\n")
    return _sound_engine

# ===== ИНИЦИАЛИЗАЦИЯ =====
# Принудительная инициализация при импорте
init_sound_system(force=True)