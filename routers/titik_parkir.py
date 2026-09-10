from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import TitikParkir

router = APIRouter()

@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return db.query(TitikParkir).all()

@router.get("/{id}")
def get_one(id: int, db: Session = Depends(get_db)):
    return db.query(TitikParkir).filter(TitikParkir.id == id).first()
