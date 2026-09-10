from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from routers import auth, area, juru_parkir, titik_parkir, aktivitas_scan, laporan, dashboard, notifikasi
import ai_service
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

FILES_DIR_JP = os.environ.get("FILES_DIR_JP", "/home/teguh/awas-photos")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading face recognition model...")
    ai_service.load_model()
    logger.info("Server started.")
    yield
    logger.info("Server shutting down.")


app = FastAPI(title="AWAS API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://awas-pwt.vercel.app",
        "https://awas-*.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if os.path.isdir(FILES_DIR_JP):
    app.mount("/photos", StaticFiles(directory=FILES_DIR_JP), name="photos")
    logger.info(f"Serving static files from {FILES_DIR_JP} at /photos")
else:
    logger.warning(f"Static files directory not found: {FILES_DIR_JP}")

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(area.router, prefix="/api/area", tags=["Area"])
app.include_router(juru_parkir.router, prefix="/api/juru-parkir", tags=["Juru Parkir"])
app.include_router(titik_parkir.router, prefix="/api/titik-parkir", tags=["Titik Parkir"])
app.include_router(aktivitas_scan.router, prefix="/api/aktivitas-scan", tags=["Aktivitas Scan"])
app.include_router(laporan.router, prefix="/api/laporan", tags=["Laporan"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(notifikasi.router, prefix="/api/notifikasi", tags=["Notifikasi"])


@app.get("/")
def root():
    return {"message": "AWAS API is running", "version": "2.0.0"}

JP_PHOTO_DIR = os.path.join(FILES_DIR_JP, "juru-parkir")

@app.get("/api/photos")
def list_photos(db: Session = Depends(get_db)):
    from models import JuruParkir
    photos = []
    if os.path.isdir(JP_PHOTO_DIR):
        for f in sorted(os.listdir(JP_PHOTO_DIR)):
            fpath = os.path.join(JP_PHOTO_DIR, f)
            if os.path.isfile(fpath):
                photos.append({
                    "filename": f,
                    "url": f"/photos/juru-parkir/{f}",
                    "size_bytes": os.path.getsize(fpath),
                })
    return {"total": len(photos), "photos": photos}

@app.get("/api/photos/{jp_id}")
def get_jp_photo(jp_id: int, db: Session = Depends(get_db)):
    from models import JuruParkir
    jp = db.query(JuruParkir).filter(JuruParkir.id == jp_id).first()
    if not jp or not jp.foto_path:
        raise HTTPException(status_code=404, detail="Foto tidak ditemukan")
    return {
        "id": jp.id,
        "nama_lengkap": jp.nama_lengkap,
        "foto_path": jp.foto_path,
        "url": f"{jp.foto_path}",
    }
