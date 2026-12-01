"""Modul storage: menyimpan dan memuat data dari file CSV.

Semua operasi file memakai with open() supaya file otomatis tertutup.
"""

import csv  # library bawaan untuk file CSV; dipakai csv.writer (tulis) dan csv.DictReader (baca)
import os  # library bawaan untuk sistem file; dipakai os.path untuk menyusun lokasi file

from dompetaja.services import Transaksi  # class Transaksi untuk membuat objek dari data file

NAMA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)),  # naik satu folder dari storage.py ke folder utama
                         "data_transaksi.csv")  # file data satu folder dengan main.py
HEADER = ["id", "tanggal", "jenis", "kategori", "keterangan", "jumlah"]  # judul kolom di baris pertama CSV


def simpan_data(daftar, nama_file=NAMA_FILE):
    """Menyimpan semua transaksi ke file CSV (mode 'w' = tulis ulang)."""
    with open(nama_file, "w", newline="", encoding="utf-8") as file:  # buka file mode tulis; with menutup file otomatis
        penulis = csv.writer(file)  # objek penulis CSV
        penulis.writerow(HEADER)  # tulis baris judul kolom
        for transaksi in daftar:  # tiap transaksi
            penulis.writerow(transaksi.ke_list())  # tulis sebagai satu baris CSV


def muat_data(nama_file=NAMA_FILE):
    """Memuat transaksi dari file CSV (mode 'r' = baca).

    - File belum ada  -> kembalikan list kosong (FileNotFoundError)
    - Baris rusak     -> baris itu dilewati (ValueError / KeyError)
    """
    daftar = []  # penampung transaksi hasil baca
    try:  # coba buka file
        with open(nama_file, "r", newline="", encoding="utf-8") as file:  # buka file mode baca
            pembaca = csv.DictReader(file)  # baca tiap baris sebagai dictionary (kunci = judul kolom)
            for baris in pembaca:  # tiap baris data
                try:  # coba ubah baris menjadi objek Transaksi
                    daftar.append(Transaksi(  # buat objek lalu masukkan ke daftar
                        int(baris["id"]), baris["tanggal"], baris["jenis"],  # id diubah ke int
                        baris["kategori"], baris["keterangan"],  # teks apa adanya
                        int(baris["jumlah"])))  # jumlah diubah ke int
                except (ValueError, KeyError):  # baris rusak: angka salah atau kolom hilang
                    print("Baris rusak dilewati:", baris)  # beri tahu, lalu lanjut ke baris berikutnya
    except FileNotFoundError:  # file belum ada (misal pertama kali dijalankan)
        print("File data belum ada, mulai dengan data kosong.")  # program tidak crash
    return daftar  # kembalikan semua transaksi yang berhasil dibaca