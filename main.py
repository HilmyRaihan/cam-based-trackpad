import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import time
from scipy.spatial import distance as dist

pyautogui.FAILSAFE = False

# --- KONFIGURASI ---
SMOOTHING = 6
BLINK_THRESHOLD = 0.21
DOUBLE_BLINK_TIME = 0.6

# Nilai awal sebelum dikalibrasi
X_MIN, X_MAX = 0.38, 0.62
Y_MIN, Y_MAX = 0.40, 0.60

base_options = python.BaseOptions(model_asset_path="face_landmarker.task")
options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    num_faces=1,
    min_face_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
detector = vision.FaceLandmarker.create_from_options(options)

screen_w, screen_h = pyautogui.size()
prev_x, prev_y = screen_w // 2, screen_h // 2
blink_timestamps = []
eye_closed = False

# Urutan langkah kalibrasi: 0=Kiri Atas, 1=Kanan Atas, 2=Kanan Bawah, 3=Kiri Bawah, 4=Selesai
calib_step = 0
calib_labels = [
    "1. Lihat pojok KIRI ATAS layar, lalu tekan 'c'",
    "2. Lihat pojok KANAN ATAS layar, lalu tekan 'c'",
    "3. Lihat pojok KANAN BAWAH layar, lalu tekan 'c'",
    "4. Lihat pojok KIRI BAWAH layar, lalu tekan 'c'"
]
calib_samples = []

def calculate_ear(eye_points):
    v1 = dist.euclidean(eye_points[1], eye_points[5])
    v2 = dist.euclidean(eye_points[2], eye_points[4])
    h = dist.euclidean(eye_points[0], eye_points[3])
    return (v1 + v2) / (2.0 * h)

cap = cv2.VideoCapture(0)
print("Kalibrasi dimulai. Ikuti instruksi di jendela kamera.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame_h, frame_w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    detection_result = detector.detect(mp_image)

    ratio_x, ratio_y = 0.5, 0.5

    if detection_result.face_landmarks:
        landmarks = detection_result.face_landmarks[0]

        right_iris = landmarks[473]
        eye_left = landmarks[362]
        eye_right = landmarks[263]
        eye_top = landmarks[386]
        eye_bottom = landmarks[374]

        eye_width = eye_right.x - eye_left.x
        eye_height = eye_bottom.y - eye_top.y

        if eye_width > 0 and eye_height > 0:
            ratio_x = (right_iris.x - eye_left.x) / eye_width
            ratio_y = (right_iris.y - eye_top.y) / eye_height

        # Gambar titik iris
        cx, cy = int(right_iris.x * frame_w), int(right_iris.y * frame_h)
        cv2.circle(frame, (cx, cy), 4, (0, 255, 0), -1)

        # JIKA KALIBRASI SELESAI (calib_step == 4), GERAKKAN KURSOR
        if calib_step == 4:
            target_x = np.interp(ratio_x, [X_MIN, X_MAX], [0, screen_w])
            target_y = np.interp(ratio_y, [Y_MIN, Y_MAX], [0, screen_h])

            curr_x = prev_x + (target_x - prev_x) / SMOOTHING
            curr_y = prev_y + (target_y - prev_y) / SMOOTHING

            pyautogui.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

            # Deteksi Double-Blink
            left_eye_indices = [33, 160, 158, 133, 153, 144]
            left_eye_coords = [
                (landmarks[i].x * frame_w, landmarks[i].y * frame_h)
                for i in left_eye_indices
            ]
            ear = calculate_ear(left_eye_coords)

            if ear < BLINK_THRESHOLD:
                eye_closed = True
            else:
                if eye_closed:
                    eye_closed = False
                    now = time.time()
                    blink_timestamps.append(now)
                    blink_timestamps = [
                        t for t in blink_timestamps if now - t <= DOUBLE_BLINK_TIME
                    ]
                    if len(blink_timestamps) >= 2:
                        pyautogui.click()
                        cv2.putText(frame, "KLIK!", (50, 90),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
                        blink_timestamps.clear()

            cv2.putText(frame, f"EAR: {ear:.2f} | Tekan 'r' untuk kalibrasi ulang", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        else:
            # Tampilkan instruksi kalibrasi dan nilai rasio real-time
            cv2.putText(frame, calib_labels[calib_step], (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
            cv2.putText(frame, f"Rasio saat ini -> X: {ratio_x:.3f}, Y: {ratio_y:.3f}", (20, 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Gaze Mouse Controller", frame)
    key = cv2.waitKey(1) & 0xFF

    # Rekam titik kalibrasi saat menekan 'c'
    if key == ord("c") and calib_step < 4:
        calib_samples.append((ratio_x, ratio_y))
        calib_step += 1

        if calib_step == 4:
            xs = [p[0] for p in calib_samples]
            ys = [p[1] for p in calib_samples]
            X_MIN, X_MAX = min(xs), max(xs)
            Y_MIN, Y_MAX = min(ys), max(ys)
            print(f"Kalibrasi Selesai! X: [{X_MIN:.3f}, {X_MAX:.3f}], Y: [{Y_MIN:.3f}, {Y_MAX:.3f}]")

    # Reset kalibrasi jika menekan 'r'
    elif key == ord("r"):
        calib_step = 0
        calib_samples.clear()

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()