"""
Skrip Kalibrasi & Feature Profiling (Tahap 2).
Membaca minimal 3 foto kalibrasi per kelas dari folder:
  dataset/kalibrasi/<nama_kelas>/*.jpg|jpeg|png
Menghitung rentang nilai fitur (min, max, rata-rata) untuk masing-masing kelas
dan menyimpannya ke calibration_profile.json untuk kalibrasi rule-based detector.
"""

from __future__ import annotations

import argparse
import json
import os
from typing import Dict, List

import numpy as np

from pipeline import (
    CLASSES,
    ObjectFeatures,
    extract_features_from_mask,
    load_bgr_image,
    preprocess_and_segment,
)

VALID_EXTS = (".png", ".jpg", ".jpeg")
FEATURE_KEYS = (
    "aspect_ratio",
    "circularity",
    "solidity",
    "rectangularity",
    "eccentricity",
    "num_holes",
    "euler_number",
    "hole_area_ratio",
    "mean_h",
    "mean_s",
    "mean_v",
    "hu0",
)


def summarize_class(samples: List[ObjectFeatures]) -> Dict[str, Dict[str, float]]:
    summary: Dict[str, Dict[str, float]] = {}
    for key in FEATURE_KEYS:
        vals = np.array([float(getattr(s, key)) for s in samples], dtype=np.float64)
        summary[key] = {
            "min": float(np.min(vals)),
            "max": float(np.max(vals)),
            "mean": float(np.mean(vals)),
            "std": float(np.std(vals)),
        }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Feature profiler untuk kalibrasi Tahap 2.")
    parser.add_argument(
        "--kalibrasi-dir",
        default="dataset/kalibrasi",
        help="Folder berisi subfolder per kelas (default: dataset/kalibrasi).",
    )
    parser.add_argument(
        "--out",
        default="calibration_profile.json",
        help="Path output JSON profil fitur (default: calibration_profile.json).",
    )
    parser.add_argument(
        "--min-area",
        type=float,
        default=400.0,
        help="Luas kontur minimum (piksel pada citra ter-resize 1000px).",
    )
    args = parser.parse_args()

    profile: Dict[str, Dict[str, Dict[str, float]]] = {}
    print("=== HASIL FEATURE PROFILING KALIBRASI ===")

    for cls in CLASSES:
        cls_dir = os.path.join(args.kalibrasi_dir, cls)
        if not os.path.isdir(cls_dir):
            print(f"[PERINGATAN] Folder tidak ditemukan: {cls_dir}")
            continue

        files = sorted(
            f for f in os.listdir(cls_dir) if f.lower().endswith(VALID_EXTS)
        )
        if not files:
            print(f"[PERINGATAN] Belum ada foto kalibrasi di: {cls_dir}")
            continue

        samples: List[ObjectFeatures] = []
        for fname in files:
            fpath = os.path.join(cls_dir, fname)
            bgr = load_bgr_image(fpath)
            stages = preprocess_and_segment(bgr)
            objs = extract_features_from_mask(stages, min_area=args.min_area)
            if not objs:
                print(f"  [!] Tidak ada objek terdeteksi di {fpath}")
                continue
            # Ambil objek terbesar pada foto kalibrasi tunggal
            _, best_feat = max(objs, key=lambda item: item[1].area)
            samples.append(best_feat)
            print(
                f"  [{cls}] {fname}: AR={best_feat.aspect_ratio:.2f} | "
                f"Circ={best_feat.circularity:.3f} | Sol={best_feat.solidity:.3f} | "
                f"Rect={best_feat.rectangularity:.3f} | Holes={best_feat.num_holes} | "
                f"Hue={best_feat.mean_h:.1f}"
            )

        if samples:
            profile[cls] = summarize_class(samples)

    if not profile:
        print("\nBelum ada sampel yang berhasil diprofilkan. Silakan isi foto ke dataset/kalibrasi/<kelas>/ terlebih dahulu.")
        return 1

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    print(f"\nProfil kalibrasi disimpan ke: {args.out}")
    print("\nRingkasan Rentang Fitur (Min - Max) per Kelas:")
    header = f"{'Kelas':<13} | {'AspectRatio':<13} | {'Circularity':<13} | {'Solidity':<13} | {'Rect':<13} | {'Holes':<7}"
    print(header)
    print("-" * len(header))
    for cls, stats in profile.items():
        ar = f"{stats['aspect_ratio']['min']:.2f}-{stats['aspect_ratio']['max']:.2f}"
        ci = f"{stats['circularity']['min']:.2f}-{stats['circularity']['max']:.2f}"
        so = f"{stats['solidity']['min']:.2f}-{stats['solidity']['max']:.2f}"
        re = f"{stats['rectangularity']['min']:.2f}-{stats['rectangularity']['max']:.2f}"
        ho = f"{stats['num_holes']['min']:.0f}-{stats['num_holes']['max']:.0f}"
        print(f"{cls:<13} | {ar:<13} | {ci:<13} | {so:<13} | {re:<13} | {ho:<7}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
