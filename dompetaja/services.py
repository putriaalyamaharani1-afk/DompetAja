"""Unit test DompetAja (tanpa tampilan).

Cara menjalankan: python -m unittest tests.test_services -v
"""

import os  # untuk menyusun lokasi file uji
import tempfile  # membuat folder sementara agar test tidak menyentuh data asli
import unittest  # library bawaan untuk pengujian otomatis

from dompetaja import storage  # modul penyimpanan yang diuji
from dompetaja.services import PengelolaTransaksi, hitung_total, insertion_sort  # function dan class yang diuji


class TestDompetAja(unittest.TestCase):  # class pengujian; method berawalan test_ otomatis dijalankan
    """Kumpulan test untuk pengolahan data, pencarian, dan pengurutan."""

    def setUp(self):
        """Dijalankan sebelum setiap test: menyiapkan data contoh."""
        self.p = PengelolaTransaksi()  # pengelola baru (kosong) untuk setiap test
        self.p.tambah("2026-11-01", "Pemasukan", "Uang saku", "Kiriman ortu", 1000000)  # data contoh 1
        self.p.tambah("2026-11-02", "Pengeluaran", "Makan", "Nasi goreng", 15000)  # data contoh 2
        self.p.tambah("2026-11-03", "Pengeluaran", "Transport", "Ojek", 20000)  # data contoh 3

    def test_tambah_data(self):
        self.assertEqual(len(self.p.daftar), 3)  # harus ada 3 data setelah setUp

    def test_jumlah_negatif_ditolak(self):
        with self.assertRaises(ValueError):  # test lulus jika ValueError muncul
            self.p.tambah("2026-11-04", "Pengeluaran", "Makan", "Bakso", -5000)  # jumlah negatif harus ditolak

    def test_cari_linear(self):
        hasil = self.p.ambil_data(kata_kunci="makan")  # mencari kata "makan"
        self.assertEqual(len(hasil), 1)  # hanya 1 transaksi yang cocok
        self.assertEqual(hasil[0].keterangan, "Nasi goreng")  # transaksi tersebut adalah Nasi goreng

    def test_urut_jumlah_naik_dan_turun(self):
        naik = [t.jumlah for t in self.p.ambil_data(kolom="jumlah")]  # urut naik berdasarkan jumlah
        turun = [t.jumlah for t in self.p.ambil_data(kolom="jumlah", menurun=True)]  # urut turun
        self.assertEqual(naik, [15000, 20000, 1000000])  # hasil naik harus sesuai
        self.assertEqual(turun, [1000000, 20000, 15000])  # hasil turun harus sesuai

    def test_insertion_sort(self):
        self.assertEqual(insertion_sort([5, 2, 9, 1]), [1, 2, 5, 9])  # urut naik pada angka biasa

    def test_insertion_sort_menurun(self):
        self.assertEqual(insertion_sort([5, 2, 9, 1], menurun=True), [9, 5, 2, 1])  # urut turun pada angka biasa

    def test_hitung_total_args(self):
        self.assertEqual(hitung_total(10, 20, 30), 60)  # *args menerima 3 angka

    def test_filter_kwargs_dan_saldo(self):
        hasil = self.p.filter_data(jenis="Pengeluaran")  # **kwargs: filter jenis pengeluaran
        self.assertEqual(len(hasil), 2)  # terdapat 2 pengeluaran
        self.assertEqual(self.p.saldo(), 1000000 - 35000)  # saldo = pemasukan - pengeluaran

    def test_simpan_dan_muat_file(self):
        folder = tempfile.mkdtemp()  # membuat folder sementara
        file_uji = os.path.join(folder, "uji.csv")  # lokasi file uji
        storage.simpan_data(self.p.daftar, file_uji)  # menyimpan data ke file uji
        self.assertEqual(len(storage.muat_data(file_uji)), 3)  # saat dimuat kembali harus ada 3 data

    def test_jumlah_format_titik_diterima(self):
        self.p.tambah("2026-11-05", "Pemasukan", "Gaji", "Freelance", "500.000")  # jumlah ditulis dengan titik
        self.assertEqual(self.p.daftar[-1].jumlah, 500000)  # harus terbaca sebagai 500000

    def test_buat_file_mode_x_tidak_menimpa(self):
        file_uji = os.path.join(tempfile.mkdtemp(), "baru.csv")  # lokasi file baru di folder sementara
        self.assertTrue(storage.buat_file_data(file_uji))  # pertama kali: file berhasil dibuat
        self.assertFalse(storage.buat_file_data(file_uji))  # kedua kali: ditolak karena file sudah ada

    def test_tambah_baris_mode_a(self):
        file_uji = os.path.join(tempfile.mkdtemp(), "uji.csv")  # lokasi file uji
        storage.simpan_data(self.p.daftar, file_uji)  # isi awal 3 data
        baru = self.p.tambah("2026-11-06", "Pengeluaran", "Hiburan", "Nonton", 40000)  # satu transaksi baru
        storage.tambah_baris(baru, file_uji)  # ditambahkan di akhir file (mode 'a')
        self.assertEqual(len(storage.muat_data(file_uji)), 4)  # total menjadi 4 data

    def test_tulis_laporan_mode_w(self):
        file_uji = os.path.join(tempfile.mkdtemp(), "laporan.txt")  # lokasi file laporan uji
        storage.tulis_laporan(self.p.buat_laporan(), file_uji)  # menulis laporan ke file
        with open(file_uji, "r", encoding="utf-8") as file:  # membaca kembali isi file
            isi = file.read()  # seluruh isi laporan
        self.assertIn("Saldo", isi)  # laporan memuat saldo
        self.assertIn("Makan", isi)  # laporan memuat rekap kategori Makan

    def test_assert_hitung_total(self):
        with self.assertRaises(AssertionError):  # test lulus jika AssertionError muncul
            hitung_total(10, "abc")  # argumen bukan angka harus ditolak oleh assert

    def test_baris_rusak_dilewati(self):
        file_uji = os.path.join(tempfile.mkdtemp(), "rusak.csv")  # lokasi file uji
        with open(file_uji, "w", encoding="utf-8") as file:  # membuat file dengan satu baris rusak
            file.write("id,tanggal,jenis,kategori,keterangan,jumlah\n")  # judul kolom
            file.write("1,2026-11-01,Pemasukan,Gaji,Freelance,500000\n")  # baris benar
            file.write("2,2026-11-02,Pengeluaran,Makan,Bakso,abc\n")  # baris rusak: jumlah bukan angka
        self.assertEqual(len(storage.muat_data(file_uji)), 1)  # hanya baris benar yang terbaca

    def test_file_hilang_tidak_crash(self):
        self.assertEqual(storage.muat_data("tidak_ada.csv"), [])  # file tidak ada -> list kosong, tidak crash


if __name__ == "__main__":  # hanya berjalan jika file dijalankan langsung
    unittest.main()  # menjalankan semua test pada file ini
    