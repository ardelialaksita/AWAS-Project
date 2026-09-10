from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import Laporan

router = APIRouter()

class LaporanSchema(BaseModel):
    pelapor_nama: str
    lokasi: str
    deskripsi: str
    foto_path: Optional[str] = None

@router.get("/")
def get_all(skip: int = 0, limit: int = 20, status: str = None, db: Session = Depends(get_db)):
    q = db.query(Laporan)
    if status:
        q = q.filter(Laporan.status == status)
    total = q.count()
    data = q.order_by(Laporan.created_at.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "data": [
            {
                "id": l.id,
                "pelapor_nama": l.pelapor_nama,
                "lokasi": l.lokasi,
                "deskripsi": l.deskripsi,
                "foto_path": l.foto_path,
                "status": l.status,
                "created_at": l.created_at,
            }
            for l in data
        ]
    }

@router.post("/")
def create(body: LaporanSchema, db: Session = Depends(get_db)):
    laporan = Laporan(**body.model_dump())
    db.add(laporan)
    db.commit()
    db.refresh(laporan)
    return {"message": "Laporan berhasil dikirim", "id": laporan.id}

@router.patch("/{id}/status")
def update_status(id: int, status: str, db: Session = Depends(get_db)):
    laporan = db.query(Laporan).filter(Laporan.id == id).first()
    if not laporan:
        return {"error": "Not found"}
    laporan.status = status
    db.commit()
    return {"message": "Status diperbarui"}
