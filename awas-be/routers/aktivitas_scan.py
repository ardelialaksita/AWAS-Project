import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import AktivitasScan, JuruParkir
import ai_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

SCANS_DIR = os.environ.get("SCANS_DIR", "/home/teguh/awas-photos/scans")


class ScanSchema(BaseModel):
    juru_parkir_id: Optional[int] = None
    hasil: str
    confidence: Optional[float] = None
    foto_scan_path: Optional[str] = None


@router.post("/")
def create_scan(body: ScanSchema, db: Session = Depends(get_db)):
    scan = AktivitasScan(
        juru_parkir_id=body.juru_parkir_id,
        hasil=body.hasil,
        confidence=body.confidence,
        foto_scan_path=body.foto_scan_path,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return {"id": scan.id, "message": "Scan recorded"}


@router.post("/scan-wajah")
async def scan_wajah(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File harus berupa gambar.")

    image_bytes = await file.read()

    # Save scan photo to disk
    os.makedirs(SCANS_DIR, exist_ok=True)
    scan_filename = f"{uuid.uuid4().hex}.jpg"
    scan_filepath = os.path.join(SCANS_DIR, scan_filename)
    with open(scan_filepath, "wb") as f:
        f.write(image_bytes)
    foto_scan_path = f"/photos/scans/{scan_filename}"

    # Load all registered face embeddings from DB
    juru_parkir_list = db.query(JuruParkir).filter(
        JuruParkir.status == "aktif",
        JuruParkir.face_encoding.isnot(None),
    ).all()

    stored = []
    for jp in juru_parkir_list:
        try:
            emb = ai_service.bytes_to_embedding(jp.face_encoding)
            stored.append({
                "juru_parkir_id": jp.id,
                "embedding": emb,
                "nama_lengkap": jp.nama_lengkap,
                "area": jp.area.nama_area if jp.area else None,
            })
        except Exception as e:
            logger.warning(f"Gagal deserialize embedding JP {jp.id}: {e}")

    try:
        result = await ai_service.predict(image_bytes, stored)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("Unhandled error in face scan")
        raise HTTPException(status_code=500, detail=f"Gagal memproses gambar: {str(e)}")

    hasil = result["hasil"]
    confidence = result["confidence"]
    matched = result["matched_juru_parkir"]

    juru_parkir_id = None
    nama = "Tidak Dikenal"
    nomor_id = "-"
    area = None

    if matched:
        juru_parkir_id = matched["juru_parkir_id"]
        nama = matched["nama_lengkap"]
        nomor_id = f"JP-{str(matched['juru_parkir_id']).zfill(4)}"
        area = matched.get("area")

    scan = AktivitasScan(
        juru_parkir_id=juru_parkir_id,
        hasil=hasil,
        confidence=confidence,
        foto_scan_path=foto_scan_path,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    return {
        "scan_id": scan.id,
        "hasil": hasil,
        "confidence": round(confidence * 100, 1),
        "nama": nama,
        "nomor_id": nomor_id,
        "area": area,
        "foto_scan_path": foto_scan_path,
        "status_label": "TERDAFTAR RESMI" if hasil == "terdaftar" else "TIDAK TERDAFTAR",
    }


@router.get("/")
def get_all(
    skip: int = 0,
    limit: int = 20,
    hasil: str = None,
    db: Session = Depends(get_db),
):
    q = db.query(AktivitasScan)
    if hasil:
        q = q.filter(AktivitasScan.hasil == hasil)
    total = q.count()
    data = q.order_by(AktivitasScan.waktu_scan.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "data": [
            {
                "id": r.id,
                "juru_parkir_id": r.juru_parkir_id,
                "nama": r.juru_parkir.nama_lengkap if r.juru_parkir else "Tidak Dikenal",
                "hasil": r.hasil,
                "confidence": round(r.confidence * 100, 1) if r.confidence else None,
                "waktu_scan": r.waktu_scan,
                "foto_scan_path": r.foto_scan_path,
            }
            for r in data
        ],
    }


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    total = db.query(AktivitasScan).count()
    terdaftar = db.query(AktivitasScan).filter(AktivitasScan.hasil == "terdaftar").count()
    tidak = db.query(AktivitasScan).filter(AktivitasScan.hasil == "tidak_terdaftar").count()
    return {"total": total, "terdaftar": terdaftar, "tidak_terdaftar": tidak}
