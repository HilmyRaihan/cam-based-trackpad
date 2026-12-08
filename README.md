Prasyarat di Komputer Penerima

Pastikan komputer yang akan menjalankan proyek sudah terpasang:

    Git (git-scm.com)

    Python 3.9 – 3.12 (python.org) — Saat instalasi di Windows, pastikan mencentang opsi "Add Python to PATH".

Langkah 1: Clone Repository

Buka terminal (Git Bash, Command Prompt, atau Terminal di macOS/Linux), arahkan ke folder tempat menyimpan proyek (misalnya Desktop atau Documents), lalu jalankan:
Bash

# 1. Unduh repository dari GitHub (ganti USERNAME dan NAMA-REPO sesuai link)
git clone https://github.com/USERNAME/NAMA-REPO.git

# 2. Masuk ke dalam folder proyek
cd NAMA-REPO

Langkah 2: Buat & Aktifkan Virtual Environment (venv)

Membuat venv mencegah bentrok library dengan proyek Python lain di komputer tersebut.

1. Buat venv:
Bash

python -m venv venv

(Jika di macOS/Linux perintah python tidak dikenali, gunakan python3 -m venv venv).

2. Aktifkan venv (pilih salah satu sesuai terminal yang dipakai):

    Git Bash (Windows):
    Bash

    source venv/Scripts/activate

    Command Prompt / CMD (Windows):
    DOS

    venv\Scripts\activate.bat

    PowerShell (Windows):
    PowerShell

    .\venv\Scripts\Activate.ps1

    macOS / Linux:
    Bash

    source venv/bin/activate

(Pastikan tulisan (venv) sudah muncul di terminal sebelum lanjut ke langkah berikutnya).
Langkah 3: Install Semua Library dari requirements.txt

Jalankan perintah berikut untuk mengunduh seluruh pustaka yang dibutuhkan (opencv-python, mediapipe, pyautogui, numpy, scipy):
Bash

pip install -r requirements.txt

(Khusus pengguna Linux: jalankan juga sudo apt-get install python3-tk python3-dev agar kontrol mouse dapat berjalan).
Langkah 4: Jalankan Program

Pastikan webcam tidak sedang dipakai oleh aplikasi lain (seperti Zoom, Google Meet, atau OBS), lalu pilih mode yang ingin dijalankan:

1. Kontrol Kursor dengan Mata (main.py):
Bash

python main.py

    Cara pakai: Ikuti instruksi di layar kamera—lihat ke masing-masing 4 sudut monitor lalu tekan tombol c untuk kalibrasi. Berkedip 2 kali dengan cepat untuk Klik Kiri, tekan r untuk kalibrasi ulang, dan tekan q untuk keluar.

2. Kontrol Kursor dengan Gesture Tangan (hand_mouse.py):
Bash

python hand_mouse.py

    Cara pakai: Angkat jari telunjuk di dalam kotak ungu untuk menggerakkan kursor, tempelkan telunjuk + jempol untuk Klik Kiri, tempelkan jari tengah + jempol untuk Klik Kanan, angkat dua jari (telunjuk + tengah) untuk Scroll, dan tekan q untuk keluar.

(Catatan khusus macOS: Jika kursor tidak bergerak saat program berjalan, buka System Settings > Privacy & Security > Accessibility dan berikan izin akses ke aplikasi Terminal / VS Code yang digunakan).
