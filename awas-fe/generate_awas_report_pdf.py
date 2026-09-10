from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


OUTPUT = "REPORT_AWAS_TUGAS_AKHIR.pdf"


def p(text, style):
    return Paragraph(text, style)


def bullet(items, style):
    story = []
    for item in items:
        story.append(Paragraph(f"- {item}", style))
    return story


def table(data, col_widths=None, styles_ref=None):
    cell_style = styles_ref["TableCell"] if styles_ref else None
    header_style = styles_ref["TableHead"] if styles_ref else None
    wrapped = []
    for row_idx, row in enumerate(data):
        wrapped_row = []
        for cell in row:
            if isinstance(cell, str):
                safe = cell.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                wrapped_row.append(Paragraph(safe, header_style if row_idx == 0 else cell_style))
            else:
                wrapped_row.append(cell)
        wrapped.append(wrapped_row)

    t = Table(wrapped, colWidths=col_widths, repeatRows=1, splitByRow=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawCentredString(A4[0] / 2, 1 * cm, f"AWAS - Laporan Tugas Akhir Semester | Halaman {doc.page}")
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Laporan Tugas Akhir Semester - AWAS",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=28, leading=34, alignment=TA_CENTER, textColor=colors.HexColor("#0f172a"), spaceAfter=16))
    styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=14, leading=20, alignment=TA_CENTER, textColor=colors.HexColor("#475569"), spaceAfter=28))
    styles.add(ParagraphStyle(name="H1Blue", parent=styles["Heading1"], fontSize=17, leading=21, textColor=colors.HexColor("#1d4ed8"), spaceBefore=18, spaceAfter=8))
    styles.add(ParagraphStyle(name="H2Dark", parent=styles["Heading2"], fontSize=13.5, leading=17, textColor=colors.HexColor("#0f172a"), spaceBefore=12, spaceAfter=5))
    styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontSize=10.2, leading=14.2, alignment=TA_LEFT, spaceAfter=6))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=9, leading=12, textColor=colors.HexColor("#334155")))
    styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8.7, leading=10.5, textColor=colors.HexColor("#1e3a8a")))
    styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontSize=8.2, leading=10.2, textColor=colors.HexColor("#111827")))

    story = []

    story.append(Spacer(1, 4.5 * cm))
    story.append(p("LAPORAN TUGAS AKHIR SEMESTER", styles["CoverSub"]))
    story.append(p("AWAS", styles["CoverTitle"]))
    story.append(p("Awasi Wajah Alun-alun Sekitar", styles["CoverSub"]))
    story.append(p("Sistem Identifikasi dan Pelaporan Juru Parkir Berbasis Face Recognition", styles["CoverSub"]))
    story.append(Spacer(1, 1.2 * cm))
    story.append(table([
        ["Komponen", "Keterangan"],
        ["Nama Proyek", "AWAS - Sistem Identifikasi Juru Parkir"],
        ["Platform", "Web Application"],
        ["Frontend", "React, TypeScript, Vite, Tailwind CSS"],
        ["Backend", "FastAPI, PostgreSQL, InsightFace"],
        ["Deployment", "Vercel, VPS, Ngrok"],
        ["Tanggal", "17 Juni 2026"],
    ], [5 * cm, 10 * cm], styles))
    story.append(PageBreak())

    story.append(p("Daftar Isi", styles["H1Blue"]))
    for i, title in enumerate([
        "Pendahuluan", "Tujuan dan Manfaat Sistem", "Ruang Lingkup", "Fitur Utama", "Tech Stack",
        "Arsitektur Sistem", "Flow Sistem", "Desain Database", "API dan Modul Backend",
        "AI Face Recognition", "Frontend dan Dashboard", "Deployment", "Pengujian",
        "Kendala dan Solusi", "Kesimpulan dan Pengembangan Lanjutan",
    ], 1):
        story.append(p(f"{i}. {title}", styles["Body"]))
    story.append(PageBreak())

    story.append(p("1. Pendahuluan", styles["H1Blue"]))
    story.append(p("AWAS (Awasi Wajah Alun-alun Sekitar) adalah aplikasi web yang dibuat untuk membantu proses identifikasi juru parkir resmi dan pelaporan indikasi parkir ilegal di area publik. Sistem ini menggunakan teknologi pengenalan wajah untuk mencocokkan wajah yang dipindai dengan data juru parkir yang telah terdaftar di database.", styles["Body"]))
    story.append(p("Proyek ini dikembangkan sebagai tugas akhir semester dengan fokus pada integrasi frontend, backend, database, penyimpanan file, dashboard monitoring, dan layanan AI berbasis face recognition.", styles["Body"]))

    story.append(p("2. Tujuan dan Manfaat Sistem", styles["H1Blue"]))
    story.append(p("Tujuan", styles["H2Dark"]))
    story += bullet([
        "Membuat sistem web untuk memverifikasi legalitas juru parkir melalui scan wajah.",
        "Menyediakan dashboard admin untuk monitoring aktivitas scan dan laporan.",
        "Menyimpan arsip foto hasil scan untuk laporan yang dikirim masyarakat.",
        "Mengelola data juru parkir, area, aktivitas scan, dan laporan secara terpusat.",
    ], styles["Body"])
    story.append(p("Manfaat", styles["H2Dark"]))
    story += bullet([
        "Membantu petugas melakukan verifikasi juru parkir secara cepat.",
        "Meningkatkan transparansi data juru parkir resmi.",
        "Memudahkan masyarakat mengirim laporan ketika ditemukan juru parkir tidak terdaftar.",
        "Menyediakan data historis untuk evaluasi dan monitoring.",
    ], styles["Body"])

    story.append(p("3. Ruang Lingkup", styles["H1Blue"]))
    story.append(table([
        ["Bagian", "Cakupan"],
        ["Frontend", "Landing page, scan wajah, form laporan, login admin, dashboard, halaman laporan, aktivitas scan, juru parkir."],
        ["Backend", "REST API untuk autentikasi, juru parkir, aktivitas scan, laporan, dashboard, notifikasi, dan static file."],
        ["Database", "PostgreSQL untuk menyimpan user, juru parkir, area, scan, laporan, dan relasi data."],
        ["AI", "InsightFace untuk deteksi wajah dan embedding 512 dimensi, lalu pencocokan cosine similarity."],
        ["Deployment", "Frontend di Vercel, backend dan PostgreSQL di VPS, akses publik backend melalui Ngrok."],
    ], [3.4 * cm, 12.3 * cm], styles))

    story.append(p("4. Fitur Utama", styles["H1Blue"]))
    story.append(table([
        ["Fitur", "Deskripsi"],
        ["Scan Wajah", "Pengguna dapat mengambil foto dari kamera atau upload gambar untuk mengecek apakah wajah cocok dengan juru parkir terdaftar."],
        ["Face Recognition", "Backend memproses gambar menggunakan InsightFace dan membandingkan embedding dengan data wajah tersimpan."],
        ["Form Laporan", "Jika hasil scan tidak terdaftar, pengguna dapat mengirim laporan berisi nama pelapor, lokasi, deskripsi, dan foto scan."],
        ["Dashboard Admin", "Menampilkan statistik jumlah scan, juru parkir legal, laporan masuk, peringatan, aktivitas terbaru, dan tren scan bulanan."],
        ["Manajemen Laporan", "Admin dapat melihat detail laporan, melihat foto hasil scan, dan memperbarui status laporan."],
        ["Arsip Foto Scan", "Foto scan disimpan pada server dan ditampilkan kembali pada detail laporan."],
        ["Notifikasi", "Dashboard menampilkan notifikasi laporan masuk untuk admin."],
    ], [4 * cm, 11.7 * cm], styles))

    story.append(PageBreak())
    story.append(p("5. Tech Stack", styles["H1Blue"]))
    story.append(table([
        ["Layer", "Teknologi", "Keterangan"],
        ["Frontend", "React 19, TypeScript, Vite 8", "Membangun SPA modern dengan routing dan komponen dashboard."],
        ["Styling", "Tailwind CSS 4, Lucide React", "Membuat UI responsif dan ikon dashboard."],
        ["HTTP Client", "Axios", "Komunikasi frontend ke backend API."],
        ["Backend", "FastAPI, Uvicorn", "REST API, upload file, routing, dan static file serving."],
        ["Database", "PostgreSQL, SQLAlchemy", "Penyimpanan data relasional."],
        ["Authentication", "JWT, python-jose, passlib bcrypt", "Login admin dan proteksi halaman dashboard."],
        ["AI", "InsightFace, ONNX Runtime, OpenCV, NumPy", "Deteksi wajah, ekstraksi embedding, dan pencocokan wajah."],
        ["Deployment", "Vercel, VPS, Ngrok", "Frontend publik di Vercel, backend di VPS, tunnel HTTPS via Ngrok."],
    ], [2.8 * cm, 5.3 * cm, 7.6 * cm], styles))

    story.append(p("6. Arsitektur Sistem", styles["H1Blue"]))
    story.append(p("Sistem menggunakan arsitektur client-server. Frontend berjalan sebagai single page application di Vercel. Backend berjalan di VPS menggunakan FastAPI. Database PostgreSQL juga berjalan di VPS. File foto disimpan di direktori server dan diekspos sebagai static file melalui endpoint /photos.", styles["Body"]))
    story.append(table([
        ["Urutan", "Komponen", "Koneksi / Fungsi"],
        ["1", "User Browser", "Pengguna membuka aplikasi melalui browser menggunakan HTTPS."],
        ["2", "Frontend React di Vercel", "Menampilkan halaman publik, fitur scan, login admin, dan dashboard."],
        ["3", "Axios REST API", "Frontend mengirim request ke backend melalui base URL API."],
        ["4", "Ngrok Public URL", "Menjadi tunnel HTTPS publik menuju backend yang berjalan di VPS."],
        ["5", "FastAPI Backend di VPS", "Memproses request, autentikasi, scan wajah, laporan, dashboard, dan static file."],
        ["6", "PostgreSQL Database", "Menyimpan user, juru parkir, aktivitas scan, laporan, area, dan relasi data."],
        ["7", "InsightFace AI Service", "Mendeteksi wajah, membuat embedding, dan mencocokkan wajah hasil scan."],
        ["8", "Static Files /photos", "Menyajikan foto profil juru parkir dan arsip foto hasil scan laporan."],
    ], [1.6 * cm, 4.5 * cm, 9.6 * cm], styles))
    story.append(table([
        ["Komponen", "Peran"],
        ["React Frontend", "Menampilkan halaman publik, scan, dashboard admin, laporan, dan grafik."],
        ["FastAPI Backend", "Menerima request API, menjalankan proses AI, menyimpan scan dan laporan."],
        ["PostgreSQL", "Menyimpan data user, juru parkir, area, scan, laporan, dan status."],
        ["InsightFace", "Mendeteksi wajah dan menghasilkan face embedding untuk proses matching."],
        ["Static File Server", "Menyajikan foto profil juru parkir dan foto hasil scan laporan."],
    ], [4 * cm, 11.7 * cm], styles))

    story.append(p("7. Flow Sistem", styles["H1Blue"]))
    story.append(p("Flow Scan Wajah", styles["H2Dark"]))
    story += bullet([
        "Pengguna membuka halaman utama dan memilih fitur scan wajah.",
        "Pengguna mengambil foto dari kamera atau mengunggah gambar.",
        "Frontend mengirim gambar ke endpoint /api/aktivitas-scan/scan-wajah.",
        "Backend menyimpan foto scan ke /home/teguh/awas-photos/scans.",
        "Backend menjalankan deteksi wajah dan ekstraksi embedding menggunakan InsightFace.",
        "Embedding hasil scan dibandingkan dengan embedding juru parkir aktif.",
        "Backend menyimpan aktivitas scan ke database dan mengembalikan hasil ke frontend.",
    ], styles["Body"])
    story.append(p("Flow Laporan", styles["H2Dark"]))
    story += bullet([
        "Jika hasil scan tidak terdaftar, frontend menampilkan form laporan.",
        "Pengguna mengisi nama, lokasi, dan deskripsi.",
        "Frontend mengirim laporan beserta foto_path dari hasil scan.",
        "Backend menyimpan laporan ke tabel laporan.",
        "Admin membuka halaman laporan dan melihat detail laporan beserta foto hasil scan.",
    ], styles["Body"])

    story.append(PageBreak())
    story.append(p("8. Desain Database", styles["H1Blue"]))
    story.append(table([
        ["Tabel", "Fungsi", "Field Penting"],
        ["users", "Menyimpan akun admin/user.", "id, nama, email, password, role, notif_last_seen"],
        ["area", "Menyimpan data area parkir.", "id, nama_area"],
        ["sub_area", "Sub-area dari area utama.", "id, nama, area_id"],
        ["koordinator", "Data koordinator lapangan.", "id, nama, area_id"],
        ["titik_parkir", "Lokasi/titik parkir.", "id, nama_titik, sub_area_id, alamat"],
        ["juru_parkir", "Data juru parkir resmi.", "id, nama_lengkap, no_ktp, area_id, foto_path, face_encoding, status"],
        ["aktivitas_scan", "Riwayat hasil scan wajah.", "id, juru_parkir_id, hasil, confidence, foto_scan_path, waktu_scan"],
        ["laporan", "Laporan masyarakat/admin.", "id, pelapor_nama, lokasi, deskripsi, foto_path, status, created_at"],
    ], [3 * cm, 4.6 * cm, 8.1 * cm], styles))
    story.append(p("Data yang telah diintegrasikan mencakup 1.641 juru parkir, 50 area, data aktivitas scan, laporan, dan data wajah yang sudah diregistrasi untuk face recognition.", styles["Body"]))

    story.append(p("9. API dan Modul Backend", styles["H1Blue"]))
    story.append(table([
        ["Router", "Endpoint Utama", "Fungsi"],
        ["auth", "/api/auth/login", "Login dan generate JWT."],
        ["juru_parkir", "/api/juru-parkir, /register-wajah", "CRUD data juru parkir dan registrasi face encoding."],
        ["aktivitas_scan", "/api/aktivitas-scan/scan-wajah", "Upload foto scan, proses AI, simpan aktivitas scan."],
        ["laporan", "/api/laporan", "Membuat, membaca, dan update status laporan."],
        ["dashboard", "/api/dashboard/stats, /tren-scan", "Statistik dashboard, aktivitas terbaru, tren scan bulanan."],
        ["notifikasi", "/api/notifikasi", "Notifikasi laporan baru untuk admin."],
        ["photos", "/photos, /api/photos", "Menyajikan foto profil dan foto scan sebagai static file."],
    ], [2.7 * cm, 5.1 * cm, 7.9 * cm], styles))

    story.append(p("10. AI Face Recognition", styles["H1Blue"]))
    story.append(p("Sistem AI menggunakan InsightFace untuk mendeteksi wajah dan mengekstraksi embedding wajah. Embedding adalah representasi numerik wajah dalam bentuk vektor 512 dimensi. Saat scan dilakukan, embedding wajah hasil scan dibandingkan dengan embedding yang tersimpan di database.", styles["Body"]))
    story += bullet([
        "Backend menerima file gambar dan memvalidasi file sebagai image.",
        "InsightFace mendeteksi wajah pada gambar.",
        "Model menghasilkan embedding wajah.",
        "Embedding dibandingkan dengan face encoding juru parkir aktif.",
        "Cosine similarity digunakan untuk menentukan kecocokan.",
        "Jika confidence melewati threshold, status menjadi terdaftar; jika tidak, tidak_terdaftar.",
    ], styles["Body"])

    story.append(PageBreak())
    story.append(p("11. Frontend dan Dashboard", styles["H1Blue"]))
    story.append(p("Frontend dibangun dengan React dan TypeScript. Routing menggunakan React Router. Komunikasi API menggunakan Axios dengan base URL dari environment variable VITE_API_URL.", styles["Body"]))
    story.append(p("Halaman Utama", styles["H2Dark"]))
    story += bullet([
        "Menampilkan informasi sistem AWAS.",
        "Menyediakan section scan wajah pada anchor #scan.",
        "Menggunakan kamera atau upload gambar untuk proses identifikasi.",
    ], styles["Body"])
    story.append(p("Dashboard Admin", styles["H2Dark"]))
    story += bullet([
        "Statistik total scan hari ini dan perubahan dari kemarin.",
        "Jumlah juru parkir legal dan persentase terverifikasi.",
        "Total scan tidak terdaftar.",
        "Total laporan masuk dan laporan pending.",
        "Tren scan per bulan dengan grafik bar dan hover angka.",
        "Aktivitas scan terbaru dan peringatan aktif.",
    ], styles["Body"])
    story.append(p("Halaman Laporan", styles["H2Dark"]))
    story += bullet([
        "Menampilkan daftar laporan masuk.",
        "Filter status laporan.",
        "Detail laporan dalam modal.",
        "Menampilkan foto hasil scan dari laporan.",
        "Update status laporan.",
    ], styles["Body"])

    story.append(p("12. Deployment", styles["H1Blue"]))
    story.append(table([
        ["Komponen", "Lokasi Deployment", "Keterangan"],
        ["Frontend", "Vercel", "URL produksi: https://awas-pwt.vercel.app"],
        ["Backend", "VPS", "FastAPI dijalankan menggunakan Uvicorn."],
        ["Database", "VPS", "PostgreSQL untuk data aplikasi."],
        ["Public Backend URL", "Ngrok", "Digunakan untuk expose API backend ke internet."],
        ["Foto/File", "VPS", "Disimpan di /home/teguh/awas-photos."],
    ], [3.5 * cm, 4.2 * cm, 8 * cm], styles))
    story += bullet([
        "Frontend menggunakan VITE_API_URL=https://7950-118-99-73-92.ngrok-free.app/api.",
        "Backend melakukan mount static file pada path /photos.",
        "Foto scan laporan disimpan di /home/teguh/awas-photos/scans.",
        "CORS backend mengizinkan origin Vercel.",
    ], styles["Body"])

    story.append(p("13. Pengujian", styles["H1Blue"]))
    story.append(table([
        ["Pengujian", "Hasil"],
        ["Login admin", "Berhasil login menggunakan akun admin dan mengakses dashboard."],
        ["Scan wajah terdaftar", "Berhasil mengembalikan status terdaftar, nama, area, dan confidence."],
        ["Scan wajah tidak terdaftar", "Berhasil menampilkan form laporan."],
        ["Kirim laporan", "Berhasil membuat record laporan dengan foto_path."],
        ["Detail laporan", "Berhasil menampilkan foto hasil scan setelah URL foto disesuaikan ke backend origin."],
        ["Dashboard tren scan", "API mengembalikan data bulanan dan frontend menampilkan grafik bar."],
        ["Static file photo", "Foto scan dapat diakses melalui URL /photos/scans/{filename}.jpg."],
    ], [4.6 * cm, 11.1 * cm], styles))

    story.append(p("14. Kendala dan Solusi", styles["H1Blue"]))
    story.append(table([
        ["Kendala", "Solusi"],
        ["Foto laporan tidak tampil di Vercel", "Path foto relatif /photos/... diarahkan ke domain Vercel. Solusi: membuat helper photoUrl() untuk prepend backend origin."],
        ["Foto hasil scan awalnya tidak tersimpan", "Endpoint scan diubah agar menyimpan file ke direktori scans dan menyimpan foto_scan_path ke database."],
        ["Grafik tren awalnya kosong", "Masalah CSS flexbox diperbaiki dengan layout chart yang memiliki tinggi eksplisit dan bar dari bawah."],
        ["Ngrok free URL dapat berubah", "Frontend environment perlu diperbarui jika URL Ngrok berubah."],
        ["Sebagian data wajah belum lengkap", "Perlu proses registrasi wajah tambahan untuk juru parkir yang belum memiliki face encoding."],
    ], [4.8 * cm, 10.9 * cm], styles))

    story.append(PageBreak())
    story.append(p("15. Kesimpulan", styles["H1Blue"]))
    story.append(p("Proyek AWAS berhasil mengintegrasikan aplikasi frontend, backend, database, static file storage, dan AI face recognition dalam satu sistem yang dapat digunakan untuk identifikasi juru parkir dan pelaporan parkir ilegal. Sistem dapat melakukan scan wajah, mencocokkan wajah dengan data juru parkir, menyimpan riwayat scan, membuat laporan, menyimpan foto hasil scan sebagai arsip, dan menampilkan data monitoring melalui dashboard admin.", styles["Body"]))
    story.append(p("Dari sisi teknis, proyek ini menunjukkan implementasi arsitektur web modern berbasis React dan FastAPI, integrasi PostgreSQL, penggunaan InsightFace untuk face recognition, serta deployment ke Vercel dan VPS.", styles["Body"]))

    story.append(p("16. Pengembangan Lanjutan", styles["H1Blue"]))
    story += bullet([
        "Menggunakan domain tetap untuk backend agar tidak bergantung pada Ngrok free tunnel.",
        "Menambah fitur role koordinator atau petugas lapangan.",
        "Menambah export laporan ke PDF/Excel dari dashboard.",
        "Menambah peta lokasi laporan dan titik parkir.",
        "Melengkapi face encoding untuk seluruh juru parkir aktif.",
        "Menambah audit log untuk aktivitas admin.",
        "Menambah kompresi dan lifecycle policy untuk arsip foto scan.",
    ], styles["Body"])

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    build()
