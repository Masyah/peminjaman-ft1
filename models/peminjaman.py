"""Peminjaman, status, dan riwayat."""
from datetime import datetime
from enum import Enum


class StatusPeminjaman(Enum):
    MENUNGGU_IZIN = "MENUNGGU_IZIN"
    DISETUJUI = "DISETUJUI"
    DITOLAK = "DITOLAK"
    DIBATALKAN = "DIBATALKAN"
    DIPAKAI = "DIPAKAI"
    SELESAI = "SELESAI"

    @property
    def label(self):
        return self.value.replace("_", " ").title()


S = StatusPeminjaman
STATUS_AKTIF = (S.MENUNGGU_IZIN, S.DISETUJUI, S.DIPAKAI)
_TRANSISI = {
    S.MENUNGGU_IZIN: {S.DISETUJUI, S.DITOLAK, S.DIBATALKAN},
    S.DISETUJUI: {S.DIPAKAI, S.DIBATALKAN},
    S.DIPAKAI: {S.SELESAI},
}


class Peminjaman:
    def __init__(self, id_peminjaman, id_peminjam, aset, tanggal, jam_mulai, jam_selesai,
                 keperluan, nomor_surat="", status=None, id_kaprodi=None,
                 nama_peminjam="", alasan_tolak=""):
        if jam_mulai >= jam_selesai:
            raise ValueError("Jam selesai harus setelah jam mulai")
        if not keperluan or not keperluan.strip():
            raise ValueError("Keperluan wajib diisi")
        self._id_peminjaman = id_peminjaman
        self._id_peminjam = id_peminjam
        self._aset = aset
        self._tanggal = tanggal
        self._jam_mulai = jam_mulai
        self._jam_selesai = jam_selesai
        self._keperluan = keperluan.strip()
        self._nomor_surat = (nomor_surat or "").strip()
        self._status = status
        self._id_kaprodi = id_kaprodi
        self._nama_peminjam = nama_peminjam
        self._alasan_tolak = alasan_tolak or ""

    id_peminjam = property(lambda s: s._id_peminjam)
    aset = property(lambda s: s._aset)
    tanggal = property(lambda s: s._tanggal)
    jam_mulai = property(lambda s: s._jam_mulai)
    jam_selesai = property(lambda s: s._jam_selesai)
    keperluan = property(lambda s: s._keperluan)
    nomor_surat = property(lambda s: s._nomor_surat)
    status = property(lambda s: s._status)
    nama_peminjam = property(lambda s: s._nama_peminjam)

    @property
    def id_peminjaman(self):
        return self._id_peminjaman

    @id_peminjaman.setter
    def id_peminjaman(self, v):
        self._id_peminjaman = v

    @property
    def id_kaprodi(self):
        return self._id_kaprodi

    @id_kaprodi.setter
    def id_kaprodi(self, v):
        self._id_kaprodi = v

    @property
    def alasan_tolak(self):
        return self._alasan_tolak

    @alasan_tolak.setter
    def alasan_tolak(self, v):
        self._alasan_tolak = v

    def is_bentrok(self, lain):
        """True bila beririsan dengan peminjaman aktif lain pada aset & tanggal sama.
        Jam berimpitan (selesai 10:00, mulai 10:00) BUKAN bentrok."""
        return (self is not lain
                and self._aset.kode_aset == lain.aset.kode_aset
                and self._tanggal == lain.tanggal
                and lain.status in STATUS_AKTIF
                and self._jam_mulai < lain.jam_selesai
                and self._jam_selesai > lain.jam_mulai)

    def ubah_status(self, baru):
        if self._status is None:
            if baru not in (S.MENUNGGU_IZIN, S.DISETUJUI):
                raise ValueError("Status awal tidak valid")
        elif baru not in _TRANSISI.get(self._status, set()):
            raise ValueError(f"Status {self._status.label} tidak dapat diubah menjadi {baru.label}")
        self._status = baru


class RiwayatPeminjaman:
    def __init__(self, id_peminjaman, keterangan, pelaku="", waktu_catat=None):
        self._id_peminjaman = id_peminjaman
        self._keterangan = keterangan
        self._pelaku = pelaku
        self._waktu_catat = waktu_catat or datetime.now()

    id_peminjaman = property(lambda s: s._id_peminjaman)
    keterangan = property(lambda s: s._keterangan)
    pelaku = property(lambda s: s._pelaku)
    waktu_catat = property(lambda s: s._waktu_catat)

    @classmethod
    def catat(cls, p, ket, pelaku=""):
        return cls(p.id_peminjaman, ket, pelaku)
