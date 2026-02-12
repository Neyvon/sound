"""
Трекер позы тела для MediaPipe 0.10.32+
"""

import cv2
import numpy as np
from typing import Dict, Optional, Tuple
import time


class PoseTracker:
    def __init__(self):
        self.pose_available = False
        self.detector = None

        print("Инициализация PoseTracker для MediaPipe 0.10.32...")
        self._initialize_pose_tracker()

    def _initialize_pose_tracker(self):
        """Инициализация MediaPipe Pose для версий 0.10.32"""
        try:
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision

            print(f"MediaPipe version: {mp.__version__}")

            # Загружаем модель позы
            model_path = "models/pose_landmarker.task"

            # Скачиваем модель если её нет
            if not self._download_pose_model(model_path):
                print("⚠ Не удалось загрузить модель позы. Использую заглушку.")
                self.pose_available = True  # Все равно True, чтобы не ломать интерфейс
                self.detector = None
                return

            # Создаем PoseLandmarker с новым API
            base_options = python.BaseOptions(model_asset_path=model_path)
            options = vision.PoseLandmarkerOptions(
                base_options=base_options,
                output_segmentation_masks=False,
                num_poses=1,
                min_pose_detection_confidence=0.5,
                min_pose_presence_confidence=0.5,
                min_tracking_confidence=0.5
            )

            self.detector = vision.PoseLandmarker.create_from_options(options)
            self.pose_available = True
            print("✓ PoseTracker инициализирован (новый API 0.10.32)")

        except ImportError as e:
            print(f"✗ MediaPipe import error: {e}")
            self.pose_available = True  # Все равно True для совместимости
        except Exception as e:
            print(f"✗ PoseTracker init error: {e}")
            self.pose_available = True  # Все равно True для совместимости

    def _download_pose_model(self, model_path: str) -> bool:
        """Скачивает модель Pose Landmarker если её нет"""
        import os
        import urllib.request

        if os.path.exists(model_path):
            print(f"✓ Модель позы уже существует: {model_path}")
            return True

        print(f"Скачиваю модель позы...")
        os.makedirs(os.path.dirname(model_path), exist_ok=True)

        # Используем легкую модель
        model_url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"

        try:
            urllib.request.urlretrieve(model_url, model_path)
            print(f"✓ Модель позы скачана: {model_path}")
            return True
        except Exception as e:
            print(f"✗ Ошибка скачивания модели: {e}")
            print("⚠ Будет использоваться симуляция позы")
            return False

    def process_frame(self, frame: np.ndarray) -> Optional[Dict]:
        """Обработка кадра для анализа позы"""
        if not self.pose_available:
            return None

        # Если детектор не загрузился, возвращаем симуляцию
        if self.detector is None:
            return self._get_simulated_pose(frame)

        try:
            # Конвертируем для нового API
            import mediapipe as mp
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            # Детекция
            result = self.detector.detect(mp_image)

            if not result.pose_landmarks or len(result.pose_landmarks) == 0:
                # Не обнаружена поза, возвращаем симуляцию
                return self._get_simulated_pose(frame)

            landmarks = result.pose_landmarks[0]

            # Преобразуем landmarks в список координат
            landmarks_list = [(lm.x, lm.y, lm.z) for lm in landmarks]

            # Расчет реальных метрик
            return self._calculate_real_metrics(landmarks_list, frame.shape)

        except Exception as e:
            print(f"Ошибка в process_frame: {e}")
            # Возвращаем симуляцию при ошибке
            return self._get_simulated_pose(frame)

    def _get_simulated_pose(self, frame: np.ndarray) -> Dict:
        """Возвращает симулированные данные позы (когда настоящий трекинг не работает)"""
        h, w = frame.shape[:2]

        # Симулируем небольшие движения для реалистичности
        current_time = time.time()
        sin_val = np.sin(current_time * 0.5) * 0.1  # Медленные колебания

        return {
            'head_angle': 5.0 + sin_val * 10,  # 5° ± колебания
            'shoulder_alignment': 3.0 + sin_val * 5,
            'body_stability': 0.7 + sin_val * 0.2,
            'head_score': 0.85 + sin_val * 0.1,
            'shoulder_score': 0.9 + sin_val * 0.05,
            'pose_detected': False,  # Важно: false для симуляции
            'is_simulated': True,
            'landmarks_list': []
        }

    def _calculate_real_metrics(self, landmarks_list: list, frame_shape: Tuple[int, int]) -> Dict:
        """Расчет реальных метрик на основе landmarks"""
        h, w = frame_shape[:2]

        # Индексы для MediaPipe Pose
        NOSE = 0
        LEFT_EYE = 2
        RIGHT_EYE = 5
        LEFT_EYE_INNER = 1
        RIGHT_EYE_INNER = 4
        LEFT_SHOULDER = 11
        RIGHT_SHOULDER = 12

        # Проверяем что есть достаточно точек
        if len(landmarks_list) < 13:
            return self._get_simulated_pose(np.zeros((h, w, 3), dtype=np.uint8))

        # 1. Расчет угла головы (по глазам)
        left_eye = landmarks_list[LEFT_EYE]
        right_eye = landmarks_list[RIGHT_EYE]

        eye_vector = np.array([
            (right_eye[0] - left_eye[0]) * w,
            (right_eye[1] - left_eye[1]) * h
        ])
        head_angle = abs(np.degrees(np.arctan2(eye_vector[1], eye_vector[0])))

        # 2. Расчет выравнивания плеч
        left_shoulder = landmarks_list[LEFT_SHOULDER]
        right_shoulder = landmarks_list[RIGHT_SHOULDER]

        shoulder_vector = np.array([
            (right_shoulder[0] - left_shoulder[0]) * w,
            (right_shoulder[1] - left_shoulder[1]) * h
        ])
        shoulder_angle = abs(np.degrees(np.arctan2(shoulder_vector[1], shoulder_vector[0])))

        # 3. Расчет стабильности тела (упрощенно)
        # Используем нос и плечи для оценки стабильности
        key_points = [
            landmarks_list[NOSE][:2],  # только x, y
            landmarks_list[LEFT_SHOULDER][:2],
            landmarks_list[RIGHT_SHOULDER][:2]
        ]

        body_stability = self._calculate_stability(key_points)

        # 4. Нормализация в оценки 0-1
        head_score = max(0.0, 1.0 - (head_angle / 45.0))
        shoulder_score = max(0.0, 1.0 - (shoulder_angle / 30.0))

        return {
            'head_angle': head_angle,
            'shoulder_alignment': shoulder_angle,
            'body_stability': body_stability,
            'head_score': head_score,
            'shoulder_score': shoulder_score,
            'pose_detected': True,
            'is_simulated': False,
            'landmarks_list': landmarks_list
        }

    def _calculate_stability(self, points: list) -> float:
        """Упрощенный расчет стабильности"""
        if len(points) < 2:
            return 0.8

        # Преобразуем в numpy array
        points_array = np.array(points)

        # Простая оценка: если точки близко друг к другу - стабильно
        center = np.mean(points_array, axis=0)
        distances = np.linalg.norm(points_array - center, axis=1)
        avg_distance = np.mean(distances)

        # Преобразуем в оценку 0-1
        stability = np.exp(-avg_distance * 10)
        return float(np.clip(stability, 0.3, 1.0))

    def draw_pose_landmarks(self, frame: np.ndarray, pose_results: Dict) -> np.ndarray:
        """Отрисовка позы на кадре"""
        if not self.pose_available or not pose_results:
            return frame

        # Если это симуляция, просто показываем статус
        if pose_results.get('is_simulated', True):
            h, w = frame.shape[:2]
            cv2.putText(frame, "POSE: SIMULATION", (w - 200, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            return frame

        # Рисуем реальные landmarks если они есть
        landmarks_list = pose_results.get('landmarks_list', [])
        if not landmarks_list:
            return frame

        h, w = frame.shape[:2]

        # Рисуем ключевые точки
        for i, landmark in enumerate(landmarks_list[:15]):  # Первые 15 точек
            x = int(landmark[0] * w)
            y = int(landmark[1] * h)

            # Разные цвета для разных частей тела
            if i == 0:  # Нос
                color = (0, 0, 255)  # Красный
                size = 6
            elif i in [1, 2, 3, 4, 5, 6]:  # Глаза
                color = (0, 255, 255)  # Желтый
                size = 4
            elif i in [11, 12]:  # Плечи
                color = (255, 0, 0)  # Синий
                size = 5
            else:  # Остальное
                color = (0, 255, 0)  # Зеленый
                size = 3

            cv2.circle(frame, (x, y), size, color, -1)

        # Рисуем линию между плечами
        if len(landmarks_list) > 12:
            ls = landmarks_list[11]
            rs = landmarks_list[12]
            ls_x, ls_y = int(ls[0] * w), int(ls[1] * h)
            rs_x, rs_y = int(rs[0] * w), int(rs[1] * h)
            cv2.line(frame, (ls_x, ls_y), (rs_x, rs_y), (255, 200, 0), 2)

        return frame

    def close(self):
        """Освобождение ресурсов"""
        if hasattr(self, 'detector') and self.detector:
            self.detector.close()
            print("✓ Ресурсы PoseTracker освобождены")