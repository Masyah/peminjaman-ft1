"""Halaman-halaman aplikasi (tiap halaman = satu class turunan Halaman)."""
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox

import customtkinter as ctk

from gui.komponen import (FONT, Halaman, Tabel, aman, fmt_tgl, parse_jam, parse_tanggal)
from models.aset import Alat, RuangBiasa, RuangKhusus
from models.peminjaman import Peminjaman


def _pilihan_aset(manajer, kelompok=None):
    return {str(a): a for a in manajer.aset_dao.semua(kelompok)}


def _teks_jadwal(daftar):
    if not daftar:
        return "Tidak ada jadwal pada tanggal ini. Kosong sepanjang hari."
    return "\n".join(f"Terpakai  {p.jam_mulai:%H:%M}-{p.jam_selesai:%H:%M}   {p.keperluan}  "
                     f"({p.nama_peminjam}, {p.status.label})" for p in sorted(daftar, key=lambda x: x.jam_mulai))


class HalamanKetersediaan(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "KETERSEDIAAN", "Lihat jadwal ruang atau alat pada tanggal tertentu.")
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=10)
        self.daftar = _pilihan_aset(self.manajer)
        self.cb = ctk.CTkComboBox(bar, values=list(self.daftar), state="readonly", width=260)
        self.cb.pack(side="left")
        self.cb.set(next(iter(self.daftar), ""))
        self.e_tgl = ctk.CTkEntry(bar, width=120)
        self.e_tgl.insert(0, fmt_tgl(date.today()))
        self.e_tgl.pack(side="left", padx=10)
        self.tombol(bar, "TAMPILKAN", self.tampil, lebar=110).pack(side="left")
        self.lbl = ctk.CTkLabel(self, text="", justify="left", anchor="w", font=(FONT, 12))
        self.lbl.pack(fill="x", padx=20, pady=10)
        self.tampil()

    @aman
    def tampil(self):
        a = self.daftar.get(self.cb.get())
        if a:
            ket = "Dapat dipinjam" if a.tersedia else "Sedang tidak dapat dipinjam"
            self.lbl.configure(text=f"{a}: {ket}\n\n" + _teks_jadwal(
                self.manajer.jadwal(a.kode_aset, parse_tanggal(self.e_tgl.get()))))


class HalamanAjukan(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "AJUKAN PEMINJAMAN",
                         "Isi formulir berikut untuk meminjam ruang atau alat di Fakultas Teknik.")
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=8)
        f.columnconfigure((0, 1, 2), weight=1)
        self.daftar = {}

        def lbl(t, r, c=0):
            ctk.CTkLabel(f, text=t, font=(FONT, 10, "bold"), text_color="#6b7280").grid(
                row=r, column=c, sticky="w", pady=(6, 0))

        lbl("JENIS ASET *", 0)
        self.jenis = ctk.CTkSegmentedButton(f, values=["Ruang", "Alat"], command=self.muat_aset)
        self.jenis.grid(row=1, column=0, sticky="w")
        lbl("PILIH ASET *", 2)
        self.cb = ctk.CTkComboBox(f, values=[""], state="readonly", command=self.pilih_aset)
        self.cb.grid(row=3, column=0, columnspan=3, sticky="ew")
        self.info = ctk.CTkLabel(f, text="", font=(FONT, 10), text_color="#6b7280")
        self.info.grid(row=4, column=0, columnspan=3, sticky="w")
        lbl("TANGGAL * (DD-MM-YYYY)", 5)
        lbl("JAM MULAI * (HH:MM)", 5, 1)
        lbl("JAM SELESAI * (HH:MM)", 5, 2)
        self.e_tgl, self.e_mulai, self.e_selesai = (ctk.CTkEntry(f) for _ in range(3))
        for c, (e, v) in enumerate(((self.e_tgl, fmt_tgl(date.today())), (self.e_mulai, "08:00"),
                                    (self.e_selesai, "10:00"))):
            e.insert(0, v)
            e.grid(row=6, column=c, sticky="ew", padx=(0, 8))
            e.bind("<FocusOut>", lambda _e: self.refresh_slot())
        lbl("KEPERLUAN *", 7)
        self.t_perlu = ctk.CTkTextbox(f, height=60, border_width=1)
        self.t_perlu.grid(row=8, column=0, columnspan=3, sticky="ew")
        lbl("NO. SURAT (wajib untuk ruang khusus)", 9)
        self.e_surat = ctk.CTkEntry(f, placeholder_text="Contoh: 142/UN.FT/TU/2026")
        self.e_surat.grid(row=10, column=0, columnspan=3, sticky="ew")
        self.pesan = ctk.CTkLabel(f, text="", font=(FONT, 11, "bold"), wraplength=700, justify="left")
        self.pesan.grid(row=11, column=0, columnspan=3, sticky="w", pady=6)
        tb = ctk.CTkFrame(f, fg_color="transparent")
        tb.grid(row=12, column=2, sticky="e")
        self.tombol(tb, "CEK BENTROK", self.cek, utama=False).pack(side="left", padx=6)
        self.tombol(tb, "AJUKAN", self.kirim).pack(side="left")
        self.slot = ctk.CTkLabel(self, text="", justify="left", anchor="w", fg_color="#f3f4f6",
                                 corner_radius=8, font=(FONT, 11))
        self.slot.pack(fill="x", padx=20, pady=10, ipady=8)
        self.jenis.set("Ruang")
        self.muat_aset()

    def _aset(self):
        return self.daftar.get(self.cb.get())

    @aman
    def muat_aset(self, _=None):
        self.daftar = _pilihan_aset(self.manajer, "ruang" if self.jenis.get() == "Ruang" else "alat")
        self.daftar = {k: a for k, a in self.daftar.items() if a.tersedia}
        self.cb.configure(values=list(self.daftar) or [""])
        self.cb.set(next(iter(self.daftar), ""))
        self.pilih_aset()

    def pilih_aset(self, _=None):
        a = self._aset()
        if a is None:
            return
        self.info.configure(text=a.info())
        self.e_surat.configure(state="normal")
        if not a.perlukan_izin():
            self.e_surat.delete(0, "end")
            self.e_surat.configure(state="disabled")
        self.refresh_slot()

    @aman
    def refresh_slot(self):
        a = self._aset()
        if a:
            self.slot.configure(text=f"  STATUS KETERSEDIAAN {a} ({self.e_tgl.get()})\n  " +
                                _teks_jadwal(self.manajer.jadwal(a.kode_aset, parse_tanggal(self.e_tgl.get()))
                                             ).replace("\n", "\n  "))

    def _buat(self):
        a = self._aset()
        if a is None:
            raise ValueError("Pilih aset terlebih dahulu")
        return Peminjaman(None, self.user.id_pengguna, a, parse_tanggal(self.e_tgl.get()),
                          parse_jam(self.e_mulai.get()), parse_jam(self.e_selesai.get()),
                          self.t_perlu.get("1.0", "end"), self.e_surat.get(),
                          nama_peminjam=self.user.nama)

    def _tampil_pesan(self, teks, ok):
        self.pesan.configure(text=teks, text_color="#15803d" if ok else "#b91c1c")

    @aman
    def cek(self):
        p = self._buat()
        b = self.manajer.cek_bentrok(p)
        self._tampil_pesan("Jadwal bentrok dengan peminjaman lain." if b else "Jadwal tersedia, tidak bentrok.",
                           not b)

    @aman
    def kirim(self):
        ok, msg = self.manajer.ajukan(self._buat())
        self._tampil_pesan(msg, ok)
        if ok:
            self.t_perlu.delete("1.0", "end")
        self.refresh_slot()


class HalamanStatus(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "STATUS PENGAJUAN", "Pantau pengajuan Anda. Pilih baris lalu batalkan bila perlu.")
        self.tabel = Tabel(self, self.KOLOM_PEMINJAMAN, 14)
        self.tabel.pack(fill="both", expand=True, padx=20, pady=10)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(0, 14))
        self.tombol(bar, "BATALKAN", self.batal).pack(side="left")
        self.tombol(bar, "REFRESH", self.muat, utama=False).pack(side="left", padx=8)
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi(self.baris_peminjaman(self.manajer.milik(self.user.id_pengguna)))

    @aman
    def batal(self):
        iid = self.tabel.terpilih()
        if iid and messagebox.askyesno("Konfirmasi", "Batalkan pengajuan ini?"):
            self.manajer.batalkan(int(iid), self.user)
            self.muat()


class HalamanRiwayat(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "RIWAYAT PEMINJAMAN",
                         "Cari berdasarkan nama peminjam, aset, tanggal (YYYY-MM-DD), atau keterangan.")
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=10)
        self.e_cari = ctk.CTkEntry(bar, width=320, placeholder_text="Kata kunci...")
        self.e_cari.pack(side="left")
        self.e_cari.bind("<Return>", lambda _e: self.muat())
        self.tombol(bar, "CARI", self.muat, lebar=90).pack(side="left", padx=8)
        self.tabel = Tabel(self, [("w", "Waktu", 140), ("a", "Aset", 140), ("p", "Peminjam", 130),
                                  ("t", "Tanggal", 85), ("k", "Keterangan", 290), ("o", "Oleh", 120)], 15)
        self.tabel.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        self.muat()

    @aman
    def muat(self):
        nilai = None if self.user.get_peran() != "Peminjam" else self.user.id_pengguna
        rows = self.manajer.cari_riwayat(self.e_cari.get(), nilai)
        self.tabel.isi([(i, (f"{r['waktu_catat']:%d-%m-%Y %H:%M}", r["nama_aset"], r["nama_peminjam"],
                             fmt_tgl(r["tanggal"]), r["keterangan"], r["pelaku"]), None)
                        for i, r in enumerate(rows)])


class HalamanSatpam(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "JADWAL HARI INI",
                         "Konfirmasi pembukaan ruang, serah-terima, dan pengembalian alat.")
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=10)
        self.e_tgl = ctk.CTkEntry(bar, width=120)
        self.e_tgl.insert(0, fmt_tgl(date.today()))
        self.e_tgl.pack(side="left")
        self.tombol(bar, "TAMPILKAN", self.muat, lebar=100).pack(side="left", padx=8)
        self.tabel = Tabel(self, self.KOLOM_PEMINJAMAN, 13)
        self.tabel.pack(fill="both", expand=True, padx=20)
        bar2 = ctk.CTkFrame(self, fg_color="transparent")
        bar2.pack(fill="x", padx=20, pady=14)
        self.tombol(bar2, "BUKA RUANG / SERAH ALAT", self.mulai, lebar=200).pack(side="left")
        self.tombol(bar2, "SELESAI / ALAT KEMBALI", self.selesai, utama=False, lebar=200).pack(side="left", padx=8)
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi(self.baris_peminjaman(self.manajer.operasional(parse_tanggal(self.e_tgl.get()))))

    def _pilih(self):
        iid = self.tabel.terpilih()
        if not iid:
            raise ValueError("Pilih salah satu baris terlebih dahulu")
        return self.manajer.cari(int(iid))

    @aman
    def mulai(self):
        p = self._pilih()
        ket = self.user.konfirmasi_mulai(p)
        self.manajer.simpan_status(p, self.user.nama, ket)
        self.muat()

    @aman
    def selesai(self):
        p = self._pilih()
        ket = self.user.konfirmasi_selesai(p)
        self.manajer.simpan_status(p, self.user.nama, ket)
        self.muat()


class HalamanKaprodi(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "PERSETUJUAN RUANG KHUSUS",
                         "Periksa pengajuan dan nomor surat, lalu setujui atau tolak.")
        self.tabel = Tabel(self, self.KOLOM_PEMINJAMAN, 14)
        self.tabel.pack(fill="both", expand=True, padx=20, pady=10)
        self.lbl = ctk.CTkLabel(self, text="Pilih baris untuk melihat nomor surat.", font=(FONT, 11))
        self.lbl.pack(anchor="w", padx=20)
        self.tabel.tree.bind("<<TreeviewSelect>>", self.detail)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=14)
        self.tombol(bar, "SETUJUI", self.setuju).pack(side="left")
        self.tombol(bar, "TOLAK", self.tolak, utama=False).pack(side="left", padx=8)
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi(self.baris_peminjaman(self.manajer.menunggu_izin()))

    @aman
    def detail(self, _e=None):
        iid = self.tabel.terpilih()
        if iid:
            self.lbl.configure(text=f"No. surat: {self.manajer.cari(int(iid)).nomor_surat}")

    def _pilih(self):
        iid = self.tabel.terpilih()
        if not iid:
            raise ValueError("Pilih salah satu pengajuan terlebih dahulu")
        return self.manajer.cari(int(iid))

    @aman
    def setuju(self):
        p = self._pilih()
        self.user.setujui(p)
        self.manajer.simpan_status(p, self.user.nama, "Disetujui oleh kaprodi")
        self.muat()

    @aman
    def tolak(self):
        p = self._pilih()
        alasan = ctk.CTkInputDialog(text="Alasan penolakan:", title="Tolak pengajuan").get_input()
        if alasan is None:
            return
        self.user.tolak(p, alasan)
        self.manajer.simpan_status(p, self.user.nama, f"Ditolak oleh kaprodi: {alasan.strip()}")
        self.muat()


class HalamanKelolaAset(Halaman):
    JENIS = {"Ruang Biasa": RuangBiasa, "Ruang Khusus": RuangKhusus, "Alat": Alat}

    def __init__(self, master, app):
        super().__init__(master, app, "KELOLA ASET", "Tambah, ubah, atau hapus ruang dan alat.")
        self.tabel = Tabel(self, [("k", "Kode", 60), ("n", "Nama", 180), ("j", "Jenis", 110),
                                  ("c", "Kapasitas", 70), ("d", "Lokasi / Kondisi", 200), ("t", "Tersedia", 70)], 9)
        self.tabel.pack(fill="x", padx=20, pady=10)
        self.tabel.tree.bind("<<TreeviewSelect>>", self.isi_form)
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=20)
        self.e_kode, self.e_nama, self.e_kap, self.e_det = (ctk.CTkEntry(f, placeholder_text=t, width=w)
                                                          for t, w in (("Kode", 70), ("Nama aset", 170),
                                                                       ("Kapasitas", 80), ("Lokasi / Kondisi", 180)))
        self.cb = ctk.CTkComboBox(f, values=list(self.JENIS), state="readonly", width=120)
        self.cb.set("Ruang Biasa")
        self.var_ada = tk.BooleanVar(value=True)
        for w in (self.e_kode, self.e_nama, self.cb, self.e_kap, self.e_det):
            w.pack(side="left", padx=3)
        ctk.CTkCheckBox(f, text="Tersedia", variable=self.var_ada, width=80).pack(side="left", padx=6)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=12)
        self.tombol(bar, "TAMBAH", self.tambah, lebar=100).pack(side="left")
        self.tombol(bar, "SIMPAN UBAHAN", self.ubah, utama=False, lebar=130).pack(side="left", padx=6)
        self.tombol(bar, "HAPUS", self.hapus, utama=False, lebar=100).pack(side="left")
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi([(a.kode_aset, (a.kode_aset, a.nama_aset,
                                       {"ruang_biasa": "Ruang Biasa", "ruang_khusus": "Ruang Khusus",
                                        "alat": "Alat"}[a.JENIS_DB],
                                       getattr(a, "kapasitas", "-"),
                                       getattr(a, "lokasi", None) or getattr(a, "kondisi", ""),
                                       "Ya" if a.tersedia else "Tidak"), None)
                        for a in self.manajer.aset_dao.semua()])

    def isi_form(self, _e=None):
        v = self.tabel.nilai_terpilih()
        if v:
            for e, t in ((self.e_kode, v[0]), (self.e_nama, v[1]), (self.e_kap, "" if v[3] == "-" else v[3]),
                         (self.e_det, v[4])):
                e.delete(0, "end")
                e.insert(0, t)
            self.cb.set(v[2])
            self.var_ada.set(v[5] == "Ya")

    def _bentuk(self):
        kls, kode, nama = self.JENIS[self.cb.get()], self.e_kode.get().strip(), self.e_nama.get()
        det, ada = self.e_det.get().strip(), self.var_ada.get()
        if not kode:
            raise ValueError("Kode aset wajib diisi")
        if kls is Alat:
            return Alat(kode, nama, det or "Baik", ada)
        return kls(kode, nama, int(self.e_kap.get() or 0), det, ada)

    @aman
    def tambah(self):
        self.manajer.aset_dao.tambah(self._bentuk())
        self.muat()

    @aman
    def ubah(self):
        self.manajer.aset_dao.ubah(self._bentuk())
        self.muat()

    @aman
    def hapus(self):
        kode = self.tabel.terpilih()
        if kode and messagebox.askyesno("Konfirmasi", f"Hapus aset {kode}?"):
            self.manajer.aset_dao.hapus(kode)
            self.muat()


class HalamanKelolaPengguna(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "KELOLA PENGGUNA", "Tambah atau hapus akun pengguna.")
        self.tabel = Tabel(self, [("n", "Nama", 190), ("u", "Username", 110), ("p", "Peran", 80),
                                  ("i", "NIM/NIP", 110), ("o", "Organisasi / Prodi", 190)], 9)
        self.tabel.pack(fill="x", padx=20, pady=10)
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=20)
        self.e_nama, self.e_user, self.e_pass, self.e_nim, self.e_org = (
            ctk.CTkEntry(f, placeholder_text=t, width=w, show="•" if t == "Password" else "")
            for t, w in (("Nama", 150), ("Username", 100), ("Password", 100), ("NIM/NIP", 100),
                         ("Organisasi / Prodi", 150)))
        self.cb = ctk.CTkComboBox(f, values=["peminjam", "satpam", "kaprodi", "admin"], state="readonly", width=100)
        self.cb.set("peminjam")
        for w in (self.e_nama, self.e_user, self.e_pass, self.cb, self.e_nim, self.e_org):
            w.pack(side="left", padx=3)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=12)
        self.tombol(bar, "TAMBAH", self.tambah, lebar=100).pack(side="left")
        self.tombol(bar, "HAPUS", self.hapus, utama=False, lebar=100).pack(side="left", padx=6)
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi([(r["id_pengguna"], (r["nama"], r["username"], r["peran"], r["nim_nip"] or "",
                                            r["asal_organisasi"] or r["program_studi"] or ""), None)
                        for r in self.manajer.pengguna_dao.semua()])

    @aman
    def tambah(self):
        peran, org = self.cb.get(), self.e_org.get().strip()
        self.manajer.pengguna_dao.tambah(self.e_nama.get().strip(), self.e_user.get().strip(),
                                         self.e_pass.get(), peran, self.e_nim.get().strip(),
                                         org if peran == "peminjam" else "", org if peran == "kaprodi" else "")
        self.muat()

    @aman
    def hapus(self):
        iid = self.tabel.terpilih()
        if iid and messagebox.askyesno("Konfirmasi", "Hapus pengguna ini?"):
            self.manajer.pengguna_dao.hapus(int(iid))
            self.muat()


class HalamanRekap(Halaman):
    def __init__(self, master, app):
        super().__init__(master, app, "REKAP PENGGUNAAN", "Seluruh pengajuan ruang dan alat. Dapat diekspor ke CSV.")
        self.tabel = Tabel(self, self.KOLOM_PEMINJAMAN, 15)
        self.tabel.pack(fill="both", expand=True, padx=20, pady=10)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(0, 14))
        self.tombol(bar, "EKSPOR CSV", self.ekspor).pack(side="left")
        self.tombol(bar, "REFRESH", self.muat, utama=False).pack(side="left", padx=8)
        self.muat()

    @aman
    def muat(self):
        self.tabel.isi(self.baris_peminjaman(self.manajer.semua()))

    @aman
    def ekspor(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="rekap_peminjaman.csv")
        if path:
            self.manajer.rekap_csv(path)
            messagebox.showinfo("Berhasil", f"Rekap disimpan di:\n{path}")
