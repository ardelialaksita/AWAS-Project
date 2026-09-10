from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Laporan, User
from jose import jwt, JWTError
from pydantic import BaseModel
import os

router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY", "changeme")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

def get_user_from_token(request: Request, db: Session) -> User:
    """Decode token tanpa validasi expiry untuk keperluan mark-seen"""
    try:
        auth = request.headers.get("authorization") or ""
        token = auth.replace("Bearer ", "").strip()
        if not token:
            return None
        # Decode tanpa verifikasi expiry
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        user_id = int(payload.get("sub"))
        return db.query(User).filter(User.id == user_id).first()
    except Exception:
        return None

def get_user_strict(request: Request, db: Session) -> User:
    """Decode token dengan validasi expiry penuh"""
    try:
        auth = request.headers.get("authorization") or ""
        token = auth.replace("Bearer ", "").strip()
        if not token:
            return None
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
        return db.query(User).filter(User.id == user_id).first()
    except (JWTError, Exception):
        return None

@router.get("/")
def get_notifikasi(request: Request, db: Session = Depends(get_db)):
    user = get_user_strict(request, db)

    laporan = (
        db.query(Laporan)
        .filter(Laporan.status == "pending")
        .order_by(Laporan.created_at.desc())
        .limit(20)
        .all()
    )

    if user and user.notif_last_seen:
        unread = db.query(Laporan).filter(
            Laporan.status == "pending",
            Laporan.created_at > user.notif_last_seen
        ).count()
    else:
        unread = db.query(Laporan).filter(Laporan.status == "pending").count()

    return {
        "total_unread": unread,
        "items": [
            {
                "id": l.id,
                "pelapor_nama": l.pelapor_nama,
                "lokasi": l.lokasi,
                "deskripsi": l.deskripsi,
                "created_at": l.created_at,
                "is_read": bool(user and user.notif_last_seen and l.created_at <= user.notif_last_seen),
            }
            for l in laporan
        ]
    }

@router.post("/mark-seen")
def mark_seen(request: Request, db: Session = Depends(get_db)):
    user = get_user_from_token(request, db)
    if not user:
        return {"message": "No user found"}
    # Gunakan NOW() dari database agar timezone konsisten
    db.execute(
        __import__('sqlalchemy').text("UPDATE public.users SET notif_last_seen = NOW() WHERE id = :id"),
        {"id": user.id}
    )
    db.commit()
    db.refresh(user)
    return {"message": "ok", "user_id": user.id, "last_seen": user.notif_last_seen}
