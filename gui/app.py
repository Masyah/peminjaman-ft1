"""Jendela utama: login, lalu menu sesuai peran (get_peran())."""
import customtkinter as ctk

from gui.halaman import (HalamanAjukan, HalamanKaprodi, HalamanKelolaAset, HalamanKelolaPengguna,
                         HalamanKetersediaan, HalamanRekap, HalamanRiwayat, HalamanSatpam, HalamanStatus)
from gui.komponen import BIRU, BIRU_GELAP, FONT, aman
from models.manajer import ManajerPeminjaman

MENU = {
    "Peminjam": [("Ketersediaan", HalamanKetersediaan), ("Ajukan", HalamanAjukan),
                 ("Status", HalamanStatus), ("Riwayat", HalamanRiwayat)],
    "Satpam": [("Jadwal Hari Ini", HalamanSatpam), ("Ketersediaan", HalamanKetersediaan),
               ("Riwayat", HalamanRiwayat)],
    "Kaprodi": [("Persetujuan", HalamanKaprodi), ("Ketersediaan", HalamanKetersediaan),
                ("Riwayat", HalamanRiwayat)],
    "Admin": [("Kelola Aset", HalamanKelolaAset), ("Kelola Pengguna", HalamanKelolaPengguna),
              ("Rekap", HalamanRekap), ("Ketersediaan", HalamanKetersediaan),
              ("Riwayat", HalamanRiwayat)],
}


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="#f3f4f6")
        self.app = app
        kartu = ctk.CTkFrame(self, width=380, corner_radius=14, fg_color="white")
        kartu.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(kartu, text="Sistem Peminjaman\nRuang & Alat FT", font=(FONT, 20, "bold")).pack(padx=50, pady=(30, 20))
        ctk.CTkLabel(kartu, text="USERNAME", font=(FONT, 10, "bold"), text_color="#6b7280").pack(anchor="w", padx=30)
        self.e_user = ctk.CTkEntry(kartu, width=300)
        self.e_user.pack(padx=30, pady=(0, 10))
        ctk.CTkLabel(kartu, text="PASSWORD", font=(FONT, 10, "bold"), text_color="#6b7280").pack(anchor="w", padx=30)
        self.e_pass = ctk.CTkEntry(kartu, width=300, show="•")
        self.e_pass.pack(padx=30, pady=(0, 6))
        self.err = ctk.CTkLabel(kartu, text="", text_color="#b91c1c", wraplength=300)
        self.err.pack(padx=30)
        ctk.CTkButton(kartu, text="MASUK →", width=300, height=36, fg_color=BIRU, hover_color=BIRU_GELAP,
                      command=self.masuk).pack(padx=30, pady=(6, 10))
        ctk.CTkLabel(kartu, text="Butuh bantuan? Hubungi Unit Pengelola Fasilitas & Sarana FT",
                     font=(FONT, 9), text_color="#6b7280", wraplength=300).pack(pady=(0, 20))
        self.e_user.focus()
        for e in (self.e_user, self.e_pass):
            e.bind("<Return>", lambda _e: self.masuk())

    def masuk(self):
        try:
            user = self.app.manajer.pengguna_dao.cari_username(self.e_user.get().strip())
        except Exception as e:  # noqa: BLE001
            self.err.configure(text=f"Gagal terhubung ke database: {e}")
            return
        if user and user.login(self.e_user.get().strip(), self.e_pass.get()):
            self.app.mulai_sesi(user)
        else:
            self.err.configure(text="Username atau password salah")


class MainFrame(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="#f3f4f6")
        self.app = app
        sisi = ctk.CTkFrame(self, width=210, fg_color="white", corner_radius=10)
        sisi.pack(side="left", fill="y", padx=(12, 6), pady=12)
        sisi.pack_propagate(False)
        ctk.CTkLabel(sisi, text=app.user.nama, font=(FONT, 13, "bold"), wraplength=180).pack(pady=(16, 0))
        ctk.CTkLabel(sisi, text=app.user.get_peran(), font=(FONT, 11), text_color="#6b7280").pack(pady=(0, 12))
        ctk.CTkLabel(sisi, text="MENU", font=(FONT, 10, "bold"), text_color="#6b7280").pack(anchor="w", padx=16)
        self.konten = ctk.CTkFrame(self, fg_color="transparent")
        self.konten.pack(side="left", fill="both", expand=True, padx=(6, 12), pady=12)
        self.tombol = {}
        menu = MENU[app.user.get_peran()]  # polymorphism: menu ditentukan oleh get_peran()
        for nama, kelas in menu:
            b = ctk.CTkButton(sisi, text=nama, anchor="w", fg_color="transparent", text_color="#111827",
                              hover_color="#e5e7eb", command=lambda n=nama, k=kelas: self.buka(n, k))
            b.pack(fill="x", padx=10, pady=2)
            self.tombol[nama] = b
        ctk.CTkButton(sisi, text="Keluar", anchor="w", fg_color="transparent", text_color="#b91c1c",
                      hover_color="#fee2e2", command=app.keluar).pack(side="bottom", fill="x", padx=10, pady=14)
        self.buka(*menu[0])

    @aman
    def buka(self, nama, kelas):
        for w in self.konten.winfo_children():
            w.destroy()
        for n, b in self.tombol.items():
            b.configure(fg_color=BIRU if n == nama else "transparent",
                        text_color="white" if n == nama else "#111827")
        kelas(self.konten, self.app).pack(fill="both", expand=True)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("Sistem Peminjaman Ruang dan Alat - Fakultas Teknik")
        self.geometry("1150x700")
        self.minsize(1000, 640)
        self.manajer = ManajerPeminjaman()
        self.user = None
        self.tampil_login()

    def _ganti(self, kelas):
        for w in self.winfo_children():
            w.destroy()
        kelas(self, self).pack(fill="both", expand=True)

    def tampil_login(self):
        self._ganti(LoginFrame)

    def mulai_sesi(self, user):
        self.user = user
        self._ganti(MainFrame)

    def keluar(self):
        self.user = None
        self.tampil_login()