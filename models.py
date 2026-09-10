from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Double, LargeBinary
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="user")
    created_at = Column(DateTime, server_default=func.now())
    notif_last_seen = Column(DateTime, nullable=True)

class Area(Base):
    __tablename__ = "area"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama_area = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class SubArea(Base):
    __tablename__ = "sub_area"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(255), nullable=False)
    area_id = Column(Integer, ForeignKey("public.area.id"))
    created_at = Column(DateTime, server_default=func.now())
    area = relationship("Area")

class Koordinator(Base):
    __tablename__ = "koordinator"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(255), nullable=False)
    area_id = Column(Integer, ForeignKey("public.area.id"))
    created_at = Column(DateTime, server_default=func.now())
    area = relationship("Area")

class TitikParkir(Base):
    __tablename__ = "titik_parkir"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama_titik = Column(String(255), nullable=False)
    sub_area_id = Column(Integer, ForeignKey("public.sub_area.id"))
    alamat = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    sub_area = relationship("SubArea")

class JuruParkir(Base):
    __tablename__ = "juru_parkir"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    nama_lengkap = Column(Text, nullable=False)
    no_ktp = Column(Text)
    no_telepon = Column(Text)
    area_id = Column(Integer, ForeignKey("public.area.id"))
    koordinator_id = Column(Integer, ForeignKey("public.koordinator.id"))
    sub_area_id = Column(Integer, ForeignKey("public.sub_area.id"))
    titik_parkir_id = Column(Integer, ForeignKey("public.titik_parkir.id"))
    alamat = Column(Text)
    foto_path = Column(String(255))
    face_encoding = Column(LargeBinary)
    status = Column(String(20), default="aktif")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now())
    area = relationship("Area")
    koordinator = relationship("Koordinator")
    sub_area = relationship("SubArea")
    titik_parkir = relationship("TitikParkir")

class AktivitasScan(Base):
    __tablename__ = "aktivitas_scan"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    juru_parkir_id = Column(Integer, ForeignKey("public.juru_parkir.id"))
    waktu_scan = Column(DateTime, server_default=func.now())
    hasil = Column(String(20))
    confidence = Column(Double)
    foto_scan_path = Column(String(255))
    juru_parkir = relationship("JuruParkir")

class Laporan(Base):
    __tablename__ = "laporan"
    __table_args__ = {"schema": "public"}
    id = Column(Integer, primary_key=True, index=True)
    pelapor_nama = Column(String(100))
    lokasi = Column(Text)
    deskripsi = Column(Text)
    foto_path = Column(String(255))
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, server_default=func.now())
