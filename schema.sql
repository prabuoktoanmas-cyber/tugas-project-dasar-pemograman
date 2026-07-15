-- ============================================================
-- Wash Shoes Management System - Database Schema
-- Dasar Programming - Sesi 13 - TI25A
-- Anmas Prabuokto - NIM 20250040084
-- ============================================================

CREATE DATABASE IF NOT EXISTS wash_shoes_db;
USE wash_shoes_db;

-- Tabel Users (untuk login)
CREATE TABLE IF NOT EXISTS users (
    id_user INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nama_lengkap VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Pelanggan
CREATE TABLE IF NOT EXISTS pelanggan (
    id_pelanggan INT AUTO_INCREMENT PRIMARY KEY,
    nama_pelanggan VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Sepatu
CREATE TABLE IF NOT EXISTS sepatu (
    id_sepatu INT AUTO_INCREMENT PRIMARY KEY,
    id_pelanggan INT NOT NULL,
    jenis_sepatu VARCHAR(100) NOT NULL,
    warna_sepatu VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan) ON DELETE CASCADE
);

-- Tabel Layanan
CREATE TABLE IF NOT EXISTS layanan (
    id_layanan INT AUTO_INCREMENT PRIMARY KEY,
    nama_layanan VARCHAR(100) NOT NULL,
    tarif DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Petugas
CREATE TABLE IF NOT EXISTS petugas (
    id_petugas INT AUTO_INCREMENT PRIMARY KEY,
    nama_petugas VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Transaksi (menggabungkan keempat modul lainnya)
CREATE TABLE IF NOT EXISTS transaksi (
    id_transaksi INT AUTO_INCREMENT PRIMARY KEY,
    id_pelanggan INT NOT NULL,
    id_sepatu INT NOT NULL,
    id_layanan INT NOT NULL,
    id_petugas INT NOT NULL,
    tanggal_transaksi DATE NOT NULL,
    status VARCHAR(30) DEFAULT 'Diproses',
    total_bayar DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan) ON DELETE CASCADE,
    FOREIGN KEY (id_sepatu) REFERENCES sepatu(id_sepatu) ON DELETE CASCADE,
    FOREIGN KEY (id_layanan) REFERENCES layanan(id_layanan) ON DELETE CASCADE,
    FOREIGN KEY (id_petugas) REFERENCES petugas(id_petugas) ON DELETE CASCADE
);

-- ============================================================
-- Data Contoh (Sample Data)
-- ============================================================

-- Akun login default -> username: admin | password: admin123
-- (Segera ganti password ini setelah login pertama kali di aplikasi nyata)
INSERT INTO users (username, password_hash, nama_lengkap) VALUES
('admin', 'pbkdf2:sha256:1000000$8QH0u97uAHixjDnK$32c7d5c78ad384cac01e9e1a601ddba724e3091c102b0bbe2a413be74a1476a6', 'Administrator');

INSERT INTO pelanggan (nama_pelanggan, no_hp) VALUES
('Budi Santoso', '081234567890'),
('Siti Aminah', '082345678901'),
('Rahmat Hidayat', '083456789012');

INSERT INTO sepatu (id_pelanggan, jenis_sepatu, warna_sepatu) VALUES
(1, 'Sneakers', 'Putih'),
(2, 'Boots', 'Coklat'),
(3, 'Sandal', 'Hitam');

INSERT INTO layanan (nama_layanan, tarif) VALUES
('Cuci Reguler', 25000.00),
('Cuci + Deep Clean', 45000.00),
('Cuci Express (1 Hari)', 60000.00);

INSERT INTO petugas (nama_petugas, no_hp) VALUES
('Andi Wijaya', '085678901234'),
('Dewi Lestari', '086789012345');

INSERT INTO transaksi (id_pelanggan, id_sepatu, id_layanan, id_petugas, tanggal_transaksi, status, total_bayar) VALUES
(1, 1, 1, 1, CURDATE(), 'Selesai', 25000.00),
(2, 2, 2, 2, CURDATE(), 'Diproses', 45000.00);
