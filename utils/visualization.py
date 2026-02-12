"""
Утилиты для визуализации интерфейса Meta Focus
"""

import cv2
import numpy as np
from typing import Dict, Tuple, Optional
import datetime

from .text_utils import put_russian_text

def draw_interface(frame: np.ndarray,
                   concentration_results: Dict,
                   fps: float,
                   timer,
                   show_pose: bool = True,
                   exercise_state: Optional[Dict] = None) -> np.ndarray:
    """
    Отрисовка интерфейса Meta Focus
    """
    h, w = frame.shape[:2]

    # Цвет состояния концентрации
    score = concentration_results['comprehensive_score']
    color, bar_color = _get_concentration_colors(concentration_results['attention_state'])

    # ЛЕВАЯ ПАНЕЛЬ - ТАЙМЕР
    frame = _draw_timer_panel(frame, timer, w, h)

    # ЦЕНТРАЛЬНАЯ ПАНЕЛЬ - КОНЦЕНТРАЦИЯ
    frame = _draw_concentration_panel(frame, concentration_results, score, color, w, h)

    # ПРАВАЯ ПАНЕЛЬ - ДЕТАЛИЗАЦИЯ
    frame = _draw_details_panel(frame, concentration_results, w, h)

    # ПРОГРЕСС-БАР КОНЦЕНТРАЦИИ
    frame = _draw_concentration_bar(frame, score, bar_color, w, h)

    # НИЖНЯЯ ПАНЕЛЬ - БИНДЫ (ИСПРАВЛЕНО!)
    frame = _draw_bottom_panel(frame, fps, concentration_results, timer, w, h)

    return frame

def _draw_bottom_panel(frame: np.ndarray,
                       fps: float,
                       concentration_results: Dict,
                       timer,
                       w: int, h: int) -> np.ndarray:
    """Отрисовка нижней панели с информацией и управлением"""
    bottom_bg = frame.copy()
    cv2.rectangle(bottom_bg, (0, h - 80), (w, h), (20, 20, 40), -1)
    frame = cv2.addWeighted(bottom_bg, 0.85, frame, 0.15, 0)

    sys_info_y = h - 55

    # FPS слева
    fps_text = f"FPS: {fps:.1f}"
    frame = put_russian_text(frame, fps_text, (20, sys_info_y), (200, 200, 200), 18)

    # Время
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    time_text = f"Время: {current_time}"
    frame = put_russian_text(frame, time_text, (120, sys_info_y), (200, 200, 200), 18)

    # Статус трекинга
    tracking_status = []
    if concentration_results['face_detected']:
        tracking_status.append("Лицо")
    if concentration_results['pose_detected']:
        tracking_status.append("Поза")

    status_text = f"Трекер: {'+'.join(tracking_status) if tracking_status else 'Нет'}"
    tracker_color = (0, 255, 0) if len(tracking_status) >= 2 else (255, 150, 0)
    frame = put_russian_text(frame, status_text, (280, sys_info_y), tracker_color, 18)

    # ===== БИНДЫ КЛАВИШ - РАВНОМЕРНОЕ РАСПОЛОЖЕНИЕ =====
    controls = [
        ("T", "Старт/пауза"),
        ("R", "Сброс"),
        ("S", "Скриншот"),
        ("P", "Поза"),
        ("ESC", "Выход")
    ]

    # Начинаем с правой стороны, идем влево
    start_x = w - 50  # Начальная позиция справа
    spacing = 115     # Расстояние между блоками

    for i, (key, desc) in enumerate(reversed(controls)):  # reversed чтобы Q была справа
        x_pos = start_x - (i * spacing)
        frame = put_russian_text(frame, f"[{key}] {desc}",
                               (x_pos - 80, sys_info_y),
                               (150, 200, 255), 16)

    # Подсказка по центру
    hint_text = "Упражнение 3: Фокус-сессия"
    frame = put_russian_text(frame, hint_text,
                           (w//2 - 120, h - 25),
                           (255, 255, 200), 16)

    return frame

# Остальные функции без изменений...
def _get_concentration_colors(attention_state: str) -> Tuple[Tuple[int, int, int], Tuple[int, int, int]]:
    if attention_state == 'HIGH_FOCUS':
        return (0, 255, 0), (0, 200, 0)
    elif attention_state == 'MEDIUM_FOCUS':
        return (0, 200, 255), (0, 150, 200)
    else:
        return (0, 0, 255), (0, 0, 150)

def _draw_timer_panel(frame: np.ndarray, timer, w: int, h: int) -> np.ndarray:
    timer_bg = frame.copy()
    cv2.rectangle(timer_bg, (10, 10), (340, 200), (0, 0, 0), -1)
    frame = cv2.addWeighted(timer_bg, 0.75, frame, 0.25, 0)

    frame = put_russian_text(frame, "ТАЙМЕР ПОМОДОРО", (20, 15), (255, 255, 0), 24)

    timer_color = (100, 255, 100) if timer.is_running else (200, 200, 200)
    time_text = timer.get_formatted_time()
    frame = put_russian_text(frame, time_text, (30, 55), timer_color, 48)

    status_text = f"{timer.get_mode_text()} - {'▶' if timer.is_running else '⏸'}"
    frame = put_russian_text(frame, status_text, (30, 115), timer_color, 20)

    count_text = f"Завершено: {timer.pomodoro_count}"
    frame = put_russian_text(frame, count_text, (30, 145), (255, 200, 100), 20)

    timer_progress = timer.get_progress()
    timer_bar_width = 300
    timer_bar_x, timer_bar_y = 20, 175

    cv2.rectangle(frame, (timer_bar_x, timer_bar_y),
                 (timer_bar_x + timer_bar_width, timer_bar_y + 12),
                 (40, 40, 40), -1)

    if timer.is_running and timer_progress > 0:
        fill_width = int(timer_bar_width * timer_progress)
        cv2.rectangle(frame, (timer_bar_x, timer_bar_y),
                     (timer_bar_x + fill_width, timer_bar_y + 12),
                     timer_color, -1)

    cv2.rectangle(frame, (timer_bar_x, timer_bar_y),
                 (timer_bar_x + timer_bar_width, timer_bar_y + 12),
                 (255, 255, 255), 1)

    return frame

def _draw_concentration_panel(frame: np.ndarray,
                              concentration_results: Dict,
                              score: float,
                              color: Tuple[int, int, int],
                              w: int, h: int) -> np.ndarray:
    center_bg = frame.copy()
    cv2.rectangle(center_bg, (w//2 - 250, 10), (w//2 + 250, 180), (0, 0, 0), -1)
    frame = cv2.addWeighted(center_bg, 0.7, frame, 0.3, 0)

    frame = put_russian_text(frame, "КОМПЛЕКСНАЯ КОНЦЕНТРАЦИЯ",
                           (w//2 - 240, 20), (255, 255, 255), 24)

    score_text = f"{score:.2f}"
    score_size = 42 if score > 0.5 else 38
    frame = put_russian_text(frame, score_text,
                           (w//2 - 240, 60), color, score_size)

    percent_text = f"({int(score * 100)}%) - {concentration_results['attention_state'].replace('_', ' ')}"
    frame = put_russian_text(frame, percent_text,
                           (w//2 - 240, 115), color, 22)

    tracking_status = []
    if concentration_results['face_detected']:
        tracking_status.append("✓ Лицо")
    if concentration_results['pose_detected']:
        tracking_status.append("✓ Поза")

    status_text = " | ".join(tracking_status) if tracking_status else "✗ Трекинг"
    status_color = (0, 255, 0) if len(tracking_status) >= 2 else (255, 150, 0)
    frame = put_russian_text(frame, status_text,
                           (w//2 + 50, 145), status_color, 18)

    return frame

def _draw_details_panel(frame: np.ndarray,
                        concentration_results: Dict,
                        w: int, h: int) -> np.ndarray:
    detail_bg = frame.copy()
    cv2.rectangle(detail_bg, (w - 350, 10), (w - 10, 200), (0, 0, 0), -1)
    frame = cv2.addWeighted(detail_bg, 0.75, frame, 0.25, 0)

    frame = put_russian_text(frame, "ДЕТАЛИЗАЦИЯ",
                           (w - 340, 20), (255, 255, 0), 22)

    details = [
        f"• Взгляд: {concentration_results['gaze_score']:.2f}",
        f"• Голова: {concentration_results['head_score']:.2f}",
        f"• Плечи: {concentration_results['shoulder_score']:.2f}",
        f"• Тело: {concentration_results['body_stability']:.2f}",
    ]

    y_offset = 60
    for detail in details:
        frame = put_russian_text(frame, detail, (w - 340, y_offset), (200, 200, 255), 18)
        y_offset += 30

    return frame

def _draw_concentration_bar(frame: np.ndarray,
                           score: float,
                           bar_color: Tuple[int, int, int],
                           w: int, h: int) -> np.ndarray:
    conc_bar_width = w - 40
    conc_bar_height = 25
    conc_bar_x, conc_bar_y = 20, h - 120

    cv2.rectangle(frame, (conc_bar_x, conc_bar_y),
                 (conc_bar_x + conc_bar_width, conc_bar_y + conc_bar_height),
                 (30, 30, 30), -1)

    conc_fill = int(conc_bar_width * score)
    cv2.rectangle(frame, (conc_bar_x, conc_bar_y),
                 (conc_bar_x + conc_fill, conc_bar_y + conc_bar_height),
                 bar_color, -1)

    cv2.rectangle(frame, (conc_bar_x, conc_bar_y),
                 (conc_bar_x + conc_bar_width, conc_bar_y + conc_bar_height),
                 (255, 255, 255), 2)

    frame = put_russian_text(frame, "Низкая",
                           (conc_bar_x + 10, conc_bar_y - 30),
                           (200, 200, 200), 16)

    frame = put_russian_text(frame, "Высокая",
                           (conc_bar_x + conc_bar_width - 70, conc_bar_y - 30),
                           (200, 200, 200), 16)

    scare_x = conc_bar_x + int(conc_bar_width * 0.45)
    cv2.line(frame, (scare_x, conc_bar_y - 10), (scare_x, conc_bar_y + conc_bar_height + 10),
             (0, 0, 255), 2)
    frame = put_russian_text(frame, "СКРИМЕР", (scare_x - 40, conc_bar_y - 40),
                           (0, 0, 255), 14)

    return frame