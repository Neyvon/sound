# test_mediapipe_simple.py
import sys

print("Testing MediaPipe installation...")

try:
    import mediapipe as mp

    print(f"✓ MediaPipe imported, version: {mp.__version__}")

    # Проверим структуру
    print(f"✓ mp attributes: {[x for x in dir(mp) if not x.startswith('_')]}")

    # Пробуем solutions
    try:
        if hasattr(mp, 'solutions'):
            print(f"✓ mp.solutions exists: {dir(mp.solutions)}")
        else:
            print("✗ mp.solutions not found")

            # Пробуем новый путь
            from mediapipe import solutions

            print(f"✓ Found solutions via 'from mediapipe import solutions'")
            print(f"  solutions attributes: {[x for x in dir(solutions) if not x.startswith('_')]}")
    except Exception as e:
        print(f"✗ solutions error: {e}")

except ImportError as e:
    print(f"✗ MediaPipe import failed: {e}")
    print("\nTry: pip install --upgrade mediapipe")