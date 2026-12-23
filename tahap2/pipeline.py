"""
Pipeline Pengolahan Citra Klasik untuk Deteksi Objek Dunia Nyata (Tahap 2).
Tahapan:
1. Pra-pemrosesan & Segmentasi (normalisasi pencahayaan + Otsu thresholding)
2. Operasi Morfologi Biner (Closing + Opening dengan mempertahankan lubang)
3. Ekstraksi Fitur Geometri, Topologi (Euler/Lubang), dan Warna (HSV)
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

CLASSES = ("pulpen", "penghapus", "tipex", "gunting", "lakban")

CLASS_COLORS: Dict[str, Tuple[int, int, int]] = {
    "pulpen": (255, 180, 0),
    "penghapus": (0, 210, 100),
    "tipex": (0, 165, 255),
    "gunting": (200, 80, 255),
    "lakban": (80, 230, 255),
    "tidak_dikenal": (128, 128, 128),
}


@dataclass
class ObjectFeatures:
    area: float
    perimeter: float
    aspect_ratio: float
    circularity: float
    solidity: float
    rectangularity: float
    eccentricity: float
    num_holes: int
    euler_number: int
    hole_area_ratio: float
    mean_h: float
    mean_s: float
    mean_v: float
    hu0: float
    centroid: Tuple[int, int]
    bbox: Tuple[int, int, int, int]


@dataclass
class DetectedObject:
    label: str
    features: ObjectFeatures
    contour: np.ndarray


@dataclass
class PipelineStages:
    resized_bgr: np.ndarray
    normalized_gray: np.ndarray
    segmented_binary: np.ndarray
    morphology_binary: np.ndarray


def resize_max_dim(image: np.ndarray, max_dim: int = 1000) -> np.ndarray:
    """Menyamakan skala maksimum citra agar parameter morfologi konsisten."""
    h, w = image.shape[:2]
    scale = max_dim / float(max(h, w))
    if scale >= 1.0:
        return image.copy()
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)


def preprocess_and_segment(
    bgr_image: np.ndarray,
    max_dim: int = 1000,
    morph_ksize: int = 5,
) -> PipelineStages:
    """
    Menjalankan tahap 1 (Pra-pemrosesan & Segmentasi) dan tahap 2 (Morfologi Biner).
    Dirancang untuk objek kontras di atas latar polos (mis. kertas HVS putih)
    dengan pencahayaan tidak merata atau bayangan tipis.
    """
    resized = resize_max_dim(bgr_image, max_dim=max_dim)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # Estimasi latar pencahayaan dengan blur skala besar untuk meratakan bayangan tipis
    bg_ksize = max(51, (min(resized.shape[:2]) // 8) | 1)
    bg_illum = cv2.GaussianBlur(gray, (bg_ksize, bg_ksize), 0)
    normalized = cv2.divide(gray, bg_illum, scale=255)

    # Reduksi derau halus sebelum Otsu thresholding
    blurred = cv2.GaussianBlur(normalized, (5, 5), 0)
    _, seg_gray = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    # Gabungkan dengan kanal Saturasi (HSV) agar objek berwarna terang tetap tersegmentasi
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
    _, seg_sat = cv2.threshold(hsv[:, :, 1], 45, 255, cv2.THRESH_BINARY)
    segmented = cv2.bitwise_or(seg_gray, seg_sat)

    # Tahap 2: Operasi Morfologi Biner (Closing menutup pantulan kilap, Opening hapus noise)
    k = max(3, morph_ksize | 1)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    morph = cv2.morphologyEx(segmented, cv2.MORPH_CLOSE, kernel, iterations=2)
    morph = cv2.morphologyEx(morph, cv2.MORPH_OPEN, kernel, iterations=1)

    return PipelineStages(
        resized_bgr=resized,
        normalized_gray=normalized,
        segmented_binary=segmented,
        morphology_binary=morph,
    )


def extract_features_from_mask(
    stages: PipelineStages,
    min_area: float = 1500.0,
) -> List[Tuple[np.ndarray, ObjectFeatures]]:
    """
    Mengekstrak kontur terluar beserta jumlah lubang (hierarki RETR_CCOMP)
    dan seluruh deskriptor geometri & warna tiap objek.
    """
    morph = stages.morphology_binary
    img_h, img_w = morph.shape[:2]
    hsv = cv2.cvtColor(stages.resized_bgr, cv2.COLOR_BGR2HSV)

    contours, hierarchy = cv2.findContours(
        morph, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE
    )
    if not contours or hierarchy is None:
        return []

    hier = hierarchy[0]
    results: List[Tuple[np.ndarray, ObjectFeatures]] = []

    for idx, cnt in enumerate(contours):
        # Hanya proses kontur terluar (parent == -1)
        if hier[idx][3] != -1:
            continue

        outer_area = float(cv2.contourArea(cnt))
        if outer_area < min_area:
            continue

        x_b, y_b, bw_b, bh_b = cv2.boundingRect(cnt)
        # Abaikan garis bayangan tipis di tepi kanvas
        touches_border = (
            x_b <= 2 or y_b <= 2 or (x_b + bw_b) >= (img_w - 2) or (y_b + bh_b) >= (img_h - 2)
        )
        if touches_border and min(bw_b, bh_b) <= 18:
            continue

        # Hitung lubang (child contours) yang cukup signifikan
        num_holes = 0
        total_hole_area = 0.0
        child_idx = hier[idx][2]
        while child_idx != -1:
            h_area = float(cv2.contourArea(contours[child_idx]))
            if h_area >= max(40.0, 0.015 * outer_area):
                num_holes += 1
                total_hole_area += h_area
            child_idx = hier[child_idx][0]

        net_area = max(1.0, outer_area - total_hole_area)
        perimeter = float(cv2.arcLength(cnt, True))
        if perimeter <= 0.0:
            continue

        circularity = (4.0 * math.pi * outer_area) / (perimeter * perimeter)
        hull = cv2.convexHull(cnt)
        hull_area = float(cv2.contourArea(hull))
        solidity = net_area / hull_area if hull_area > 0.0 else 0.0

        (_, _), (w, h), _ = cv2.minAreaRect(cnt)
        if w <= 0.0 or h <= 0.0:
            continue
        aspect_ratio = max(w, h) / min(w, h)
        rectangularity = outer_area / (w * h)

        eccentricity = 0.0
        if len(cnt) >= 5:
            (_, _), (ma, MA), _ = cv2.fitEllipse(cnt)
            if MA > 0.0:
                ratio = min(ma, MA) / max(ma, MA)
                eccentricity = math.sqrt(max(0.0, 1.0 - ratio * ratio))

        hole_area_ratio = total_hole_area / outer_area if outer_area > 0.0 else 0.0
        euler_number = 1 - num_holes

        # Mask objek (termasuk pengurangan lubang) untuk Color Moment (mean HSV)
        obj_mask = np.zeros(morph.shape, dtype=np.uint8)
        cv2.drawContours(obj_mask, [cnt], -1, 255, -1)
        c_idx = hier[idx][2]
        while c_idx != -1:
            if cv2.contourArea(contours[c_idx]) >= max(40.0, 0.015 * outer_area):
                cv2.drawContours(obj_mask, [contours[c_idx]], -1, 0, -1)
            c_idx = hier[c_idx][0]

        mean_h, mean_s, mean_v, _ = cv2.mean(hsv, mask=obj_mask)

        moments = cv2.moments(cnt)
        hu = cv2.HuMoments(moments).flatten()
        hu0 = -math.copysign(1.0, hu[0]) * math.log10(abs(hu[0])) if hu[0] != 0.0 else 0.0

        x, y, bw, bh = cv2.boundingRect(cnt)
        if moments["m00"] > 0.0:
            cx = int(round(moments["m10"] / moments["m00"]))
            cy = int(round(moments["m01"] / moments["m00"]))
        else:
            cx = x + bw // 2
            cy = y + bh // 2

        feats = ObjectFeatures(
            area=net_area,
            perimeter=perimeter,
            aspect_ratio=aspect_ratio,
            circularity=circularity,
            solidity=solidity,
            rectangularity=rectangularity,
            eccentricity=eccentricity,
            num_holes=num_holes,
            euler_number=euler_number,
            hole_area_ratio=hole_area_ratio,
            mean_h=mean_h,
            mean_s=mean_s,
            mean_v=mean_v,
            hu0=hu0,
            centroid=(cx, cy),
            bbox=(x, y, bw, bh),
        )
        results.append((cnt, feats))

    # Urutkan dari atas ke bawah, kiri ke kanan
    results.sort(key=lambda item: (item[1].bbox[1] // 60, item[1].bbox[0]))
    return results


def load_bgr_image(image_path: str) -> np.ndarray:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"File citra tidak ditemukan: {image_path}")
    bgr = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError(f"Gagal membaca file citra: {image_path}")
    return bgr
