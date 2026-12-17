"""Flask web application for rice leaf disease classification using CNN (EfficientNetV2B0)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from disease_info import CLASS_ORDER, DISEASE_CATALOG
from inference import CONFIDENCE_THRESHOLD, RiceLeafClassifier

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"
SAMPLES_DIR = BASE_DIR / "static" / "samples"
EVAL_DIR = BASE_DIR / "static" / "eval"

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_MB = 10

EVAL_CHARTS: list[dict[str, Any]] = [
    {
        "file": "confusion_matrix.png",
        "title": "Confusion Matrix (214 Citra Testing)",
        "caption": "Perbandingan label aktual dan prediksi model pada data uji yang belum pernah dilihat.",
        "width": 1156,
        "height": 913,
        "layout": "pair-4x3",
    },
    {
        "file": "sample_predictions.png",
        "title": "Contoh Prediksi Benar & Salah pada Data Uji",
        "caption": "Sampel hasil klasifikasi data testing beserta kasus kesalahan prediksi antar kelas.",
        "width": 2131,
        "height": 1231,
        "layout": "pair-4x3",
    },
    {
        "file": "learning_curves.png",
        "title": "Kurva Akurasi & Loss (Training vs Validasi)",
        "caption": "Perkembangan pelatihan 11 epoch dengan bobot terbaik pada epoch ke-6 (status Good Fit).",
        "width": 1934,
        "height": 685,
        "layout": "wide",
    },
    {
        "file": "metrics_and_roc.png",
        "title": "Metrik Per Kelas & Kurva ROC-AUC",
        "caption": "Precision, Recall, F1-Score tiap kelas serta nilai Macro ROC-AUC sebesar 0,9941.",
        "width": 2159,
        "height": 734,
        "layout": "wide",
    },
    {
        "file": "class_distribution.png",
        "title": "Distribusi Jumlah Citra Per Kelas",
        "caption": "Sebaran 1.422 citra bersih pada 4 kelas target setelah tahap pembersihan data.",
        "width": 1365,
        "height": 673,
        "layout": "pair-2x1",
    },
    {
        "file": "data_split_distribution.png",
        "title": "Distribusi Pembagian Data (70% / 15% / 15%)",
        "caption": "Stratified split sebelum augmentasi untuk mencegah kebocoran data antar partisi.",
        "width": 1409,
        "height": 642,
        "layout": "pair-2x1",
    },
    {
        "file": "augmentation_samples.png",
        "title": "Contoh Augmentasi Data Training",
        "caption": "Variasi flip, rotasi/zoom, kecerahan, dan kontras khusus pada data training.",
        "width": 2304,
        "height": 448,
        "layout": "wide",
    },
    {
        "file": "normalization_comparison.png",
        "title": "Perbandingan Normalisasi Piksel",
        "caption": "Distribusi nilai piksel sebelum [0..255] dan sesudah normalisasi internal model.",
        "width": 1859,
        "height": 583,
        "layout": "wide",
    },
    {
        "file": "resolution_aspect_analysis.png",
        "title": "Analisis Resolusi & Rasio Aspek Citra",
        "caption": "Keragaman dimensi citra asli lapangan sebelum diseragamkan ke 224x224.",
        "width": 2459,
        "height": 670,
        "layout": "wide",
    },
    {
        "file": "eda_sample_images.png",
        "title": "Sampel Eksplorasi Dataset (EDA)",
        "caption": "Contoh visual citra asli dari keempat kelas pada dataset RiceLeafBD.",
        "width": 1935,
        "height": 1674,
        "layout": "pair-1x1",
    },
    {
        "file": "preprocessing_steps.png",
        "title": "Tahapan Preprocessing Citra",
        "caption": "Konversi BGR ke RGB dan penyeragaman resolusi ke 224x224 piksel.",
        "width": 1605,
        "height": 1946,
        "layout": "pair-1x1",
    },
]

SAMPLE_ALLOWLIST: dict[str, dict[str, Any]] = {
    "bacterial_leaf_blight": {
        "slug": "bacterial_leaf_blight",
        "class_name": "Bacterial Leaf Blight",
        "label_id": "Hawar Daun Bakteri",
        "filename": "sample_bacterial_leaf_blight.jpg",
        "width": 1170,
        "height": 1560,
    },
    "brown_spot": {
        "slug": "brown_spot",
        "class_name": "Brown Spot",
        "label_id": "Bercak Cokelat",
        "filename": "sample_brown_spot.jpg",
        "width": 1080,
        "height": 1661,
    },
    "healthy_leaf": {
        "slug": "healthy_leaf",
        "class_name": "Healthy Leaf",
        "label_id": "Daun Padi Sehat",
        "filename": "sample_healthy_leaf.jpg",
        "width": 1600,
        "height": 1200,
    },
    "tungro_virus": {
        "slug": "tungro_virus",
        "class_name": "Tungro Virus",
        "label_id": "Virus Tungro",
        "filename": "sample_tungro_virus.jpg",
        "width": 1200,
        "height": 1600,
    },
}


def load_training_report() -> dict[str, Any]:
    report_path = MODEL_DIR / "training_report.json"
    if not report_path.is_file():
        return {}
    return json.loads(report_path.read_text(encoding="utf-8"))


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

    classifier = RiceLeafClassifier(
        model_path=MODEL_DIR / "model_padi.tflite",
        labels_path=MODEL_DIR / "labels.txt",
    )
    report = load_training_report()
    available_charts = [
        chart for chart in EVAL_CHARTS if (EVAL_DIR / chart["file"]).is_file()
    ]
    available_samples = [
        sample
        for sample in SAMPLE_ALLOWLIST.values()
        if (SAMPLES_DIR / sample["filename"]).is_file()
    ]
    disease_list = [DISEASE_CATALOG[cls] for cls in CLASS_ORDER]

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_err: RequestEntityTooLarge):
        return (
            jsonify(
                {
                    "error": (
                        f"Ukuran berkas melebihi batas {MAX_UPLOAD_MB} MB. "
                        "Kompres gambar atau pilih foto lain yang lebih kecil."
                    )
                }
            ),
            413,
        )

    @app.route("/favicon.ico")
    def favicon():
        return ("", 204)

    @app.route("/")
    def index():
        js_path = BASE_DIR / "static" / "js" / "app.js"
        css_path = BASE_DIR / "static" / "css" / "style.css"
        asset_v = str(
            int(
                max(
                    js_path.stat().st_mtime if js_path.is_file() else 0,
                    css_path.stat().st_mtime if css_path.is_file() else 0,
                )
            )
        )
        return render_template(
            "index.html",
            report=report,
            charts=available_charts,
            samples=available_samples,
            diseases=disease_list,
            threshold=CONFIDENCE_THRESHOLD,
            max_upload_mb=MAX_UPLOAD_MB,
            asset_v=asset_v,
        )

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify(
            {
                "status": "ok",
                "model_file": classifier.model_path.name,
                "classes": classifier.labels,
                "threshold": CONFIDENCE_THRESHOLD,
            }
        )

    @app.route("/api/report", methods=["GET"])
    def api_report():
        return jsonify(report)

    @app.route("/api/predict", methods=["POST"])
    def api_predict():
        if "image" not in request.files:
            return (
                jsonify(
                    {
                        "error": (
                            "Tidak ada foto yang dikirim. Pilih gambar dari perangkat terlebih dahulu."
                        )
                    }
                ),
                400,
            )

        uploaded = request.files["image"]
        filename = (uploaded.filename or "").strip()
        if not filename:
            return jsonify({"error": "Nama berkas kosong. Pilih file gambar terlebih dahulu."}), 400

        ext = Path(filename).suffix.lower()
        if ext and ext not in ALLOWED_EXTENSIONS:
            return (
                jsonify(
                    {
                        "error": (
                            f"Format berkas '{ext}' tidak didukung. "
                            "Gunakan foto berformat JPG, PNG, atau WEBP."
                        )
                    }
                ),
                415,
            )

        raw_bytes = uploaded.read()
        if not raw_bytes:
            return jsonify({"error": "Berkas gambar kosong (0 byte). Pilih foto lain."}), 400

        try:
            result = classifier.predict(raw_bytes)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception:
            return (
                jsonify(
                    {
                        "error": (
                            "Terjadi gangguan saat memproses model pada server. "
                            "Muat ulang halaman lalu coba kirim ulang foto."
                        )
                    }
                ),
                500,
            )

        result["source_name"] = filename
        return jsonify(result)

    @app.route("/api/predict-sample/<slug>", methods=["POST"])
    def api_predict_sample(slug: str):
        sample = SAMPLE_ALLOWLIST.get(slug)
        if sample is None:
            return jsonify({"error": "Foto contoh tidak ditemukan."}), 404

        sample_path = SAMPLES_DIR / sample["filename"]
        if not sample_path.is_file():
            return jsonify({"error": "Berkas foto contoh belum tersedia di server."}), 404

        try:
            result = classifier.predict(sample_path.read_bytes())
        except Exception:
            return jsonify({"error": "Gagal menjalankan prediksi pada foto contoh."}), 500

        result["source_name"] = f"Foto contoh ({sample['label_id']})"
        result["sample_ground_truth"] = sample["class_name"]
        return jsonify(result)

    return app


app = create_app()

if __name__ == "__main__":
    env_port = os.environ.get("PORT")
    host = os.environ.get("FLASK_HOST", "0.0.0.0" if env_port else "127.0.0.1")
    port = int(env_port or os.environ.get("FLASK_PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
