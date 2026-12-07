"""Komponen GUI bersama: parser input, tabel, dan class dasar Halaman."""
import functools
from datetime import datetime
from tkinter import messagebox, ttk

import customtkinter as ctk

BIRU, BIRU_GELAP = "#1d4ed8", "#1e40af"
WARNA_STATUS = {"DISETUJUI": "#15803d", "MENUNGGU_IZIN": "#b45309", "DITOLAK": "#b91c1c",
                "DIBATALKAN": "#6b7280", "DIPAKAI": "#1d4ed8", "SELESAI": "#374151"}
FONT = "Segoe UI"


def parse_tanggal(s):
    for f in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), f).date()
        except ValueError:
            pass
    raise ValueError("Format tanggal salah. Gunakan DD-MM-YYYY, contoh 10-11-2026")


def parse_jam(s):
    try:
        return datetime.strptime(s.strip(), "%H:%M").time()
    except ValueError:
        raise ValueError("Format jam salah. Gunakan HH:MM, contoh 08:00")


def fmt_tgl(d):
    return d.strftime("%d-%m-%Y")


def aman(fn):
    """Tampilkan semua error (validasi/database) sebagai kotak pesan, bukan crash."""
    @functools.wraps(fn)
    def bungkus(self, *a, **k):
        try:
            return fn(self, *a, **k)
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Terjadi kesalahan", str(e))
    return bungkus

class Tabel(ctk.CTkFrame):
    def __init__(self, master, kolom, tinggi=10):
        super().__init__(master, fg_color="transparent")
        # ttk tidak ikut skala layar, jadi dihitung manual
        skala = getattr(self, "_get_widget_scaling", lambda: 1.0)()
        huruf = -int(15 * skala)  # ukuran dalam piksel
        gaya = ttk.Style()
        gaya.theme_use("clam")
        gaya.configure("Treeview", rowheight=int(36 * skala), font=(FONT, huruf))
        gaya.configure("Treeview.Heading", font=(FONT, huruf, "bold"), padding=int(6 * skala))
        self.tree = ttk.Treeview(self, columns=[k[0] for k in kolom], show="headings", height=5)
        for kid, judul, lebar in kolom:
            self.tree.heading(kid, text=judul)
            self.tree.column(kid, width=int(lebar * skala), anchor="w", stretch=True)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for s, w in WARNA_STATUS.items():
            self.tree.tag_configure(s, foreground=w)

    def isi(self, baris):
        """baris: list of (iid, nilai_tuple, tag)"""
        self.tree.delete(*self.tree.get_children())
        for iid, nilai, tag in baris:
            self.tree.insert("", "end", iid=str(iid), values=nilai, tags=(tag,) if tag else ())

    def terpilih(self):
        s = self.tree.selection()
        return s[0] if s else None

    def nilai_terpilih(self):
        s = self.tree.selection()
        return self.tree.item(s[0], "values") if s else None

class Halaman(ctk.CTkFrame):
    """Class dasar semua halaman (inheritance dari CTkFrame)."""

    def __init__(self, master, app, judul, sub=""):
        super().__init__(master, fg_color="white", corner_radius=10)
        self.app, self.manajer, self.user = app, app.manajer, app.user
        ctk.CTkLabel(self, text=judul, font=(FONT, 16, "bold")).pack(anchor="w", padx=20, pady=(16, 0))
        if sub:
            ctk.CTkLabel(self, text=sub, font=(FONT, 11), text_color="#6b7280").pack(anchor="w", padx=20)

    def tombol(self, master, teks, perintah, utama=True, lebar=140):
        return ctk.CTkButton(master, text=teks, command=perintah, width=lebar,
                             fg_color=BIRU if utama else "#e5e7eb", hover_color=BIRU_GELAP if utama else "#d1d5db",
                             text_color="white" if utama else "#111827")

    def baris_peminjaman(self, daftar):
        return [(p.id_peminjaman,
                 (p.id_peminjaman, p.nama_peminjam, str(p.aset), fmt_tgl(p.tanggal),
                  f"{p.jam_mulai:%H:%M}-{p.jam_selesai:%H:%M}", p.keperluan,
                  p.status.label + (f" ({p.alasan_tolak})" if p.alasan_tolak else "")),
                 p.status.value) for p in daftar]

    KOLOM_PEMINJAMAN = [("id", "ID", 40), ("peminjam", "Peminjam", 130), ("aset", "Aset", 150),
                        ("tgl", "Tanggal", 85), ("jam", "Jam", 90), ("perlu", "Keperluan", 220),
                        ("status", "Status", 160)]
