"""ManajerPeminjaman: logika bisnis (cek bentrok, alur izin, riwayat)."""
import csv
from datetime import date

from database.dao import AsetDAO, PenggunaDAO, PeminjamanDAO
from models.peminjaman import RiwayatPeminjaman, StatusPeminjaman as S


class ManajerPeminjaman:
    def __init__(self):
        self.aset_dao = AsetDAO()
        self.pengguna_dao = PenggunaDAO()
        self._dao = PeminjamanDAO()

    # --- query ---
    def jadwal(self, kode, tanggal):
        return self._dao.aktif_pada(kode, tanggal)

    def cari(self, id_p):
        return self._dao.cari_id(id_p)

    def milik(self, id_peminjam):
        return self._dao.milik(id_peminjam)

    def menunggu_izin(self):
        return self._dao.menunggu_izin()

    def operasional(self, tanggal):
        return self._dao.operasional(tanggal)

    def semua(self):
        return self._dao.semua()

    def cari_riwayat(self, kata="", id_peminjam=None):
        return self._dao.cari_riwayat(kata, id_peminjam)

    # --- bentrok & pengajuan ---
    def cek_bentrok(self, p):
        return [l for l in self._dao.aktif_pada(p.aset.kode_aset, p.tanggal) if p.is_bentrok(l)]

    def ajukan(self, p):
        """Mengembalikan (berhasil, pesan). ValueError bila data tidak valid."""
        if p.tanggal < date.today():
            raise ValueError("Tanggal peminjaman tidak boleh di masa lalu")
        if not p.aset.tersedia:
            raise ValueError("Aset ini sedang tidak dapat dipinjam")
        if p.aset.perlukan_izin() and not p.nomor_surat:
            raise ValueError("Ruang khusus wajib mengisi nomor surat resmi")
        bentrok = self.cek_bentrok(p)
        if bentrok:
            b = bentrok[0]
            return False, (f"Bentrok dengan jadwal {b.jam_mulai:%H:%M}-{b.jam_selesai:%H:%M} "
                           f"({b.nama_peminjam}). Pilih jam atau aset lain.")
        # POLYMORPHISM: tanpa if per tipe aset
        p.ubah_status(S.MENUNGGU_IZIN if p.aset.perlukan_izin() else S.DISETUJUI)
        p.id_peminjaman = self._dao.tambah(p)
        self._dao.tambah_riwayat(RiwayatPeminjaman.catat(
            p, f"Pengajuan dibuat, status {p.status.label}", p.nama_peminjam))
        return True, f"Pengajuan berhasil. Status: {p.status.label}"

    # --- perubahan status ---
    def simpan_status(self, p, pelaku, keterangan):
        self._dao.update_status(p)
        self._dao.tambah_riwayat(RiwayatPeminjaman.catat(p, keterangan, pelaku))

    def batalkan(self, id_p, pengguna):
        p = self._dao.cari_id(id_p)
        if p is None or p.id_peminjam != pengguna.id_pengguna:
            raise ValueError("Pengajuan tidak ditemukan")
        p.ubah_status(S.DIBATALKAN)
        self.simpan_status(p, pengguna.nama, "Dibatalkan oleh peminjam")

    def rekap_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Peminjam", "Aset", "Tanggal", "Mulai", "Selesai", "Keperluan",
                        "No. Surat", "Status"])
            for p in self._dao.semua():
                w.writerow([p.id_peminjaman, p.nama_peminjam, str(p.aset), p.tanggal,
                            f"{p.jam_mulai:%H:%M}", f"{p.jam_selesai:%H:%M}", p.keperluan,
                            p.nomor_surat, p.status.label])
