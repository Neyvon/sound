"""
ОДИН РАЗ ЗАПУСТИ - УБЬЁТ ВСЕ ПРОЦЕССЫ И ПЕРЕСОЗДАСТ ЗВУК
"""

import os
import sys
import subprocess
import time

print("💀 УБИВАЮ ВСЕ ПРОЦЕССЫ PYTHON...")
os.system("taskkill /f /im python.exe 2>nul")
time.sleep(2)

print("📁 ПЕРЕСОЗДАЮ ПАПКУ СО ЗВУКАМИ...")
os.makedirs("assets/sounds", exist_ok=True)

print("📥 КАЧАЮ РЕАЛЬНЫЙ СТРАШНЫЙ ЗВУК...")
import urllib.request
url = "https://www.myinstants.com/media/sounds/airhorn-sound-effect.mp3"
urllib.request.urlretrieve(url, "assets/sounds/airhorn.mp3")
print("✅ СКАЧАЛ airhorn.mp3")

print("\n🔊 ТЕСТ ЗВУКА ЧЕРЕЗ 2 СЕКУНДЫ...")
time.sleep(2)

import pygame
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
sound = pygame.mixer.Sound("assets/sounds/airhorn.mp3")
sound.set_volume(1.0)
sound.play()
time.sleep(3)

print("🔥 ЕСЛИ ТЫ УСЛЫШАЛ ЗВУК - ИДИ В main.py!")