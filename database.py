from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus
from dotenv import load_dotenv
import os

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "anggundewanti")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# URL-encode user & password agar karakter khusus (titik, @, dll) tidak
# menyebabkan error parsing pada koneksi ke Supabase / Railway.
DATABASE_URL = (
    f"postgresql://{quote_plus(DB_USER)}:{quote_plus(DB_PASSWORD)}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Gunakan SSL hanya untuk cloud/production (Supabase, Railway, dll).
# Local PostgreSQL tidak butuh SSL.
_is_local = DB_HOST in ("localhost", "127.0.0.1", "::1")
_connect_args = {} if _is_local else {"sslmode": "require"}

engine = create_engine(
    DATABASE_URL,
    connect_args=_connect_args,
    pool_pre_ping=True
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

