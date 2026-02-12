#!/usr/bin/env python3
"""
META FOCUS - БЕРЁТ ЗВУК ИЗ ASSETS
"""

import cv2
import sys
import os
import time
import pygame

# ===== БЕРЁМ ЗВУК ИЗ ПАПКИ =====
SOUND_PATH = "assets/sounds/airhorn.wav"

# Если нет wav, ищем любой звуковой файл
if not os.path.exists(SOUND_PATH):
    sound_files = []
    for file in os.listdir("assets/sounds"):
        if file.endswith(('.wav', '.mp3', '.ogg')):
            sound_files.append(os.path.join("assets/sounds", file))

    if sound_files:
        SOUND_PATH = sound_files[0]
        print(f"✅ Нашёл звук: {os.path.basename(SOUND_PATH)}")
    else:
        print("❌ В папке assets/sounds нет звуковых файлов!")
        sys.exit(1)

# ===== ЗАГРУЖАЕМ ЗВУК =====
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
    SCARE_SOUND = pygame.mixer.Sound(SOUND_PATH)
    SCARE_SOUND.set_volume(1.0)
    print(f"✅ Загружен: {os.path.basename(SOUND_PATH)}")
except Exception as e:
    print(f"❌ Ошибка загрузки звука: {e}")
    sys.exit(1)

# ===== ИМПОРТЫ =====
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core.fixed_pose_tracker import FixedPoseTracker
from core.pomodoro_timer import PomodoroTimer
from core.concentration_analyzer import ConcentrationAnalyzer
from utils.visualization import draw_interface

# ===== КОНСТАНТЫ =====
SCARE_THRESHOLD = 0.50


# ===== MAIN =====
def main():
    print("\n" + "=" * 60)
    print("🔥 META FOCUS - РЕАЛЬНЫЙ СКРИМЕР 🔥")
    print("=" * 60)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    pose = FixedPoseTracker()
    timer = PomodoroTimer()
    analyzer = ConcentrationAnalyzer()

    last_scare = 0
    scare_cooldown = 5
    last_timer_update = time.time()

    print("\n✅ ГОТОВО!")
    print("=" * 60)
    print("🕹 T - СТАРТ/ПАУЗА   R - СБРОС   ESC - ВЫХОД")
    print(f"🔴 СКРИМЕР ПРИ КОНЦЕНТРАЦИИ < {SCARE_THRESHOLD}")
    print("=" * 60 + "\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        # Поза
        pose_results = pose.process_frame(frame)

        # Концентрация
        concentration = analyzer.analyze_comprehensive(None, pose_results)
        score = concentration['comprehensive_score']

        # Таймер
        current_time = time.time()
        if timer.is_running:
            if current_time - last_timer_update >= 1.0:
                timer.update()
                last_timer_update = current_time

        # ===== СКРИМЕР =====
        if (score < SCARE_THRESHOLD and
                timer.is_running and
                current_time - last_scare > scare_cooldown):
            print(f"\n🔴🔴🔴 КОНЦЕНТРАЦИЯ {score:.2f} - СКРИМЕР!!! 🔴🔴🔴")
            SCARE_SOUND.play()
            last_scare = current_time

        # Интерфейс
        frame = pose.draw_pose_landmarks(frame, pose_results)
        frame = draw_interface(frame, concentration, 30, timer, True)
        cv2.imshow('META FOCUS - СКРИМЕР', frame)

        # Управление
        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key == ord('q'):
            break
        elif key == ord('t'):
            if timer.is_running:
                timer.pause()
                print("\n⏸ ПАУЗА")
            else:
                timer.start()
                print("\n▶ СТАРТ")
                last_timer_update = time.time()
        elif key == ord('r'):
            timer.reset()
            print("\n🔄 СБРОС")

        # Статус
        status = "▶" if timer.is_running else "⏸"
        print(f"\r{status} {timer.get_formatted_time()} | КОНЦ: {score:.2f} | ПОМИДОР: {timer.pomodoro_count}", end="")

    cap.release()
    cv2.destroyAllWindows()
    pose.close()


if __name__ == "__main__":
    main()