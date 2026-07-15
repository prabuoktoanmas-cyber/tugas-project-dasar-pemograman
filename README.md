# Wash Shoes Management System

Aplikasi web sederhana untuk mengelola operasional usaha jasa cuci sepatu:
data pelanggan, sepatu, layanan, petugas, transaksi, dashboard ringkasan, dan pencarian data.

**Dasar Programming — Sesi 13 — TI25A**
Anmas Prabuokto — NIM 20250040084

## Tech Stack
- Python + Flask (server-side)
- MySQL / MariaDB (5 tabel relasional)
- HTML & CSS (dashboard bertema cuci sepatu)
- XAMPP (web server lokal / Apache + MySQL)

## Struktur Folder
```
wash-shoes/
├── app.py              # Route utama Flask (dashboard + CRUD semua modul)
├── db.py               # Helper koneksi & query database
├── config.py           # Konfigurasi koneksi database
├── schema.sql          # Struktur tabel + data contoh
├── requirements.txt
├── static/css/style.css
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── pelanggan.html
    ├── sepatu.html
    ├── layanan.html
    ├── petugas.html
    └── transaksi.html
```

## Login

Aplikasi sekarang memiliki halaman login. Semua halaman (dashboard & modul CRUD)
hanya bisa diakses setelah login.

**Akun default** (dibuat otomatis dari `schema.sql`):
- Username: `admin`
- Password: `admin123`

Segera ganti password ini lewat phpMyAdmin (tabel `users`) jika aplikasi dipakai sungguhan.

**Jika database `wash_shoes_db` sudah pernah dibuat sebelumnya** (belum ada tabel `users`),
tidak perlu impor ulang `schema.sql`. Cukup buka phpMyAdmin → pilih database `wash_shoes_db`
→ tab **SQL** → copy-paste isi file `update_login.sql` → klik **Go**.

## Cara Menjalankan (dengan XAMPP)

1. **Aktifkan XAMPP** → jalankan modul **Apache** dan **MySQL** dari XAMPP Control Panel.

2. **Buat database** → buka `http://localhost/phpmyadmin`, lalu import file `schema.sql`
   (atau jalankan isinya lewat tab SQL). Ini akan membuat database `wash_shoes_db`
   beserta 5 tabel dan data contoh.

3. **Install dependency Python**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Sesuaikan koneksi database** di `config.py` jika password MySQL Anda tidak kosong.

5. **Jalankan aplikasi**:
   ```bash
   python app.py
   ```

6. Buka browser ke **http://127.0.0.1:5000/**

## Fitur

| Modul | Fitur |
|---|---|
| Login | Autentikasi user dengan session, semua halaman terproteksi |
| Dashboard | Ringkasan total data semua modul + pendapatan + transaksi terbaru |
| Pelanggan | Tambah, edit inline, hapus, cari |
| Sepatu | Tambah, edit inline, hapus (relasi ke pelanggan) |
| Layanan | Tambah, edit inline, hapus (nama + tarif) |
| Petugas | Tambah, edit inline, hapus |
| Transaksi | Catat transaksi gabungan (pelanggan+sepatu+layanan+petugas), ubah status, hapus, cari |
| Laporan | Rekap pelanggan berdasarkan jumlah transaksi (siapa yang repeat order / pelanggan setia), filter minimal transaksi, dan detail riwayat lengkap per pelanggan |

## Skema Database (ERD Ringkas)

```
pelanggan (1) ──< sepatu (1) ──┐
petugas   (1) ──────────────┐ │
layanan   (1) ──────────────┼─┼──< transaksi
pelanggan (1) ───────────────┘
```
`transaksi` menyimpan foreign key ke `pelanggan`, `sepatu`, `layanan`, dan `petugas`
sehingga riwayat transaksi selalu bisa ditelusuri kembali.
