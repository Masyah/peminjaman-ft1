# Sistem Peminjaman Ruang dan Alat - Fakultas Teknik (PBO, Python)

## Menjalankan
1. Jalankan Laragon (Start All) -> buka PHPMyAdmin -> import `schema.sql` (membuat database `peminjaman_ft` + data awal).
2. `pip install -r requirements.txt`
3. `python main.py`

Koneksi default: host `localhost`, user `root`, tanpa password (default Laragon).
Ubah lewat environment variable `DB_HOST`, `DB_USER`, `DB_PASS`, `DB_NAME` bila berbeda.

## Akun contoh
| Peran | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Satpam | satpam | satpam123 |
| Kaprodi | kaprodi | kaprodi123 |
| Peminjam | budi / citra | budi123 / citra123 |

## Pengujian logika (tanpa database)
`python -m unittest tests.test_model -v`

## Struktur
- `models/` class PBO (Pengguna, Aset, Peminjaman, ManajerPeminjaman)
- `database/` Koneksi dan DAO (semua SQL di sini)
- `gui/` tampilan CustomTkinter
