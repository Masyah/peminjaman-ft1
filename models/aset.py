"""Hierarki Aset: Aset -> Ruangan -> RuangBiasa/RuangKhusus, dan Alat."""
from abc import ABC, abstractmethod

from models.peminjaman import StatusPeminjaman as S


class Aset(ABC):
    JENIS_DB = ""

    def __init__(self, kode_aset, nama_aset, tersedia=True):
        self._kode_aset = kode_aset
        self._nama_aset = ""
        self.nama_aset = nama_aset
        self._tersedia = bool(tersedia)

    @property
    def kode_aset(self):
        return self._kode_aset

    @property
    def nama_aset(self):
        return self._nama_aset

    @nama_aset.setter
    def nama_aset(self, nilai):
        if not nilai or not nilai.strip():
            raise ValueError("Nama aset tidak boleh kosong")
        self._nama_aset = nilai.strip()

    @property
    def tersedia(self):
        return self._tersedia

    @tersedia.setter
    def tersedia(self, nilai):
        self._tersedia = bool(nilai)

    @abstractmethod
    def perlukan_izin(self) -> bool: ...

    @abstractmethod
    def get_jenis(self) -> str: ...

    @abstractmethod
    def info(self) -> str:
        """Keterangan singkat aset untuk ditampilkan di antarmuka."""

    @abstractmethod
    def konfirmasi_mulai(self, p) -> str:
        """Dipanggil satpam: ubah status ke DIPAKAI, kembalikan keterangan riwayat."""

    @abstractmethod
    def konfirmasi_selesai(self, p) -> str:
        """Dipanggil satpam: ubah status ke SELESAI, kembalikan keterangan riwayat."""

    def __str__(self):
        return f"{self._nama_aset} ({self._kode_aset})"


class Ruangan(Aset):
    def __init__(self, kode_aset, nama_aset, kapasitas, lokasi="", tersedia=True):
        super().__init__(kode_aset, nama_aset, tersedia)
        self._kapasitas = 1
        self.kapasitas = kapasitas
        self._lokasi = lokasi or ""

    @property
    def kapasitas(self):
        return self._kapasitas

    @kapasitas.setter
    def kapasitas(self, nilai):
        if int(nilai) <= 0:
            raise ValueError("Kapasitas harus lebih dari 0")
        self._kapasitas = int(nilai)

    @property
    def lokasi(self):
        return self._lokasi

    def get_jenis(self):
        return "Ruangan"

    def info(self):
        return f"Kapasitas: {self._kapasitas} orang • {self._lokasi}"

    def konfirmasi_mulai(self, p):
        p.ubah_status(S.DIPAKAI)
        return "Ruang dibuka oleh satpam"

    def konfirmasi_selesai(self, p):
        p.ubah_status(S.SELESAI)
        return "Pemakaian ruang selesai"


class RuangBiasa(Ruangan):
    JENIS_DB = "ruang_biasa"

    def perlukan_izin(self):
        return False


class RuangKhusus(Ruangan):
    JENIS_DB = "ruang_khusus"

    def perlukan_izin(self):
        return True

    def info(self):
        return super().info() + "  • Ruang khusus (perlu izin kaprodi)"


class Alat(Aset):
    JENIS_DB = "alat"

    def __init__(self, kode_aset, nama_aset, kondisi="Baik", tersedia=True):
        super().__init__(kode_aset, nama_aset, tersedia)
        self._kondisi = kondisi or "Baik"

    @property
    def kondisi(self):
        return self._kondisi

    def perlukan_izin(self):
        return False

    def get_jenis(self):
        return "Alat"

    def info(self):
        return f"Kondisi: {self._kondisi}"

    def konfirmasi_mulai(self, p):
        p.ubah_status(S.DIPAKAI)
        return "Alat diserahkan oleh satpam"

    def konfirmasi_selesai(self, p):
        p.ubah_status(S.SELESAI)
        return "Alat dikembalikan, dikonfirmasi satpam"


def buat_aset(row):
    """Pabrik objek Aset dari baris database (dict)."""
    j = row["jenis"]
    if j == "alat":
        return Alat(row["kode_aset"], row["nama_aset"], row["kondisi"], row["tersedia"])
    kelas = RuangKhusus if j == "ruang_khusus" else RuangBiasa
    return kelas(row["kode_aset"], row["nama_aset"], row["kapasitas"] or 1,
                 row["lokasi"], row["tersedia"])
