import os
import io
import pickle
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# ─── Thread pool for blocking inference ──────────────────────────────────
_executor = ThreadPoolExecutor(max_workers=2)

# ─── Global model state ───────────────────────────────────────────────────
_face_analyzer = None
FACE_SIMILARITY_THRESHOLD = float(os.getenv("FACE_SIMILARITY_THRESHOLD", "0.40"))
FACE_SIZE_THRESHOLD = int(os.getenv("FACE_SIZE_THRESHOLD", "80"))  # min face px


def load_model():
    global _face_analyzer
    if _face_analyzer is not None:
        return

    try:
        import insightface
        from insightface.app import FaceAnalysis

        logger.info("Loading InsightFace model (buffalo_l)...")
        _face_analyzer = FaceAnalysis(name="buffalo_l", root=os.path.join(os.path.dirname(__file__), "ai_model"))
        _face_analyzer.prepare(ctx_id=-1, det_thresh=0.5)  # CPU, detection threshold
        logger.info("InsightFace model loaded successfully.")
    except Exception as e:
        logger.error(f"Failed to load InsightFace: {e}")
        _face_analyzer = None


def get_model():
    return _face_analyzer


def validate_image(image_bytes: bytes) -> Image.Image:
    if len(image_bytes) == 0:
        raise ValueError("Gambar kosong.")
    if len(image_bytes) > 10 * 1024 * 1024:
        raise ValueError("Gambar terlalu besar (maks 10 MB).")

    img = Image.open(io.BytesIO(image_bytes))
    fmt = img.format
    if fmt not in ("JPEG", "PNG", "WEBP"):
        raise ValueError(f"Format gambar tidak didukung: {fmt}")

    img = img.convert("RGB")
    w, h = img.size
    if w < 100 or h < 100:
        raise ValueError(f"Resolusi gambar terlalu kecil ({w}x{h}), minimal 100x100.")

    return img


def detect_and_extract(image_bytes: bytes) -> tuple:
    """
    Detect face and return (face_cropped_np_array, embedding_512d, bbox).
    Raises ValueError if no face detected.
    """
    analyzer = get_model()
    if analyzer is None:
        raise RuntimeError("Model face recognition belum siap.")

    img = validate_image(image_bytes)
    img_array = np.array(img)

    faces = analyzer.get(img_array)
    if len(faces) == 0:
        raise ValueError("Tidak ada wajah terdeteksi dalam gambar.")

    face = faces[0]
    bbox = face.bbox.astype(int).tolist()
    x1, y1, x2, y2 = bbox
    face_w, face_h = x2 - x1, y2 - y1

    if face_w < FACE_SIZE_THRESHOLD or face_h < FACE_SIZE_THRESHOLD:
        raise ValueError(
            f"Wajah terlalu kecil ({face_w}x{face_h}), "
            f"minimal {FACE_SIZE_THRESHOLD}x{FACE_SIZE_THRESHOLD} px."
        )

    embedding = face.normed_embedding  # 512-d, L2-normalized
    face_crop = img_array[y1:y2, x1:x2]

    return face_crop, embedding, bbox


def compare_embeddings(emb1: np.ndarray, emb2: np.ndarray) -> float:
    """Cosine similarity (embeddings are L2-normalized → dot product)."""
    return float(np.dot(emb1, emb2))


def embedding_to_bytes(embedding: np.ndarray) -> bytes:
    return pickle.dumps(embedding)


def bytes_to_embedding(data: bytes) -> np.ndarray:
    return pickle.loads(data)


async def predict(image_bytes: bytes, stored_embeddings: list) -> dict:
    """
    Run inference asynchronously.

    stored_embeddings: list of dicts [
        {"juru_parkir_id": int, "embedding": np.ndarray, "nama_lengkap": str, ...},
        ...
    ]

    Returns dict with hasil, confidence, matched_juru_parkir, etc.
    """
    loop = asyncio.get_running_loop()

    def _inference():
        _, query_emb, bbox = detect_and_extract(image_bytes)

        best_match = None
        best_sim = 0.0

        for se in stored_embeddings:
            sim = compare_embeddings(query_emb, se["embedding"])
            if sim > best_sim:
                best_sim = sim
                best_match = se

        hasil = "terdaftar"
        confidence = best_sim
        matched = None

        if best_match is None or best_sim < FACE_SIMILARITY_THRESHOLD:
            hasil = "tidak_terdaftar"
        else:
            matched = best_match

        return {
            "hasil": hasil,
            "confidence": confidence,
            "matched_juru_parkir": matched,
            "query_embedding": query_emb,
        }

    return await loop.run_in_executor(_executor, _inference)
