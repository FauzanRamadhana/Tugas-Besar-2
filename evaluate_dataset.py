"""
Skrip evaluasi batch untuk menguji akurasi shape_detector.py terhadap seluruh
dataset uji mandiri (dataset/ground_truth.json) dan menyimpan citra overlay.
"""

from __future__ import annotations

import json
import os
import sys

import cv2

from shape_detector import (
    SHAPE_CLASSES,
    detect_shapes,
    format_output,
    load_binary_image,
    render_overlay,
)


def main() -> int:
    gt_file = os.path.join("dataset", "ground_truth.json")
    if not os.path.isfile(gt_file):
        print("dataset/ground_truth.json belum ada. Jalankan generate_dataset.py dulu.")
        return 1

    with open(gt_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    os.makedirs("outputs", exist_ok=True)

    passed_images = 0
    total_objects_gt = 0
    correct_objects = 0

    for item in items:
        img_path = item["file"]
        gt = item["ground_truth"]

        _, binary = load_binary_image(img_path)
        counts, detections = detect_shapes(binary)
        overlay = render_overlay(binary, detections)

        base_name = os.path.splitext(os.path.basename(img_path))[0]
        out_path = os.path.join("outputs", f"{base_name}_hasil.png")
        cv2.imwrite(out_path, overlay)

        is_match = all(counts.get(c, 0) == gt.get(c, 0) for c in SHAPE_CLASSES)
        if is_match:
            passed_images += 1

        for c in SHAPE_CLASSES:
            total_objects_gt += gt.get(c, 0)
            correct_objects += min(counts.get(c, 0), gt.get(c, 0))

        status = "PASS" if is_match else "FAIL"
        print(f"[{status}] {img_path}")
        print(f"   {format_output(counts)}")
        if not is_match:
            print(f"   Expected: {gt}")
            for idx, det in enumerate(detections, start=1):
                f = det.features
                print(
                    f"     #{idx} {det.label} (v_c={f.vertices_coarse}, v_f={f.vertices_fine}, "
                    f"circ={f.circularity:.3f}, sol={f.solidity:.3f}, rect={f.rectangularity:.3f}, "
                    f"c_fill={f.circle_fill_ratio:.3f}, t_fill={f.triangle_fill_ratio:.3f})"
                )

    print(
        f"\nRingkasan: {passed_images}/{len(items)} gambar 100% sesuai "
        f"(total objek terklasifikasi tepat: {correct_objects}/{total_objects_gt})."
    )
    return 0 if passed_images == len(items) else 1


if __name__ == "__main__":
    raise SystemExit(main())
