# Tugas Besar 2 Tahap 1 — Pengolahan Citra Digital
**Topik:** Ekstraksi Fitur Geometri dan Pengenalan Pola (*Shape Recognition*)

Program deteksi, klasifikasi, dan penghitungan bentuk geometri dasar 2D (`lingkaran`, `segitiga`, `kotak`, `bintang`, `segienam`) dari citra biner menggunakan pendekatan **pengolahan citra klasik** (OpenCV + NumPy, tanpa *Machine Learning* atau *Deep Learning*).

## Struktur Berkas
- `shape_detector.py` — Program utama deteksi, ekstraksi fitur geometri, dan klasifikasi bentuk.
- `evaluate_dataset.py` — Skrip evaluasi otomatis terhadap seluruh `dataset/` dan penyimpanan hasil overlay ke `outputs/`.
- `requirements.txt` — Daftar pustaka Python yang diperlukan (`opencv-python`, `numpy`).
- `dataset/` — Berisi 6 gambar uji mandiri (`.png`, `.bmp`, `.jpg`) beserta `ground_truth.json`.
- `outputs/` — Berisi hasil visualisasi overlay label dari `evaluate_dataset.py`.
- `Laporan Tugas Besar 2_Tahap 1.pdf` — Laporan singkat tugas besar.

## Cara Instalasi & Menjalankan

```bash
pip install -r requirements.txt
```

### 1. Menjalankan pada Satu Gambar
```bash
python3 shape_detector.py dataset/uji_1_kombinasi_dasar.png
```
Contoh output standar di terminal:
```text
Hasil Deteksi Bentuk: lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0
```

### 2. Opsi Tambahan (Overlay & Rincian Fitur)
```bash
python3 shape_detector.py dataset/uji_2_lengkap_rotasi.png -o outputs/hasil.png -v
```
Program juga mendukung parameter `--min-area` (default `35.0`), `--threshold` (default `127`), serta `--show` untuk menampilkan jendela visualisasi.

### 3. Menguji Seluruh Dataset Mandiri
```bash
python3 evaluate_dataset.py
```
