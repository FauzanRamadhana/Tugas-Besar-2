"""
Web Demo Server untuk Tugas Besar 2 (Tahap 2) - Real-World Object Detection.
Menggunakan Flask dan langsung memanggil pipeline klasik di pipeline.py & object_detector.py.
"""

from __future__ import annotations

import base64
import json
import os
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

from object_detector import detect_objects, format_output, render_overlay
from pipeline import CLASSES, load_bgr_image, resize_max_dim

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_TESTING_DIR = os.path.join(BASE_DIR, "dataset", "testing")
GROUND_TRUTH_PATH = os.path.join(DATASET_TESTING_DIR, "ground_truth.json")
CALIBRATION_PATH = os.path.join(BASE_DIR, "calibration_profile.json")

CLASS_RULES: Dict[str, str] = {
    "pulpen": "AR >= 7.0, Ecc >= 0.96, Holes = 0",
    "penghapus": "Rect >= 0.80, Sol >= 0.93, AR >= 1.8, Holes = 0",
    "tipex": "Rect < 0.80, AR < 3.5, Holes = 0",
    "gunting": "Holes >= 2, AR >= 1.5, Sol < 0.75",
    "lakban": "Holes = 1, Circ >= 0.60, AR <= 1.50",
}

app = Flask(__name__, template_folder="templates", static_folder="static")


def _encode_image(img: np.ndarray, as_png: bool = False) -> str:
    ext = ".png" if as_png else ".jpg"
    params = [] if as_png else [int(cv2.IMWRITE_JPEG_QUALITY), 88]
    ok, buf = cv2.imencode(ext, img, params)
    if not ok:
        raise ValueError("Gagal mengodekan gambar hasil.")
    mime = "image/png" if as_png else "image/jpeg"
    b64 = base64.b64encode(buf.tobytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _load_ground_truth() -> List[Dict[str, Any]]:
    if not os.path.isfile(GROUND_TRUTH_PATH):
        return []
    with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _resolve_sample_path(rel_path: str) -> Optional[str]:
    norm_rel = os.path.normpath(rel_path).replace("\\", "/")
    full_path = os.path.abspath(os.path.join(BASE_DIR, norm_rel))
    dataset_root = os.path.abspath(os.path.join(BASE_DIR, "dataset"))
    if not full_path.startswith(dataset_root + os.sep):
        return None
    if not os.path.isfile(full_path):
        return None
    return full_path


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/samples", methods=["GET"])
def api_samples():
    items = _load_ground_truth()
    samples = []
    for item in items:
        rel_file = item["file"]
        gt = item["ground_truth"]
        samples.append(
            {
                "id": os.path.basename(rel_file),
                "file": rel_file,
                "ground_truth": gt,
                "total_objects": sum(gt.values()),
            }
        )
    return jsonify({"classes": list(CLASSES), "samples": samples})


@app.route("/api/preview", methods=["GET"])
def api_preview():
    sample_rel = request.args.get("sample", "").strip()
    full_path = _resolve_sample_path(sample_rel)
    if full_path is None:
        return jsonify({"error": "Sampel tidak ditemukan."}), 404
    bgr = resize_max_dim(load_bgr_image(full_path), max_dim=1000)
    ok, buf = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
    if not ok:
        return jsonify({"error": "Gagal membaca pratinjau."}), 500
    return Response(buf.tobytes(), mimetype="image/jpeg")


@app.route("/api/calibration", methods=["GET"])
def api_calibration():
    if not os.path.isfile(CALIBRATION_PATH):
        return jsonify({"error": "File calibration_profile.json tidak ditemukan."}), 404

    with open(CALIBRATION_PATH, "r", encoding="utf-8") as f:
        profile = json.load(f)

    ordered = []
    for cls in CLASSES:
        if cls not in profile:
            continue
        p = profile[cls]
        ordered.append(
            {
                "name": cls,
                "rule": CLASS_RULES.get(cls, ""),
                "aspect_ratio": [round(p["aspect_ratio"]["min"], 2), round(p["aspect_ratio"]["max"], 2)],
                "circularity": [round(p["circularity"]["min"], 2), round(p["circularity"]["max"], 2)],
                "solidity": [round(p["solidity"]["min"], 2), round(p["solidity"]["max"], 2)],
                "rectangularity": [round(p["rectangularity"]["min"], 2), round(p["rectangularity"]["max"], 2)],
                "num_holes": [int(p["num_holes"]["min"]), int(p["num_holes"]["max"])],
            }
        )
    return jsonify({"classes": ordered})


@app.route("/api/detect", methods=["POST"])
def api_detect():
    try:
        morph_ksize = int(request.form.get("morph_ksize", 5))
        min_area = float(request.form.get("min_area", 1500.0))
    except ValueError:
        return jsonify({"error": "Parameter morph_ksize atau min_area tidak valid."}), 400

    morph_ksize = max(3, min(31, morph_ksize))
    if morph_ksize % 2 == 0:
        morph_ksize += 1
    min_area = max(100.0, min(50000.0, min_area))

    bgr: Optional[np.ndarray] = None
    source_name = ""
    ground_truth: Optional[Dict[str, int]] = None

    if "file" in request.files and request.files["file"].filename:
        uploaded = request.files["file"]
        source_name = uploaded.filename
        raw_bytes = uploaded.read()
        arr = np.frombuffer(raw_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if bgr is None:
            return jsonify({"error": "Format gambar tidak dapat dibaca."}), 400
    else:
        sample_rel = request.form.get("sample", "").strip()
        if not sample_rel:
            return jsonify({"error": "Pilih citra uji atau upload foto terlebih dahulu."}), 400
        full_path = _resolve_sample_path(sample_rel)
        if full_path is None:
            return jsonify({"error": f"Sampel tidak ditemukan: {sample_rel}"}), 404
        source_name = os.path.basename(full_path)
        bgr = load_bgr_image(full_path)

        for item in _load_ground_truth():
            if os.path.basename(item["file"]) == source_name:
                ground_truth = item["ground_truth"]
                break

    counts, detections, stages = detect_objects(
        bgr, min_area=min_area, morph_ksize=morph_ksize
    )
    overlay = render_overlay(stages.resized_bgr, detections)

    is_match: Optional[bool] = None
    if ground_truth is not None:
        is_match = all(counts.get(c, 0) == ground_truth.get(c, 0) for c in CLASSES)

    det_list = []
    for idx, det in enumerate(detections, start=1):
        f = det.features
        det_list.append(
            {
                "id": idx,
                "label": det.label,
                "area": round(f.area, 1),
                "aspect_ratio": round(f.aspect_ratio, 2),
                "circularity": round(f.circularity, 3),
                "solidity": round(f.solidity, 3),
                "rectangularity": round(f.rectangularity, 3),
                "eccentricity": round(f.eccentricity, 3),
                "num_holes": f.num_holes,
            }
        )

    return jsonify(
        {
            "source": source_name,
            "params": {"morph_ksize": morph_ksize, "min_area": min_area},
            "formatted_output": format_output(counts),
            "counts": counts,
            "ground_truth": ground_truth,
            "is_match": is_match,
            "total_detected": len(detections),
            "detections": det_list,
            "stages": {
                "asli": _encode_image(stages.resized_bgr, as_png=False),
                "normalisasi": _encode_image(stages.normalized_gray, as_png=False),
                "segmentasi": _encode_image(stages.segmented_binary, as_png=True),
                "morfologi": _encode_image(stages.morphology_binary, as_png=True),
                "hasil": _encode_image(overlay, as_png=False),
            },
        }
    )


@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    payload = request.get_json(silent=True) or {}
    morph_ksize = int(payload.get("morph_ksize", 5))
    min_area = float(payload.get("min_area", 1500.0))

    morph_ksize = max(3, min(31, morph_ksize))
    if morph_ksize % 2 == 0:
        morph_ksize += 1
    min_area = max(100.0, min(50000.0, min_area))

    items = _load_ground_truth()
    results = []
    passed_images = 0
    total_gt = 0
    correct_objects = 0

    for item in items:
        rel_file = item["file"]
        gt = item["ground_truth"]
        full_path = _resolve_sample_path(rel_file)
        if full_path is None:
            continue

        bgr = load_bgr_image(full_path)
        counts, _, _ = detect_objects(bgr, min_area=min_area, morph_ksize=morph_ksize)
        is_match = all(counts.get(c, 0) == gt.get(c, 0) for c in CLASSES)
        if is_match:
            passed_images += 1

        img_gt = sum(gt.values())
        img_correct = sum(min(counts.get(c, 0), gt.get(c, 0)) for c in CLASSES)
        total_gt += img_gt
        correct_objects += img_correct

        results.append(
            {
                "id": os.path.basename(rel_file),
                "file": rel_file,
                "formatted_output": format_output(counts),
                "counts": counts,
                "ground_truth": gt,
                "is_match": is_match,
                "matched_objects": img_correct,
                "total_objects": img_gt,
            }
        )

    accuracy = round(100.0 * correct_objects / total_gt, 1) if total_gt else 0.0
    return jsonify(
        {
            "params": {"morph_ksize": morph_ksize, "min_area": min_area},
            "passed_images": passed_images,
            "total_images": len(results),
            "correct_objects": correct_objects,
            "total_objects": total_gt,
            "accuracy_pct": accuracy,
            "results": results,
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
