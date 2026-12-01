"""Modul storage: simpan dan muat data CSV (selalu pakai with open)."""

import csv
import os

from dompetaja.services import Transaksi

# File data disimpan di folder utama proyek
NAMA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                         "data_transaksi.csv")
HEADER = ["id", "tanggal", "jenis", "kategori", "keterangan", "jumlah"]


def simpan_data(daftar, nama_file=NAMA_FILE):
    """Menyimpan semua transaksi ke CSV (mode 'w')."""
    with open(nama_file, "w", newline="", encoding="utf-8") as file:
        penulis = csv.writer(file)
        penulis.writerow(HEADER)
        for transaksi in daftar:
            penulis.writerow(transaksi.ke_list())


def muat_data(nama_file=NAMA_FILE):
    """Memuat transaksi dari CSV (mode 'r').
    File hilang -> list kosong. Baris rusak -> dilewati."""
    daftar = []
    try:
        with open(nama_file, "r", newline="", encoding="utf-8") as file:
            for baris in csv.DictReader(file):
                try:
                    daftar.append(Transaksi(
                        int(baris["id"]), baris["tanggal"], baris["jenis"],
                        baris["kategori"], baris["keterangan"],
                        int(baris["jumlah"])))
                except (ValueError, KeyError):
                    print("Baris rusak dilewati:", baris)
    except FileNotFoundError:
        print("File data belum ada, mulai dengan data kosong.")
    return daftar