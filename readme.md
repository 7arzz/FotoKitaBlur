# 📸 FotoKitaBlur

Aplikasi kamera real-time yang menggunakan deteksi gestur tangan untuk mengaktifkan efek blur. Tunjukkan pose **✌️ Victory** ke kamera — layar langsung blur!

---

## ✨ Fitur

- 🖐️ Deteksi hingga **2 tangan** secara bersamaan
- 🦴 Visualisasi **skeleton tangan** berwarna-warni secara real-time
- ✌️ Blur otomatis saat pose **Victory (✌️)** terdeteksi
- 🪞 Tampilan **mirror** (seperti selfie)
- 🧹 Layar **bersih tanpa teks**

---

## 🛠️ Instalasi

### 1. Pastikan Python sudah terinstal
Cek versi Python (minimal 3.9):
```bash
python --version
```

### 2. Install library yang dibutuhkan
```bash
pip install opencv-python mediapipe
```

### 3. Jalankan aplikasi
```bash
python index.py
```

> Model HandLandmarker (~29 MB) akan otomatis diunduh saat pertama kali dijalankan. Pastikan terhubung ke internet.

---

## 🎮 Cara Penggunaan

### Langkah dasar
1. Jalankan `python index.py`
2. Tunggu hingga jendela kamera terbuka dan muncul pesan `Siap!` di terminal
3. Arahkan tangan ke kamera

### Mengaktifkan Blur
Tunjukkan pose **✌️ Victory** seperti ini:

```
  ✌️  BENAR             ❌ SALAH
  
  Telunjuk  ↑           Semua jari lurus (🖐️)
  Jari tengah ↑         Jempol + kelingking (🤘)
  Jari manis  ✊ (ditekuk)
  Kelingking  ✊ (ditekuk)
```

**Tips agar deteksi akurat:**
- Arahkan **telapak tangan menghadap kamera** (bukan menyamping)
- Tekuk jari manis dan kelingking **rapat ke telapak**
- Posisikan tangan di **tengah frame**
- Jangan terlalu jauh dari kamera

### Skeleton Tangan
Saat tangan terdeteksi, akan muncul visualisasi skeleton berwarna:

| Warna | Jari |
|-------|------|
| 🟡 Kuning | Jempol |
| 🟢 Hijau | Telunjuk |
| 🟠 Oranye | Jari Tengah |
| 🔴 Oranye-Merah | Jari Manis |
| 🟣 Ungu | Kelingking |

### Keluar dari aplikasi
Tekan tombol **`q`** di jendela kamera.

> ⚠️ Gunakan tombol `q` di jendela kamera, bukan `Ctrl+C` di terminal. Jika menggunakan `Ctrl+C`, kamera mungkin tidak ter-release dengan benar dan bisa menyebabkan masalah saat menjalankan ulang.

---

## ❓ Troubleshooting

| Masalah | Solusi |
|---------|--------|
| `Gagal membaca frame dari kamera` | Pastikan kamera tidak digunakan aplikasi lain (Zoom, Teams, browser, dll.) |
| Kamera tidak terdeteksi | Coba cabut dan pasang kembali kabel kamera / restart aplikasi |
| Pose ✌️ tidak terdeteksi | Pastikan telapak menghadap kamera, tekuk rapat jari manis & kelingking |
| Muncul 2 jendela kamera | Matikan semua proses Python dulu: `Get-Process python \| Stop-Process -Force` |
| Error saat install mediapipe | Coba downgrade Python ke versi 3.10 atau 3.11 |

---

## 📦 Teknologi

- **[OpenCV](https://opencv.org/)** — Akses kamera & pemrosesan gambar
- **[MediaPipe](https://mediapipe.dev/)** — Deteksi dan tracking landmark tangan (model HandLandmarker)

---

## 📁 Struktur File

```
FotoKitaBlur/
├── index.py              # Script utama
├── hand_landmarker.task  # Model AI (auto-download)
└── readme.md             # Dokumentasi ini
```
