import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.components import containers
import urllib.request
import os
import sys
import time

# =====================================================
# Download model HandLandmarker jika belum ada
# =====================================================
MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"

if not os.path.exists(MODEL_PATH):
    print("Mengunduh model HandLandmarker... (sekitar 29 MB, harap tunggu)")
    try:
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Model berhasil diunduh!")
    except Exception as e:
        print(f"Gagal mengunduh model: {e}")
        print("Coba download manual dari:")
        print(MODEL_URL)
        sys.exit(1)

# =====================================================
# Konfigurasi HandLandmarker (Tasks API baru)
# =====================================================
base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
options = mp_vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=mp_vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
hand_landmarker = mp_vision.HandLandmarker.create_from_options(options)

# =====================================================
# Fungsi Deteksi Pose Victory (✌️)
# =====================================================
def is_victory_pose(landmarks):
    """
    Mengecek pose ✌️:
    - Telunjuk (index) lurus ke atas
    - Jari tengah (middle) lurus ke atas
    - Jari manis (ring) ditekuk
    - Kelingking (pinky) ditekuk

    MediaPipe Hand Landmark IDs:
      5=INDEX_MCP,  6=INDEX_PIP,  7=INDEX_DIP,  8=INDEX_TIP
      9=MIDDLE_MCP, 10=MIDDLE_PIP, 11=MIDDLE_DIP, 12=MIDDLE_TIP
      13=RING_MCP,  14=RING_PIP,  15=RING_DIP,  16=RING_TIP
      17=PINKY_MCP, 18=PINKY_PIP, 19=PINKY_DIP, 20=PINKY_TIP
      0=WRIST
    """
    # Margin kecil agar tidak terlalu sensitif terhadap sudut tangan
    m = 0.02

    # Jari lurus: tip lebih atas dari MCP (Y lebih kecil)
    index_up  = landmarks[8].y  < landmarks[5].y  - m
    middle_up = landmarks[12].y < landmarks[9].y  - m

    # Jari ditekuk: tip lebih bawah dari PIP (cukup bandingkan vs PIP sudah jelas)
    ring_down  = landmarks[16].y > landmarks[14].y - m
    pinky_down = landmarks[20].y > landmarks[18].y - m

    return index_up and middle_up and ring_down and pinky_down

# =====================================================
# Fungsi Menggambar Skeleton Tangan
# =====================================================
HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),          # Jempol
    (0,5),(5,6),(6,7),(7,8),          # Telunjuk
    (0,9),(9,10),(10,11),(11,12),     # Tengah
    (0,13),(13,14),(14,15),(15,16),   # Manis
    (0,17),(17,18),(18,19),(19,20),   # Kelingking
    (5,9),(9,13),(13,17),             # Lintang telapak
]

# Warna BGR per jari
FINGER_COLORS = {
    "thumb":  (100, 220, 255),  # kuning cerah
    "index":  ( 50, 255,  80),  # hijau
    "middle": ( 50, 200, 255),  # oranye
    "ring":   ( 50, 100, 255),  # oranye-merah
    "pinky":  (200,  50, 255),  # merah-ungu
    "palm":   (200, 200, 200),  # abu-abu
}

def get_conn_color(a, b):
    if a in range(1,5)  or b in range(1,5):  return FINGER_COLORS["thumb"]
    if a in range(5,9)  or b in range(5,9):  return FINGER_COLORS["index"]
    if a in range(9,13) or b in range(9,13): return FINGER_COLORS["middle"]
    if a in range(13,17)or b in range(13,17):return FINGER_COLORS["ring"]
    if a in range(17,21)or b in range(17,21):return FINGER_COLORS["pinky"]
    return FINGER_COLORS["palm"]

def draw_hand_landmarks(frame, hand_landmarks):
    h, w = frame.shape[:2]
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks]
    # Garis koneksi
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, pts[a], pts[b], get_conn_color(a, b), 2, cv2.LINE_AA)
    # Titik landmark
    for i, pt in enumerate(pts):
        r = 7 if i in (4,8,12,16,20) else 4  # ujung jari lebih besar
        cv2.circle(frame, pt, r, (255,255,255), -1, cv2.LINE_AA)
        cv2.circle(frame, pt, r, (40, 40, 40),   1, cv2.LINE_AA)

# =====================================================
# Loop Kamera Utama
# =====================================================
# Coba buka kamera dari index 0 s/d 3
cap = None
for cam_index in range(4):
    print(f"Mencoba kamera index {cam_index}...")
    _cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)  # CAP_DSHOW lebih stabil di Windows
    if _cap.isOpened():
        # Beri waktu driver kamera untuk inisialisasi
        time.sleep(0.5)
        ok, test_frame = _cap.read()
        if ok and test_frame is not None:
            cap = _cap
            print(f"Kamera ditemukan di index {cam_index}!")
            break
        else:
            _cap.release()
    else:
        _cap.release()

if cap is None:
    print("Error: Tidak dapat membuka kamera manapun (index 0-3).")
    print("Pastikan kamera tidak digunakan aplikasi lain (Teams, Zoom, browser, dll).")
    sys.exit(1)

print("Kamera aktif! Arahkan pose ✌️ untuk mengaktifkan blur.")
print("Tekan 'q' untuk keluar.")

frame_index = 0
start_time = time.perf_counter()  # waktu mulai untuk timestamp monoton

# Skip beberapa frame pertama (kamera butuh waktu kalibrasi exposure/white-balance)
WARMUP_FRAMES = 10
print(f"Inisialisasi kamera ({WARMUP_FRAMES} frame warmup)...")
for _ in range(WARMUP_FRAMES):
    cap.read()
print("Siap!")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Gagal membaca frame dari kamera.")
        break

    # Balik frame agar seperti cermin
    frame = cv2.flip(frame, 1)
    frame_index += 1

    # Konversi ke MediaPipe Image
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    )

    # Timestamp monoton berdasarkan waktu nyata (lebih stabil daripada CAP_PROP_POS_MSEC)
    timestamp_ms = int((time.perf_counter() - start_time) * 1000)

    detection_result = hand_landmarker.detect_for_video(mp_image, timestamp_ms)

    blur_active = False
    all_landmarks = detection_result.hand_landmarks if detection_result.hand_landmarks else []

    # Cek apakah ada tangan yang menunjukkan pose victory
    for hand_landmarks in all_landmarks:
        if is_victory_pose(hand_landmarks):
            blur_active = True
            break

    # Terapkan efek blur atau tampilkan normal
    if blur_active:
        frame = cv2.GaussianBlur(frame, (51, 51), 0)
    else:
        # Gambar skeleton untuk SEMUA tangan yang terdeteksi
        for hand_landmarks in all_landmarks:
            draw_hand_landmarks(frame, hand_landmarks)

    cv2.imshow("FotoKitaBlur - Victory Pose Detector", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
hand_landmarker.close()
cv2.destroyAllWindows()
print("Program selesai.")
