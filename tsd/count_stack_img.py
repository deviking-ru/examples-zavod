import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, medfilt

# --- Указываем путь к файлу ---
file_path = '/home/deviking/develop/zavod/shtacket_26.jpg'

img = cv2.imread(file_path)
if img is None:
    raise FileNotFoundError(f"Не удалось загрузить изображение '{file_path}'")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Вычисление среднего значения по строкам (горизонтальный профиль)
profile = np.mean(gray, axis=1)

# Сглаживаем профиль — убираем шумы (умеренно)
profile_smooth = medfilt(profile, kernel_size=3)

# Находим пики (границы между деталей) — сбалансированные параметры
peaks, _ = find_peaks(
    profile_smooth,
    height=np.percentile(profile_smooth, 48),  # понизили порог
    distance=5,                                # уменьшили расстояние
    prominence=1.2                             # чуть ниже "высота" пика
)

# Количество деталей = количество пиков + 1
count = len(peaks)

print(f"✅ Найдено {count} деталей")

# Визуализация
plt.figure(figsize=(12, 6))
plt.plot(profile, label="Исходный профиль", alpha=0.6, color='blue')
plt.plot(profile_smooth, label="Сглаженный профиль", linewidth=2, color='green')
plt.plot(peaks, profile_smooth[peaks], "x", color="red", markersize=10, label="Границы")
plt.title(f"Горизонтальный профиль яркости — {count} деталей")
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()