"""
Skrip pembuat Laporan Singkat (maks. 3 halaman A4) dalam format PDF
menggunakan Google Chrome headless.
"""

from __future__ import annotations

import argparse
import base64
import os
import subprocess
import sys


def _img_to_data_uri(path: str) -> str:
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def build_html(nama: str, nim: str) -> str:
    in1 = _img_to_data_uri("dataset/uji_1_kombinasi_dasar.png")
    out1 = _img_to_data_uri("outputs/uji_1_kombinasi_dasar_hasil.png")
    in2 = _img_to_data_uri("dataset/uji_2_lengkap_rotasi.png")
    out2 = _img_to_data_uri("outputs/uji_2_lengkap_rotasi_hasil.png")
    in6 = _img_to_data_uri("dataset/uji_6_padat_12_objek.png")
    out6 = _img_to_data_uri("outputs/uji_6_padat_12_objek_hasil.png")

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Laporan Tugas Besar 2 Tahap 1 - PCD</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 15mm 14mm 15mm;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 9.6pt;
    line-height: 1.42;
    color: #1f2937;
    margin: 0;
  }}
  .header {{
    border-bottom: 2px solid #1d4ed8;
    padding-bottom: 6px;
    margin-bottom: 10px;
  }}
  .header h1 {{
    font-size: 14pt;
    margin: 0 0 2px 0;
    color: #111827;
  }}
  .meta {{
    font-size: 9pt;
    color: #4b5563;
  }}
  h2 {{
    font-size: 11pt;
    color: #1d4ed8;
    margin: 10px 0 5px 0;
    border-left: 3px solid #1d4ed8;
    padding-left: 6px;
  }}
  p, ul {{
    margin: 4px 0 6px 0;
  }}
  ul {{
    padding-left: 18px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 8px 0;
    font-size: 8.6pt;
  }}
  th, td {{
    border: 1px solid #d1d5db;
    padding: 4px 6px;
    text-align: left;
  }}
  th {{
    background: #eff6ff;
    color: #1e3a8a;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    background: #f3f4f6;
    padding: 1px 4px;
    border-radius: 3px;
    font-size: 8.4pt;
  }}
  .terminal {{
    background: #111827;
    color: #e5e7eb;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 8pt;
    padding: 6px 8px;
    border-radius: 4px;
    margin: 4px 0 8px 0;
    white-space: pre-wrap;
  }}
  .pair-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin: 5px 0 6px 0;
  }}
  .img-box {{
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 4px;
    text-align: center;
    background: #f9fafb;
  }}
  .img-box img {{
    width: 100%;
    max-height: 155px;
    object-fit: contain;
    display: block;
    margin: 0 auto 3px auto;
    background: #000;
  }}
  .caption {{
    font-size: 8pt;
    color: #4b5563;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<div class="header">
  <h1>Laporan Tugas Besar 2 Tahap 1: Pengenalan Bentuk Geometri 2D</h1>
  <div class="meta">
    <strong>Mata Kuliah:</strong> Pengolahan Citra Digital &nbsp;|&nbsp;
    <strong>Nama:</strong> {nama} &nbsp;|&nbsp;
    <strong>NIM:</strong> {nim}
  </div>
</div>

<h2>1. Metode dan Algoritma Klasifikasi</h2>
<p>
  Program (<code>shape_detector.py</code>) dibangun menggunakan Python dengan pustaka <strong>OpenCV</strong> dan <strong>NumPy</strong> tanpa model <em>Machine Learning</em>/<em>Deep Learning</em>. Alur pemrosesan terdiri dari empat tahap:
</p>
<ul>
  <li><strong>Pra-pemrosesan &amp; Ekstraksi Kontur:</strong> Citra (<code>.png</code>, <code>.jpg</code>, <code>.bmp</code>) dibaca dalam skala keabuan lalu dibinerisasi (<code>threshold=127</code>) untuk menjamin latar <code>0</code> dan objek <code>255</code> (termasuk mengatasi artefak kompresi JPEG). Kontur eksternal diekstrak dengan <code>cv2.findContours</code> dan kontur berluas &lt; 80 piksel diabaikan sebagai derau.</li>
  <li><strong>Ekstraksi Fitur Geometri (<em>Shape Descriptors</em>):</strong>
    <ul>
      <li><strong>Aproksimasi Poligon (Douglas-Peucker):</strong> <code>cv2.approxPolyDP</code> pada dua skala toleransi, yaitu <code>0.02 &times; P</code> (<em>v_coarse</em>) dan <code>0.012 &times; P</code> (<em>v_fine</em>), untuk menghitung jumlah titik sudut (<em>vertices</em>).</li>
      <li><strong>Kebulatan (<em>Circularity</em>):</strong> <code>4&pi; &middot; Area / Perimeter&sup2;</code> (mendekati <code>1.0</code> untuk lingkaran dan <code>~0.907</code> untuk segienam beraturan).</li>
      <li><strong>Soliditas (<em>Solidity</em>):</strong> <code>Area / ConvexHullArea</code> (mendekati <code>1.0</code> untuk bentuk konveks, tetapi rendah pada bentuk cekung seperti bintang).</li>
      <li><strong>Rasio Pengisian &amp; Aspek (Invarian Rotasi):</strong> <em>Rectangularity</em> terhadap <code>cv2.minAreaRect</code>, <em>Aspect Ratio</em>, <em>Circle Fill Ratio</em> (<code>Area / AreaMinCircle</code>), dan <em>Triangle Fill Ratio</em> (<code>Area / AreaMinTriangle</code>).</li>
    </ul>
  </li>
</ul>

<table>
  <thead>
    <tr>
      <th>Kelas Bentuk</th>
      <th>Kriteria Utama</th>
      <th>Karakteristik Pembeda</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>bintang</strong></td>
      <td><code>solidity &lt; 0.82</code> dan (<code>v_fine &ge; 7</code> atau <code>circ &lt; 0.65</code>)</td>
      <td>Satu-satunya kelas non-konveks dengan 5 cekungan dalam (soliditas ~0.45–0.65).</td>
    </tr>
    <tr>
      <td><strong>segitiga</strong></td>
      <td><code>v_coarse == 3</code> atau (<code>t_fill &ge; 0.88</code>, <code>rect &lt; 0.72</code>)</td>
      <td>3 titik sudut untuk sama sisi, sama kaki, maupun sembarang pada semua rotasi.</td>
    </tr>
    <tr>
      <td><strong>kotak</strong></td>
      <td><code>v_coarse == 4</code> dan <code>rectangularity &ge; 0.78</code></td>
      <td>4 titik sudut dan mengisi <em>rotated bounding box</em> mendekati 1.0 (persegi &amp; persegi panjang).</td>
    </tr>
    <tr>
      <td><strong>segienam</strong></td>
      <td><code>v_coarse == 6</code> atau (<code>v_fine == 6</code>, <code>c_fill &lt; 0.90</code>)</td>
      <td>Dicek sebelum lingkaran karena segienam memiliki <em>circularity</em> tinggi (~0.82–0.90), namun <code>c_fill</code> ~0.82.</td>
    </tr>
    <tr>
      <td><strong>lingkaran</strong></td>
      <td><code>circ &ge; 0.80</code>, <code>c_fill &ge; 0.87</code>, <code>ar &le; 1.25</code>, <code>v_fine &ge; 7</code></td>
      <td>Mengisi hampir seluruh <em>minimum enclosing circle</em> (<code>c_fill &gt; 0.94</code>) dengan banyak segmen halus.</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>2. Hasil Pengujian Dataset Mandiri (Input &amp; Output)</h2>
<p>
  Pengujian dilakukan pada <strong>6 citra uji mandiri</strong> (<code>dataset/</code>) dengan variasi jumlah, ukuran, orientasi, serta format <code>.png</code>, <code>.bmp</code>, dan <code>.jpg</code>. Seluruh <strong>48/48 objek</strong> pada 6 gambar uji terklasifikasi 100% tepat.
</p>

<div class="pair-grid">
  <div class="img-box">
    <img src="{in1}" alt="Input Uji 1">
    <div class="caption">Input 1 (<code>uji_1_kombinasi_dasar.png</code>)</div>
  </div>
  <div class="img-box">
    <img src="{out1}" alt="Output Uji 1">
    <div class="caption">Output Overlay Uji 1</div>
  </div>
</div>
<div class="terminal">$ python3 shape_detector.py dataset/uji_1_kombinasi_dasar.png
Hasil Deteksi Bentuk: lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0</div>

<div class="pair-grid">
  <div class="img-box">
    <img src="{in2}" alt="Input Uji 2">
    <div class="caption">Input 2 (<code>uji_2_lengkap_rotasi.png</code>)</div>
  </div>
  <div class="img-box">
    <img src="{out2}" alt="Output Uji 2">
    <div class="caption">Output Overlay Uji 2</div>
  </div>
</div>
<div class="terminal">$ python3 shape_detector.py dataset/uji_2_lengkap_rotasi.png
Hasil Deteksi Bentuk: lingkaran=2; segitiga=1; kotak=2; bintang=2; segienam=2</div>

<div class="pair-grid">
  <div class="img-box">
    <img src="{in6}" alt="Input Uji 6">
    <div class="caption">Input 6 (<code>uji_6_padat_12_objek.png</code>)</div>
  </div>
  <div class="img-box">
    <img src="{out6}" alt="Output Uji 6">
    <div class="caption">Output Overlay Uji 6</div>
  </div>
</div>
<div class="terminal">$ python3 shape_detector.py dataset/uji_6_padat_12_objek.png
Hasil Deteksi Bentuk: lingkaran=2; segitiga=3; kotak=2; bintang=2; segienam=3</div>

<div class="page-break"></div>

<h2>3. Rekapitulasi Evaluasi &amp; Analisis Kegagalan Deteksi</h2>

<table>
  <thead>
    <tr>
      <th>Berkas Uji</th>
      <th>Format</th>
      <th>Output Program di Terminal</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>uji_1_kombinasi_dasar.png</code></td>
      <td>PNG</td>
      <td><code>lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0</code></td>
      <td>100% Tepat (7/7)</td>
    </tr>
    <tr>
      <td><code>uji_2_lengkap_rotasi.png</code></td>
      <td>PNG</td>
      <td><code>lingkaran=2; segitiga=1; kotak=2; bintang=2; segienam=2</code></td>
      <td>100% Tepat (9/9)</td>
    </tr>
    <tr>
      <td><code>uji_3_segienam_vs_lingkaran.png</code></td>
      <td>PNG</td>
      <td><code>lingkaran=3; segitiga=0; kotak=0; bintang=0; segienam=3</code></td>
      <td>100% Tepat (6/6)</td>
    </tr>
    <tr>
      <td><code>uji_4_format_bmp.bmp</code></td>
      <td>BMP</td>
      <td><code>lingkaran=1; segitiga=2; kotak=2; bintang=2; segienam=1</code></td>
      <td>100% Tepat (8/8)</td>
    </tr>
    <tr>
      <td><code>uji_5_kompresi_jpg.jpg</code></td>
      <td>JPG</td>
      <td><code>lingkaran=2; segitiga=1; kotak=1; bintang=1; segienam=1</code></td>
      <td>100% Tepat (6/6)</td>
    </tr>
    <tr>
      <td><code>uji_6_padat_12_objek.png</code></td>
      <td>PNG</td>
      <td><code>lingkaran=2; segitiga=3; kotak=2; bintang=2; segienam=3</code></td>
      <td>100% Tepat (12/12)</td>
    </tr>
  </tbody>
</table>

<p><strong>Analisis Kasus Kegagalan Deteksi (Kondisi Ekstrem):</strong></p>
<ul>
  <li><strong>Objek Berukuran Sangat Kecil:</strong> Berdasarkan pengujian variasi radius, seluruh 5 bentuk masih terdeteksi benar hingga ukuran radius <code>10 px</code>. Namun pada radius <code>6 px</code>, luas segitiga dan bintang turun di bawah ambang filter derau (<code>min_area = 80 px</code>) sehingga tidak terhitung (<em>false negative</em>). Selain itu, jumlah piksel batas yang terlalu sedikit menyebabkan efek tangga (<em>stair-stepping</em>) memperbesar ketidakpastian nilai <em>circularity</em> dan jumlah <em>vertices</em>.</li>
  <li><strong>Sudut Tumpul / Terlalu Membulat (<em>Heavy Blur / Anti-Aliasing</em>):</strong> Untuk pembulatan sudut sedang (uji <em>Gaussian blur</em> kernel <code>21&times;21</code>), klasifikasi masih bertahan berkat cadangan fitur <em>triangle fill ratio</em> dan <em>circle fill ratio</em>. Namun pada pembulatan ekstrem (kernel <code>39&times;39</code>): (a) sudut-sudut <strong>segienam</strong> menjadi sangat tumpul hingga nilai <em>circle fill ratio</em> naik ke <code>0.938</code> dan <em>circularity</em> ke <code>0.895</code> sehingga terklasifikasi sebagai <strong>lingkaran</strong>; serta (b) cekungan pada <strong>bintang</strong> ikut terisi sehingga <em>solidity</em> meningkat dari ~<code>0.50</code> menjadi <code>0.934</code> dan keliru dikenali sebagai <strong>segienam</strong>.</li>
  <li><strong>Objek Saling Tumpang Tindih atau Menyentuh Tepi Citra:</strong> Sesuai asumsi pada spesifikasi tugas, metode <code>findContours</code> menganggap satu wilayah putih terhubung sebagai satu objek. Jika dua objek bersentuhan, konturnya akan menyatu dan menghasilkan deskriptor gabungan yang salah klasifikasi.</li>
</ul>

</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Buat laporan PDF Tugas Besar 2 Tahap 1.")
    parser.add_argument("--nama", default="[Nama Lengkap Anda]", help="Nama lengkap mahasiswa")
    parser.add_argument("--nim", default="[NIM Anda]", help="NIM mahasiswa")
    parser.add_argument(
        "--out",
        default="Laporan_Tugas_Besar_2_Tahap_1.pdf",
        help="Nama file PDF output",
    )
    args = parser.parse_args()

    html_path = os.path.abspath("laporan_temp.html")
    pdf_path = os.path.abspath(args.out)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html(args.nama, args.nim))

    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not os.path.isfile(chrome_bin):
        print(f"HTML tersimpan di {html_path}, tetapi Chrome tidak ditemukan untuk ekspor PDF.")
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

    print(f"Laporan PDF berhasil dibuat: {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
