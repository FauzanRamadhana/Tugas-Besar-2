"""
Program Deteksi dan Klasifikasi Objek Dunia Nyata (Tugas Besar 2 Tahap 2).
Domain: Alat Tulis Kantor (pulpen, penghapus, tipex, gunting, lakban)

Pendekatan: Pengolahan citra klasik berbasis aturan (rule-based) dari fitur
morfologi, geometri, topologi (Euler/lubang), dan warna (tanpa ML/DL).
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Dict, List, Optional

import cv2
import numpy as np

from pipeline import (
    CLASS_COLORS,
    CLASSES,
    DetectedObject,
    ObjectFeatures,
    PipelineStages,
    extract_features_from_mask,
    load_bgr_image,
    preprocess_and_segment,
)


def classify_object_rule_based(f: ObjectFeatures) -> str:
    """
    Klasifikasi rule-based terkalibrasi berdasarkan profil fitur 15 foto kalibrasi:
    - gunting   : Holes=2, Sol=0.42-0.53, Circ=0.15-0.23, AR=2.21-2.37
    - lakban    : Holes=1, Circ=0.82-0.84, Sol=0.49-0.52, AR=1.21-1.23
    - pulpen    : Holes=0, AR=9.82-16.32, Circ=0.14-0.23, Sol=0.89-0.94
    - penghapus : Holes=0, AR=2.22-5.11, Rect=0.88-0.93, Sol=0.97-0.98
    - tipex     : Holes=0, AR=1.56-2.02, Rect=0.68-0.69, Circ=0.62-0.67
    """
    # 1. Gunting: 2 lubang pegangan (atau 1 lubang jika salah satu terpotong/tertutup namun tetap memanjang & non-konveks)
    if f.num_holes >= 2 and f.aspect_ratio >= 1.5 and f.solidity < 0.75:
        return "gunting"
    if f.num_holes == 1 and f.aspect_ratio >= 1.8 and f.solidity < 0.65:
        return "gunting"

    # 2. Lakban: 1 lubang besar di tengah, bulat (circularity tinggi, AR mendekati 1)
    if f.num_holes == 1 and f.circularity >= 0.60 and f.aspect_ratio <= 1.50:
        return "lakban"

    # 3. Pulpen: sangat memanjang & ramping (AR jauh di atas penghapus)
    if f.aspect_ratio >= 7.0 and f.eccentricity >= 0.96:
        return "pulpen"

    # 4. Penghapus: balok padat persegi panjang (Rect >= 0.80, Sol >= 0.94, tanpa lubang)
    if f.num_holes == 0 and f.rectangularity >= 0.80 and f.solidity >= 0.93 and f.aspect_ratio >= 1.8:
        return "penghapus"

    # 5. Tipe-X (correction tape): kapsul/oval padat (Rect ~ 0.68-0.78, Circ >= 0.55)
    if f.num_holes == 0 and f.aspect_ratio < 3.5 and f.rectangularity < 0.80:
        return "tipex"

    # Fallback aturan terdekat jika ada sedikit noise/distorsi cahaya
    if f.aspect_ratio >= 6.0:
        return "pulpen"
    if f.num_holes == 1 and f.aspect_ratio <= 1.6:
        return "lakban"
    if f.rectangularity >= 0.80 and f.solidity >= 0.90:
        return "penghapus"

    return "tipex"


def detect_objects(
    bgr_image: np.ndarray,
    min_area: float = 1500.0,
    morph_ksize: int = 5,
) -> tuple[Dict[str, int], List[DetectedObject], PipelineStages]:
    stages = preprocess_and_segment(bgr_image, morph_ksize=morph_ksize)
    raw_objects = extract_features_from_mask(stages, min_area=min_area)

    counts: Dict[str, int] = {cls: 0 for cls in CLASSES}
    detections: List[DetectedObject] = []

    for cnt, feats in raw_objects:
        label = classify_object_rule_based(feats)
        if label in counts:
            counts[label] += 1
        detections.append(DetectedObject(label=label, features=feats, contour=cnt))

    return counts, detections, stages


def format_output(counts: Dict[str, int]) -> str:
    parts = [f"{cls}={counts.get(cls, 0)}" for cls in CLASSES]
    return "Hasil Deteksi Objek: " + "; ".join(parts)


def render_overlay(bgr_image: np.ndarray, detections: List[DetectedObject]) -> np.ndarray:
    vis = bgr_image.copy()
    for idx, det in enumerate(detections, start=1):
        color = CLASS_COLORS.get(det.label, CLASS_COLORS["tidak_dikenal"])
        cv2.drawContours(vis, [det.contour], -1, color, 3)

        cx, cy = det.features.centroid
        _, y, _, _ = det.features.bbox
        text = f"#{idx} {det.label}"

        font = cv2.FONT_HERSHEY_SIMPLEX
        scale, thickness = 0.65, 2
        (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)

        tx = max(6, min(cx - tw // 2, vis.shape[1] - tw - 8))
        ty = y - 10 if y - th - 12 > 0 else cy + th // 2

        cv2.rectangle(
            vis,
            (tx - 4, ty - th - 4),
            (tx + tw + 4, ty + baseline + 3),
            (20, 20, 20),
            -1,
        )
        cv2.putText(vis, text, (tx, ty), font, scale, color, thickness, cv2.LINE_AA)
    return vis


def save_pipeline_visuals(
    stages: PipelineStages,
    overlay: np.ndarray,
    out_dir: str,
    stem: str,
) -> None:
    os.makedirs(out_dir, exist_ok=True)
    cv2.imwrite(os.path.join(out_dir, f"{stem}_1_asli.png"), stages.resized_bgr)
    cv2.imwrite(os.path.join(out_dir, f"{stem}_2_normalisasi.png"), stages.normalized_gray)
    cv2.imwrite(os.path.join(out_dir, f"{stem}_3_segmentasi.png"), stages.segmented_binary)
    cv2.imwrite(os.path.join(out_dir, f"{stem}_4_morfologi.png"), stages.morphology_binary)
    cv2.imwrite(os.path.join(out_dir, f"{stem}_5_hasil_akhir.png"), overlay)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deteksi dan klasifikasi 5 objek ATK dunia nyata (klasik rule-based)."
    )
    parser.add_argument("image", help="Path menuju foto input (.png, .jpg, .jpeg).")
    parser.add_argument("-o", "--output", default=None, help="Path simpan citra overlay.")
    parser.add_argument(
        "--pipeline-dir",
        default=None,
        help="Folder untuk menyimpan tahapan pipeline (untuk dokumentasi laporan).",
    )
    parser.add_argument("--min-area", type=float, default=1500.0, help="Luas kontur minimum (default: 1500).")
    parser.add_argument("--morph-ksize", type=int, default=5, help="Ukuran kernel morfologi (default: 5).")
    parser.add_argument("-v", "--verbose", action="store_true", help="Tampilkan rincian fitur tiap objek.")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    try:
        bgr = load_bgr_image(args.image)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    counts, detections, stages = detect_objects(
        bgr, min_area=args.min_area, morph_ksize=args.morph_ksize
    )
    print(format_output(counts))

    if args.verbose:
        print(f"\nRincian objek terdeteksi ({len(detections)} objek):")
        for idx, det in enumerate(detections, start=1):
            f = det.features
            print(
                f"  [{idx}] {det.label:<12} | area={f.area:8.1f} | AR={f.aspect_ratio:5.2f} | "
                f"circ={f.circularity:.3f} | sol={f.solidity:.3f} | rect={f.rectangularity:.3f} | "
                f"ecc={f.eccentricity:.3f} | holes={f.num_holes} | hue={f.mean_h:5.1f}"
            )

    if args.output or args.pipeline_dir:
        overlay = render_overlay(stages.resized_bgr, detections)
        if args.output:
            out_dir = os.path.dirname(args.output)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            cv2.imwrite(args.output, overlay)
        if args.pipeline_dir:
            stem = os.path.splitext(os.path.basename(args.image))[0]
            save_pipeline_visuals(stages, overlay, args.pipeline_dir, stem)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
