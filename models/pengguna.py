"""Hierarki Pengguna: Pengguna -> Peminjam, Satpam, Kaprodi, Admin."""
import hashlib
from abc import ABC, abstractmethod

from models.peminjaman import StatusPeminjaman as S


def hash_password(teks):
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


class Pengguna(ABC):
    def __init__(self, id_pengguna, nama, username, password_hash=""):
        self._id_pengguna = id_pengguna
        self._nama = ""
        self.nama = nama
        self._username = username
        self._password_hash = password_hash

    id_pengguna = property(lambda s: s._id_pengguna)
    username = property(lambda s: s._username)

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, v):
        if not v or not v.strip():
            raise ValueError("Nama tidak boleh kosong")
        self._nama = v.strip()

    def login(self, username, password):
        return username == self._username and hash_password(password) == self._password_hash

    @abstractmethod
    def get_peran(self) -> str: ...


class Peminjam(Pengguna):
    def __init__(self, id_pengguna, nama, username, password_hash="", nim_nip="", asal_organisasi=""):
        super().__init__(id_pengguna, nama, username, password_hash)
        self._nim_nip = nim_nip or ""
        self._asal_organisasi = asal_organisasi or ""

    def get_peran(self):
        return "Peminjam"


class Satpam(Pengguna):
    def get_peran(self):
        return "Satpam"

    def konfirmasi_mulai(self, p):
        """Polymorphism: perilaku ditentukan oleh jenis aset (Ruangan/Alat)."""
        return p.aset.konfirmasi_mulai(p)

    def konfirmasi_selesai(self, p):
        return p.aset.konfirmasi_selesai(p)


class Kaprodi(Pengguna):
    def __init__(self, id_pengguna, nama, username, password_hash="", program_studi=""):
        super().__init__(id_pengguna, nama, username, password_hash)
        self._program_studi = program_studi or ""

    def get_peran(self):
        return "Kaprodi"

    def setujui(self, p):
        p.id_kaprodi = self._id_pengguna
        p.ubah_status(S.DISETUJUI)

    def tolak(self, p, alasan):
        if not alasan or not alasan.strip():
            raise ValueError("Alasan penolakan wajib diisi")
        p.id_kaprodi = self._id_pengguna
        p.alasan_tolak = alasan.strip()
        p.ubah_status(S.DITOLAK)


class Admin(Pengguna):
    def get_peran(self):
        return "Admin"


def buat_pengguna(r):
    a = (r["id_pengguna"], r["nama"], r["username"], r["password_hash"])
    return {
        "peminjam": lambda: Peminjam(*a, r["nim_nip"], r["asal_organisasi"]),
        "kaprodi": lambda: Kaprodi(*a, r["program_studi"]),
        "satpam": lambda: Satpam(*a),
        "admin": lambda: Admin(*a),
    }[r["peran"]]()
