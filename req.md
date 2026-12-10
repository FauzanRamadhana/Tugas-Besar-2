Topik: Ekstraksi Fitur Geometri dan Pengenalan Pola (Shape Recognition)

Dalam pengolahan citra digital, identifikasi objek berdasarkan karakteristik geometrinya merupakan langkah fundamental sebelum melangkah ke tahap analisis citra yang lebih kompleks. Pada tugas tahap pertama ini, mahasiswa diminta untuk membangun sebuah program yang mampu mendeteksi, mengklasifikasikan, dan menghitung jumlah bentuk geometris dasar 2 dimensi (2D) dari sebuah citra biner.

Ekstraksi fitur bentuk (shape descriptors), seperti jumlah titik sudut (vertices), rasio aspek (aspect ratio), kebulatan (circularity), dan soliditas (solidity).

A. Spesifikasi Teknis Program


A.1. Masukan (Input)

Berupa file citra biner (hitam-putih) dengan format standar (.png, .jpg, atau .bmp).

Latar Belakang (Background): Berwarna hitam (nilai piksel 0).

Objek (Foreground): Berwarna putih (nilai piksel 255).

Citra dapat berisi satu atau lebih objek dengan variasi ukuran dan posisi (tidak saling tumpang tindih).

A.2. Kelas Bentuk yang Dikenali Program wajib mengenali minimal 5 jenis bentuk dasar 2D, yaitu:

Segitiga (sama sisi, sama kaki, atau sembarang)

Segiempat / Kotak (persegi dan persegi panjang)

Lingkaran

Bintang (umumnya bintang 5 sudut)

Bentuk dasar lainnya (misalnya: segilima/pentagon, segienam/hexagon, atau oval/elips — tentukan minimal 1 bentuk tambahan secara konsisten).

A.3. Luaran (Output) Program harus menampilkan hasil perhitungan jumlah setiap bentuk yang terdeteksi pada konsol/terminal dengan format standar berikut:

Hasil Deteksi Bentuk: lingkaran=1; segitiga=3; kotak=2; bintang=1; segilima=0
Dapat juga memberikan label / overlay yang memberikan informasi jenis objek.

B. Batasan & Aturan Pengerjaan
Bahasa Pemrograman: Bebas (disarankan menggunakan Python dengan pustaka OpenCV/NumPy/Scikit-Image, atau MATLAB).

Larangan Keras: Tidak diperbolehkan menggunakan model Machine Learning atau Deep Learning (seperti CNN, YOLO, SVM, dll.). Klasifikasi wajib menggunakan pendekatan pengolahan citra klasik berbasis analisis kontur/geometr

C. Luaran Pengumpulan (Deliverables)
Mahasiswa wajib mengumpulkan satu arsip .zip dengan format penamaan Tugas1_NIM_NamaLengkap.zip yang berisi:

Kode Sumber (Source Code): File program lengkap yang siap dijalankan beserta requirements.txt (jika menggunakan Python).

Dataset Uji Mandiri: Minimal 5 gambar uji buatan sendiri (misalnya dibuat menggunakan MS Paint atau skrip) dengan variasi jumlah dan kombinasi bentuk yang berbeda.

Laporan Singkat (Format PDF, maks. 3 halaman):

Penjelasan singkat metode/algoritma yang digunakan untuk membedakan tiap bentuk.

Tangkapan layar (screenshot) input gambar dan output hasil eksekusi program.

Analisis singkat jika terjadi kegagalan deteksi (misalnya pada objek berukuran sangat kecil atau sudut yang tumpul).

