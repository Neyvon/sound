#!/usr/bin/env python3
"""
🔥 ТЕСТ РЕАЛЬНОГО СКРИМЕРА - БЕРЕТ ФАЙЛ ИЗ ASSETS/SOUNDS
Запускай и проверяй, реально ли страшно!
"""

import os
import sys
import random
import time


def find_scare_files():
    """Ищет все звуковые файлы в папке assets/sounds"""
    scare_files = []
    sound_extensions = ['.wav', '.mp3', '.ogg', '.m4a', '.flac']

    # Проверяем существование папки
    if not os.path.exists('assets/sounds'):
        print("❌ Папка assets/sounds не найдена!")
        return []

    # Ищем все аудиофайлы
    for file in os.listdir('assets/sounds'):
        file_ext = os.path.splitext(file)[1].lower()
        if file_ext in sound_extensions:
            full_path = os.path.join('assets/sounds', file)
            scare_files.append(full_path)
            print(f"  📁 Найден: {file} ({os.path.getsize(full_path) / 1024:.1f} KB)")

    return scare_files


def test_with_pygame(file_path):
    """Тест через PyGame (МАКСИМАЛЬНАЯ ГРОМКОСТЬ)"""
    try:
        import pygame
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)

        print(f"\n🎮 PyGame: Загружаю {os.path.basename(file_path)}...")
        sound = pygame.mixer.Sound(file_path)

        # СТАВИМ МАКСИМАЛЬНУЮ ГРОМКОСТЬ!
        sound.set_volume(1.0)

        print("🔊🔊🔊 ВОСПРОИЗВЕДЕНИЕ! 🔊🔊🔊")
        print(f"   Длительность: {sound.get_length():.1f} сек")
        print(f"   Громкость: 100%")
        print(f"   Частота: {pygame.mixer.get_init()[0]} Hz")

        sound.play()

        # Ждем окончания + 0.5 сек запаса
        time.sleep(sound.get_length() + 0.5)

        pygame.mixer.quit()
        return True

    except ImportError:
        print("❌ PyGame не установлен!")
        return False
    except Exception as e:
        print(f"❌ Ошибка PyGame: {e}")
        return False


def test_with_playsound(file_path):
    """Тест через playsound (альтернатива)"""
    try:
        from playsound import playsound

        print(f"\n🎵 Playsound: {os.path.basename(file_path)}")
        print("🔊 Воспроизведение...")

        playsound(file_path)
        return True

    except ImportError:
        print("❌ Playsound не установлен!")
        return False
    except Exception as e:
        print(f"❌ Ошибка playsound: {e}")
        return False


def test_with_os_system(file_path):
    """Тест через системные команды (кросс-платформа)"""
    import platform

    system = platform.system()
    print(f"\n💻 Система: {system}")

    try:
        if system == "Windows":
            # Windows - используем wmplayer или mci
            os.system(f'start /min wmplayer "{file_path}"')
            print("🔊 Запущен Windows Media Player")
            time.sleep(2)
            return True

        elif system == "Darwin":  # macOS
            os.system(f'afplay "{file_path}"')
            return True

        elif system == "Linux":
            # Пробуем разные плееры
            players = ['ffplay', 'aplay', 'paplay', 'mpg123']
            for player in players:
                if os.system(f'which {player} > /dev/null 2>&1') == 0:
                    os.system(f'{player} "{file_path}"')
                    return True
            print("❌ Не найден аудиоплеер для Linux")
            return False

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


def main():
    """ГЛАВНАЯ ФУНКЦИЯ ТЕСТА"""

    print("\n" + "=" * 70)
    print("🔥🔥🔥 ТЕСТ РЕАЛЬНОГО СКРИМЕРА META FOCUS 🔥🔥🔥")
    print("=" * 70)

    # 1. Ищем файлы
    print("\n📁 Сканируем папку assets/sounds...")
    scare_files = find_scare_files()

    if not scare_files:
        print("\n❌ НЕТ ЗВУКОВЫХ ФАЙЛОВ!")
        print("\n📥 Скачай скримеры командой:")
        print("   python download_scare_sound.py")
        print("\nИли создай папку assets/sounds и кинь туда WAV/MP3 файлы")
        return

    # 2. Показываем список
    print("\n" + "=" * 70)
    print(f"🎯 НАЙДЕНО {len(scare_files)} ФАЙЛОВ:")
    print("=" * 70)

    for i, file_path in enumerate(scare_files, 1):
        file_size = os.path.getsize(file_path) / 1024
        file_name = os.path.basename(file_path)
        print(f"{i:2d}. {file_name} ({file_size:.1f} KB)")

    # 3. Выбор файла
    print("\n" + "-" * 70)
    choice = input("🎮 Выбери номер файла (Enter - случайный): ").strip()

    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(scare_files):
            selected_file = scare_files[idx]
        else:
            print("⚠ Неверный номер, беру случайный!")
            selected_file = random.choice(scare_files)
    else:
        selected_file = random.choice(scare_files)
        print(f"🎲 Случайный выбор: {os.path.basename(selected_file)}")

    # 4. Информация о файле
    file_stats = os.stat(selected_file)
    print("\n" + "=" * 70)
    print(f"📊 ИНФОРМАЦИЯ О ФАЙЛЕ:")
    print("=" * 70)
    print(f"   Файл: {os.path.basename(selected_file)}")
    print(f"   Путь: {os.path.abspath(selected_file)}")
    print(f"   Размер: {file_stats.st_size / 1024:.1f} KB")
    print(f"   Создан: {time.ctime(file_stats.st_ctime)}")

    # 5. ТЕСТИРУЕМ!
    print("\n" + "=" * 70)
    print("🎯 НАЧАЛО ТЕСТИРОВАНИЯ")
    print("=" * 70)

    success = False

    # Метод 1: PyGame (САМЫЙ ЛУЧШИЙ)
    print("\n[1/3] 🔥 ТЕСТ ЧЕРЕЗ PYGAME:")
    try:
        if test_with_pygame(selected_file):
            success = True
    except Exception as e:
        print(f"   ⚠ {e}")

    # Метод 2: Playsound
    if not success:
        print("\n[2/3] 🎵 ТЕСТ ЧЕРЕЗ PLAYSOUND:")
        if test_with_playsound(selected_file):
            success = True

    # Метод 3: Системные команды
    if not success:
        print("\n[3/3] 💻 ТЕСТ ЧЕРЕЗ СИСТЕМУ:")
        if test_with_os_system(selected_file):
            success = True

    # 6. ИТОГ
    print("\n" + "=" * 70)
    if success:
        print("✅✅✅ ТЕСТ ПРОЙДЕН! ЗВУК ВОСПРОИЗВЕДЕН! ✅✅✅")

        # Дополнительная инфраструктура
        print("\n📌 РЕКОМЕНДАЦИИ:")
        print("   • Если звук тихий - установи PyGame: pip install pygame")
        print("   • Если хочешь добавить свои скримеры - кинь в assets/sounds/")
        print("   • Поддерживаемые форматы: WAV, MP3, OGG, M4A, FLAC")

    else:
        print("❌❌❌ ТЕСТ ПРОВАЛЕН! ЗВУКА НЕТ! ❌❌❌")
        print("\n📌 ЧТО ДЕЛАТЬ:")
        print("   1. Установи PyGame: pip install pygame numpy")
        print("   2. Скачай скример: python download_scare_sound.py")
        print("   3. Или просто кинь любой WAV/MP3 в assets/sounds/")
        print("   4. Проверь, что файл не битый - открой в плеере")

    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()

        # Дополнительный тест на анти-спам
        if input("\n🔄 Проверить анти-спам (5 сек)? (y/n): ").lower() == 'y':
            print("\n🎯 Тест анти-спама - 3 быстрых вызова")
            from utils.sound import play_scare_sound

            for i in range(3):
                print(f"\n🔴 Вызов {i + 1}:")
                play_scare_sound()
                time.sleep(0.5)  # Быстро, меньше 5 секунд

            print("\n⏳ Ждем 6 секунд...")
            time.sleep(6)

            print("\n🔴 Еще один вызов (должен сработать):")
            play_scare_sound()
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n\n⏹ Тест прерван пользователем")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")