#!/usr/bin/env python3
"""
Трекер взгляда Meta Focus - ФИНАЛЬНАЯ ВЕРСИЯ с правильным русским текстом.
"""

import cv2
import sys
import os
import datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Добавляем путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.gaze_tracker import GazeTracker


# ========== ФУНКЦИИ РУССКОГО ТЕКСТА ==========
def load_russian_font(font_size=20):
    """Загрузка русского шрифта"""
    font_paths = [
        'C:/Windows/Fonts/arial.ttf',  # Windows
        'C:/Windows/Fonts/tahoma.ttf',  # Windows
        'fonts/arial.ttf',  # Локальная папка
        '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',  # Linux
        '/System/Library/Fonts/Arial.ttf',  # macOS
    ]

    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, font_size)
            except:
                continue

    print("⚠ Русский шрифт не найден, используется стандартный")
    return ImageFont.load_default()


def put_russian_text_perfect(img, text, position, color=(255, 255, 255), font_size=20, bg_color=None):
    """
    ИДЕАЛЬНАЯ отрисовка русского текста с правильной коррекцией.
    """
    x, y = position

    # Загружаем шрифт
    font = load_russian_font(font_size)

    # Конвертируем в PIL
    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)

    # Пытаемся получить точные метрики текста
    try:
        # Метод 1: Используем textbbox для точного позиционирования
        bbox = draw.textbbox((0, 0), text, font=font)
        text_height = bbox[3] - bbox[1]
        text_descent = font.getmetrics()[1]  # Спуск ниже базовой линии

        # В PIL координата Y - это базовая линия
        # Чтобы текст начинался с нужной позиции, нужно учесть ascent
        ascent = font.getmetrics()[0]
        y_corrected = y + ascent - 7 # Теперь текст будет начинаться с указанного Y

    except:
        # Метод 2: Эмпирическая коррекция
        y_correction = {
            14: 12,  # font_size: смещение
            16: 14,
            18: 16,
            20: 18,
            24: 22,
            30: 28
        }.get(font_size, 16)
        y_corrected = y + y_correction

    # Фон если нужен
    if bg_color:
        try:
            bbox = draw.textbbox((x, y_corrected), text, font=font)
            # Немного расширяем фон
            bbox = (bbox[0] - 2, bbox[1] - 2, bbox[2] + 2, bbox[3] + 2)
            draw.rectangle(bbox, fill=bg_color[::-1])
        except:
            pass

    # Рисуем текст
    draw.text((x, y_corrected), text, font=font, fill=color[::-1])

    # Конвертируем обратно
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)


# ========== ИНТЕРФЕЙС ==========
def draw_interface(frame, results, fps):
    """Отрисовка всего интерфейса"""
    h, w = frame.shape[:2]

    # Цвет состояния
    if results['attention_state'] == 'HIGH_FOCUS':
        color = (0, 255, 0)  # Зеленый
        bar_color = (0, 255, 0)
    elif results['attention_state'] == 'MEDIUM_FOCUS':
        color = (0, 200, 255)  # Оранжевый
        bar_color = (0, 165, 255)
    elif results['attention_state'] == 'LOW_FOCUS':
        color = (0, 0, 255)  # Красный
        bar_color = (0, 0, 255)
    else:
        color = (200, 200, 200)  # Серый
        bar_color = (100, 100, 100)

    # ===== 1. ФОН ДЛЯ ТЕКСТА =====
    overlay = frame.copy()
    cv2.rectangle(overlay, (5, 5), (350, 125), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

    # Переводы
    translations = {
        'HIGH_FOCUS': 'ВЫСОКАЯ КОНЦЕНТРАЦИЯ',
        'MEDIUM_FOCUS': 'СРЕДНЯЯ КОНЦЕНТРАЦИЯ',
        'LOW_FOCUS': 'НИЗКАЯ КОНЦЕНТРАЦИЯ',
        'UNKNOWN': 'НЕИЗВЕСТНО',
        'CENTER': 'ЦЕНТР',
        'LEFT': 'ВЛЕВО',
        'RIGHT': 'ВПРАВО',
        'UP': 'ВВЕРХ',
        'DOWN': 'ВНИЗ',
    }

    state = translations.get(results['attention_state'], results['attention_state'])
    direction = translations.get(results['gaze_direction'], results['gaze_direction'])

    # ===== 2. ОСНОВНОЙ ТЕКСТ =====
    texts = [
        f"META FOCUS ТРЕКЕР",
        f"Состояние: {state}",
        f"Стабильность: {results['stability']:.2f}",
        f"Направление: {direction}",
        f"Лицо: {'Обнаружено' if results['face_detected'] else 'Не найдено'}"
    ]

    y_start = 35
    for i, text in enumerate(texts):
        if i == 0:  # Заголовок
            text_color = (255, 255, 0)  # Желтый
            size = 20
            y = y_start
        else:  # Остальной текст
            text_color = color
            size = 18
            y = y_start + i * 28

        frame = put_russian_text_perfect(frame, text, (15, y), text_color, size)

    # ===== 3. FPS =====
    fps_text = f"FPS: {fps:.1f}"
    frame = put_russian_text_perfect(frame, fps_text, (w - 120, 35), (255, 255, 0), 18)

    # ===== 4. ПРОГРЕСС-БАР СТАБИЛЬНОСТИ =====
    bar_width = 250
    bar_height = 25
    bar_x, bar_y = (w - bar_width) // 2, h - 60

    # Фон бара
    cv2.rectangle(frame, (bar_x, bar_y),
                  (bar_x + bar_width, bar_y + bar_height),
                  (30, 30, 30), -1)

    # Заполнение
    fill = int(bar_width * results['stability'])
    cv2.rectangle(frame, (bar_x, bar_y),
                  (bar_x + fill, bar_y + bar_height),
                  bar_color, -1)

    # Рамка
    cv2.rectangle(frame, (bar_x, bar_y),
                  (bar_x + bar_width, bar_y + bar_height),
                  (255, 255, 255), 2)

    # Текст над баром
    bar_text = f"УРОВЕНЬ СТАБИЛЬНОСТИ: {results['stability']:.0%}"
    text_width = bar_width // 2 - 70
    frame = put_russian_text_perfect(frame, bar_text, (bar_x + text_width, bar_y - 30),
                                     (255, 255, 255), 16)

    # ===== 5. ИНДИКАТОР ВНУТРИ БАРА =====
    if results['stability'] > 0.6:
        level = "ВЫСОКИЙ"
        text_col = (0, 0, 0)  # Черный на зеленом
    elif results['stability'] > 0.3:
        level = "СРЕДНИЙ"
        text_col = (255, 255, 255)  # Белый на оранжевом
    else:
        level = "НИЗКИЙ"
        text_col = (255, 255, 255)  # Белый на красном

    # Центрируем текст в баре
    text_x = bar_x + (bar_width - 60) // 2
    text_y = bar_y + 5
    frame = put_russian_text_perfect(frame, level, (text_x, text_y), text_col, 16)

    # ===== 6. ПОДСКАЗКИ ВНИЗУ =====
    hints = [
        "Q - Выход",
        "R - Сброс",
        "S - Скриншот"
    ]

    hint_y = h - 25
    for i, hint in enumerate(hints):
        hint_x = 10 + i * 100
        frame = put_russian_text_perfect(frame, hint, (hint_x, hint_y),
                                         (150, 150, 150), 14)

    return frame


# ========== ОСНОВНАЯ ПРОГРАММА ==========
def main():
    print("\n" + "=" * 60)
    print("META FOCUS - ТРЕКЕР ВЗГЛЯДА ДЛЯ КОНЦЕНТРАЦИИ")
    print("=" * 60)

    # Инициализация трекера
    try:
        tracker = GazeTracker(model_path="models/face_landmarker.task")
        print("✓ Трекер инициализирован")
    except Exception as e:
        print(f"✗ Ошибка инициализации: {e}")
        return

    # Камера
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("\n⚙ Запуск трекера...")
    print("   Смотрите в камеру для анализа концентрации")
    print("-" * 60)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Ошибка камеры")
                break

            # Обработка
            results = tracker.process(frame)
            fps = results.get('fps', 0)

            # Отрисовка
            frame = draw_interface(frame, results, fps)

            # Отображение
            cv2.imshow('Meta Focus - Трекер концентрации внимания', frame)

            # Консольный вывод
            if results['face_detected']:
                state_symbol = {
                    'HIGH_FOCUS': '🟢',
                    'MEDIUM_FOCUS': '🟡',
                    'LOW_FOCUS': '🔴'
                }.get(results['attention_state'], '⚪')

                print(f"\r{state_symbol} Стабильность: {results['stability']:.2f} | "
                      f"Направление: {results['gaze_direction']:8} | "
                      f"FPS: {fps:5.1f}", end="")

            # Управление
            key = cv2.waitKey(1) & 0xFF
            if key in [ord('q'), ord('Q'), 27]:  # Q или ESC
                break
            elif key in [ord('r'), ord('R')]:
                tracker.reset()
                print("\n✓ Стабильность сброшена")
            elif key in [ord('s'), ord('S')]:
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"meta_focus_{timestamp}.png"
                cv2.imwrite(filename, frame)
                print(f"\n✓ Скриншот: {filename}")

    except KeyboardInterrupt:
        print("\n\n⏹ Прервано")
    except Exception as e:
        print(f"\n\n⚠ Ошибка: {e}")
    finally:
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()
        print("\n" + "=" * 60)
        print("Трекер остановлен. Хорошего дня!")
        print("=" * 60)


if __name__ == "__main__":
    main()
