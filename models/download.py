"""
Скрипт для загрузки необходимых моделей MediaPipe.
Запустить один раз перед использованием трекера.
"""

import urllib.request
import os
import sys


def download_file(url, filename):
    """Скачивает файл по URL с прогресс-баром"""
    print(f"Скачиваю {filename}...")

    def progress(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size)
        sys.stdout.write(f"\rПрогресс: {percent}%")
        sys.stdout.flush()

    try:
        urllib.request.urlretrieve(url, filename, progress)
        print(f"\n✓ {filename} успешно скачан!")
        return True
    except Exception as e:
        print(f"\n✗ Ошибка при скачивании {filename}: {e}")
        return False


def check_and_download_models(models_dir="models"):
    """Проверяет и скачивает необходимые модели"""

    # Создаем папку для моделей если ее нет
    os.makedirs(models_dir, exist_ok=True)

    # Список моделей для скачивания
    models = [
        {
            "name": "face_landmarker.task",
            "url": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
            "size_mb": 9.3  # Примерный размер
        }
    ]

    print("=" * 50)
    print("Проверка моделей для Meta Focus Gaze Tracker")
    print("=" * 50)

    downloaded = 0
    for model in models:
        model_path = os.path.join(models_dir, model["name"])

        if os.path.exists(model_path):
            file_size = os.path.getsize(model_path) / (1024 * 1024)  # в MB
            if file_size > model["size_mb"] * 0.9:  # Проверяем, что файл не битый
                print(f"✓ {model['name']} уже загружен ({file_size:.1f} MB)")
                continue

        # Скачиваем модель
        if download_file(model["url"], model_path):
            downloaded += 1

    print("=" * 50)
    if downloaded > 0:
        print(f"Загружено {downloaded} новых моделей.")
    else:
        print("Все модели уже загружены.")
    print("=" * 50)

    # Проверяем наличие OpenCV
    try:
        import cv2
        print(f"✓ OpenCV версия: {cv2.__version__}")
    except ImportError:
        print("✗ OpenCV не установлен. Установите: pip install opencv-python")

    # Проверяем наличие MediaPipe
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe версия: {mp.__version__}")
    except ImportError:
        print("✗ MediaPipe не установлен. Установите: pip install mediapipe")


if __name__ == "__main__":
    # Можно указать свою папку для моделей
    import argparse

    parser = argparse.ArgumentParser(description='Загрузка моделей для трекера взгляда')
    parser.add_argument('--models-dir', default='models', help='Папка для сохранения моделей')
    args = parser.parse_args()

    check_and_download_models(args.models_dir)