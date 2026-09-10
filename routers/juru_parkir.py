from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import JuruParkir
import ai_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
def get_all(
    skip: int = 0,
    limit: int = 20,
    status: str = None,
    area_id: int = None,
    db: Session = Depends(get_db),
):
    q = db.query(JuruParkir)
    if status:
        q = q.filter(JuruParkir.status == status)
    if area_id:
        q = q.filter(JuruParkir.area_id == area_id)
    total = q.count()
    data = q.offset(skip).limit(limit).all()
    return {
        "total": total,
        "data": [
            {
                "id": jp.id,
                "nama_lengkap": jp.nama_lengkap,
                "no_ktp": jp.no_ktp,
                "no_telepon": jp.no_telepon,
                "status": jp.status,
                "area": jp.area.nama_area if jp.area else None,
                "koordinator": jp.koordinator.nama if jp.koordinator else None,
                "foto_path": jp.foto_path,
                "has_face_encoding": jp.face_encoding is not None,
                "created_at": jp.created_at,
            }
            for jp in data
        ],
    }


@router.get("/{id}")
def get_one(id: int, db: Session = Depends(get_db)):
    jp = db.query(JuruParkir).filter(JuruParkir.id == id).first()
    if not jp:
        return {"error": "Not found"}
    return {
        "id": jp.id,
        "nama_lengkap": jp.nama_lengkap,
        "no_ktp": jp.no_ktp,
        "no_telepon": jp.no_telepon,
        "alamat": jp.alamat,
        "status": jp.status,
        "area": jp.area.nama_area if jp.area else None,
        "koordinator": jp.koordinator.nama if jp.koordinator else None,
        "sub_area": jp.sub_area.nama if jp.sub_area else None,
        "titik_parkir": jp.titik_parkir.nama_titik if jp.titik_parkir else None,
        "foto_path": jp.foto_path,
        "has_face_encoding": jp.face_encoding is not None,
        "created_at": jp.created_at,
        "updated_at": jp.updated_at,
    }


@router.post("/{id}/register-wajah")
async def register_wajah(
    id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    jp = db.query(JuruParkir).filter(JuruParkir.id == id).first()
    if not jp:
        raise HTTPException(status_code=404, detail="Juru parkir tidak ditemukan.")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File harus berupa gambar.")

    image_bytes = await file.read()

    try:
        _, embedding, bbox = ai_service.detect_and_extract(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("Face registration failed")
        raise HTTPException(status_code=500, detail=f"Gagal memproses wajah: {str(e)}")

    jp.face_encoding = ai_service.embedding_to_bytes(embedding)
    db.commit()

    return {
        "message": "Wajah berhasil didaftarkan",
        "juru_parkir_id": jp.id,
        "nama_lengkap": jp.nama_lengkap,
        "face_dim": len(embedding),
    }
