"""
Web Demo Server untuk Tugas Besar 2 (Tahap 1 & Tahap 2) - Pengolahan Citra Digital.
Tahap 1: Deteksi Bentuk Geometri 2D (shape_detector.py)
Tahap 2: Deteksi Objek Dunia Nyata ATK (pipeline.py & object_detector.py)
"""

from __future__ import annotations

import base64
import json
import os
import sys
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
for p in (BASE_DIR, ROOT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import shape_detector as sd  # noqa: E402
from object_detector import detect_objects, format_output as format_t2_output, render_overlay as render_t2_overlay  # noqa: E402
from pipeline import CLASSES as T2_CLASSES, load_bgr_image, resize_max_dim  # noqa: E402

T1_GT_PATH = os.path.join(ROOT_DIR, "dataset", "ground_truth.json")
T2_GT_PATH = os.path.join(BASE_DIR, "dataset", "testing", "ground_truth.json")
CALIBRATION_PATH = os.path.join(BASE_DIR, "calibration_profile.json")

T1_CLASS_RULES: List[Dict[str, Any]] = [
    {
        "name": "lingkaran",
        "rule": "Circ >= 0.80, c_fill >= 0.87, AR <= 1.25, v_fine >= 7",
        "metrics": [("Circularity", ">= 0.80"), ("Circle Fill", ">= 0.87"), ("Aspect Ratio", "<= 1.25"), ("Vertices Fine", ">= 7")],
    },
    {
        "name": "segitiga",
        "rule": "v_coarse = 3 atau v_fine = 3 atau t_fill >= 0.88",
        "metrics": [("Vertices", "3 sudut"), ("Triangle Fill", ">= 0.88"), ("Rectangularity", "< 0.72"), ("Solidity", ">= 0.85")],
    },
    {
        "name": "kotak",
        "rule": "(v_coarse = 4 atau v_fine = 4) dan Rect >= 0.78",
        "metrics": [("Vertices", "4 sudut"), ("Rectangularity", ">= 0.78"), ("Solidity", "~ 1.00"), ("Rotasi", "Invarian")],
    },
    {
        "name": "bintang",
        "rule": "Sol < 0.82 atau (defects >= 4 dan Sol < 0.95)",
        "metrics": [("Solidity", "< 0.82 / < 0.95"), ("Defects", ">= 4 lekukan"), ("Circularity", "< 0.65"), ("Tipe", "Non-konveks")],
    },
    {
        "name": "segienam",
        "rule": "v_coarse = 6 atau (v_fine = 6 dan c_fill < 0.90)",
        "metrics": [("Vertices", "6 sudut"), ("Circle Fill", "< 0.90"), ("Circularity", "~ 0.90"), ("Prioritas", "Sebelum lingkaran")],
    },
]

T2_CLASS_RULES: Dict[str, str] = {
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


def _normalize_mode(raw: Optional[str]) -> str:
    return "tahap1" if (raw or "").strip().lower() == "tahap1" else "tahap2"


def _load_gt(mode: str) -> List[Dict[str, Any]]:
    path = T1_GT_PATH if mode == "tahap1" else T2_GT_PATH
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _resolve_sample_path(mode: str, rel_path: str) -> Optional[str]:
    base = ROOT_DIR if mode == "tahap1" else BASE_DIR
    norm_rel = os.path.normpath(rel_path).replace("\\", "/")
    full_path = os.path.abspath(os.path.join(base, norm_rel))
    allowed_root = os.path.abspath(os.path.join(base, "dataset"))
    if not full_path.startswith(allowed_root + os.sep):
        return None
    if not os.path.isfile(full_path):
        return None
    return full_path


def _binarize_t1_gray(gray: np.ndarray, threshold: int) -> np.ndarray:
    _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    border_pixels = np.concatenate([binary[0, :], binary[-1, :], binary[:, 0], binary[:, -1]])
    if np.mean(border_pixels == 255) > 0.75:
        binary = cv2.bitwise_not(binary)
    return binary


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/samples", methods=["GET"])
def api_samples():
    mode = _normalize_mode(request.args.get("mode"))
    classes = list(sd.SHAPE_CLASSES) if mode == "tahap1" else list(T2_CLASSES)
    items = _load_gt(mode)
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
    return jsonify({"mode": mode, "classes": classes, "samples": samples})


@app.route("/api/preview", methods=["GET"])
def api_preview():
    mode = _normalize_mode(request.args.get("mode"))
    sample_rel = request.args.get("sample", "").strip()
    full_path = _resolve_sample_path(mode, sample_rel)
    if full_path is None:
        return jsonify({"error": "Sampel tidak ditemukan."}), 404

    bgr = load_bgr_image(full_path)
    if mode == "tahap2":
        bgr = resize_max_dim(bgr, max_dim=1000)
        ok, buf = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        mime = "image/jpeg"
    else:
        ok, buf = cv2.imencode(".png", bgr)
        mime = "image/png"

    if not ok:
        return jsonify({"error": "Gagal membaca pratinjau."}), 500
    return Response(buf.tobytes(), mimetype=mime)


@app.route("/api/calibration", methods=["GET"])
def api_calibration():
    mode = _normalize_mode(request.args.get("mode"))
    if mode == "tahap1":
        return jsonify(
            {
                "mode": "tahap1",
                "title": "Aturan Deskriptor Geometri (Tahap 1)",
                "subtitle": "Klasifikasi rule-based 5 bentuk dasar 2D (shape_detector.py)",
                "badge": "5 kelas bentuk",
                "classes": T1_CLASS_RULES,
            }
        )

    if not os.path.isfile(CALIBRATION_PATH):
        return jsonify({"error": "File calibration_profile.json tidak ditemukan."}), 404

    with open(CALIBRATION_PATH, "r", encoding="utf-8") as f:
        profile = json.load(f)

    ordered = []
    for cls in T2_CLASSES:
        if cls not in profile:
            continue
        p = profile[cls]
        ordered.append(
            {
                "name": cls,
                "rule": T2_CLASS_RULES.get(cls, ""),
                "metrics": [
                    ("Aspect Ratio", f"{p['aspect_ratio']['min']:.2f} - {p['aspect_ratio']['max']:.2f}"),
                    ("Circularity", f"{p['circularity']['min']:.2f} - {p['circularity']['max']:.2f}"),
                    ("Solidity", f"{p['solidity']['min']:.2f} - {p['solidity']['max']:.2f}"),
                    ("Rectangularity", f"{p['rectangularity']['min']:.2f} - {p['rectangularity']['max']:.2f}"),
                    ("Jumlah Lubang", f"{int(p['num_holes']['min'])}"),
                ],
            }
        )
    return jsonify(
        {
            "mode": "tahap2",
            "title": "Profil Kalibrasi Fitur (Tahap 2)",
            "subtitle": "Rentang fitur dari 15 citra kalibrasi (3 sampel per kelas)",
            "badge": "5 kelas ATK",
            "classes": ordered,
        }
    )


@app.route("/api/detect", methods=["POST"])
def api_detect():
    mode = _normalize_mode(request.form.get("mode"))

    source_name = ""
    ground_truth: Optional[Dict[str, int]] = None
    bgr: Optional[np.ndarray] = None

    if "file" in request.files and request.files["file"].filename:
        uploaded = request.files["file"]
        source_name = uploaded.filename
        arr = np.frombuffer(uploaded.read(), dtype=np.uint8)
        bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if bgr is None:
            return jsonify({"error": "Format gambar tidak dapat dibaca."}), 400
    else:
        sample_rel = request.form.get("sample", "").strip()
        if not sample_rel:
            return jsonify({"error": "Pilih citra uji atau upload foto terlebih dahulu."}), 400
        full_path = _resolve_sample_path(mode, sample_rel)
        if full_path is None:
            return jsonify({"error": f"Sampel tidak ditemukan: {sample_rel}"}), 404
        source_name = os.path.basename(full_path)
        bgr = load_bgr_image(full_path)
        for item in _load_gt(mode):
            if os.path.basename(item["file"]) == source_name:
                ground_truth = item["ground_truth"]
                break

    if mode == "tahap1":
        try:
            threshold = int(request.form.get("threshold", 127))
            min_area = float(request.form.get("min_area", 35.0))
        except ValueError:
            return jsonify({"error": "Parameter threshold atau min_area tidak valid."}), 400

        threshold = max(0, min(255, threshold))
        min_area = max(5.0, min(50000.0, min_area))

        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        binary = _binarize_t1_gray(gray, threshold)
        counts, detections = sd.detect_shapes(binary, min_area=min_area)
        overlay = sd.render_overlay(binary, detections)

        is_match: Optional[bool] = None
        if ground_truth is not None:
            is_match = all(counts.get(c, 0) == ground_truth.get(c, 0) for c in sd.SHAPE_CLASSES)

        det_list = []
        for idx, det in enumerate(detections, start=1):
            f = det.features
            det_list.append(
                {
                    "id": idx,
                    "label": det.label,
                    "area": round(f.area, 1),
                    "vertices": f"{f.vertices_coarse} / {f.vertices_fine}",
                    "circularity": round(f.circularity, 3),
                    "solidity": round(f.solidity, 3),
                    "rectangularity": round(f.rectangularity, 3),
                    "defects": f.significant_defects,
                }
            )

        return jsonify(
            {
                "mode": "tahap1",
                "source": source_name,
                "formatted_output": sd.format_output(counts),
                "classes": list(sd.SHAPE_CLASSES),
                "counts": counts,
                "ground_truth": ground_truth,
                "is_match": is_match,
                "total_detected": len(detections),
                "detections": det_list,
                "stages": [
                    {"key": "asli", "short": "Asli", "title": "1. Citra Asli", "src": _encode_image(bgr, as_png=True)},
                    {"key": "biner", "short": "Binerisasi", "title": "2. Citra Biner", "src": _encode_image(binary, as_png=True)},
                    {"key": "hasil", "short": "Hasil Akhir", "title": "3. Hasil Deteksi Bentuk", "src": _encode_image(overlay, as_png=True)},
                ],
            }
        )

    # Tahap 2
    try:
        morph_ksize = int(request.form.get("morph_ksize", 5))
        min_area = float(request.form.get("min_area", 1500.0))
    except ValueError:
        return jsonify({"error": "Parameter morph_ksize atau min_area tidak valid."}), 400

    morph_ksize = max(3, min(31, morph_ksize))
    if morph_ksize % 2 == 0:
        morph_ksize += 1
    min_area = max(100.0, min(50000.0, min_area))

    counts, detections, stages = detect_objects(
        bgr, min_area=min_area, morph_ksize=morph_ksize
    )
    overlay = render_t2_overlay(stages.resized_bgr, detections)

    is_match = None
    if ground_truth is not None:
        is_match = all(counts.get(c, 0) == ground_truth.get(c, 0) for c in T2_CLASSES)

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
                "num_holes": f.num_holes,
            }
        )

    return jsonify(
        {
            "mode": "tahap2",
            "source": source_name,
            "formatted_output": format_t2_output(counts),
            "classes": list(T2_CLASSES),
            "counts": counts,
            "ground_truth": ground_truth,
            "is_match": is_match,
            "total_detected": len(detections),
            "detections": det_list,
            "stages": [
                {"key": "asli", "short": "Asli", "title": "1. Citra Asli", "src": _encode_image(stages.resized_bgr, as_png=False)},
                {"key": "normalisasi", "short": "Normalisasi", "title": "2. Normalisasi Pencahayaan", "src": _encode_image(stages.normalized_gray, as_png=False)},
                {"key": "segmentasi", "short": "Segmentasi", "title": "3. Segmentasi Biner", "src": _encode_image(stages.segmented_binary, as_png=True)},
                {"key": "morfologi", "short": "Morfologi", "title": "4. Morfologi Biner", "src": _encode_image(stages.morphology_binary, as_png=True)},
                {"key": "hasil", "short": "Hasil Akhir", "title": "5. Hasil Deteksi Akhir", "src": _encode_image(overlay, as_png=False)},
            ],
        }
    )


@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    payload = request.get_json(silent=True) or {}
    mode = _normalize_mode(payload.get("mode"))
    items = _load_gt(mode)

    results = []
    passed_images = 0
    total_gt = 0
    correct_objects = 0

    if mode == "tahap1":
        threshold = max(0, min(255, int(payload.get("threshold", 127))))
        min_area = max(5.0, min(50000.0, float(payload.get("min_area", 35.0))))
        for item in items:
            rel_file = item["file"]
            gt = item["ground_truth"]
            full_path = _resolve_sample_path("tahap1", rel_file)
            if full_path is None:
                continue
            _, binary = sd.load_binary_image(full_path, threshold=threshold)
            counts, _ = sd.detect_shapes(binary, min_area=min_area)
            is_match = all(counts.get(c, 0) == gt.get(c, 0) for c in sd.SHAPE_CLASSES)
            if is_match:
                passed_images += 1
            img_gt = sum(gt.values())
            img_correct = sum(min(counts.get(c, 0), gt.get(c, 0)) for c in sd.SHAPE_CLASSES)
            total_gt += img_gt
            correct_objects += img_correct
            results.append(
                {
                    "id": os.path.basename(rel_file),
                    "file": rel_file,
                    "formatted_output": sd.format_output(counts),
                    "counts": counts,
                    "ground_truth": gt,
                    "is_match": is_match,
                    "matched_objects": img_correct,
                    "total_objects": img_gt,
                }
            )
    else:
        morph_ksize = max(3, min(31, int(payload.get("morph_ksize", 5))))
        if morph_ksize % 2 == 0:
            morph_ksize += 1
        min_area = max(100.0, min(50000.0, float(payload.get("min_area", 1500.0))))
        for item in items:
            rel_file = item["file"]
            gt = item["ground_truth"]
            full_path = _resolve_sample_path("tahap2", rel_file)
            if full_path is None:
                continue
            bgr = load_bgr_image(full_path)
            counts, _, _ = detect_objects(bgr, min_area=min_area, morph_ksize=morph_ksize)
            is_match = all(counts.get(c, 0) == gt.get(c, 0) for c in T2_CLASSES)
            if is_match:
                passed_images += 1
            img_gt = sum(gt.values())
            img_correct = sum(min(counts.get(c, 0), gt.get(c, 0)) for c in T2_CLASSES)
            total_gt += img_gt
            correct_objects += img_correct
            results.append(
                {
                    "id": os.path.basename(rel_file),
                    "file": rel_file,
                    "formatted_output": format_t2_output(counts),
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
            "mode": mode,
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
