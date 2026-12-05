"""
Generator Dataset Uji Mandiri untuk Deteksi Bentuk Geometri 2D.
Menghasilkan minimal 5 citra biner (background=0, foreground=255) dengan variasi
jumlah, ukuran, rotasi, posisi, dan kombinasi bentuk (lingkaran, segitiga,
kotak, bintang, segienam) serta format file (.png, .jpg, .bmp).
"""

from __future__ import annotations

import json
import math
import os
from typing import Dict, List, Tuple

import cv2
import numpy as np


def _rotate_points(pts: np.ndarray, angle_deg: float, center: Tuple[float, float]) -> np.ndarray:
    """Memutar himpunan titik 2D terhadap titik pusat."""
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    cx, cy = center
    shifted = pts.astype(np.float64) - np.array([cx, cy])
    rot = np.empty_like(shifted)
    rot[:, 0] = shifted[:, 0] * cos_a - shifted[:, 1] * sin_a
    rot[:, 1] = shifted[:, 0] * sin_a + shifted[:, 1] * cos_a
    return np.round(rot + np.array([cx, cy])).astype(np.int32)


def draw_circle(img: np.ndarray, cx: int, cy: int, radius: int) -> None:
    cv2.circle(img, (cx, cy), radius, 255, thickness=-1)


def draw_triangle(
    img: np.ndarray,
    cx: int,
    cy: int,
    size: int,
    angle_deg: float = 0.0,
    kind: str = "equilateral",
) -> None:
    """Menggambar segitiga sama sisi, sama kaki, atau sembarang."""
    if kind == "equilateral":
        pts = np.array([
            [cx, cy - size],
            [cx - int(size * math.sqrt(3) / 2), cy + size // 2],
            [cx + int(size * math.sqrt(3) / 2), cy + size // 2],
        ])
    elif kind == "isosceles":
        pts = np.array([
            [cx, cy - int(size * 1.15)],
            [cx - int(size * 0.55), cy + int(size * 0.75)],
            [cx + int(size * 0.55), cy + int(size * 0.75)],
        ])
    else:  # scalene / sembarang
        pts = np.array([
            [cx - int(size * 0.25), cy - size],
            [cx - int(size * 0.95), cy + int(size * 0.65)],
            [cx + int(size * 0.90), cy + int(size * 0.35)],
        ])
    pts = _rotate_points(pts, angle_deg, (cx, cy))
    cv2.fillPoly(img, [pts], 255)


def draw_rectangle(
    img: np.ndarray,
    cx: int,
    cy: int,
    width: int,
    height: int,
    angle_deg: float = 0.0,
) -> None:
    """Menggambar persegi atau persegi panjang dengan rotasi sembarang."""
    hw, hh = width / 2.0, height / 2.0
    pts = np.array([
        [cx - hw, cy - hh],
        [cx + hw, cy - hh],
        [cx + hw, cy + hh],
        [cx - hw, cy + hh],
    ])
    pts = _rotate_points(pts, angle_deg, (cx, cy))
    cv2.fillPoly(img, [pts], 255)


def draw_hexagon(
    img: np.ndarray,
    cx: int,
    cy: int,
    radius: int,
    angle_deg: float = 0.0,
) -> None:
    """Menggambar segienam beraturan dengan rotasi sembarang."""
    pts = []
    for k in range(6):
        theta = math.radians(60 * k + angle_deg)
        pts.append([cx + radius * math.cos(theta), cy + radius * math.sin(theta)])
    pts_arr = np.round(np.array(pts)).astype(np.int32)
    cv2.fillPoly(img, [pts_arr], 255)


def draw_star(
    img: np.ndarray,
    cx: int,
    cy: int,
    outer_r: int,
    inner_ratio: float = 0.42,
    angle_deg: float = -90.0,
) -> None:
    """Menggambar bintang 5 sudut."""
    inner_r = outer_r * inner_ratio
    pts = []
    for k in range(10):
        r = outer_r if k % 2 == 0 else inner_r
        theta = math.radians(36 * k + angle_deg)
        pts.append([cx + r * math.cos(theta), cy + r * math.sin(theta)])
    pts_arr = np.round(np.array(pts)).astype(np.int32)
    cv2.fillPoly(img, [pts_arr], 255)


def generate_all(output_dir: str = "dataset") -> List[Dict[str, object]]:
    os.makedirs(output_dir, exist_ok=True)
    metadata: List[Dict[str, object]] = []

    # ---------------------------------------------------------
    # Gambar 1: Sesuai contoh spesifikasi (1 lingkaran, 3 segitiga, 2 kotak, 1 bintang, 0 segienam)
    # ---------------------------------------------------------
    img1 = np.zeros((600, 900), dtype=np.uint8)
    draw_circle(img1, 130, 140, 62)
    draw_triangle(img1, 360, 140, 65, angle_deg=0, kind="equilateral")
    draw_triangle(img1, 590, 150, 70, angle_deg=25, kind="isosceles")
    draw_triangle(img1, 780, 150, 65, angle_deg=-20, kind="scalene")
    draw_rectangle(img1, 180, 420, 110, 110, angle_deg=0)
    draw_rectangle(img1, 450, 430, 165, 85, angle_deg=20)
    draw_star(img1, 730, 420, 75, inner_ratio=0.40, angle_deg=-90)
    p1 = os.path.join(output_dir, "uji_1_kombinasi_dasar.png")
    cv2.imwrite(p1, img1)
    metadata.append({
        "file": p1,
        "ground_truth": {"lingkaran": 1, "segitiga": 3, "kotak": 2, "bintang": 1, "segienam": 0},
    })

    # ---------------------------------------------------------
    # Gambar 2: Semua 5 kelas lengkap dengan variasi ukuran & rotasi
    # ---------------------------------------------------------
    img2 = np.zeros((650, 950), dtype=np.uint8)
    draw_circle(img2, 130, 130, 55)
    draw_circle(img2, 810, 500, 72)
    draw_triangle(img2, 360, 140, 62, angle_deg=45, kind="equilateral")
    draw_rectangle(img2, 600, 135, 130, 75, angle_deg=-30)
    draw_rectangle(img2, 150, 490, 95, 95, angle_deg=35)
    draw_star(img2, 800, 150, 72, inner_ratio=0.38, angle_deg=-72)
    draw_star(img2, 470, 495, 60, inner_ratio=0.48, angle_deg=-90)
    draw_hexagon(img2, 320, 320, 65, angle_deg=15)
    draw_hexagon(img2, 640, 330, 48, angle_deg=0)
    p2 = os.path.join(output_dir, "uji_2_lengkap_rotasi.png")
    cv2.imwrite(p2, img2)
    metadata.append({
        "file": p2,
        "ground_truth": {"lingkaran": 2, "segitiga": 1, "kotak": 2, "bintang": 2, "segienam": 2},
    })

    # ---------------------------------------------------------
    # Gambar 3: Fokus perbandingan Segienam vs Lingkaran (sering tertukar karena circularity ~0.9)
    # ---------------------------------------------------------
    img3 = np.zeros((600, 900), dtype=np.uint8)
    draw_hexagon(img3, 140, 150, 68, angle_deg=0)
    draw_hexagon(img3, 390, 150, 52, angle_deg=30)
    draw_hexagon(img3, 660, 150, 80, angle_deg=17)
    draw_circle(img3, 200, 420, 70)
    draw_circle(img3, 470, 420, 45)
    draw_circle(img3, 730, 420, 60)
    p3 = os.path.join(output_dir, "uji_3_segienam_vs_lingkaran.png")
    cv2.imwrite(p3, img3)
    metadata.append({
        "file": p3,
        "ground_truth": {"lingkaran": 3, "segitiga": 0, "kotak": 0, "bintang": 0, "segienam": 3},
    })

    # ---------------------------------------------------------
    # Gambar 4: Format .bmp dengan banyak objek kecil-menengah & variasi jenis segitiga/kotak
    # ---------------------------------------------------------
    img4 = np.zeros((650, 950), dtype=np.uint8)
    draw_triangle(img4, 120, 130, 45, angle_deg=10, kind="scalene")
    draw_triangle(img4, 300, 130, 55, angle_deg=110, kind="isosceles")
    draw_rectangle(img4, 520, 130, 145, 55, angle_deg=0)
    draw_rectangle(img4, 770, 130, 75, 75, angle_deg=45)
    draw_hexagon(img4, 160, 400, 50, angle_deg=10)
    draw_star(img4, 390, 410, 65, inner_ratio=0.45, angle_deg=-90)
    draw_star(img4, 620, 410, 48, inner_ratio=0.38, angle_deg=-55)
    draw_circle(img4, 820, 410, 50)
    p4 = os.path.join(output_dir, "uji_4_format_bmp.bmp")
    cv2.imwrite(p4, img4)
    metadata.append({
        "file": p4,
        "ground_truth": {"lingkaran": 1, "segitiga": 2, "kotak": 2, "bintang": 2, "segienam": 1},
    })

    # ---------------------------------------------------------
    # Gambar 5: Format .jpg (menguji ketahanan terhadap kompresi lossy JPEG)
    # ---------------------------------------------------------
    img5 = np.zeros((600, 900), dtype=np.uint8)
    draw_circle(img5, 140, 150, 58)
    draw_circle(img5, 420, 150, 38)
    draw_triangle(img5, 710, 150, 68, angle_deg=-35, kind="equilateral")
    draw_rectangle(img5, 160, 430, 120, 80, angle_deg=12)
    draw_hexagon(img5, 450, 430, 65, angle_deg=22)
    draw_star(img5, 740, 430, 70, inner_ratio=0.40, angle_deg=-90)
    p5 = os.path.join(output_dir, "uji_5_kompresi_jpg.jpg")
    cv2.imwrite(p5, img5, [cv2.IMWRITE_JPEG_QUALITY, 92])
    metadata.append({
        "file": p5,
        "ground_truth": {"lingkaran": 2, "segitiga": 1, "kotak": 1, "bintang": 1, "segienam": 1},
    })

    # ---------------------------------------------------------
    # Gambar 6: Banyak objek (12 objek campuran ukuran kecil hingga besar)
    # ---------------------------------------------------------
    img6 = np.zeros((720, 1080), dtype=np.uint8)
    # Baris 1
    draw_circle(img6, 120, 130, 35)
    draw_triangle(img6, 310, 130, 50, angle_deg=15, kind="equilateral")
    draw_rectangle(img6, 520, 130, 90, 90, angle_deg=20)
    draw_star(img6, 740, 130, 55, inner_ratio=0.40, angle_deg=-90)
    draw_hexagon(img6, 950, 130, 52, angle_deg=0)
    # Baris 2
    draw_rectangle(img6, 150, 360, 140, 60, angle_deg=-15)
    draw_hexagon(img6, 380, 360, 64, angle_deg=25)
    draw_circle(img6, 610, 360, 62)
    draw_triangle(img6, 840, 360, 60, angle_deg=165, kind="isosceles")
    # Baris 3
    draw_star(img6, 180, 580, 68, inner_ratio=0.44, angle_deg=-70)
    draw_triangle(img6, 500, 580, 58, angle_deg=40, kind="scalene")
    draw_hexagon(img6, 830, 580, 42, angle_deg=12)
    p6 = os.path.join(output_dir, "uji_6_padat_12_objek.png")
    cv2.imwrite(p6, img6)
    metadata.append({
        "file": p6,
        "ground_truth": {"lingkaran": 2, "segitiga": 3, "kotak": 2, "bintang": 2, "segienam": 3},
    })

    gt_path = os.path.join(output_dir, "ground_truth.json")
    with open(gt_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    return metadata


if __name__ == "__main__":
    items = generate_all()
    print(f"Berhasil membuat {len(items)} gambar uji di folder 'dataset/':")
    for item in items:
        print(f"  - {item['file']} -> {item['ground_truth']}")
