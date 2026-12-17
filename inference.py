"""Thread-safe LiteRT (TFLite) inference engine for rice leaf CNN classification."""

from __future__ import annotations

import io
import os
import threading
import time
from pathlib import Path
from typing import Any

import numpy as np
from ai_edge_litert.interpreter import Interpreter
from PIL import Image, ImageOps, UnidentifiedImageError

try:
    import cv2
except ImportError:
    cv2 = None

from disease_info import CLASS_ORDER, DISEASE_CATALOG, FIELD_DISCLAIMER

IMG_SIZE = (224, 224)
CONFIDENCE_THRESHOLD = 60.0


class RiceLeafClassifier:
    """Loads the exported EfficientNetV2B0 TFLite model and runs image inference."""

    def __init__(self, model_path: Path, labels_path: Path) -> None:
        self.model_path = Path(model_path)
        self.labels_path = Path(labels_path)

        if not self.model_path.is_file():
            raise FileNotFoundError(f"Model file tidak ditemukan: {self.model_path}")

        self.labels = self._load_labels()
        self._lock = threading.Lock()

        # Restrict XNNPACK worker threads so WSGI hosts (e.g. PythonAnywhere) do not hit thread limits.
        num_threads = int(os.environ.get("LITERT_THREADS", "1"))
        self._interpreter = Interpreter(model_path=str(self.model_path), num_threads=num_threads)
        self._interpreter.allocate_tensors()
        self._input_details = self._interpreter.get_input_details()[0]
        self._output_details = self._interpreter.get_output_details()[0]

    def _load_labels(self) -> list[str]:
        if self.labels_path.is_file():
            lines = [
                line.strip()
                for line in self.labels_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            if lines:
                return lines
        return list(CLASS_ORDER)

    def preprocess(self, image_bytes: bytes) -> tuple[np.ndarray, dict[str, Any]]:
        """Apply identical preprocessing to the training notebook (EXIF -> RGB -> 224x224 float32)."""
        try:
            with Image.open(io.BytesIO(image_bytes)) as raw_img:
                img_format = raw_img.format or "UNKNOWN"
                transposed = ImageOps.exif_transpose(raw_img)
                rgb_img = transposed.convert("RGB")
                orig_width, orig_height = rgb_img.size
                img_np = np.asarray(rgb_img, dtype=np.uint8)
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise ValueError(
                "Berkas tidak dapat dibaca sebagai citra yang valid. "
                "Pastikan file berformat JPG, PNG, atau WEBP dan tidak rusak."
            ) from exc

        if orig_width < 16 or orig_height < 16:
            raise ValueError(
                "Resolusi gambar terlalu kecil (kurang dari 16x16 piksel). "
                "Unggah foto daun padi yang lebih jelas."
            )

        # EfficientNetV2B0 embeds include_preprocessing=True, so pixels stay in [0, 255].
        if cv2 is not None:
            resized = cv2.resize(img_np, IMG_SIZE, interpolation=cv2.INTER_AREA)
        else:
            resized = np.asarray(
                Image.fromarray(img_np).resize(IMG_SIZE, Image.Resampling.BOX),
                dtype=np.uint8,
            )
        tensor = np.expand_dims(resized.astype(np.float32), axis=0)

        image_info = {
            "width": orig_width,
            "height": orig_height,
            "format": img_format,
            "model_input": f"{IMG_SIZE[0]}x{IMG_SIZE[1]} RGB",
        }
        return tensor, image_info

    def predict(self, image_bytes: bytes) -> dict[str, Any]:
        input_tensor, image_info = self.preprocess(image_bytes)

        t0 = time.perf_counter()
        # LiteRT Interpreter is not re-entrant across concurrent Flask request threads.
        with self._lock:
            self._interpreter.set_tensor(self._input_details["index"], input_tensor)
            self._interpreter.invoke()
            raw_output = self._interpreter.get_tensor(self._output_details["index"])[0]
        inference_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        probs = np.asarray(raw_output, dtype=np.float64)
        total = float(probs.sum())
        if total > 0:
            probs = probs / total

        best_idx = int(np.argmax(probs))
        best_class = self.labels[best_idx]
        confidence = round(float(probs[best_idx]) * 100.0, 2)
        is_confident = confidence >= CONFIDENCE_THRESHOLD

        probabilities = []
        for idx, cls_name in enumerate(self.labels):
            meta = DISEASE_CATALOG.get(cls_name, {})
            probabilities.append(
                {
                    "class_name": cls_name,
                    "label_id": meta.get("label_id", cls_name),
                    "severity": meta.get("severity", "disease"),
                    "probability": round(float(probs[idx]) * 100.0, 2),
                    "is_top": idx == best_idx,
                }
            )
        probabilities_sorted = sorted(
            probabilities, key=lambda item: item["probability"], reverse=True
        )

        top_meta = DISEASE_CATALOG.get(best_class, {})
        if is_confident:
            label_id = top_meta.get("label_id", best_class)
            short_tag = top_meta.get("short_tag", "")
            severity = top_meta.get("severity", "disease")
            guidance = {
                "pathogen": top_meta.get("pathogen", ""),
                "summary": top_meta.get("summary", ""),
                "symptoms": top_meta.get("symptoms", []),
                "actions": top_meta.get("actions", []),
                "disclaimer": FIELD_DISCLAIMER,
            }
        else:
            label_id = "Tidak terdeteksi sebagai daun padi"
            short_tag = "Tidak Terdeteksi"
            severity = "rejected"
            guidance = None

        return {
            "predicted_class": best_class if is_confident else "Not Rice Leaf",
            "top_raw_class": best_class,
            "label_id": label_id,
            "short_tag": short_tag,
            "severity": severity,
            "confidence": confidence,
            "threshold": CONFIDENCE_THRESHOLD,
            "is_confident": is_confident,
            "is_rice_leaf": is_confident,
            "inference_ms": inference_ms,
            "image_info": image_info,
            "probabilities": probabilities_sorted,
            "guidance": guidance,
        }
