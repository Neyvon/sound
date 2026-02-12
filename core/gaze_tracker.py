import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import time
import os
from typing import Dict, List, Optional, Tuple


class GazeTracker:
    def __init__(self, model_path: str = "models/face_landmarker.task"):
        """
        Инициализация трекера взгляда.

        Args:
            model_path: Путь к файлу модели face_landmarker.task
        """

        # Проверяем существование модели
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Модель не найдена: {model_path}\n"
                f"Запустите сначала: python models/download_models.py"
            )

        print(f"Загружаю модель из: {model_path}")

        # Инициализация FaceLandmarker с правильными параметрами
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=True,  # Теперь это булево значение
            output_facial_transformation_matrixes=True,  # Множественное число!
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.detector = vision.FaceLandmarker.create_from_options(options)

        # Константы для MediaPipe Face Mesh
        self._setup_landmark_indices()

        # Состояние трекера
        self.gaze_history: List[np.ndarray] = []
        self.stability_score: float = 1.0
        self.frame_count: int = 0
        self.start_time: float = time.time()
        self.last_landmarks = None

        print("Трекер взгляда инициализирован")

    def _setup_landmark_indices(self):
        """Настройка индексов landmarks для глаз и радужек"""
        # Индексы из MediaPipe Face Mesh (478 точек в новой версии!)
        # Проверим, какая версия у нас
        import mediapipe as mp
        print(f"MediaPipe version: {mp.__version__}")

        # Для версии 0.10.0+ с 478 точками
        self.LEFT_IRIS = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS = [473, 474, 475, 476, 477]
        self.LEFT_EYE_OUTLINE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_OUTLINE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        self.LEFT_EYE_INNER = [243, 244, 245, 246, 247, 248, 249]
        self.RIGHT_EYE_INNER = [463, 464, 465, 466, 467, 468, 469]

        # Ключевые точки для нормализации
        self.LEFT_EYE_LEFT_CORNER = 33  # Левый угол левого глаза
        self.LEFT_EYE_RIGHT_CORNER = 133  # Правый угол левого глаза
        self.RIGHT_EYE_LEFT_CORNER = 362  # Левый угол правого глаза
        self.RIGHT_EYE_RIGHT_CORNER = 263  # Правый угол правого глаза

    def calculate_gaze_metrics(self, landmarks, frame_shape: Tuple[int, int]) -> Dict:
        """Расчет метрик взгляда"""
        h, w = frame_shape[:2]

        # Сохраняем последние landmarks для отладки
        self.last_landmarks = landmarks

        # Получаем координаты в пикселях
        def get_coords(indices):
            coords = []
            for i in indices:
                if i < len(landmarks):
                    coords.append((landmarks[i].x * w, landmarks[i].y * h))
            return np.array(coords) if coords else np.array([])

        # Центры радужек
        left_iris_coords = get_coords(self.LEFT_IRIS)
        right_iris_coords = get_coords(self.RIGHT_IRIS)

        if len(left_iris_coords) == 0 or len(right_iris_coords) == 0:
            return None

        left_iris_center = np.mean(left_iris_coords, axis=0)
        right_iris_center = np.mean(right_iris_coords, axis=0)

        # Центры глаз (по внешнему контуру)
        left_eye_coords = get_coords(self.LEFT_EYE_OUTLINE)
        right_eye_coords = get_coords(self.RIGHT_EYE_OUTLINE)

        if len(left_eye_coords) == 0 or len(right_eye_coords) == 0:
            return None

        left_eye_center = np.mean(left_eye_coords, axis=0)
        right_eye_center = np.mean(right_eye_coords, axis=0)

        # Углы глаз для нормализации
        left_eye_left = (landmarks[self.LEFT_EYE_LEFT_CORNER].x * w,
                         landmarks[self.LEFT_EYE_LEFT_CORNER].y * h)
        left_eye_right = (landmarks[self.LEFT_EYE_RIGHT_CORNER].x * w,
                          landmarks[self.LEFT_EYE_RIGHT_CORNER].y * h)
        right_eye_left = (landmarks[self.RIGHT_EYE_LEFT_CORNER].x * w,
                          landmarks[self.RIGHT_EYE_LEFT_CORNER].y * h)
        right_eye_right = (landmarks[self.RIGHT_EYE_RIGHT_CORNER].x * w,
                           landmarks[self.RIGHT_EYE_RIGHT_CORNER].y * h)

        left_eye_width = np.linalg.norm(np.array(left_eye_right) - np.array(left_eye_left))
        right_eye_width = np.linalg.norm(np.array(right_eye_right) - np.array(right_eye_left))

        # Смещение радужки относительно центра глаза
        left_offset = left_iris_center - left_eye_center
        right_offset = right_iris_center - right_eye_center

        # Нормализация
        left_offset_norm = left_offset / (left_eye_width / 3) if left_eye_width > 0 else np.array([0, 0])
        right_offset_norm = right_offset / (right_eye_width / 3) if right_eye_width > 0 else np.array([0, 0])
        avg_offset = (left_offset_norm + right_offset_norm) / 2

        # Определение направления
        direction = self._get_gaze_direction(avg_offset)

        return {
            'left_iris': left_iris_center.astype(int),
            'right_iris': right_iris_center.astype(int),
            'left_eye_center': left_eye_center.astype(int),
            'right_eye_center': right_eye_center.astype(int),
            'left_eye_left': np.array(left_eye_left).astype(int),
            'left_eye_right': np.array(left_eye_right).astype(int),
            'right_eye_left': np.array(right_eye_left).astype(int),
            'right_eye_right': np.array(right_eye_right).astype(int),
            'direction': direction,
            'offset': avg_offset,
            'offsets_raw': {
                'left': left_offset,
                'right': right_offset
            },
            'eye_widths': {
                'left': left_eye_width,
                'right': right_eye_width
            }
        }

    def _get_gaze_direction(self, offset: np.ndarray) -> str:
        """Определение направления взгляда по смещению"""
        if offset is None or len(offset) < 2:
            return "UNKNOWN"

        x, y = offset

        # Пороговые значения (можно настраивать)
        if x < -0.3:
            horz = "LEFT"
        elif x > 0.3:
            horz = "RIGHT"
        else:
            horz = "CENTER"

        if y < -0.2:
            vert = "UP"
        elif y > 0.2:
            vert = "DOWN"
        else:
            vert = "CENTER"

        if horz == "CENTER" and vert == "CENTER":
            return "CENTER"
        elif horz == "CENTER":
            return vert
        elif vert == "CENTER":
            return horz
        else:
            return f"{vert}_{horz}"

    def update_stability(self, current_offset: np.ndarray, window_size: int = 30) -> float:
        """Обновление оценки стабильности взгляда"""
        self.gaze_history.append(current_offset)

        if len(self.gaze_history) > window_size:
            self.gaze_history.pop(0)

        if len(self.gaze_history) < 5:  # Минимум 5 кадров для оценки
            return 1.0

        # Вычисляем дисперсию
        history_array = np.array(self.gaze_history)
        variance = np.sum(np.var(history_array, axis=0))

        # Преобразуем в стабильность (0-1)
        # Эмпирическая формула - можно калибровать
        stability = np.exp(-variance / 50.0)  # 50 - параметр чувствительности

        return float(np.clip(stability, 0.0, 1.0))

    def get_attention_state(self, stability: float) -> str:
        """Определение состояния внимания по стабильности"""
        if stability > 0.7:
            return "HIGH_FOCUS"
        elif stability > 0.4:
            return "MEDIUM_FOCUS"
        else:
            return "LOW_FOCUS"

    def process(self, frame: np.ndarray) -> Dict:
        """
        Основной метод обработки кадра.

        Returns:
            Словарь с результатами анализа
        """
        self.frame_count += 1

        # Конвертация цвета
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Детекция
        result = self.detector.detect(mp_image)

        # Базовый результат
        output = {
            'timestamp': time.time(),
            'frame_number': self.frame_count,
            'face_detected': False,
            'gaze_direction': 'NO_FACE',
            'stability': self.stability_score,
            'attention_state': 'UNKNOWN',
            'fps': self.frame_count / max(0.001, (time.time() - self.start_time))
        }

        # Если лицо обнаружено
        if result.face_landmarks and len(result.face_landmarks) > 0:
            landmarks = result.face_landmarks[0]

            # Получаем метрики взгляда
            gaze_info = self.calculate_gaze_metrics(landmarks, frame.shape)

            if gaze_info:
                # Обновляем стабильность (объединяем смещения с обоих глаз)
                current_data = np.concatenate([
                    gaze_info['offsets_raw']['left'],
                    gaze_info['offsets_raw']['right']
                ])

                self.stability_score = self.update_stability(current_data)
                attention_state = self.get_attention_state(self.stability_score)

                # Обновляем результат
                output.update({
                    'face_detected': True,
                    'gaze_direction': gaze_info['direction'],
                    'stability': self.stability_score,
                    'attention_state': attention_state,
                    'gaze_info': gaze_info,
                    'landmarks_count': len(landmarks)
                })
            else:
                output.update({
                    'face_detected': True,
                    'gaze_direction': 'LANDMARKS_ERROR',
                    'attention_state': 'UNKNOWN'
                })

        return output

    def reset(self):
        """Сброс состояния трекера"""
        self.gaze_history.clear()
        self.stability_score = 1.0
        self.frame_count = 0
        self.start_time = time.time()
        print("Состояние трекера сброшено")

    def close(self):
        """Освобождение ресурсов"""
        if hasattr(self, 'detector'):
            self.detector.close()
            print("Ресурсы трекера освобождены")

    def get_debug_info(self) -> Dict:
        """Получение отладочной информации"""
        return {
            'gaze_history_length': len(self.gaze_history),
            'frame_count': self.frame_count,
            'runtime': time.time() - self.start_time,
            'avg_fps': self.frame_count / max(0.001, (time.time() - self.start_time))
        }
