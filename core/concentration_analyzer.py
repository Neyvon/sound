"""
Анализатор концентрации на основе комплексных данных
"""

import numpy as np
from typing import Dict, Optional


class ConcentrationAnalyzer:
    def __init__(self, warning_threshold: float = 0.7):
        """
        Инициализация анализатора концентрации

        Args:
            warning_threshold: Порог для предупреждения о низкой концентрации
        """
        self.warning_threshold = warning_threshold

        # Веса компонентов концентрации
        self.weights = {
            'gaze': 0.4,  # Взгляд - 40%
            'head_stability': 0.25,  # Голова - 25%
            'shoulder_alignment': 0.2,  # Плечи - 20%
            'body_movement': 0.15  # Тело - 15%
        }

        # История концентрации для анализа трендов
        self.concentration_history = []
        self.max_history = 50

        # Флаг отладки
        self.debug = True

    def analyze_comprehensive(self,
                              gaze_results: Optional[Dict] = None,
                              pose_results: Optional[Dict] = None) -> Dict:
        """
        Комплексный анализ концентрации на основе всех доступных данных
        """
        # ОТЛАДКА
        if self.debug and pose_results is not None:
            print(f"\nANALYZER DEBUG: pose_results keys = {list(pose_results.keys())}")
            if 'pose_detected' in pose_results:
                print(f"ANALYZER DEBUG: pose_detected = {pose_results['pose_detected']}")

        # Базовые значения если данные отсутствуют
        gaze_stability = gaze_results.get('stability', 0.5) if gaze_results else 0.5
        face_detected = gaze_results.get('face_detected', False) if gaze_results else False

        # ПОЛУЧАЕМ МЕТРИКИ ПОЗЫ - ИСПРАВЛЕННАЯ ЛОГИКА
        if pose_results is not None and pose_results.get('pose_detected', False):
            # Есть реальные данные позы
            head_score = pose_results.get('head_score', 0.5)
            shoulder_score = pose_results.get('shoulder_score', 0.5)
            body_stability = pose_results.get('body_stability', 0.5)
            pose_detected = True

            if self.debug:
                print(f"ANALYZER: Using REAL pose data - head: {head_score:.2f}, shoulders: {shoulder_score:.2f}")
        else:
            # Нет данных позы или они недостоверны
            # Используем базовые значения, но ниже чем 0.5 чтобы было заметно
            head_score = 0.3
            shoulder_score = 0.3
            body_stability = 0.3
            pose_detected = False

            if self.debug and pose_results is not None:
                print(f"ANALYZER: No reliable pose data. pose_detected={pose_results.get('pose_detected', False)}")

        # КОМПЛЕКСНАЯ ФОРМУЛА КОНЦЕНТРАЦИИ
        comprehensive_score = (
                gaze_stability * self.weights['gaze'] +
                head_score * self.weights['head_stability'] +
                shoulder_score * self.weights['shoulder_alignment'] +
                body_stability * self.weights['body_movement']
        )

        # Корректировка если не все данные доступны
        if not face_detected and not pose_detected:
            comprehensive_score = 0.3  # Низкое значение при отсутствии данных
            if self.debug:
                print(f"ANALYZER: No face or pose - score=0.3")
        elif not face_detected or not pose_detected:
            comprehensive_score *= 0.8  # Штраф за отсутствие части данных
            if self.debug:
                print(f"ANALYZER: Missing some data - score reduced by 20%")

        # Определение уровня концентрации
        attention_state = self._determine_attention_state(comprehensive_score)

        # Обновление истории
        self._update_history(comprehensive_score)

        # Анализ тренда
        trend = self._analyze_trend()

        return {
            'comprehensive_score': comprehensive_score,
            'attention_state': attention_state,
            'gaze_score': gaze_stability,
            'head_score': head_score,
            'shoulder_score': shoulder_score,
            'body_stability': body_stability,
            'pose_score': (head_score + shoulder_score + body_stability) / 3 if pose_detected else 0.3,
            'components': {
                'gaze': gaze_stability,
                'head_stability': head_score,
                'shoulder_alignment': shoulder_score,
                'body_movement': body_stability
            },
            'face_detected': face_detected,
            'pose_detected': pose_detected,
            'trend': trend,
            'is_low_concentration': comprehensive_score < self.warning_threshold,
            'head_angle': pose_results.get('head_angle', 0) if pose_results else 0,
            'shoulder_alignment': pose_results.get('shoulder_alignment', 0) if pose_results else 0
        }

    def _determine_attention_state(self, score: float) -> str:
        """Определение состояния внимания на основе оценки"""
        if score > 0.7:
            return 'HIGH_FOCUS'
        elif score > 0.4:
            return 'MEDIUM_FOCUS'
        else:
            return 'LOW_FOCUS'

    def _update_history(self, score: float) -> None:
        """Обновление истории концентрации"""
        self.concentration_history.append(score)
        if len(self.concentration_history) > self.max_history:
            self.concentration_history.pop(0)

    def _analyze_trend(self) -> str:
        """Анализ тренда концентрации"""
        if len(self.concentration_history) < 10:
            return 'STABLE'

        recent_scores = self.concentration_history[-10:]
        if len(recent_scores) < 2:
            return 'STABLE'

        # Простая линейная регрессия для определения тренда
        x = np.arange(len(recent_scores))
        y = np.array(recent_scores)

        # Коэффициент наклона
        slope = np.polyfit(x, y, 1)[0]

        if slope > 0.01:
            return 'IMPROVING'
        elif slope < -0.01:
            return 'DECLINING'
        else:
            return 'STABLE'

    def get_concentration_stats(self) -> Dict:
        """Получение статистики концентрации"""
        if not self.concentration_history:
            return {
                'avg': 0.5,
                'min': 0.0,
                'max': 1.0,
                'std': 0.0,
                'samples': 0
            }

        history_array = np.array(self.concentration_history)
        return {
            'avg': float(np.mean(history_array)),
            'min': float(np.min(history_array)),
            'max': float(np.max(history_array)),
            'std': float(np.std(history_array)),
            'samples': len(self.concentration_history)
        }

    def reset_history(self) -> None:
        """Сброс истории концентрации"""
        self.concentration_history = []
        print("✓ История концентрации сброшена")