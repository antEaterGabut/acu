# SISM (`acu`) — Sistem Inferensi Skrining Medis

Aplikasi CLI interaktif berbasis Python 3 dan SQLite untuk membantu skrining awal kemungkinan kondisi medis berdasarkan tingkat keparahan gejala pengguna.

> **Disclaimer:** Program ini bersifat edukatif dan alat bantu skrining awal, **bukan** pengganti diagnosis medis profesional. Selalu konsultasikan keluhan kesehatan dengan dokter atau tenaga medis.

---

## Instalasi

### 1. Via PyPI (`pipx` / `pip`) — Lintas OS
```bash
# Direkomendasikan menggunakan pipx agar terisolasi:
pipx install acu-scan

# Atau menggunakan pip:
pip install --user acu-scan
```

### 2. Biner Standalone (Windows & Linux) & Paket RPM
Unduh `acu-windows-x86_64.exe`, `acu-linux-x86_64`, atau file `.rpm` Fedora langsung dari halaman [GitHub Releases](https://github.com/antEaterGabut/acu/releases).

---

## Penggunaan

Jalankan perintah berikut dari direktori mana saja di terminal:
```bash
acu
```
Ikuti panduan interaktif dengan memasukkan angka skala **1–4** sesuai kondisi yang dirasakan. Tekan `Ctrl+C` kapan saja untuk keluar dari program.

---

## Alur Kerja & Arsitektur Sistem

```text
1. INISIALISASI & DATABASE (~/.acu/sism.db)
   ├── Cek apakah database SQLite lokal di ~/.acu/sism.db sudah tersedia.
   └── Jika belum ada: baca dataset mentah (.csv & .json) dari src/assets/data/,
       lalu kompilasi otomatis menjadi database SQLite di direktori pengguna.

2. TAHAP 1: PENYARINGAN KATEGORI UMUM
   ├── Ambil daftar kategori keluhan umum dari database.
   ├── Pengguna memberi skor skala 1–4 pada tiap kategori.
   └── Kategori dengan skor >= 2 disimpan sebagai filter skrining.

3. TAHAP 2: PENDALAMAN GEJALA SPESIFIK
   ├── Tarik maksimal 10 gejala spesifik yang berelasi dengan kategori terpilih.
   └── Pengguna memberi skor keparahan 1–4 untuk setiap gejala.

4. TAHAP 3: KALKULASI & OUTPUT HASIL
   ├── Cocokkan skor jawaban pengguna dengan bobot gejala tiap penyakit.
   ├── Urutkan berdasarkan tingkat kecocokan tertinggi (Top 5).
   └── Tampilkan persentase kecocokan beserta langkah pencegahan awal.
```

---

## Struktur Proyek

```text
acu/
├── src/
│   ├── main.py          # Entry point CLI, manajemen path runtime, dan alur 3 tahap
│   ├── database.py      # Kompilasi dataset CSV/JSON ke SQLite
│   ├── engine.py        # Mesin inferensi & perhitungan skor kecocokan gejala
│   ├── ui.py            # Antarmuka terminal (warna ANSI, input skala, tabel hasil)
│   └── assets/data/     # Dataset gejala, pencegahan (.csv), dan kategori (.json)
├── pyproject.toml       # Konfigurasi paket PyPI & entry point CLI
└── .github/workflows/   # CI/CD GitHub Actions untuk biner Windows, Linux, dan RPM
```
