import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import math
import time

pyautogui.FAILSAFE = False

# --- KONFIGURASI PARAMETER ---
SMOOTHING = 5            # Kehalusan gerak kursor (3 - 8)
FRAME_MARGIN = 100       # Batas area aktif di kamera (px) agar tangan mudah menjangkau sudut layar
PINCH_THRESHOLD = 35     # Jarak maksimal antar ujung jari untuk memicu klik (piksel)
CLICK_COOLDOWN = 0.4     # Jeda minimal antar klik agar tidak double-click tidak sengaja (detik)

# Inisialisasi MediaPipe HandLandmarker
base_options = python.BaseOptions(model_asset_path="hand_landmarker.task")
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
detector = vision.HandLandmarker.create_from_options(options)

screen_w, screen_h = pyautogui.size()
prev_x, prev_y = screen_w // 2, screen_h // 2
last_click_time = 0

cap = cv2.VideoCapture(0)
print("Hand Mouse aktif. Tekan 'q' untuk keluar.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Efek cermin agar gerakan kiri-kanan tangan sesuai dengan layar
    frame = cv2.flip(frame, 1)
    frame_h, frame_w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Gambar kotak area kerja aktif (Active Zone) di layar kamera
    cv2.rectangle(
        frame,
        (FRAME_MARGIN, FRAME_MARGIN),
        (frame_w - FRAME_MARGIN, frame_h - FRAME_MARGIN),
        (255, 0, 255),
        2
    )

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    result = detector.detect(mp_image)

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]

        # Ambil koordinat piksel ujung jari penting:
        # 4 = Jempol (Thumb), 8 = Telunjuk (Index), 12 = Jari Tengah (Middle)
        thumb_x, thumb_y = int(landmarks[4].x * frame_w), int(landmarks[4].y * frame_h)
        index_x, index_y = int(landmarks[8].x * frame_w), int(landmarks[8].y * frame_h)
        middle_x, middle_y = int(landmarks[12].x * frame_w), int(landmarks[12].y * frame_h)

        # Titik sendi tengah jari untuk mengecek apakah jari terangkat atau menekuk
        index_pip_y = int(landmarks[6].y * frame_h)
        middle_pip_y = int(landmarks[10].y * frame_h)

        index_up = index_y < index_pip_y
        middle_up = middle_y < middle_pip_y

        # Visualisasi titik ujung jari
        cv2.circle(frame, (thumb_x, thumb_y), 8, (255, 255, 0), -1)
        cv2.circle(frame, (index_x, index_y), 8, (0, 255, 0), -1)
        cv2.circle(frame, (middle_x, middle_y), 8, (0, 165, 255), -1)

        # 1. MODE GERAK KURSOR: Hanya jari telunjuk yang terangkat
        if index_up and not middle_up:
            target_x = np.interp(index_x, [FRAME_MARGIN, frame_w - FRAME_MARGIN], [0, screen_w])
            target_y = np.interp(index_y, [FRAME_MARGIN, frame_h - FRAME_MARGIN], [0, screen_h])

            curr_x = prev_x + (target_x - prev_x) / SMOOTHING
            curr_y = prev_y + (target_y - prev_y) / SMOOTHING

            pyautogui.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

        # 2. MODE KLIK KIRI: Telunjuk + Jempol mencubit (pinch)
        dist_left_click = math.hypot(index_x - thumb_x, index_y - thumb_y)
        if dist_left_click < PINCH_THRESHOLD:
            cv2.line(frame, (index_x, index_y), (thumb_x, thumb_y), (0, 0, 255), 3)
            if time.time() - last_click_time > CLICK_COOLDOWN:
                pyautogui.click()
                last_click_time = time.time()
                cv2.putText(frame, "KLIK KIRI", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        # 3. MODE KLIK KANAN: Jari Tengah + Jempol menempel
        dist_right_click = math.hypot(middle_x - thumb_x, middle_y - thumb_y)
        if dist_right_click < PINCH_THRESHOLD:
            cv2.line(frame, (middle_x, middle_y), (thumb_x, thumb_y), (255, 0, 0), 3)
            if time.time() - last_click_time > CLICK_COOLDOWN:
                pyautogui.rightClick()
                last_click_time = time.time()
                cv2.putText(frame, "KLIK KANAN", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)

        # 4. MODE SCROLL: Telunjuk dan Jari Tengah sama-sama terangkat
        if index_up and middle_up:
            # Hitung selisih gerak vertikal tangan
            dy = prev_y - np.interp(index_y, [FRAME_MARGIN, frame_h - FRAME_MARGIN], [0, screen_h])
            if abs(dy) > 15:
                pyautogui.scroll(int(dy * 0.5))
                cv2.putText(frame, "SCROLL", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

    cv2.imshow("Hilmy Stark gesture", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()