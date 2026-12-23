"""
Skrip evaluasi batch untuk menguji akurasi object_detector.py terhadap seluruh
citra testing dunia nyata (dataset/testing/ground_truth.json) dan menyimpan
hasil overlay ke outputs/testing/.
"""

from __future__ import annotations

import json
import os

import cv2

from object_detector import detect_objects, format_output, render_overlay
from pipeline import CLASSES, load_bgr_image


def main() -> int:
    gt_file = os.path.join("dataset", "testing", "ground_truth.json")
    if not os.path.isfile(gt_file):
        print(f"File ground truth tidak ditemukan: {gt_file}")
        return 1

    with open(gt_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    os.makedirs(os.path.join("outputs", "testing"), exist_ok=True)

    passed_images = 0
    total_objects_gt = 0
    correct_objects = 0

    for item in items:
        img_path = item["file"]
        gt = item["ground_truth"]

        bgr = load_bgr_image(img_path)
        counts, detections, stages = detect_objects(bgr)
        overlay = render_overlay(stages.resized_bgr, detections)

        base = os.path.splitext(os.path.basename(img_path))[0]
        cv2.imwrite(os.path.join("outputs", "testing", f"{base}_hasil.png"), overlay)

        is_match = all(counts.get(c, 0) == gt.get(c, 0) for c in CLASSES)
        if is_match:
            passed_images += 1

        for c in CLASSES:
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
                    f"     #{idx} {det.label:<10} area={f.area:7.1f} AR={f.aspect_ratio:5.2f} "
                    f"circ={f.circularity:.3f} sol={f.solidity:.3f} rect={f.rectangularity:.3f} "
                    f"holes={f.num_holes} bbox={f.bbox}"
                )

    acc = 100.0 * correct_objects / total_objects_gt if total_objects_gt else 0.0
    print(
        f"\nRingkasan: {passed_images}/{len(items)} gambar 100% sesuai "
        f"(objek tepat: {correct_objects}/{total_objects_gt} = {acc:.1f}%)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
