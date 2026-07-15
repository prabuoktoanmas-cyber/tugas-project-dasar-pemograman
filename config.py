"""
Konfigurasi koneksi database untuk Wash Shoes Management System.
Sesuaikan HOST, USER, PASSWORD, DATABASE dengan pengaturan XAMPP/MySQL di komputer Anda.
"""

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",          # default XAMPP kosong, ganti jika password MySQL Anda diisi
    "database": "wash_shoes_db",
    "port": 3306
}

SECRET_KEY = "wash-shoes-secret-key-ti25a"
