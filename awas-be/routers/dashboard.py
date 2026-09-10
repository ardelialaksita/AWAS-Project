from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from database import get_db
from models import JuruParkir, AktivitasScan, Laporan
from datetime import date

router = APIRouter()

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    today = date.today()

    scan_hari_ini = db.query(AktivitasScan).filter(
        func.date(AktivitasScan.waktu_scan) == today
    ).count()

    scan_kemarin = db.query(AktivitasScan).filter(
        func.date(AktivitasScan.waktu_scan) == today.replace(day=today.day - 1)
    ).count() if today.day > 1 else 0

    juru_legal = db.query(JuruParkir).filter(JuruParkir.status == "aktif").count()
    juru_total = db.query(JuruParkir).count()
    tidak_terdaftar = db.query(AktivitasScan).filter(
        AktivitasScan.hasil == "tidak_terdaftar"
    ).count()
    laporan_masuk = db.query(Laporan).count()
    laporan_pending = db.query(Laporan).filter(Laporan.status == "pending").count()

    pct_legal = round((juru_legal / juru_total * 100), 1) if juru_total > 0 else 0
    scan_diff = scan_hari_ini - scan_kemarin
    scan_pct = round((scan_diff / scan_kemarin * 100), 1) if scan_kemarin > 0 else 0

    return {
        "scan_hari_ini": scan_hari_ini,
        "scan_pct_change": scan_pct,
        "juru_legal": juru_legal,
        "juru_total": juru_total,
        "pct_legal": pct_legal,
        "tidak_terdaftar": tidak_terdaftar,
        "laporan_masuk": laporan_masuk,
        "laporan_pending": laporan_pending,
    }

@router.get("/aktivitas-terbaru")
def get_aktivitas_terbaru(limit: int = 10, db: Session = Depends(get_db)):
    rows = (
        db.query(AktivitasScan)
        .order_by(AktivitasScan.waktu_scan.desc())
        .limit(limit)
        .all()
    )
    result = []
    for r in rows:
        nama = r.juru_parkir.nama_lengkap if r.juru_parkir else "Tidak Dikenal"
        initials = "".join([w[0] for w in nama.split()][:2]).upper() if r.juru_parkir else "??"
        result.append({
            "id": r.id,
            "nama": nama,
            "initials": initials,
            "hasil": r.hasil,
            "confidence": r.confidence,
            "waktu_scan": r.waktu_scan,
            "foto_scan_path": r.foto_scan_path,
        })
    return result

@router.get("/tren-scan")
def get_tren_scan(db: Session = Depends(get_db)):
    rows = (
        db.query(
            extract("month", AktivitasScan.waktu_scan).label("bulan"),
            extract("year", AktivitasScan.waktu_scan).label("tahun"),
            AktivitasScan.hasil,
            func.count().label("total"),
        )
        .group_by("tahun", "bulan", AktivitasScan.hasil)
        .order_by("tahun", "bulan")
        .all()
    )
    return [{"bulan": int(r.bulan), "tahun": int(r.tahun), "hasil": r.hasil, "total": r.total} for r in rows]

@router.get("/distribusi-area")
def get_distribusi_area(db: Session = Depends(get_db)):
    rows = (
        db.query(
            JuruParkir.area_id,
            func.count().label("total")
        )
        .group_by(JuruParkir.area_id)
        .all()
    )
    total = sum(r.total for r in rows)
    result = []
    for r in rows:
        pct = round(r.total / total * 100, 1) if total > 0 else 0
        result.append({"area_id": r.area_id, "total": r.total, "pct": pct})
    return result
