"""
Program Deteksi dan Klasifikasi Bentuk Geometri 2D (Citra Biner)
Topik: Ekstraksi Fitur Geometri dan Pengenalan Pola (Shape Recognition)

Pendekatan: Pengolahan citra klasik berbasis analisis kontur dan deskriptor
geometri (tanpa Machine Learning / Deep Learning).

Kelas bentuk yang dikenali:
1. lingkaran
2. segitiga
3. kotak (persegi & persegi panjang)
4. bintang
5. segienam
"""

from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

SHAPE_CLASSES = ("lingkaran", "segitiga", "kotak", "bintang", "segienam")

# Warna BGR untuk visualisasi overlay tiap kelas
CLASS_COLORS: Dict[str, Tuple[int, int, int]] = {
    "lingkaran": (255, 180, 0),   # Biru muda
    "segitiga": (0, 220, 100),    # Hijau
    "kotak": (0, 165, 255),       # Oranye
    "bintang": (200, 80, 255),    # Ungu/Magenta
    "segienam": (80, 230, 255),   # Kuning
    "tidak_dikenal": (128, 128, 128),
}


@dataclass
class ShapeFeatures:
    """Menyimpan hasil ekstraksi fitur geometri suatu kontur."""

    area: float
    perimeter: float
    vertices_coarse: int
    vertices_fine: int
    circularity: float
    solidity: float
    aspect_ratio: float
    rectangularity: float
    circle_fill_ratio: float
    triangle_fill_ratio: float
    significant_defects: int
    centroid: Tuple[int, int]
    bbox: Tuple[int, int, int, int]


@dataclass
class DetectedShape:
    """Menyimpan hasil klasifikasi sebuah objek pada citra."""

    label: str
    features: ShapeFeatures
    contour: np.ndarray


def load_binary_image(image_path: str, threshold: int = 127) -> Tuple[np.ndarray, np.ndarray]:
    """
    Membaca citra input (.png, .jpg, .bmp) dan mengonversinya menjadi citra biner
    (background=0, foreground=255).

    Mengembalikan tuple (gray_image, binary_image).
    """
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"File citra tidak ditemukan: {image_path}")

    gray = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise ValueError(f"Gagal membaca file citra (format tidak valid): {image_path}")

    _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

    # Auto-invert jika mayoritas tepi kanvas berwarna putih (background putih, objek hitam)
    border_pixels = np.concatenate([binary[0, :], binary[-1, :], binary[:, 0], binary[:, -1]])
    if np.mean(border_pixels == 255) > 0.75:
        binary = cv2.bitwise_not(binary)

    return gray, binary


def extract_features(contour: np.ndarray) -> Optional[ShapeFeatures]:
    """
    Mengekstrak deskriptor bentuk (shape descriptors) dari satu kontur.
    """
    area = float(cv2.contourArea(contour))
    perimeter = float(cv2.arcLength(contour, True))
    if area <= 0.0 or perimeter <= 0.0:
        return None

    # Aproksimasi poligon (Douglas-Peucker) pada dua tingkat toleransi
    approx_coarse = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
    approx_fine = cv2.approxPolyDP(contour, 0.012 * perimeter, True)

    # Kebulatan (Circularity = 4 * pi * Area / Perimeter^2)
    circularity = (4.0 * math.pi * area) / (perimeter * perimeter)

    # Soliditas (Solidity = Area / Convex Hull Area)
    hull = cv2.convexHull(contour)
    hull_area = float(cv2.contourArea(hull))
    solidity = area / hull_area if hull_area > 0.0 else 0.0

    # Rotated Bounding Box untuk rasio aspek dan rectangularity (invarian rotasi)
    (_, _), (w, h), _ = cv2.minAreaRect(contour)
    if w <= 0.0 or h <= 0.0:
        return None
    aspect_ratio = max(w, h) / min(w, h)
    rectangularity = area / (w * h)

    # Rasio luas terhadap Minimum Enclosing Circle
    (_, _), radius = cv2.minEnclosingCircle(contour)
    circle_area = math.pi * radius * radius
    circle_fill_ratio = area / circle_area if circle_area > 0.0 else 0.0

    # Rasio luas terhadap Minimum Enclosing Triangle
    tri_area, _ = cv2.minEnclosingTriangle(contour.astype(np.float32))
    triangle_fill_ratio = area / float(tri_area) if tri_area > 0.0 else 0.0

    # Jumlah lekukan konveks yang signifikan (untuk membedakan bintang tumpul)
    significant_defects = 0
    if len(contour) >= 4:
        try:
            hull_idx = cv2.convexHull(contour, returnPoints=False)
            if hull_idx is not None and len(hull_idx) >= 3:
                defects = cv2.convexityDefects(contour, hull_idx)
                if defects is not None:
                    min_depth = max(2.5, 0.045 * radius)
                    for _, _, _, d in defects.reshape(-1, 4):
                        depth_px = float(d) / 256.0
                        if depth_px > min_depth:
                            significant_defects += 1
        except cv2.error:
            significant_defects = 0

    # Centroid (menggunakan momen citra) dan bounding box tegak
    moments = cv2.moments(contour)
    x, y, bw, bh = cv2.boundingRect(contour)
    if moments["m00"] > 0.0:
        cx = int(round(moments["m10"] / moments["m00"]))
        cy = int(round(moments["m01"] / moments["m00"]))
    else:
        cx = x + bw // 2
        cy = y + bh // 2

    return ShapeFeatures(
        area=area,
        perimeter=perimeter,
        vertices_coarse=len(approx_coarse),
        vertices_fine=len(approx_fine),
        circularity=circularity,
        solidity=solidity,
        aspect_ratio=aspect_ratio,
        rectangularity=rectangularity,
        circle_fill_ratio=circle_fill_ratio,
        triangle_fill_ratio=triangle_fill_ratio,
        significant_defects=significant_defects,
        centroid=(cx, cy),
        bbox=(x, y, bw, bh),
    )


def classify_shape(features: ShapeFeatures) -> str:
    """
    Mengklasifikasikan objek ke salah satu dari 5 kelas bentuk dasar
    menggunakan aturan berbasis deskriptor geometri klasik.
    """
    v_coarse = features.vertices_coarse
    v_fine = features.vertices_fine
    circ = features.circularity
    sol = features.solidity
    rect = features.rectangularity
    c_fill = features.circle_fill_ratio
    t_fill = features.triangle_fill_ratio
    ar = features.aspect_ratio

    # 1. Bintang: objek non-konveks (soliditas rendah atau memiliki lekukan dalam signifikan)
    if (sol < 0.82 and (v_fine >= 7 or circ < 0.65)) or (features.significant_defects >= 4 and sol < 0.95):
        return "bintang"

    # 2. Segitiga: memiliki 3 titik sudut atau rasio pengisian segitiga sangat tinggi
    if v_coarse == 3 or (v_fine == 3) or (t_fill >= 0.88 and rect < 0.72 and sol >= 0.85):
        return "segitiga"

    # 3. Segiempat / Kotak: 4 titik sudut dan mengisi rotated bounding box dengan rapat
    if (v_coarse == 4 or v_fine == 4) and rect >= 0.78:
        return "kotak"

    # 4. Segienam: 6 titik sudut (bisa memiliki circularity ~0.90 sehingga dicek sebelum lingkaran)
    if v_coarse == 6 or (v_fine == 6 and c_fill < 0.90):
        return "segienam"

    # 5. Lingkaran: kebulatan tinggi, mengisi enclosing circle sangat rapat, aspek ~1, banyak sudut halus
    if circ >= 0.80 and c_fill >= 0.87 and ar <= 1.25 and v_fine >= 7:
        return "lingkaran"

    # Fallback heuristik untuk bentuk dengan sedikit distorsi rasterisasi / kompresi
    if rect >= 0.85 and v_coarse in (4, 5) and circ < 0.84:
        return "kotak"
    if t_fill >= 0.82 and sol >= 0.85 and circ < 0.72:
        return "segitiga"
    if v_coarse == 6 and c_fill < 0.88 and sol >= 0.94:
        return "segienam"
    if circ >= 0.78 and c_fill >= 0.84 and ar <= 1.30:
        return "lingkaran"

    return "tidak_dikenal"


def detect_shapes(
    binary_image: np.ndarray,
    min_area: float = 35.0,
) -> Tuple[Dict[str, int], List[DetectedShape]]:
    """
    Mendeteksi, mengklasifikasikan, dan menghitung semua objek pada citra biner.
    """
    contours, _ = cv2.findContours(
        binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    counts: Dict[str, int] = {shape: 0 for shape in SHAPE_CLASSES}
    detections: List[DetectedShape] = []

    # Urutkan kontur dari atas ke bawah, kiri ke kanan agar output konsisten
    contours_sorted = sorted(
        contours,
        key=lambda c: (cv2.boundingRect(c)[1] // 40, cv2.boundingRect(c)[0]),
    )

    for cnt in contours_sorted:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue

        features = extract_features(cnt)
        if features is None:
            continue

        label = classify_shape(features)
        if label in counts:
            counts[label] += 1

        detections.append(DetectedShape(label=label, features=features, contour=cnt))

    return counts, detections


def format_output(counts: Dict[str, int]) -> str:
    """
    Memformat hasil perhitungan sesuai standar spesifikasi tugas.
    Contoh: Hasil Deteksi Bentuk: lingkaran=1; segitiga=3; kotak=2; bintang=1; segienam=0
    """
    parts = [f"{shape}={counts.get(shape, 0)}" for shape in SHAPE_CLASSES]
    return "Hasil Deteksi Bentuk: " + "; ".join(parts)


def render_overlay(
    binary_image: np.ndarray,
    detections: List[DetectedShape],
) -> np.ndarray:
    """
    Membuat citra visualisasi dengan kontur berwarna dan label jenis bentuk
    pada tiap objek yang terdeteksi.
    """
    vis = cv2.cvtColor(binary_image, cv2.COLOR_GRAY2BGR)

    for idx, det in enumerate(detections, start=1):
        color = CLASS_COLORS.get(det.label, CLASS_COLORS["tidak_dikenal"])
        cv2.drawContours(vis, [det.contour], -1, color, 2)

        cx, cy = det.features.centroid
        _, y, _, _ = det.features.bbox
        text = f"#{idx} {det.label}"

        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.55
        thickness = 2
        (tw, th), baseline = cv2.getTextSize(text, font, font_scale, thickness)

        tx = max(4, min(cx - tw // 2, vis.shape[1] - tw - 6))
        ty = y - 8 if y - th - 10 > 0 else cy + th // 2

        # Latar belakang label agar teks mudah dibaca
        cv2.rectangle(
            vis,
            (tx - 3, ty - th - 3),
            (tx + tw + 3, ty + baseline + 2),
            (25, 25, 25),
            -1,
        )
        cv2.putText(vis, text, (tx, ty), font, font_scale, color, thickness, cv2.LINE_AA)

    return vis


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deteksi dan klasifikasi bentuk geometri 2D dari citra biner (klasik)."
    )
    parser.add_argument(
        "image",
        help="Path menuju file citra biner (.png, .jpg, atau .bmp).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Path untuk menyimpan citra hasil overlay label (opsional).",
    )
    parser.add_argument(
        "--min-area",
        type=float,
        default=35.0,
        help="Luas kontur minimum (piksel) untuk dianggap sebagai objek (default: 35).",
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=127,
        help="Nilai ambang binerisasi grayscale (default: 127).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Tampilkan rincian fitur geometri tiap objek yang terdeteksi.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Tampilkan jendela visualisasi hasil deteksi (memerlukan GUI).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    try:
        _, binary = load_binary_image(args.image, threshold=args.threshold)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    counts, detections = detect_shapes(binary, min_area=args.min_area)

    # Output standar wajib
    print(format_output(counts))

    if args.verbose:
        print(f"\nRincian objek terdeteksi ({len(detections)} objek):")
        for idx, det in enumerate(detections, start=1):
            f = det.features
            print(
                f"  [{idx}] {det.label:<10} | area={f.area:7.1f} | "
                f"v_coarse={f.vertices_coarse} v_fine={f.vertices_fine} | "
                f"circ={f.circularity:.3f} | sol={f.solidity:.3f} | "
                f"rect={f.rectangularity:.3f} | c_fill={f.circle_fill_ratio:.3f} | "
                f"ar={f.aspect_ratio:.2f}"
            )

    if args.output or args.show:
        overlay = render_overlay(binary, detections)
        if args.output:
            out_dir = os.path.dirname(args.output)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            cv2.imwrite(args.output, overlay)
            if args.verbose:
                print(f"\nCitra overlay disimpan ke: {args.output}")
        if args.show:
            cv2.imshow("Hasil Deteksi Bentuk", overlay)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
