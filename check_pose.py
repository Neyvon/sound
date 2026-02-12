# test_pose_detection.py
import cv2
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.pose_tracker import PoseTracker

print("Тестирование PoseTracker...")
print("=" * 60)

# Создаем трекер
tracker = PoseTracker()
print(f"pose_available: {tracker.pose_available}")

# Открываем камеру
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Не удалось открыть камеру")
    sys.exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print("\nСмотрите в камеру. Нажмите 'q' для выхода.")
print("=" * 60)

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Обрабатываем каждый 10-й кадр чтобы не перегружать
    if frame_count % 10 == 0:
        results = tracker.process_frame(frame)

        if results:
            print(f"\rКадр {frame_count}: "
                  f"pose_detected={results.get('pose_detected', False)}, "
                  f"head_score={results.get('head_score', 0):.2f}, "
                  f"shoulder_score={results.get('shoulder_score', 0):.2f}, "
                  f"is_simulated={results.get('is_simulated', False)}", end="")
        else:
            print(f"\rКадр {frame_count}: results is None", end="")

    # Показываем кадр
    cv2.imshow('Test Pose Detection', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
tracker.close()

print("\n\nТест завершен!")