-- ============================================================
-- UPDATE DATABASE YANG SUDAH ADA (tambah fitur login)
-- Jalankan file ini SAJA jika database wash_shoes_db sudah pernah dibuat sebelumnya.
-- Jika belum pernah, cukup jalankan schema.sql (sudah termasuk semuanya).
-- ============================================================

USE wash_shoes_db;

CREATE TABLE IF NOT EXISTS users (
    id_user INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nama_lengkap VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Akun login default -> username: admin | password: admin123
INSERT INTO users (username, password_hash, nama_lengkap) VALUES
('admin', 'pbkdf2:sha256:1000000$8QH0u97uAHixjDnK$32c7d5c78ad384cac01e9e1a601ddba724e3091c102b0bbe2a413be74a1476a6', 'Administrator');
