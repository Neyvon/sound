"""
Загрузка всех необходимых моделей для Meta Focus
"""
import os
import urllib.request

MODELS = {
    "face_landmarker.task": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
    "pose_landmarker.task": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
}


def download_model(url, path):
    print(f"Скачиваю {os.path.basename(path)}...")
    try:
        urllib.request.urlretrieve(url, path)
        print(f"✓ Успешно: {path}")
        return True
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        return False


if __name__ == "__main__":
    os.makedirs("models", exist_ok=True)

    for filename, url in MODELS.items():
        path = os.path.join("models", filename)
        if not os.path.exists(path):
            download_model(url, path)
        else:
            print(f"✓ {filename} уже существует")

    print("\nВсе модели готовы!")