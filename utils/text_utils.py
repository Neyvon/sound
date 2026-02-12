"""
Утилиты для отрисовки русского текста в OpenCV через PIL.
"""

from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
import os

def load_russian_font(font_size=20):
    """Пытаемся найти русский шрифт в системе"""
    font_paths = [
        'C:/Windows/Fonts/arial.ttf',  # Windows
        'C:/Windows/Fonts/tahoma.ttf',  # Windows
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',  # Linux
        '/System/Library/Fonts/Arial.ttf',  # macOS
        'fonts/arial.ttf'  # Локальная папка
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, font_size)
            except Exception as e:
                print(f"Не удалось загрузить шрифт {font_path}: {e}")
                continue

    # Если не нашли шрифт, используем стандартный (будет английский)
    print("ВНИМАНИЕ: Русский шрифт не найден, используется английский по умолчанию")
    return ImageFont.load_default()

def put_russian_text(img, text, position, color=(255, 255, 255), font_size=20, bg_color=None):
    """
    Отрисовка русского текста на изображении OpenCV.

    Args:
        img: Изображение OpenCV (numpy array) в формате BGR
        text: Текст для отрисовки
        position: (x, y) координаты левого верхнего угла
        color: Цвет текста в формате BGR (синий, зеленый, красный)
        font_size: Размер шрифта
        bg_color: Цвет фона (None - прозрачный)

    Returns:
        Изображение OpenCV с текстом
    """
    # Конвертируем OpenCV изображение (BGR) в PIL (RGB)
    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)

    # Загружаем шрифт
    font = load_russian_font(font_size)

    # Если нужен фон
    if bg_color:
        # Получаем размеры текста
        try:
            bbox = draw.textbbox(position, text, font=font)
            # Рисуем прямоугольник фона
            draw.rectangle(bbox, fill=bg_color[::-1])  # BGR -> RGB
        except:
            # Для простых шрифтов без bbox
            pass

    # Рисуем текст (конвертируем BGR в RGB для PIL)
    draw.text(position, text, font=font, fill=color[::-1])  # BGR -> RGB

    # Конвертируем обратно в OpenCV (RGB -> BGR)
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

def draw_russian_text_box(img, texts, start_position=(10, 10),
                         text_color=(255, 255, 255),
                         bg_color=(0, 0, 0, 180),  # RGBA с прозрачностью
                         font_size=20,
                         padding=10):
    """
    Рисует блок текста с полупрозрачным фоном.

    Args:
        img: Изображение OpenCV
        texts: Список строк текста
        start_position: (x, y) начальной позиции
        text_color: Цвет текста (BGR)
        bg_color: Цвет фона (RGBA)
        font_size: Размер шрифта
        padding: Отступ внутри блока

    Returns:
        Изображение с текстовым блоком
    """
    # Загружаем шрифт для расчета размеров
    font = load_russian_font(font_size)

    # Создаем временное PIL изображение для расчета размеров
    temp_img = Image.new('RGB', (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)

    # Рассчитываем размеры текста
    text_width = 0
    text_height = 0
    line_heights = []

    for text in texts:
        try:
            bbox = temp_draw.textbbox((0, 0), text, font=font)
            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]
            text_width = max(text_width, width)
            line_heights.append(height)
        except:
            # Если не работает bbox, используем приблизительные значения
            text_width = max(text_width, len(text) * font_size // 2)
            line_heights.append(font_size)

    text_height = sum(line_heights) + (len(texts) - 1) * 5  # 5px между строками

    # Координаты блока
    x, y = start_position
    block_width = text_width + 2 * padding
    block_height = text_height + 2 * padding

    # Рисуем полупрозрачный фон
    overlay = img.copy()
    cv2.rectangle(overlay, (x, y), (x + block_width, y + block_height),
                 bg_color[:3], -1)  # Используем только RGB
    img = cv2.addWeighted(overlay, bg_color[3]/255, img, 1 - bg_color[3]/255, 0)

    # Рисуем текст построчно
    current_y = y + padding
    for i, text in enumerate(texts):
        img = put_russian_text(img, text, (x + padding, current_y),
                              text_color, font_size)
        current_y += line_heights[i] + 5

    return img

# Словарь переводов для системы отслеживания взгляда
TRANSLATIONS = {
    # Состояния внимания
    'HIGH_FOCUS': 'ВЫСОКАЯ КОНЦЕНТРАЦИЯ',
    'MEDIUM_FOCUS': 'СРЕДНЯЯ КОНЦЕНТРАЦИЯ',
    'LOW_FOCUS': 'НИЗКАЯ КОНЦЕНТРАЦИЯ',
    'UNKNOWN': 'НЕИЗВЕСТНО',

    # Направления взгляда
    'CENTER': 'ЦЕНТР',
    'LEFT': 'ВЛЕВО',
    'RIGHT': 'ВПРАВО',
    'UP': 'ВВЕРХ',
    'DOWN': 'ВНИЗ',
    'UP_LEFT': 'ВВЕРХ-ЛЕВО',
    'UP_RIGHT': 'ВВЕРХ-ВПРАВО',
    'DOWN_LEFT': 'ВНИЗ-ЛЕВО',
    'DOWN_RIGHT': 'ВНИЗ-ВПРАВО',
    'NO_FACE': 'ЛИЦО НЕ НАЙДЕНО',
    'LANDMARKS_ERROR': 'ОШИБКА ТОЧЕК',

    # Метки интерфейса
    'State': 'Состояние',
    'Stability': 'Стабильность',
    'Direction': 'Направление',
    'Face': 'Лицо',
    'Yes': 'Да',
    'No': 'Нет',
    'FPS': 'Кадры/сек'
}

def translate_key(key):
    """Перевод ключа на русский"""
    return TRANSLATIONS.get(key, key)

def get_russian_attention_state(state):
    """Получение русского перевода состояния внимания"""
    return TRANSLATIONS.get(state, state)

def get_russian_gaze_direction(direction):
    """Получение русского перевода направления взгляда"""
    return TRANSLATIONS.get(direction, direction)

def put_russian_text_corrected(img, text, position, color=(255, 255, 255), font_size=20):
    """Отрисовка с предустановленной коррекцией для красивого отображения"""
    x, y = position
    # Эмпирически подобранные коррекции для разных размеров шрифта
    y_correction = {
        14: 3,
        16: 4,
        18: 5,
        20: 6,
        24: 8,
        28: 10
    }.get(font_size, 5)

    return put_russian_text(img, text, (x, y + y_correction), color, font_size)
