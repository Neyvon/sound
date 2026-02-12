#!/usr/bin/env python3
"""
Тест импортов для Meta Focus
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("Тестирование импортов Meta Focus")
print("=" * 60)

# Тестируем основные модули
modules_to_test = [
    'core.gaze_tracker',
    'core.pomodoro_timer',
    'core.concentration_analyzer',
    'core.pose_tracker',
    'utils.visualization',
    'utils.text_utils'
]

for module_name in modules_to_test:
    try:
        __import__(module_name)
        print(f"✓ {module_name}: УСПЕШНО")
    except ImportError as e:
        print(f"✗ {module_name}: {e}")

print("=" * 60)

# Тестируем медиапайп отдельно
try:
    import mediapipe as mp

    print(f"✓ MediaPipe: версия {mp.__version__}")

    # Пробуем найти solutions
    try:
        from mediapipe.python.solutions import pose

        print("✓ mediapipe.python.solutions.pose: УСПЕШНО")
    except ImportError:
        try:
            import mediapipe.solutions.pose as pose

            print("✓ mediapipe.solutions.pose: УСПЕШНО")
        except ImportError:
            print("✗ Не удалось найти pose в mediapipe")

except ImportError as e:
    print(f"✗ MediaPipe: {e}")

print("=" * 60)