# core/fixed_pose_tracker.py
"""
Исправленный трекер позы с правильными расчетами
"""

import cv2
import numpy as np
from typing import Dict, Optional, Tuple
import time
import os


class FixedPoseTracker:
    def __init__(self):
        self.pose_available = True
        self.detector = None

        print("Инициализация FixedPoseTracker...")
        self._initialize()

        # Для плавности
        self.head_history = []
        self.shoulder_history = []
        self.max_history = 10

    def _initialize(self):
        """Инициализация детектора позы"""
        try:
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision

            model_path = "models/pose_landmarker.task"

            if not os.path.exists(model_path):
                print(f"Модель не найдена: {model_path}")
                return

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
            print("✓ FixedPoseTracker инициализирован")

        except Exception as e:
            print(f"Ошибка инициализации: {e}")
            self.detector = None

    def process_frame(self, frame: np.ndarray) -> Dict:
        """Обработка кадра с правильными расчетами"""
        if not self.detector:
            return self._get_fallback_data()

        try:
            import mediapipe as mp
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            result = self.detector.detect(mp_image)

            if not result.pose_landmarks or len(result.pose_landmarks) == 0:
                return self._get_fallback_data()

            landmarks = result.pose_landmarks[0]
            landmarks_list = [(lm.x, lm.y, lm.z) for lm in landmarks]

            if len(landmarks_list) < 13:
                return self._get_fallback_data()

            # Ключевые индексы
            LEFT_EYE = 2
            RIGHT_EYE = 5
            LEFT_SHOULDER = 11
            RIGHT_SHOULDER = 12
            NOSE = 0

            # Получаем точки
            left_eye = landmarks_list[LEFT_EYE]
            right_eye = landmarks_list[RIGHT_EYE]
            left_shoulder = landmarks_list[LEFT_SHOULDER]
            right_shoulder = landmarks_list[RIGHT_SHOULDER]
            nose = landmarks_list[NOSE]

            # 1. Расчет угла головы (по глазам) - ПРАВИЛЬНЫЙ РАСЧЕТ
            # Разница координат глаз
            eye_dx = right_eye[0] - left_eye[0]
            eye_dy = right_eye[1] - left_eye[1]

            # Предотвращаем деление на ноль
            if abs(eye_dx) < 0.0001:
                eye_dx = 0.0001

            # Угол в градусах (-90 до 90)
            head_angle_rad = np.arctan(eye_dy / eye_dx)
            head_angle = abs(np.degrees(head_angle_rad))

            # 2. Расчет угла плеч
            shoulder_dx = right_shoulder[0] - left_shoulder[0]
            shoulder_dy = right_shoulder[1] - left_shoulder[1]

            if abs(shoulder_dx) < 0.0001:
                shoulder_dx = 0.0001

            shoulder_angle_rad = np.arctan(shoulder_dy / shoulder_dx)
            shoulder_angle = abs(np.degrees(shoulder_angle_rad))

            # 3. Стабильность на основе носа и плеч
            key_points = np.array([
                [nose[0], nose[1]],
                [left_shoulder[0], left_shoulder[1]],
                [right_shoulder[0], right_shoulder[1]]
            ])

            # Дисперсия точек
            if len(self.head_history) > 0:
                variance = np.mean([
                    np.var([p[0] for p in self.head_history]),
                    np.var([p[1] for p in self.head_history])
                ])
                body_stability = np.exp(-variance * 50)
            else:
                body_stability = 0.7

            # Обновляем историю
            self.head_history.append([nose[0], nose[1]])
            if len(self.head_history) > self.max_history:
                self.head_history.pop(0)

            # 4. Преобразуем углы в оценки (0-1)
            # Нормальные углы: 0-10 градусов = хорошая осанка
            head_score = 1.0 - min(1.0, head_angle / 20.0)  # 20° = 0, 0° = 1
            shoulder_score = 1.0 - min(1.0, shoulder_angle / 15.0)  # 15° = 0, 0° = 1

            # Применяем плавность
            head_score = max(0.3, min(0.95, head_score))
            shoulder_score = max(0.3, min(0.95, shoulder_score))
            body_stability = max(0.3, min(0.95, body_stability))

            # Отладка
            print(f"\rPOSE: head={head_angle:.1f}°({head_score:.2f}) "
                  f"shoulder={shoulder_angle:.1f}°({shoulder_score:.2f}) "
                  f"stability={body_stability:.2f}", end="")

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

        except Exception as e:
            print(f"\rОшибка обработки: {e}", end="")
            return self._get_fallback_data()

    def _get_fallback_data(self):
        """Данные по умолчанию когда трекинг не работает"""
        # Легкие колебания для реалистичности
        t = time.time()
        sin_val = np.sin(t * 0.3) * 0.05

        return {
            'head_angle': 5.0 + sin_val * 5,
            'shoulder_alignment': 3.0 + sin_val * 3,
            'body_stability': 0.7 + sin_val * 0.1,
            'head_score': 0.8 + sin_val * 0.1,
            'shoulder_score': 0.85 + sin_val * 0.05,
            'pose_detected': False,
            'is_simulated': True,
            'landmarks_list': []
        }

    def draw_pose_landmarks(self, frame: np.ndarray, pose_results: Dict) -> np.ndarray:
        """Отрисовка позы"""
        if not pose_results or not pose_results.get('pose_detected', False):
            return frame

        h, w = frame.shape[:2]

        if pose_results.get('is_simulated', True):
            # Симуляция
            cv2.putText(frame, "POSE: FALLBACK", (w - 180, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 2)
        else:
            # Реальный трекинг
            cv2.putText(frame, "POSE: REAL", (w - 120, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # Отрисовка ключевых точек если есть
            landmarks_list = pose_results.get('landmarks_list', [])
            if landmarks_list and len(landmarks_list) > 12:
                # Нос
                nose = landmarks_list[0]
                nose_x, nose_y = int(nose[0] * w), int(nose[1] * h)
                cv2.circle(frame, (nose_x, nose_y), 6, (0, 0, 255), -1)

                # Плечи
                left_shoulder = landmarks_list[11]
                right_shoulder = landmarks_list[12]
                ls_x, ls_y = int(left_shoulder[0] * w), int(left_shoulder[1] * h)
                rs_x, rs_y = int(right_shoulder[0] * w), int(right_shoulder[1] * h)

                cv2.circle(frame, (ls_x, ls_y), 5, (255, 0, 0), -1)
                cv2.circle(frame, (rs_x, rs_y), 5, (255, 0, 0), -1)
                cv2.line(frame, (ls_x, ls_y), (rs_x, rs_y), (255, 200, 0), 2)

        return frame

    def close(self):
        """Освобождение ресурсов"""
        if hasattr(self, 'detector') and self.detector:
            self.detector.close()
            print("Ресурсы FixedPoseTracker освобождены")