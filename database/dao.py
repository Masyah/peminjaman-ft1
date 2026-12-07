"""DAO: seluruh perintah SQL ada di sini. Class model tidak berisi SQL."""
from datetime import datetime, timedelta

from database.koneksi import Koneksi
from models.aset import buat_aset
from models.pengguna import buat_pengguna, hash_password
from models.peminjaman import Peminjaman, StatusPeminjaman as S


def _jam(v):
    return (datetime.min + v).time() if isinstance(v, timedelta) else v


class PenggunaDAO:
    def cari_username(self, username):
        r = Koneksi.jalankan("SELECT * FROM pengguna WHERE username=%s", (username,), ambil=True)
        return buat_pengguna(r[0]) if r else None

    def semua(self):
        return Koneksi.jalankan("SELECT id_pengguna,nama,username,peran,nim_nip,asal_organisasi,"
                                "program_studi FROM pengguna ORDER BY peran,nama", ambil=True)

    def tambah(self, nama, username, password, peran, nim_nip, organisasi, prodi):
        if not (nama and username and password):
            raise ValueError("Nama, username, dan password wajib diisi")
        return Koneksi.jalankan(
            "INSERT INTO pengguna (nama,username,password_hash,peran,nim_nip,asal_organisasi,program_studi)"
            " VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (nama, username, hash_password(password), peran, nim_nip or None, organisasi or None, prodi or None))

    def hapus(self, id_pengguna):
        Koneksi.jalankan("DELETE FROM pengguna WHERE id_pengguna=%s", (id_pengguna,))


class AsetDAO:
    def semua(self, kelompok=None):
        sql = "SELECT * FROM aset"
        if kelompok == "ruang":
            sql += " WHERE jenis IN ('ruang_biasa','ruang_khusus')"
        elif kelompok == "alat":
            sql += " WHERE jenis='alat'"
        return [buat_aset(r) for r in Koneksi.jalankan(sql + " ORDER BY kode_aset", ambil=True)]

    def _nilai(self, a):
        return (a.nama_aset, a.JENIS_DB, getattr(a, "kapasitas", None), getattr(a, "lokasi", None),
                getattr(a, "kondisi", None), int(a.tersedia))

    def tambah(self, a):
        Koneksi.jalankan("INSERT INTO aset (nama_aset,jenis,kapasitas,lokasi,kondisi,tersedia,kode_aset)"
                         " VALUES (%s,%s,%s,%s,%s,%s,%s)", self._nilai(a) + (a.kode_aset,))

    def ubah(self, a):
        Koneksi.jalankan("UPDATE aset SET nama_aset=%s,jenis=%s,kapasitas=%s,lokasi=%s,kondisi=%s,"
                         "tersedia=%s WHERE kode_aset=%s", self._nilai(a) + (a.kode_aset,))

    def hapus(self, kode):
        Koneksi.jalankan("DELETE FROM aset WHERE kode_aset=%s", (kode,))


_SELECT = ("SELECT pm.*, u.nama AS nama_peminjam, a.nama_aset, a.jenis, a.kapasitas, a.lokasi,"
           " a.kondisi, a.tersedia FROM peminjaman pm"
           " JOIN pengguna u ON u.id_pengguna=pm.id_peminjam"
           " JOIN aset a ON a.kode_aset=pm.kode_aset ")


def _ke_peminjaman(r):
    return Peminjaman(r["id_peminjaman"], r["id_peminjam"], buat_aset(r), r["tanggal"],
                      _jam(r["jam_mulai"]), _jam(r["jam_selesai"]), r["keperluan"],
                      r["nomor_surat"] or "", S(r["status"]), r["id_kaprodi"],
                      r["nama_peminjam"], r["alasan_tolak"] or "")


class PeminjamanDAO:
    def _ambil(self, where="", params=()):
        rows = Koneksi.jalankan(f"{_SELECT} {where} ORDER BY pm.tanggal DESC, pm.jam_mulai",
                                params, ambil=True)
        return [_ke_peminjaman(r) for r in rows]

    def tambah(self, p):
        return Koneksi.jalankan(
            "INSERT INTO peminjaman (id_peminjam,kode_aset,tanggal,jam_mulai,jam_selesai,keperluan,"
            "nomor_surat,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (p.id_peminjam, p.aset.kode_aset, p.tanggal, p.jam_mulai, p.jam_selesai, p.keperluan,
             p.nomor_surat or None, p.status.value))

    def cari_id(self, id_p):
        r = self._ambil("WHERE pm.id_peminjaman=%s", (id_p,))
        return r[0] if r else None

    def aktif_pada(self, kode, tanggal):
        return self._ambil("WHERE pm.kode_aset=%s AND pm.tanggal=%s AND pm.status IN "
                           "('MENUNGGU_IZIN','DISETUJUI','DIPAKAI')", (kode, tanggal))

    def milik(self, id_peminjam):
        return self._ambil("WHERE pm.id_peminjam=%s", (id_peminjam,))

    def menunggu_izin(self):
        return self._ambil("WHERE pm.status='MENUNGGU_IZIN'")

    def operasional(self, tanggal):
        return self._ambil("WHERE pm.tanggal=%s AND pm.status IN ('DISETUJUI','DIPAKAI')", (tanggal,))

    def semua(self):
        return self._ambil()

    def update_status(self, p):
        Koneksi.jalankan("UPDATE peminjaman SET status=%s,id_kaprodi=%s,alasan_tolak=%s "
                         "WHERE id_peminjaman=%s",
                         (p.status.value, p.id_kaprodi, p.alasan_tolak or None, p.id_peminjaman))

    def tambah_riwayat(self, r):
        Koneksi.jalankan("INSERT INTO riwayat (id_peminjaman,waktu_catat,keterangan,pelaku) "
                         "VALUES (%s,%s,%s,%s)", (r.id_peminjaman, r.waktu_catat, r.keterangan, r.pelaku))

    def cari_riwayat(self, kata="", id_peminjam=None):
        k = f"%{kata.strip()}%"
        sql = ("SELECT r.waktu_catat,a.nama_aset,u.nama AS nama_peminjam,pm.tanggal,"
               "r.keterangan,r.pelaku FROM riwayat r"
               " JOIN peminjaman pm ON pm.id_peminjaman=r.id_peminjaman"
               " JOIN aset a ON a.kode_aset=pm.kode_aset"
               " JOIN pengguna u ON u.id_pengguna=pm.id_peminjam"
               " WHERE (u.nama LIKE %s OR a.nama_aset LIKE %s OR CAST(pm.tanggal AS CHAR) LIKE %s"
               " OR r.keterangan LIKE %s)")
        params = [k, k, k, k]
        if id_peminjam:
            sql += " AND pm.id_peminjam=%s"
            params.append(id_peminjam)
        return Koneksi.jalankan(sql + " ORDER BY r.waktu_catat DESC", tuple(params), ambil=True)
