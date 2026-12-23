"""
Skrip pembuat Laporan Singkat Tugas Besar 2 Tahap 2 (format PDF)
dengan tata letak akademis (cover Universitas Telkom + Times New Roman)
menyerupai format LaTeX Tahap 1, menggunakan Google Chrome headless.
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys


def _img_to_data_uri(path: str) -> str:
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def build_html() -> str:
    with open("calibration_profile.json", "r", encoding="utf-8") as f:
        prof = json.load(f)

    logo_uri = _img_to_data_uri("../logo_telkom.png") if os.path.isfile("../logo_telkom.png") else ""
    p1 = _img_to_data_uri("outputs/pipeline_test_09/test_09_1_asli.png")
    p2 = _img_to_data_uri("outputs/pipeline_test_09/test_09_2_normalisasi.png")
    p3 = _img_to_data_uri("outputs/pipeline_test_09/test_09_3_segmentasi.png")
    p4 = _img_to_data_uri("outputs/pipeline_test_09/test_09_4_morfologi.png")
    p5 = _img_to_data_uri("outputs/pipeline_test_09/test_09_5_hasil_akhir.png")
    t10_in = _img_to_data_uri("dataset/testing/test_10.jpg")
    t10_out = _img_to_data_uri("outputs/testing/test_10_hasil.png")

    def rng(cls: str, key: str, fmt: str = ".2f") -> str:
        s = prof[cls][key]
        return f"{s['min']:{fmt}}–{s['max']:{fmt}}"

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Laporan Tugas Besar 2 Tahap 2 - PCD</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 20mm 16mm 20mm;
  }}
  body {{
    font-family: "Times New Roman", Times, Georgia, serif;
    font-size: 10.5pt;
    line-height: 1.38;
    color: #000000;
    margin: 0;
    text-align: justify;
  }}
  .cover {{
    text-align: center;
    padding-top: 28mm;
  }}
  .cover h1 {{
    font-size: 17pt;
    margin: 0 0 6px 0;
    font-weight: bold;
  }}
  .cover .sub {{
    font-size: 12pt;
    margin: 22mm 0 22mm 0;
  }}
  .cover .logo {{
    width: 115px;
    margin: 0 auto 22mm auto;
    display: block;
  }}
  .cover .authors {{
    font-size: 12pt;
    line-height: 1.6;
    margin-bottom: 24mm;
  }}
  .cover .univ {{
    font-size: 14pt;
    font-weight: bold;
    line-height: 1.4;
  }}
  h2 {{
    font-size: 13pt;
    font-weight: bold;
    margin: 12px 0 5px 0;
    color: #000000;
    text-align: left;
  }}
  p {{ margin: 4px 0 6px 0; }}
  ol, ul {{ margin: 4px 0 7px 0; padding-left: 20px; }}
  li {{ margin-bottom: 2px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 4px 0;
    font-size: 8.8pt;
  }}
  th, td {{
    border-top: 1px solid #000;
    border-bottom: 1px solid #000;
    padding: 4px 5px;
    text-align: left;
  }}
  thead th {{
    border-top: 1.5px solid #000;
    border-bottom: 1px solid #000;
    font-weight: bold;
  }}
  tbody tr:last-child td {{
    border-bottom: 1.5px solid #000;
  }}
  tbody tr:not(:last-child) td {{
    border-bottom: none;
  }}
  code {{
    font-family: "Courier New", Courier, monospace;
    font-size: 8.8pt;
  }}
  .cap {{
    text-align: center;
    font-size: 9.5pt;
    margin: 3px 0 9px 0;
  }}
  .pipe-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-top: 6px;
  }}
  .pair-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-top: 6px;
  }}
  .img-cell {{
    text-align: center;
  }}
  .img-cell img {{
    width: 100%;
    max-height: 130px;
    object-fit: contain;
    display: block;
    margin: 0 auto 3px auto;
  }}
  .subcap {{
    font-size: 8.8pt;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <h1>LAPORAN TUGAS BESAR 2 (TAHAP 2)</h1>
  <h1>REAL-WORLD OBJECT DETECTION</h1>
  <div class="sub">Disusun untuk Memenuhi Tugas Besar Mata Kuliah Pengolahan Citra Digital</div>
  <img class="logo" src="{logo_uri}" alt="Logo Telkom">
  <div class="authors">
    Oleh:<br>
    Achmad Dani Saputra (103012580004)<br>
    Fauzan Ramadhana Sadikin (103012580025)<br>
    Balbino Pedro Baptista (103012350551)
  </div>
  <div class="univ">UNIVERSITAS TELKOM<br>2026</div>
</div>

<div class="page-break"></div>

<h2>1. Profil Domain dan Kalibrasi Fitur</h2>
<p>
  Pada tahap kedua ini, sistem dikembangkan untuk mendeteksi, mengklasifikasikan, dan menghitung objek dunia nyata (<i>real-world images</i>) hasil akuisisi kamera ponsel tanpa menggunakan <i>Machine Learning</i> maupun <i>Deep Learning</i>. Domain yang dipilih adalah <b>Alat Tulis Kantor (ATK)</b> di atas latar kertas HVS putih polos dengan 5 kelas objek: <code>pulpen</code>, <code>penghapus</code>, <code>tipex</code> (<i>correction tape</i>), <code>gunting</code>, dan <code>lakban</code> hitam.
</p>
<p>
  Dataset uji mandiri dikumpulkan melalui pengambilan foto kamera sendiri sebanyak 25 citra, terdiri atas 15 citra kalibrasi (3 sampel per kelas) dan 10 citra <i>testing</i> (kombinasi 2–5 objek) dengan variasi rotasi bebas, jarak kamera, serta pencahayaan terang hingga redup dan bayangan tipis. Hasil kalibrasi fitur menggunakan skrip <code>feature_profiler.py</code> dirangkum pada Table 1.
</p>

<table>
  <thead>
    <tr>
      <th>Kelas</th>
      <th>Aspect Ratio</th>
      <th>Circularity</th>
      <th>Solidity</th>
      <th>Rect</th>
      <th>Holes</th>
      <th>Ciri Utama Pembeda</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>pulpen</code></td><td>{rng('pulpen','aspect_ratio')}</td><td>{rng('pulpen','circularity')}</td><td>{rng('pulpen','solidity')}</td><td>{rng('pulpen','rectangularity')}</td><td>{rng('pulpen','num_holes','.0f')}</td><td>Sangat memanjang (AR &ge; 7.0, ecc &ge; 0.96)</td></tr>
    <tr><td><code>penghapus</code></td><td>{rng('penghapus','aspect_ratio')}</td><td>{rng('penghapus','circularity')}</td><td>{rng('penghapus','solidity')}</td><td>{rng('penghapus','rectangularity')}</td><td>{rng('penghapus','num_holes','.0f')}</td><td>Balok persegi panjang padat (Rect &ge; 0.80)</td></tr>
    <tr><td><code>tipex</code></td><td>{rng('tipex','aspect_ratio')}</td><td>{rng('tipex','circularity')}</td><td>{rng('tipex','solidity')}</td><td>{rng('tipex','rectangularity')}</td><td>{rng('tipex','num_holes','.0f')}</td><td>Kapsul/oval padat (Rect &lt; 0.80, AR &lt; 3.5)</td></tr>
    <tr><td><code>gunting</code></td><td>{rng('gunting','aspect_ratio')}</td><td>{rng('gunting','circularity')}</td><td>{rng('gunting','solidity')}</td><td>{rng('gunting','rectangularity')}</td><td>{rng('gunting','num_holes','.0f')}</td><td>2 lubang pegangan, non-konveks (Sol &lt; 0.75)</td></tr>
    <tr><td><code>lakban</code></td><td>{rng('lakban','aspect_ratio')}</td><td>{rng('lakban','circularity')}</td><td>{rng('lakban','solidity')}</td><td>{rng('lakban','rectangularity')}</td><td>{rng('lakban','num_holes','.0f')}</td><td>Bulat (Circ &ge; 0.60) dengan 1 lubang tengah</td></tr>
  </tbody>
</table>
<div class="cap">Table 1: Rentang nilai fitur hasil kalibrasi dari 15 citra kalibrasi.</div>

<div class="page-break"></div>

<h2>2. Visualisasi Tahapan Pemrosesan (<i>Pipeline</i>)</h2>
<p>Pemrosesan pada <code>pipeline.py</code> dan <code>object_detector.py</code> dilakukan melalui empat tahapan:</p>
<ol>
  <li><b>Pra-pemrosesan &amp; Normalisasi Pencahayaan:</b> Citra di-<i>resize</i> (sisi maksimum 1000 piksel), dikonversi ke <i>grayscale</i>, lalu dinormalisasi menggunakan pembagian terhadap estimasi latar <i>Gaussian blur</i> skala besar (<code>cv2.divide</code>) untuk meredam bayangan tipis.</li>
  <li><b>Segmentasi Biner:</b> Penggabungan <i>Otsu thresholding</i> (<code>THRESH_BINARY_INV</code>) dengan kanal saturasi HSV (S &gt; 45).</li>
  <li><b>Operasi Morfologi Biner:</b> Operasi <i>Closing</i> (2&times;) dan <i>Opening</i> (1&times;) memakai kernel elips 5&times;5 untuk menutup kilap cahaya tanpa menutup lubang objek.</li>
  <li><b>Ekstraksi Fitur &amp; Klasifikasi <i>Rule-Based</i>:</b> Kontur diekstrak dengan <code>RETR_CCOMP</code> untuk menghitung lubang (<i>Euler Number</i>) serta deskriptor geometri dan warna.</li>
</ol>

<div class="pipe-grid">
  <div class="img-cell"><img src="{p1}"><div class="subcap">(a) Citra Asli (<code>test_09.jpg</code>)</div></div>
  <div class="img-cell"><img src="{p2}"><div class="subcap">(b) Normalisasi Pencahayaan</div></div>
  <div class="img-cell"><img src="{p3}"><div class="subcap">(c) Segmentasi (Otsu + HSV)</div></div>
</div>
<div class="pair-grid" style="width:82%; margin-left:auto; margin-right:auto;">
  <div class="img-cell"><img src="{p4}"><div class="subcap">(d) Morfologi Biner (5&times;5)</div></div>
  <div class="img-cell"><img src="{p5}"><div class="subcap">(e) Hasil Deteksi Akhir</div></div>
</div>
<div class="cap">Figure 1: Visualisasi bertahap <i>pipeline</i> deteksi pada sampel <code>test_09.jpg</code>.</div>

<div class="page-break"></div>

<h2>3. Evaluasi Akurasi dan Analisis Kegagalan</h2>
<p>
  Evaluasi menggunakan skrip <code>evaluate_testing.py</code> pada seluruh 10 citra <i>testing</i> (total 33 objek) mencapai akurasi <b>10/10 citra (33/33 objek = 100.0% tepat)</b>, sebagaimana dirangkum pada Table 2.
</p>

<table>
  <thead>
    <tr>
      <th>Citra Uji</th>
      <th>Variasi Kondisi</th>
      <th>Output Program (Terminal)</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>test_01.jpg</code></td><td>2 objek, dekat-sedang, terang</td><td><code>pulpen=1; penghapus=1; tipex=0; gunting=0; lakban=0</code></td><td>PASS</td></tr>
    <tr><td><code>test_02.jpg</code></td><td>2 objek, dekat, terang</td><td><code>pulpen=0; penghapus=0; tipex=1; gunting=0; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_03.jpg</code></td><td>2 objek, jauh, agak redup</td><td><code>pulpen=1; penghapus=0; tipex=0; gunting=1; lakban=0</code></td><td>PASS</td></tr>
    <tr><td><code>test_04.jpg</code></td><td>3 objek, sedang, bayangan tipis</td><td><code>pulpen=0; penghapus=1; tipex=1; gunting=0; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_05.jpg</code></td><td>3 objek, jauh, terang</td><td><code>pulpen=0; penghapus=1; tipex=0; gunting=1; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_06.jpg</code></td><td>3 objek, sedang, agak redup</td><td><code>pulpen=1; penghapus=0; tipex=1; gunting=1; lakban=0</code></td><td>PASS</td></tr>
    <tr><td><code>test_07.jpg</code></td><td>4 objek, jauh, terang</td><td><code>pulpen=1; penghapus=1; tipex=1; gunting=0; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_08.jpg</code></td><td>4 objek, jauh, bayangan tipis</td><td><code>pulpen=0; penghapus=1; tipex=1; gunting=1; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_09.jpg</code></td><td>5 objek, jauh, terang merata</td><td><code>pulpen=1; penghapus=1; tipex=1; gunting=1; lakban=1</code></td><td>PASS</td></tr>
    <tr><td><code>test_10.jpg</code></td><td>5 objek, rotasi acak, agak redup</td><td><code>pulpen=1; penghapus=1; tipex=1; gunting=1; lakban=1</code></td><td>PASS</td></tr>
  </tbody>
</table>
<div class="cap">Table 2: Rekapitulasi hasil deteksi pada 10 citra <i>testing</i> dunia nyata (33/33 objek tepat).</div>

<div class="pair-grid" style="width:74%; margin-left:auto; margin-right:auto;">
  <div class="img-cell"><img src="{t10_in}" style="max-height:112px;"><div class="subcap">(a) Input <code>test_10.jpg</code> (Redup)</div></div>
  <div class="img-cell"><img src="{t10_out}" style="max-height:112px;"><div class="subcap">(b) Output Overlay <code>test_10</code></div></div>
</div>
<div class="cap">Figure 2: Hasil deteksi pada kondisi pencahayaan redup (5/5 objek tepat).</div>

<p><b>Analisis Teknis Penyebab Kegagalan Deteksi (Berdasarkan Eksperimen):</b></p>
<ol type="a">
  <li><b>Bayangan Tajam Menempel ke Objek:</b> Pada percobaan foto awal <code>penghapus</code>, bayangan tangan yang pekat menempel langsung ke objek sehingga <i>Otsu thresholding</i> menyatukan bayangan dan penghapus menjadi satu kontur besar (<code>AR</code> turun ke 1.07–1.30 dan <code>Rect</code> ke 0.62–0.68).</li>
  <li><b>Ukuran <i>Structuring Element</i> Morfologi:</b> Pengujian variasi <code>morph_ksize</code> pada <code>test_09.jpg</code> menunjukkan bahwa ukuran terlalu besar (25&times;25) menyebabkan operasi <i>closing</i> menutup lubang tengah <code>lakban</code> dan pegangan <code>gunting</code>, sehingga keduanya gagal terdeteksi (<code>gunting=0, lakban=0</code>) dan keliru diklasifikasikan sebagai <code>tipex</code>. Ukuran 15&times;15 memunculkan kontur semu tambahan, sedangkan 5&times;5 paling optimal.</li>
  <li><b>Material Transparan &amp; Kilap:</b> Bodi <code>tipex</code> berplastik transparan abu-abu dapat memunculkan lubang semu dari gulungan pita di dalamnya, yang diatasi dengan mengombinasikan fitur <code>AspectRatio</code> dan <code>Rectangularity</code>.</li>
</ol>

</body>
</html>
"""


def main() -> int:
    html_path = os.path.abspath("laporan_tahap2_temp.html")
    pdf_path = os.path.abspath("Laporan Tugas Besar 2_Tahap 2.pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html())

    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not os.path.isfile(chrome_bin):
        print(f"Chrome tidak ditemukan di {chrome_bin}", file=sys.stderr)
        return 1

    cmd = [
        chrome_bin,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print("Gagal mengekspor PDF:", proc.stderr, file=sys.stderr)
        return proc.returncode

    if os.path.exists(html_path):
        os.remove(html_path)

    print(f"Laporan PDF Tahap 2 berhasil dibuat: {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
