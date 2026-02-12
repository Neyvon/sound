import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Инициализация детектора лиц
base_options = python.BaseOptions(model_asset_path='models/face_detector.tflite')
options = vision.FaceDetectorOptions(base_options=base_options)
detector = vision.FaceDetector.create_from_options(options)

video_capture = cv2.VideoCapture(0)

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    # Конвертируем BGR в RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Создаем объект Image из mediapipe
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    # Детекция лиц
    detection_result = detector.detect(mp_image)

    # Рисуем bounding boxes
    if detection_result.detections:
        for detection in detection_result.detections:
            bbox = detection.bounding_box
            x, y, w, h = bbox.origin_x, bbox.origin_y, bbox.width, bbox.height

            # Рисуем прямоугольник
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Можно добавить confidence score
            cv2.putText(frame, f'{detection.categories[0].score:.2f}',
                        (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    cv2.imshow('Face Detection (MediaPipe 0.10+)', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Освобождаем ресурсы
detector.close()
video_capture.release()
cv2.destroyAllWindows()