# TST Attendance Portal (Ratu)

## Daftar Isi
1. [Pengenalan Sistem](#pengenalan-sistem)
2. [Fitur Utama](#fitur-utama)
3. [Arsitektur Sistem](#arsitektur-sistem)
4. [Cara Akses](#cara-akses)
5. [Instalasi & Setup](#instalasi--setup)
6. [Panduan Penggunaan](#panduan-penggunaan)
7. [API Documentation](#api-documentation)
8. [Troubleshooting](#troubleshooting)

---

## Pengenalan Sistem

**TST Attendance Portal (Ratu)** adalah sistem manajemen kehadiran (attendance) terintegrasi yang dirancang untuk mempermudah proses check-in peserta event secara real-time. Sistem ini menggunakan verifikasi identitas terpusat dan JWT token untuk keamanan maksimal.

### Informasi Teknis
- **Nama Layanan**: TST Attendance Portal (Ratu)
- **URL Produksi**: https://ratu.theokaitou.my.id
- **Bahasa Pemrograman**: Python (FastAPI)
- **Database**: In-Memory (dapat diperluas dengan PostgreSQL)
- **Deployment**: Docker + Docker Compose
- **Infrastruktur**: Cloud dengan Cloudflare TLS

### Komponen Sistem
1. **Portal Service (Ratu)** - Frontend dan API Gateway
2. **Attendance Service** - Backend untuk manajemen check-in
3. **Identity Service (Dina)** - Sistem autentikasi terpusat
4. **Nginx** - Reverse proxy

---

## Fitur Utama

### ✨ User Features
- **User Registration & Login** - Pendaftaran akun dengan role-based access
- **Quick Check-in** - Proses check-in peserta dengan Event ID dan Ticket ID
- **Real-time Attendance Report** - Laporan kehadiran yang update secara real-time
- **Session Management** - Manajemen token dan session

### 🔒 Security Features
- **JWT Authentication** - Token-based authentication (HS256)
- **Password Hashing** - Password tersimpan secara aman dengan bcrypt
- **Role-based Access Control** - Committee dan Admin roles
- **HTTPS/TLS** - Enkripsi data in-transit via Cloudflare

### UX Features
- **Responsive Design** - Mobile-friendly interface
- **Alibaba-style UI** - Modern, clean design dengan dark blue theme
- **Real-time Status Badge** - Online/Offline status indicator
- **Fast Performance** - Optimized untuk response time cepat

---

## Arsitektur Sistem

```
┌─────────────────────────────────────────────────────┐
│         HTTPS (Cloudflare TLS)                      │
│         ratu.theokaitou.my.id                       │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │   Nginx (Port 80/443)   │
        │   Reverse Proxy         │
        └────────────┬────────────┘
                     │
        ┌────────────▼─────────────────┐
        │   Portal Service (Ratu)      │
        │   Port: 18082 (localhost)    │
        │   FastAPI + Jinja2 Templates │
        └────────────┬────────────────┘
                     │
        ┌────────────┴────────────────────────┐
        │                                     │
   ┌────▼─────────────┐          ┌───────────▼──────────┐
   │ Attendance Svc   │          │  Identity Svc (Dina) │
   │ Port: 8000       │          │  https://dina...     │
   │ (Internal)       │          │  (External)          │
   └──────────────────┘          └──────────────────────┘
```

### Alur Request
1. User membuka `https://ratu.theokaitou.my.id`
2. Nginx forward request ke Portal Service (port 18082)
3. Portal Service render landing page atau portal page
4. User login → Portal forward ke Identity Service (Dina)
5. Token diterima → User bisa check-in
6. Check-in → Portal forward ke Attendance Service
7. Attendance Service catat check-in dan return response

---

## Cara Akses

### Akses Web
1. **Landing Page (Home)**
   - URL: https://ratu.theokaitou.my.id/
   - Menampilkan overview sistem, fitur, dan cara kerja
   - Tombol "Get Started" untuk akses portal

2. **Portal Check-in**
   - URL: https://ratu.theokaitou.my.id/portal
   - Login/Register jika belum memiliki akun
   - Lakukan check-in atau lihat attendance recap

### Health Check
```bash
curl -k https://ratu.theokaitou.my.id/health
# Response:
# {"status":"ok","service":"portal","identity_base":"https://dina.theokaitou.my.id"}
```

### API Endpoints

#### Authentication
```bash
# Register User
POST /api/auth/register
Content-Type: application/json

{
  "username": "user123",
  "password": "password123",
  "role": "admin"  # or "committee"
}

# Login
POST /api/auth/login
Content-Type: application/json

{
  "username": "user123",
  "password": "password123"
}

# Get Current User Info
GET /api/auth/me
Authorization: Bearer <TOKEN>
```

#### Check-in
```bash
# Record Check-in
POST /api/checkins
Authorization: Bearer <TOKEN>
Content-Type: application/json

{
  "event_id": "E001",
  "ticket_id": "T001"
}

# Get Attendance Report
GET /api/attendance/{event_id}
Authorization: Bearer <TOKEN>
```

---

## Instalasi & Setup

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (untuk development lokal)
- Git

### Local Development Setup

1. **Clone Repository**
```bash
git clone https://github.com/ratukhansaaaa/tst-ratu-attendance-portal.git
cd tst-ratu-attendance-portal
```

2. **Setup Environment Variables**
```bash
# Create .env file
cat > .env << EOF
JWT_SECRET=RatuDinaTST2026_
JWT_ALG=HS256
IDENTITY_BASE_URL=https://dina.theokaitou.my.id
ATTENDANCE_BASE_URL=http://ratu-attendance:8000
EOF
```

3. **Build & Run with Docker Compose**
```bash
# Development (with local nginx proxy)
docker-compose up -d

# Or production (without local nginx)
docker-compose -f docker-compose.prod.yml up -d
```

4. **Access the Application**
- Landing Page: http://localhost:18082
- Portal: http://localhost:18082/portal
- Health: http://localhost:18082/health

### Production Deployment

1. **SSH ke Production Server**
```bash
ssh -o ProxyCommand="cloudflared access ssh --hostname %h" root@ssh.theokaitou.my.id
```

2. **Deploy Code**
```bash
cd /root/tst-ratu-attendance-portal
# Pull latest code
git pull origin main
# Or manually update files

# Deploy containers
./deploy.sh
```

3. **Verify Deployment**
```bash
# Check container status
docker ps | grep ratu

# Check logs
docker logs ratu
docker logs ratu-attendance

# Test endpoint
curl -k https://ratu.theokaitou.my.id/health
```

### File Structure
```
tst-ratu-attendance-portal/
├── portal_service/               # Portal & API Gateway
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app & routing
│   │   ├── proxy.py             # HTTP forwarding utility
│   │   └── models.py            # Data models
│   ├── templates/
│   │   ├── landing.html         # Landing page
│   │   └── index.html           # Portal page
│   ├── static/
│   │   ├── styles.css           # Main stylesheet
│   │   └── app.js               # Client-side logic
│   ├── Dockerfile
│   └── requirements.txt
│
├── attendance_service/           # Attendance backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── auth.py              # JWT validation
│   │   └── models.py            # Data models
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml           # Local development
├── docker-compose.prod.yml      # Production
├── deploy.sh                    # Deployment script
├── README.md                    # This file
└── .env                         # Environment variables
```

---

## Panduan Penggunaan

### Untuk Operator Check-in

#### 1. Login ke Portal
1. Buka https://ratu.theokaitou.my.id/portal
2. Masukkan username dan password
3. Klik tombol "Masuk"
4. Tunggu halaman memuat - status badge berubah menjadi "Online"

#### 2. Melakukan Check-in
1. Di halaman portal, pilih "Check-in Cepat" dari sidebar
2. Isi form:
   - **Event ID**: Kode event (contoh: E001, SEMINAR2026)
   - **Ticket ID**: Nomor tiket peserta (contoh: T001, TK-12345)
3. Klik "Check-in Peserta"
4. Tunggu konfirmasi - jika berhasil, form ticket ID akan kosong otomatis
5. Peserta sudah tercatat dalam attendance report

#### 3. Melihat Rekap Attendance
1. Pilih "Rekap Attendance" dari sidebar
2. Isi **Event ID** (harus sama dengan event saat check-in)
3. Klik "Lihat Rekap"
4. Lihat daftar semua peserta yang sudah check-in dengan waktu check-in

### Untuk Peserta/Guest

#### 1. Register Akun
1. Buka https://ratu.theokaitou.my.id/portal
2. Scroll ke bagian "Daftar Akun Baru"
3. Isi form:
   - **Username**: Pilih username unik
   - **Password**: Password minimal 6 karakter
   - **Role**: Pilih "committee" atau "admin"
4. Klik "Daftar"
5. Akun berhasil dibuat, sekarang bisa login

#### 2. Cek Status Check-in
Beri username/password ke operator untuk melakukan check-in, atau operator bisa:
1. Login dengan akun masing-masing
2. Lakukan check-in dengan ticket ID yang sesuai

### Contoh Use Case

**Skenario: Event "TST 2026" dengan 100 peserta**

1. **Persiapan**
   - Admin buat 100 ticket IDs (T001-T100)
   - Berikan password akun operator ke tim check-in

2. **Hari Event**
   - Operator login ke portal dengan akun mereka
   - Peserta datang dengan ticket/identitas
   - Operator input Event ID "TST2026" dan Ticket ID peserta
   - Sistem catat check-in dengan timestamp

3. **Laporan**
   - Setelah event selesai, lihat rekap dengan Event ID "TST2026"
   - Export data untuk reporting/follow-up

---

## API Documentation

### Authentication Endpoints

#### POST /api/auth/register
Register akun baru
```
Request:
{
  "username": "john_doe",
  "password": "secure_pass123",
  "role": "admin"
}

Response (200 OK):
{
  "message": "registered",
  "username": "john_doe",
  "role": "admin"
}
```

#### POST /api/auth/login
Login dan dapatkan token
```
Request:
{
  "username": "john_doe",
  "password": "secure_pass123"
}

Response (200 OK):
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### GET /api/auth/me
Get informasi user yang sedang login
```
Header:
Authorization: Bearer <TOKEN>

Response (200 OK):
{
  "sub": "john_doe",
  "role": "admin",
  "iat": 1704779890,
  "exp": 1704783490
}
```

### Attendance Endpoints

#### POST /api/checkins
Record check-in peserta
```
Header:
Authorization: Bearer <TOKEN>

Request:
{
  "event_id": "TST2026",
  "ticket_id": "T001"
}

Response (200 OK):
{
  "message": "check-in recorded",
  "record": {
    "event_id": "TST2026",
    "ticket_id": "T001",
    "checked_in_at_utc": "2026-01-08T15:30:45.123456+00:00",
    "checked_in_by": "operator1"
  }
}
```

#### GET /api/attendance/{event_id}
Get attendance report untuk event tertentu
```
Header:
Authorization: Bearer <TOKEN>

Response (200 OK):
{
  "event_id": "TST2026",
  "total": 25,
  "records": [
    {
      "event_id": "TST2026",
      "ticket_id": "T001",
      "checked_in_at_utc": "2026-01-08T15:30:45.123456+00:00",
      "checked_in_by": "operator1"
    },
    {
      "event_id": "TST2026",
      "ticket_id": "T002",
      "checked_in_at_utc": "2026-01-08T15:31:10.654321+00:00",
      "checked_in_by": "operator1"
    }
    ...
  ]
}
```

### Error Responses

#### 401 Unauthorized
```json
{
  "detail": "Invalid token"
}
```

#### 400 Bad Request
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "ticket_id"],
      "msg": "Field required"
    }
  ]
}
```

#### 404 Not Found
```json
{
  "detail": "Not found"
}
```

---

## Troubleshooting

### Problem: "Connection Reset" saat akses portal
**Solusi:**
- Check apakah containers running: `docker ps`
- Restart containers: `./deploy.sh`
- Check logs: `docker logs ratu`

### Problem: "Invalid token" saat check-in
**Solusi:**
- Token expired (berlaku 1 jam), login ulang
- Check apakah menggunakan token yang benar: `GET /api/auth/me`

### Problem: CSS/JS tidak ter-load (halaman blank)
**Solusi:**
- Clear browser cache (Ctrl+Shift+Delete)
- Hard refresh: Ctrl+F5 (atau Cmd+Shift+R di Mac)
- Check apakah static files exist: `docker exec ratu ls -la /app/static/`

### Problem: Cannot connect to dina.theokaitou.my.id
**Solusi:**
- Check network connectivity dari server production
- Verify IDENTITY_BASE_URL di `.env`
- Test: `curl -k https://dina.theokaitou.my.id/health`

### Problem: Port 18082 already in use
**Solusi:**
- Find process using port: `lsof -i :18082`
- Kill process: `kill -9 <PID>`
- Or change port di docker-compose.yml

### Problem: HTTPS certificate error
**Solusi:**
- Certificate sudah di-handle oleh Cloudflare (TLS termination)
- Untuk testing lokal: gunakan `-k` flag: `curl -k https://...`
- Ensure `.env` menggunakan https untuk IDENTITY_BASE_URL

---

## Development Notes

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| JWT_SECRET | (required) | Secret key untuk sign JWT tokens |
| JWT_ALG | HS256 | Algorithm untuk JWT |
| IDENTITY_BASE_URL | (required) | Base URL untuk Identity Service (Dina) |
| ATTENDANCE_BASE_URL | (required) | Base URL untuk Attendance Service |

### Deployment Script (deploy.sh)
```bash
#!/bin/bash
# 1. Remove old containers
# 2. Build new images dengan docker-compose
# 3. Start containers dengan docker-compose up
# 4. Show running containers status
```

### Testing API dengan cURL

```bash
# 1. Register
curl -k -X POST https://ratu.theokaitou.my.id/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"pass123","role":"admin"}'

# 2. Login (dapatkan token)
TOKEN=$(curl -s -k -X POST https://ratu.theokaitou.my.id/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"pass123"}' | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
echo "Token: $TOKEN"

# 3. Check-in
curl -k -X POST https://ratu.theokaitou.my.id/api/checkins \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"event_id":"E001","ticket_id":"T001"}'

# 4. Get Attendance
curl -k https://ratu.theokaitou.my.id/api/attendance/E001 \
  -H "Authorization: Bearer $TOKEN"
```

---

## Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Backend | FastAPI | 0.104.1 |
| Python | Python | 3.11 |
| JWT | PyJWT | 2.8.1 |
| Password Hashing | bcrypt | 4.1.2 |
| HTTP Client | httpx | 0.25.2 |
| Container | Docker | Latest |
| Orchestration | Docker Compose | Latest |
| Reverse Proxy | Nginx | Latest |
| TLS/HTTPS | Cloudflare | - |

---

## Security Considerations

1. **JWT Token Expiration**: Token berlaku 1 jam (3600 detik)
2. **Password Hashing**: Semua password di-hash dengan bcrypt
3. **HTTPS/TLS**: Semua traffic ke-encrypt via Cloudflare
4. **CORS**: Diatur untuk mencegah akses cross-origin yang tidak diinginkan
5. **Input Validation**: Semua input di-validate di backend

---

## Performance

- **Response Time**: ~100-200ms untuk endpoint check-in
- **Concurrent Users**: Support untuk 100+ concurrent check-in
- **Database**: In-memory (dapat di-scale dengan Redis/PostgreSQL)
- **Caching**: Browser cache-busting dengan query string versioning

---

## Maintenance

### Regular Tasks
- Monitor server logs: `docker logs ratu`
- Check disk space: `df -h`
- Verify uptime: `docker stats`
- Backup attendance data (jika menggunakan database)

### Updates
```bash
# Pull latest code
git pull origin main

# Rebuild containers
./deploy.sh

# Verify health
curl -k https://ratu.theokaitou.my.id/health
```

---

## Contact & Support

Untuk pertanyaan atau issue:
1. Check dokumentasi ini terlebih dahulu
2. Review logs: `docker logs ratu`
3. Test API dengan curl commands
4. Contact development team dengan error details

---

## License & Attribution

- **Project**: TST Attendance Portal (Ratu)
- **Integration**: Identity Service (Dina) untuk authentication
- **Year**: 2026

---

**Last Updated**: January 8, 2026  
**Version**: 1.0.0
