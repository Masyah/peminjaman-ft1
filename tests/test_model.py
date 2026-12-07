import unittest
from datetime import date, time

from models.aset import Alat, RuangBiasa, RuangKhusus
from models.peminjaman import Peminjaman, StatusPeminjaman as S
from models.pengguna import Kaprodi, Peminjam, Satpam, hash_password


def pm(aset, m, s, status=S.DISETUJUI, tgl=date(2026, 11, 10)):
    return Peminjaman(1, 1, aset, tgl, time(*m), time(*s), "Kuliah", status=status)


class TestModel(unittest.TestCase):
    def setUp(self):
        self.r = RuangBiasa("R01", "RKBF 1.1", 40, "Lt 1")

    def test_bentrok_beririsan(self):
        self.assertTrue(pm(self.r, (9, 0), (11, 0)).is_bentrok(pm(self.r, (8, 0), (10, 0))))

    def test_jam_berimpitan_bukan_bentrok(self):
        self.assertFalse(pm(self.r, (10, 0), (12, 0)).is_bentrok(pm(self.r, (8, 0), (10, 0))))

    def test_status_nonaktif_tidak_bentrok(self):
        self.assertFalse(pm(self.r, (9, 0), (11, 0)).is_bentrok(pm(self.r, (8, 0), (10, 0), S.DITOLAK)))

    def test_polymorphism_perlukan_izin(self):
        self.assertEqual([a.perlukan_izin() for a in
                          (self.r, RuangKhusus("R10", "Aud", 100), Alat("A01", "Proyektor"))],
                         [False, True, False])

    def test_validasi(self):
        with self.assertRaises(ValueError):
            RuangBiasa("R", "X", 0)
        with self.assertRaises(ValueError):
            pm(self.r, (10, 0), (9, 0))

    def test_alur_status(self):
        p = Peminjaman(1, 1, RuangKhusus("R10", "Aud", 100), date(2026, 11, 10), time(8), time(10), "Rapat")
        p.ubah_status(S.MENUNGGU_IZIN)
        Kaprodi(9, "Ani", "k").setujui(p)
        self.assertEqual(p.status, S.DISETUJUI)
        with self.assertRaises(ValueError):
            p.ubah_status(S.SELESAI)

    def test_satpam_polymorphism(self):
        satpam = Satpam(2, "Joko", "s")
        ruang, alat = pm(self.r, (8, 0), (9, 0)), pm(Alat("A01", "Proyektor"), (8, 0), (9, 0))
        self.assertEqual(satpam.konfirmasi_mulai(ruang), "Ruang dibuka oleh satpam")
        self.assertEqual(satpam.konfirmasi_mulai(alat), "Alat diserahkan oleh satpam")
        self.assertEqual(ruang.status, S.DIPAKAI)
        self.assertEqual(satpam.konfirmasi_selesai(alat), "Alat dikembalikan, dikonfirmasi satpam")
        self.assertEqual(alat.status, S.SELESAI)

    def test_satpam_tidak_bisa_selesai_sebelum_dipakai(self):
        with self.assertRaises(ValueError):
            Satpam(2, "Joko", "s").konfirmasi_selesai(pm(self.r, (8, 0), (9, 0)))

    def test_info_aset(self):
        self.assertIn("Kapasitas: 40", self.r.info())
        self.assertIn("perlu izin kaprodi", RuangKhusus("R10", "Aud", 100, "Gd").info())
        self.assertEqual(Alat("A01", "Proyektor").info(), "Kondisi: Baik")

    def test_login(self):
        u = Peminjam(1, "Budi", "budi", hash_password("rahasia"))
        self.assertTrue(u.login("budi", "rahasia"))
        self.assertFalse(u.login("budi", "salah"))


if __name__ == "__main__":
    unittest.main()
