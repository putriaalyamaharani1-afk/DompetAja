"""Unit test DompetAja (tanpa UI)."""

import os
import tempfile
import unittest

from dompetaja import storage
from dompetaja.services import PengelolaTransaksi, hitung_total, insertion_sort


class TestDompetAja(unittest.TestCase):
    def setUp(self):
        """Dijalankan sebelum tiap test: siapkan data contoh."""
        self.p = PengelolaTransaksi()
        self.p.tambah("2026-11-01", "Pemasukan", "Uang saku", "Kiriman ortu", 1000000)
        self.p.tambah("2026-11-02", "Pengeluaran", "Makan", "Nasi goreng", 15000)
        self.p.tambah("2026-11-03", "Pengeluaran", "Transport", "Ojek", 20000)

    def test_tambah_data(self):
        self.assertEqual(len(self.p.daftar), 3)

    def test_jumlah_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            self.p.tambah("2026-11-04", "Pengeluaran", "Makan", "Bakso", -5000)

    def test_cari_linear(self):
        hasil = self.p.ambil_data(kata_kunci="makan")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].keterangan, "Nasi goreng")

    def test_urut_jumlah_naik_dan_turun(self):
        naik = [t.jumlah for t in self.p.ambil_data(kolom="jumlah")]
        turun = [t.jumlah for t in self.p.ambil_data(kolom="jumlah", menurun=True)]
        self.assertEqual(naik, [15000, 20000, 1000000])
        self.assertEqual(turun, [1000000, 20000, 15000])

    def test_insertion_sort(self):
        self.assertEqual(insertion_sort([5, 2, 9, 1]), [1, 2, 5, 9])

    def test_hitung_total_args(self):
        self.assertEqual(hitung_total(10, 20, 30), 60)

    def test_filter_kwargs_dan_saldo(self):
        hasil = self.p.filter_data(jenis="Pengeluaran")
        self.assertEqual(len(hasil), 2)
        self.assertEqual(self.p.saldo(), 1000000 - 35000)

    def test_simpan_dan_muat_file(self):
        folder = tempfile.mkdtemp()
        file_uji = os.path.join(folder, "uji.csv")
        storage.simpan_data(self.p.daftar, file_uji)
        self.assertEqual(len(storage.muat_data(file_uji)), 3)

    def test_jumlah_format_titik_diterima(self):
        self.p.tambah("2026-11-05", "Pemasukan", "Gaji", "Freelance", "500.000")
        self.assertEqual(self.p.daftar[-1].jumlah, 500000)

    def test_file_hilang_tidak_crash(self):
        self.assertEqual(storage.muat_data("tidak_ada.csv"), [])


if __name__ == "__main__":
    unittest.main()