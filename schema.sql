-- Jalankan di HeidiSQL (Laragon): File > Run SQL file, atau tempel lalu F9
CREATE DATABASE IF NOT EXISTS peminjaman_ft CHARACTER SET utf8mb4;
USE peminjaman_ft;
DROP TABLE IF EXISTS riwayat;
DROP TABLE IF EXISTS peminjaman;
DROP TABLE IF EXISTS aset;
DROP TABLE IF EXISTS pengguna;

CREATE TABLE pengguna (
  id_pengguna INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash CHAR(64) NOT NULL,
  peran ENUM('peminjam','satpam','kaprodi','admin') NOT NULL,
  nim_nip VARCHAR(30), asal_organisasi VARCHAR(100), program_studi VARCHAR(100)
);
CREATE TABLE aset (
  kode_aset VARCHAR(10) PRIMARY KEY,
  nama_aset VARCHAR(100) NOT NULL,
  jenis ENUM('ruang_biasa','ruang_khusus','alat') NOT NULL,
  kapasitas INT, lokasi VARCHAR(100), kondisi VARCHAR(50),
  tersedia TINYINT(1) NOT NULL DEFAULT 1
);
CREATE TABLE peminjaman (
  id_peminjaman INT AUTO_INCREMENT PRIMARY KEY,
  id_peminjam INT NOT NULL,
  kode_aset VARCHAR(10) NOT NULL,
  tanggal DATE NOT NULL, jam_mulai TIME NOT NULL, jam_selesai TIME NOT NULL,
  keperluan VARCHAR(255) NOT NULL, nomor_surat VARCHAR(100),
  status ENUM('MENUNGGU_IZIN','DISETUJUI','DITOLAK','DIBATALKAN','DIPAKAI','SELESAI') NOT NULL,
  id_kaprodi INT NULL, alasan_tolak VARCHAR(255),
  dibuat DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_peminjam) REFERENCES pengguna(id_pengguna),
  FOREIGN KEY (kode_aset) REFERENCES aset(kode_aset),
  FOREIGN KEY (id_kaprodi) REFERENCES pengguna(id_pengguna)
);
CREATE TABLE riwayat (
  id_riwayat INT AUTO_INCREMENT PRIMARY KEY,
  id_peminjaman INT NOT NULL,
  waktu_catat DATETIME DEFAULT CURRENT_TIMESTAMP,
  keterangan VARCHAR(255), pelaku VARCHAR(100),
  FOREIGN KEY (id_peminjaman) REFERENCES peminjaman(id_peminjaman) ON DELETE CASCADE
);

-- Data awal (password di-hash SHA-256, sama dengan hash_password() di Python)
INSERT INTO pengguna (nama,username,password_hash,peran,nim_nip,asal_organisasi,program_studi) VALUES
('Admin Fakultas','admin',SHA2('admin123',256),'admin',NULL,NULL,NULL),
('Pak Joko (Satpam)','satpam',SHA2('satpam123',256),'satpam',NULL,NULL,NULL),
('Dr. Ani (Kaprodi TI)','kaprodi',SHA2('kaprodi123',256),'kaprodi',NULL,NULL,'Teknik Informatika'),
('Budi Santoso','budi',SHA2('budi123',256),'peminjam','250411100001','HMIF',NULL),
('Citra Lestari','citra',SHA2('citra123',256),'peminjam','250411100002','UKM Robotik',NULL);
INSERT INTO aset (kode_aset,nama_aset,jenis,kapasitas,lokasi,kondisi) VALUES
('R01','RKBF 1.1','ruang_biasa',40,'RKBF Lt. 1',NULL),
('R02','RKBF 1.2','ruang_biasa',40,'RKBF Lt. 1',NULL),
('R03','RKBF 2.1','ruang_biasa',50,'RKBF Lt. 2',NULL),
('R10','Auditorium Mini','ruang_khusus',100,'Gedung Fakultas Teknik',NULL),
('A01','Proyektor Epson',  'alat',NULL,NULL,'Baik'),
('A02','Laptop Presentasi','alat',NULL,NULL,'Baik');
