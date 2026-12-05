# Tugas Besar 2 Tahap 1 — Pengolahan Citra Digital
**Topik:** Ekstraksi Fitur Geometri dan Pengenalan Pola (*Shape Recognition*)

Program deteksi, klasifikasi, dan penghitungan bentuk geometri dasar 2D (`lingkaran`, `segitiga`, `kotak`, `bintang`, `segienam`) dari citra biner menggunakan pendekatan **pengolahan citra klasik** (OpenCV + NumPy, tanpa *Machine Learning* atau *Deep Learning*).

## Struktur Berkas
- `shape_detector.py` — Program utama deteksi dan klasifikasi bentuk.
- `generate_dataset.py` — Skrip pembuat 6 citra uji mandiri di folder `dataset/` (`.png`, `.bmp`, `.jpg`).
- `evaluate_dataset.py` — Skrip evaluasi otomatis untuk seluruh dataset uji dan penyimpanan overlay ke `outputs/`.
- `build_report.py` — Skrip pembuat laporan PDF ringkas (maks. 3 halaman) menggunakan Google Chrome headless.
- `requirements.txt` — Daftar pustaka Python yang diperlukan.
- `dataset/` — Berisi 6 gambar uji mandiri beserta `ground_truth.json`.
- `outputs/` — Berisi hasil visualisasi overlay label dari `evaluate_dataset.py`.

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

### 3. Menguji Seluruh Dataset Mandiri
```bash
python3 evaluate_dataset.py
```

### 4. Membuat Laporan PDF (dengan Nama & NIM Anda)
```bash
python3 build_report.py --nama "Nama Lengkap Anda" --nim "12345678"
```

## Pengemasan Pengumpulan (`.zip`)
Sesuai format pada petunjuk tugas (`Tugas1_NIM_NamaLengkap.zip`), buat arsip yang berisi kode sumber, `requirements.txt`, folder `dataset/`, dan file laporan PDF:
```bash
zip -r Tugas1_NIM_NamaLengkap.zip shape_detector.py generate_dataset.py evaluate_dataset.py requirements.txt dataset/ Laporan_Tugas_Besar_2_Tahap_1.pdf
```
