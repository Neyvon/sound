"""
Модуль упражнения "Фокус-сессия" (Упражнение 3)
С РАБОЧИМ СКРИМЕРОМ - БЕЗ УСЛОВИЙ-ЗАГЛУШЕК
"""

import time
import numpy as np
from typing import Dict, Optional
from enum import Enum

# Импортируем звук
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.sound import play_scare_sound, play_fixation_sound, play_recovery_success_sound

class ExerciseState(Enum):
    WAITING_FIXATION = "waiting_fixation"
    FOCUS_WORK = "focus_work"
    DISTRACTED = "distracted"
    RECOVERY = "recovery"
    RECOVERY_SUCCESS = "recovery_success"
    COMPLETED = "completed"

class FocusExercise:
    def __init__(self):
        self.state = ExerciseState.WAITING_FIXATION
        self.state_start_time = time.time()

        self.reference_pose = None
        self.reference_gaze = None
        self.reference_time = None

        # Параметры
        self.fixation_duration = 3.0
        self.recovery_duration = 12.0
        self.distraction_threshold = 0.45  # Порог скримера
        self.recovery_similarity_threshold = 0.8

        # Статистика
        self.session_stats = {
            'distractions': 0,
            'successful_recoveries': 0,
            'failed_recoveries': 0,
            'total_recovery_time': 0,
            'last_distraction_time': None
        }

        # Флаг для анти-спама ВНУТРИ одного отвлечения
        self.scare_played_for_current_distraction = False

        print("🔧 FocusExercise инициализирован")
        print(f"   Скример при концентрации < {self.distraction_threshold}")

    def reset(self):
        """Сброс упражнения"""
        self.state = ExerciseState.WAITING_FIXATION
        self.state_start_time = time.time()
        self.reference_pose = None
        self.reference_gaze = None
        self.reference_time = None
        self.scare_played_for_current_distraction = False
        print("\n🔄 Упражнение сброшено. Жду фиксацию позы...")

    def capture_reference(self, pose_results: Optional[Dict], gaze_results: Optional[Dict]) -> bool:
        """Фиксация эталонной позы"""
        has_pose = pose_results and pose_results.get('pose_detected', False) and not pose_results.get('is_simulated', True)
        has_gaze = gaze_results and gaze_results.get('face_detected', False)

        if not has_pose and not has_gaze:
            return False

        self.reference_pose = {
            'head_angle': pose_results.get('head_angle', 0) if has_pose else 0,
            'shoulder_alignment': pose_results.get('shoulder_alignment', 0) if has_pose else 0,
            'body_stability': pose_results.get('body_stability', 0.7) if has_pose else 0.7,
            'landmarks': pose_results.get('landmarks_list', []) if has_pose else []
        }

        self.reference_time = time.time()
        play_fixation_sound()

        print("\n🎯 ЭТАЛОН ЗАФИКСИРОВАН!")
        return True

    def calculate_pose_similarity(self, current_pose: Optional[Dict]) -> float:
        """Сравнение с эталоном"""
        if not current_pose or not self.reference_pose or not current_pose.get('pose_detected', False):
            return 0.0

        head_diff = abs(current_pose.get('head_angle', 0) - self.reference_pose['head_angle'])
        shoulder_diff = abs(current_pose.get('shoulder_alignment', 0) - self.reference_pose['shoulder_alignment'])

        head_similarity = max(0, 1.0 - (head_diff / 20.0))
        shoulder_similarity = max(0, 1.0 - (shoulder_diff / 15.0))

        return min(1.0, head_similarity * 0.6 + shoulder_similarity * 0.4)

    def update(self,
               concentration_results: Dict,
               pose_results: Optional[Dict],
               gaze_results: Optional[Dict],
               timer_running: bool) -> Dict:
        """
        ОСНОВНОЙ ЦИКЛ - ЗДЕСЬ ВСЕ РАБОТАЕТ!
        """
        current_time = time.time()
        elapsed_in_state = current_time - self.state_start_time
        score = concentration_results.get('comprehensive_score', 0.5)

        # ========== МАШИНА СОСТОЯНИЙ ==========

        # 1. ФИКСАЦИЯ ПОЗЫ
        if self.state == ExerciseState.WAITING_FIXATION:
            if self.reference_pose is None:
                self.capture_reference(pose_results, gaze_results)

            if self.reference_time and (current_time - self.reference_time) >= self.fixation_duration:
                self.state = ExerciseState.FOCUS_WORK
                self.state_start_time = current_time
                self.scare_played_for_current_distraction = False
                print("\n▶ ФОКУС-СЕССИЯ НАЧАТА!")

        # 2. РАБОЧАЯ ФАЗА - ЗДЕСЬ СКРИМЕР!
        elif self.state == ExerciseState.FOCUS_WORK:
            # ПРОВЕРКА НА СКРИМЕР - КАЖДЫЙ КАДР!
            if (score < self.distraction_threshold and timer_running):

                # Скример играем ТОЛЬКО если еще не играли в ЭТО отвлечение
                if not self.scare_played_for_current_distraction:
                    print(f"\n🔴🔴🔴 СКРИМЕР! Концентрация: {score:.2f} < {self.distraction_threshold}")
                    play_scare_sound(force=True)  # force=True для теста

                    self.session_stats['distractions'] += 1
                    self.session_stats['last_distraction_time'] = current_time
                    self.scare_played_for_current_distraction = True

                # Переход в состояние отвлечения
                self.state = ExerciseState.DISTRACTED
                self.state_start_time = current_time

        # 3. ОТВЛЕЧЕНИЕ - сразу в восстановление
        elif self.state == ExerciseState.DISTRACTED:
            self.state = ExerciseState.RECOVERY
            self.state_start_time = current_time
            print(f"\n🧘 ВОССТАНОВЛЕНИЕ! Замрите на {self.recovery_duration} сек")

        # 4. ФАЗА ВОССТАНОВЛЕНИЯ
        elif self.state == ExerciseState.RECOVERY:
            similarity = self.calculate_pose_similarity(pose_results)

            # Успешное восстановление
            if similarity >= self.recovery_similarity_threshold and elapsed_in_state >= 3.0:
                self.state = ExerciseState.RECOVERY_SUCCESS
                self.state_start_time = current_time
                self.session_stats['successful_recoveries'] += 1
                self.session_stats['total_recovery_time'] += elapsed_in_state
                play_recovery_success_sound()
                print(f"\n✨ ВОССТАНОВЛЕНО! Схожесть: {similarity:.2f}")

            # Время вышло
            elif elapsed_in_state >= self.recovery_duration:
                self.state = ExerciseState.FOCUS_WORK
                self.state_start_time = current_time
                self.scare_played_for_current_distraction = False  # СБРАСЫВАЕМ ФЛАГ!
                self.session_stats['failed_recoveries'] += 1
                print(f"\n⚠ Время вышло, продолжаем работу")

        # 5. УСПЕШНОЕ ВОССТАНОВЛЕНИЕ - возврат к работе
        elif self.state == ExerciseState.RECOVERY_SUCCESS:
            if elapsed_in_state >= 2.0:
                self.state = ExerciseState.FOCUS_WORK
                self.state_start_time = current_time
                self.scare_played_for_current_distraction = False  # СБРАСЫВАЕМ ФЛАГ!
                print("\n▶ ПРОДОЛЖАЕМ РАБОТУ")

        # ===== ФОРМИРУЕМ ОТВЕТ ДЛЯ ИНТЕРФЕЙСА =====
        recovery_progress = 0.0
        recovery_time_left = 0

        if self.state == ExerciseState.RECOVERY:
            recovery_progress = min(1.0, elapsed_in_state / self.recovery_duration)
            recovery_time_left = max(0, self.recovery_duration - elapsed_in_state)

        similarity_to_reference = self.calculate_pose_similarity(pose_results)

        # ВАЖНО: показываем триггер скримера для отладки
        scare_triggered = (self.state == ExerciseState.FOCUS_WORK and
                          score < self.distraction_threshold and
                          timer_running)

        return {
            'state': self.state.value,
            'state_display': self._get_state_display(),
            'hint': self._get_hint_text(),
            'recovery_progress': recovery_progress,
            'recovery_time_left': recovery_time_left,
            'similarity_to_reference': similarity_to_reference,
            'fixation_active': self.reference_time is not None and self.state == ExerciseState.WAITING_FIXATION,
            'fixation_progress': min(1.0, (current_time - self.reference_time) / self.fixation_duration) if self.reference_time else 0,
            'stats': self.session_stats,
            'scare_triggered': scare_triggered,  # Для визуализации
            'scare_played': self.scare_played_for_current_distraction,
            'current_score': score  # Для отладки
        }

    def _get_state_display(self) -> str:
        states = {
            ExerciseState.WAITING_FIXATION: "ФИКСАЦИЯ ПОЗЫ",
            ExerciseState.FOCUS_WORK: "ФОКУС-СЕССИЯ",
            ExerciseState.DISTRACTED: "ОТВЛЕЧЕНИЕ!",
            ExerciseState.RECOVERY: "ВОССТАНОВЛЕНИЕ",
            ExerciseState.RECOVERY_SUCCESS: "ОТЛИЧНО!",
            ExerciseState.COMPLETED: "ЗАВЕРШЕНО"
        }
        return states.get(self.state, self.state.value)

    def _get_hint_text(self) -> str:
        if self.state == ExerciseState.WAITING_FIXATION:
            if self.reference_time is None:
                return "Встаньте прямо, смотрите в центр экрана"
            else:
                remaining = self.fixation_duration - (time.time() - self.reference_time)
                return f"Держите позу... {remaining:.0f} сек"

        elif self.state == ExerciseState.FOCUS_WORK:
            return "Работайте. При отвлечении - ГРОМКИЙ СКРИМЕР!"

        elif self.state == ExerciseState.DISTRACTED:
            return "Отвлеклись! Скример сыгран"

        elif self.state == ExerciseState.RECOVERY:
            return f"Замрите в эталонной позе! Осталось: {self.recovery_time_left:.0f} сек"

        elif self.state == ExerciseState.RECOVERY_SUCCESS:
            return "✅ Концентрация восстановлена! Молодец!"

        return ""