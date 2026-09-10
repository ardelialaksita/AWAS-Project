from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Area

router = APIRouter()

@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return db.query(Area).all()

@router.get("/{id}")
def get_one(id: int, db: Session = Depends(get_db)):
    return db.query(Area).filter(Area.id == id).first()
