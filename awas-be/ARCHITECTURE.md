# AWAS — System Architecture

**AWAS** (Awasi Wajah Alun-alun Sekitar) is a face-recognition-based identity verification system for parking attendants (*juru parkir*) in the Purwokerto town square area, managed by Dinas Perhubungan (Dishub).

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USERS (Browser)                                │
│              https://awas-pwt.vercel.app                                    │
└───────────────────────────┬─────────────────────────────────────────────────┘
                            │ HTTPS
                            ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                          VERCEL (CDN + Edge)                                 │
│  ┌────────────────────────────────────┐                                     │
│  │    React SPA (Vite Build)          │                                     │
│  │    - Landing Page                   │  static assets served              │
│  │    - Admin Dashboard                │  via Vercel Edge                    │
│  │    - Face Scan (camera/upload)     │                                     │
│  └────────────────────────────────────┘                                     │
│          │                                                                   │
│          │ API calls to ngrok URL (VITE_API_URL)                            │
└──────────┼───────────────────────────────────────────────────────────────────┘
           │ HTTPS
           ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                       NGROK (Tunnel)                                         │
│          https://7950-118-99-73-92.ngrok-free.app                           │
│          Free tier — URL changes on restart                                  │
└───────────────────────────┬──────────────────────────────────────────────────┘
                            │ HTTP (localhost:8000)
                            ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                     VPS — Docker Host (100.71.145.113)                      │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────┐       │
│  │  systemd: awas-api.service (uvicorn)                             │       │
│  │  ┌─────────────────────────────────────────────────────────────┐ │       │
│  │  │  FastAPI Application (Python 3.14)                          │ │       │
│  │  │  ┌───────────┐ ┌──────────┐ ┌───────────┐ ┌───────────┐   │ │       │
│  │  │  │ REST API  │ │ CORS     │ │ Auth JWT  │ │ Lifecycle │   │ │       │
│  │  │  │ Routers   │ │ Middle-  │ │ (jose)    │ │ (lifespan)│   │ │       │
│  │  │  │           │ │ ware     │ │           │ │           │   │ │       │
│  │  │  └───────────┘ └──────────┘ └───────────┘ └───────────┘   │ │       │
│  │  │                                                             │ │       │
│  │  │  ┌──────────────────────────────────────────────────────┐  │ │       │
│  │  │  │  AI Service (insightface — buffalo_l)                │  │ │       │
│  │  │  │  - FaceAnalysis (RetinaFace detector)                │  │ │       │
│  │  │  │  - ArcFace 512-d embedding                           │  │ │       │
│  │  │  │  - CPU inference (ctx_id=-1)                         │  │ │       │
│  │  │  │  - ThreadPoolExecutor (max_workers=2)                │  │ │       │
│  │  │  └──────────────────────────────────────────────────────┘  │ │       │
│  │  │                                                             │ │       │
│  │  │  ┌──────────────────────────────────────────────────────┐  │ │       │
│  │  │  │  SQLAlchemy ORM                                      │  │ │       │
│  │  │  │  - Models: User, Area, JuruParkir, AktivitasScan...   │  │ │       │
│  │  │  │  - SessionLocal → PostgreSQL                          │  │ │       │
│  │  │  └──────────────────────────────────────────────────────┘  │ │       │
│  │  └─────────────────────────────────────────────────────────────┘ │       │
│  └──────────────────────────────────────────────────────────────────┘       │
│                            │                                               │
│                            │ TCP :5433                                      │
│                            ▼                                               │
│  ┌──────────────────────────────────────────────────────────────────┐       │
│  │  Docker Container: awas-postgres (PostgreSQL 16)                 │       │
│  │  - Database: sijupak                                            │       │
│  │  - User: sijupak                                                │       │
│  │  - Port: 5433 (internal)                                        │       │
│  └──────────────────────────────────────────────────────────────────┘       │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Frontend Architecture (React + Vite + TailwindCSS)

```
src/
├── App.tsx                          # BrowserRouter + Route definitions
├── main.tsx                         # Entry point
├── index.css                        # TailwindCSS imports
│
├── context/
│   └── AuthContext.tsx              # Auth state (login/register/logout)
│
├── layouts/
│   ├── MainLayout.tsx              # Navbar + Footer wrapper (public pages)
│   └── DashboardLayout.tsx         # Sidebar + Topbar + Notif dropdown
│
├── components/                      # Reusable UI components
│   ├── Navbar.tsx                   # Fixed top nav — desktop + mobile
│   ├── HeroSection.tsx             # Jumbotron with CTA
│   ├── HowItWorksSection.tsx       # 4-step guide
│   ├── ScanSection.tsx             # Camera/Upload → Face scan API
│   ├── FeaturesSection.tsx         # Feature grid
│   ├── StatsSection.tsx            # Statistics counters
│   ├── CTASection.tsx              # Contact + call-to-action
│   ├── Footer.tsx                  # Site footer
│   ├── ProtectedRoute.tsx          # Auth guard (redirect if no token)
│   └── SessionGuard.tsx            # Token expiry countdown modal
│
├── pages/
│   ├── LandingPage.tsx             # Composes all public sections
│   ├── LoginPage.tsx               # Public login
│   ├── RegisterPage.tsx            # Public register
│   ├── AdminLoginPage.tsx          # Admin login
│   └── dashboard/
│       ├── DashboardHome.tsx       # Stats, charts, activity feed
│       ├── JuruParkirPage.tsx      # CRUD juru parkir
│       ├── AktivitasScanPage.tsx   # Scan history table
│       ├── LaporanPage.tsx         # Reports management
│       └── PlaceholderPage.tsx     # Placeholder for future features
│
├── lib/
│   └── axios.ts                    # Axios instance with baseURL + JWT interceptor
│
└── types/
    └── auth.ts                     # TypeScript interfaces
```

**Key Data Flow (Frontend):**
1. Axios instance configured with `VITE_API_URL` env var
2. Request interceptor attaches JWT `access_token` from `localStorage`
3. `AuthContext` manages auth state across the app
4. ScanSection captures image → sends `multipart/form-data` POST → displays result + optional report form

---

## 3. Backend API Routes

| Method | Endpoint | Router | Auth | Description |
|--------|----------|--------|------|-------------|
| GET | `/` | `main.py` | - | Health check |
| POST | `/api/auth/register` | `auth.py` | - | Register user |
| POST | `/api/auth/login` | `auth.py` | - | Login → JWT |
| GET | `/api/area/` | `area.py` | - | List areas |
| GET | `/api/area/{id}` | `area.py` | - | Get area detail |
| GET | `/api/juru-parkir/` | `juru_parkir.py` | - | List JP (filterable) |
| GET | `/api/juru-parkir/{id}` | `juru_parkir.py` | - | Get JP detail |
| POST | `/api/juru-parkir/{id}/register-wajah` | `juru_parkir.py` | - | Register face image → extract 512-d embedding |
| GET | `/api/titik-parkir/` | `titik_parkir.py` | - | List parking spots |
| POST | `/api/aktivitas-scan/` | `aktivitas_scan.py` | - | Create scan record (manual) |
| POST | `/api/aktivitas-scan/scan-wajah` | `aktivitas_scan.py` | - | **Face scan** — detect + match + record |
| GET | `/api/aktivitas-scan/` | `aktivitas_scan.py` | - | List scans (filterable) |
| GET | `/api/aktivitas-scan/summary` | `aktivitas_scan.py` | - | Scan counts (total/terdaftar/tidak) |
| GET | `/api/laporan/` | `laporan.py` | - | List reports |
| POST | `/api/laporan/` | `laporan.py` | - | Create report |
| PATCH | `/api/laporan/{id}/status` | `laporan.py` | - | Update report status |
| GET | `/api/dashboard/stats` | `dashboard.py` | ✓ | Dashboard summary stats |
| GET | `/api/dashboard/aktivitas-terbaru` | `dashboard.py` | ✓ | Recent activity feed |
| GET | `/api/dashboard/tren-scan` | `dashboard.py` | ✓ | Monthly scan trends |
| GET | `/api/dashboard/distribusi-area` | `dashboard.py` | ✓ | Area distribution |
| GET | `/api/notifikasi/` | `notifikasi.py` | ✓ | Notifications with unread count |
| POST | `/api/notifikasi/mark-seen` | `notifikasi.py` | ✓ | Mark notifications as seen |

---

## 4. AI/ML Pipeline

```
User uploads/captures face image
         │
         ▼
┌──────────────────────┐
│   validate_image()   │  ← format (JPEG/PNG/WEBP), size (≤10MB), resolution (≥100×100)
│   ai_service.py      │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  detect_and_extract() │
│  ┌──────────────────┐│
│  │ RetinaFace       ││  ← Face detection (via insightface)
│  │ (ONNX Runtime)   ││     det_thresh=0.5
│  └────────┬─────────┘│
│           ▼          │
│  ┌──────────────────┐│
│  │ ArcFace (W50+)   ││  ← 512-d embedding extraction
│  │ L2-normalized    ││     (buffalo_l model)
│  └──────────────────┘│
└──────────┬───────────┘
           ▼
┌──────────────────────────────┐
│   predict() — async          │
│                              │
│   For each registered JP:    │
│     cosine_sim = query_emb · │
│                  stored_emb  │
│                              │
│   best_sim > threshold(0.40) │
│     → hasil: "terdaftar"     │
│   else → hasil: "tidak_terdaftar"  │
└──────────┬───────────────────┘
           ▼
┌──────────────────────┐
│  Record scan result   │
│  in aktivitas_scan    │
│  table + return to FE │
└──────────────────────┘
```

**Key model parameters:**
- Model: `insightface` / `buffalo_l` (112×112 input)
- Embedding dimension: 512
- Similarity metric: Cosine similarity (dot product of L2-normalized vectors)
- Threshold: `FACE_SIMILARITY_THRESHOLD` (default 0.40)
- Inference backend: CPU (`ctx_id=-1`), `ThreadPoolExecutor(max_workers=2)`
- Face serialization: `pickle` → stored as `LargeBinary` in `juru_parkir.face_encoding`

---

## 5. Database Schema (PostgreSQL)

```
public.users
├── id (PK, SERIAL)
├── nama VARCHAR(100)
├── email VARCHAR(100) UNIQUE
├── password VARCHAR(255)          ← bcrypt hash
├── role VARCHAR(20)               ← "admin" / "user"
├── notif_last_seen TIMESTAMP
└── created_at TIMESTAMP

public.area
├── id (PK, SERIAL)
├── nama_area VARCHAR(255)
└── created_at TIMESTAMP

public.sub_area
├── id (PK, SERIAL)
├── nama VARCHAR(255)
├── area_id → area.id (FK)
└── created_at TIMESTAMP

public.koordinator
├── id (PK, SERIAL)
├── nama VARCHAR(255)
├── area_id → area.id (FK)
└── created_at TIMESTAMP

public.titik_parkir
├── id (PK, SERIAL)
├── nama_titik VARCHAR(255)
├── sub_area_id → sub_area.id (FK)
├── alamat TEXT
└── created_at TIMESTAMP

public.juru_parkir
├── id (PK, SERIAL)
├── nama_lengkap TEXT
├── no_ktp TEXT
├── no_telepon TEXT
├── area_id → area.id (FK)
├── koordinator_id → koordinator.id (FK)
├── sub_area_id → sub_area.id (FK)
├── titik_parkir_id → titik_parkir.id (FK)
├── alamat TEXT
├── foto_path VARCHAR(255)
├── face_encoding BYTEA            ← pickled 512-d np.ndarray
├── status VARCHAR(20)             ← "aktif" / "nonaktif"
└── created_at, updated_at

public.aktivitas_scan
├── id (PK, SERIAL)
├── juru_parkir_id → juru_parkir.id (FK, nullable)
├── waktu_scan TIMESTAMP
├── hasil VARCHAR(20)              ← "terdaftar" / "tidak_terdaftar"
├── confidence DOUBLE PRECISION
├── foto_scan_path VARCHAR(255)
└── juru_parkir (relationship)

public.laporan
├── id (PK, SERIAL)
├── pelapor_nama VARCHAR(100)
├── lokasi TEXT
├── deskripsi TEXT
├── foto_path VARCHAR(255)
├── status VARCHAR(20)             ← "pending" / "diproses" / "selesai"
└── created_at TIMESTAMP
```

---

## 6. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  VPS — teguh@100.71.145.113 (Tailscale SSH)                                │
│  OS: Ubuntu/Linux (user: teguh, no sudo without TTY)                       │
│                                                                             │
│  ├── systemd --user service: awas-api.service                              │
│  │   ├── ExecStart: uvicorn main:app --host 0.0.0.0 --port 8000           │
│  │   ├── WorkingDirectory: ~/sijupak_be-main                               │
│  │   ├── Python venv: ~/sijupak_be-main/venv                               │
│  │   ├── Restart: always                                                   │
│  │   └── linger enabled → starts on boot                                   │
│  │                                                                          │
│  ├── Docker container: awas-postgres                                        │
│  │   ├── Image: postgres:16                                                 │
│  │   ├── Port: 5433 → 5432                                                  │
│  │   ├── Volume: ~/postgres_data:/var/lib/postgresql/data                  │
│  │   └── Env: POSTGRES_USER=sijupak, POSTGRES_PASSWORD=sijupak123          │
│  │                                                                          │
│  ├── ngrok tunnel (background)                                              │
│  │   ├── Config: ~/.config/ngrok/ngrok.yml                                  │
│  │   ├── Tunnel: awas → http://localhost:8000                               │
│  │   └── URL: https://7950-118-99-73-92.ngrok-free.app                     │
│  │                                                                          │
│  └── AI Model: ~/sijupak_be-main/ai_model/buffalo_l/                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│  Vercel — awas-pwt.vercel.app                                              │
│  ├── Framework: Vite                                                        │
│  ├── Build: npm run build → vite build                                     │
│  ├── SPA rewrites: vercel.json                                             │
│  └── Env: VITE_API_URL=https://7950-118-99-73-92.ngrok-free.app/api       │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. End-to-End Data Flow (Face Scan)

```
User opens https://awas-pwt.vercel.app/#scan
         │
         ▼
  ┌─────────────────────────────┐
  │ ScanSection.tsx             │
  │ - "Buka Kamera" or "Upload" │
  │ - Captures image as Blob    │
  └──────────────┬──────────────┘
                 │ POST /api/aktivitas-scan/scan-wajah
                 │ Content-Type: multipart/form-data
                 │ file=image_blob
                 ▼
  ┌─────────────────────────────────────────────────────┐
  │ FastAPI — aktivitas_scan.py :: scan_wajah()         │
  │ 1. Validasi content-type (image/*)                  │
  │ 2. Read image bytes                                 │
  │ 3. Query all JP with face_encoding IS NOT NULL      │
  │ 4. Deserialize stored embeddings (pickle)           │
  │ 5. Call ai_service.predict(image_bytes, stored)     │
  │     └─ ThreadPoolExecutor → CPU inference           │
  │ 6. Insert scan record → aktivitas_scan table        │
  └──────────────┬──────────────────────────────────────┘
                 │ Response JSON
                 ▼
  ┌──────────────────────────────────────────────┐
  │ {                                            │
  │   "scan_id": 1,                              │
  │   "hasil": "terdaftar",                      │
  │   "confidence": 100.0,                       │
  │   "nama": "Budi Santoso",                    │
  │   "nomor_id": "JP-0001",                     │
  │   "area": "Alun-Alun",                       │
  │   "status_label": "TERDAFTAR RESMI"          │
  │ }                                            │
  └──────────────┬───────────────────────────────┘
                 ▼
  ScanSection.tsx displays result:
  - Green card if "terdaftar" → show name, ID, area
  - Red card if "tidak_terdaftar" → show report form
```

---

## 8. Key Dependencies

### Backend (Python)
| Package | Purpose |
|---------|---------|
| `fastapi` | REST framework |
| `uvicorn` | ASGI server |
| `sqlalchemy` | ORM |
| `psycopg2-binary` | PostgreSQL driver |
| `python-jose` | JWT auth |
| `passlib[bcrypt]` | Password hashing |
| `insightface` | Face detection & recognition |
| `onnxruntime` | ONNX inference engine |
| `opencv-python-headless` | Image processing |
| `numpy` | Array operations |
| `Pillow` | Image validation |
| `python-multipart` | File upload parsing |

### Frontend (JavaScript/TypeScript)
| Package | Purpose |
|---------|---------|
| `react` 19 | UI framework |
| `react-router-dom` 7 | Client routing |
| `axios` | HTTP client |
| `lucide-react` | Icons |
| `tailwindcss` 4 | Utility CSS |
| `vite` 8 | Build tool |
| `typescript` 6 | Type safety |

---

## 9. Environment Variables

### Backend (`.env`)
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sijupak
DB_USER=sijupak
DB_PASSWORD=sijupak123
SECRET_KEY=<jwt-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FACE_SIMILARITY_THRESHOLD=0.40
FACE_SIZE_THRESHOLD=80
```

### Frontend (`.env.production`)
```
VITE_API_URL=https://7950-118-99-73-92.ngrok-free.app/api
```

---

## 10. Known Constraints

| Constraint | Impact |
|------------|--------|
| ngrok free tier | URL changes on tunnel restart → must update `VITE_API_URL` + redeploy FE |
| No custom domain | Cannot use stable DNS for backend |
| CPU inference | Face detection ~500ms–1s per image on CPU |
| No sudo on VPS | Uses systemd user services + lingering for auto-start |
| SPA routing | `vercel.json` rewrites all paths to `/` for client-side routing |
