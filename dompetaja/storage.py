"""Modul storage: menyimpan dan memuat data dari file.

Semua operasi file menggunakan with open() agar file otomatis tertutup.
Mode file yang dipakai:
- 'x' : membuat file data pertama kali (tidak menimpa file yang sudah ada)
- 'a' : menambah satu transaksi baru di akhir file
- 'r' : membaca data (iteratif, baris demi baris)
- 'w' : menulis ulang data setelah penghapusan, dan menulis file laporan
"""

import csv  # library untuk file CSV; dipakai csv.writer (menulis) dan csv.DictReader (membaca)
import os  # library untuk sistem file; dipakai os.path untuk menyusun lokasi file

from dompetaja.services import Transaksi  # class Transaksi untuk membuat objek dari data file

FOLDER_UTAMA = os.path.dirname(os.path.dirname(__file__))  # naik satu folder dari storage.py ke folder utama
NAMA_FILE = os.path.join(FOLDER_UTAMA, "data_transaksi.csv")  # file data satu folder dengan main.py
NAMA_LAPORAN = os.path.join(FOLDER_UTAMA, "laporan_keuangan.txt")  # file laporan satu folder dengan main.py
HEADER = ["id", "tanggal", "jenis", "kategori", "keterangan", "jumlah"]  # judul kolom pada baris pertama CSV


def buat_file_data(nama_file=NAMA_FILE):
    """Membuat file data pertama kali (mode 'x').

    Mode 'x' menolak file yang sudah ada sehingga data lama tidak tertimpa.
    Mengembalikan True jika file baru dibuat, False jika file sudah ada.
    """
    try:  # mencoba membuat file baru
        with open(nama_file, "x", newline="", encoding="utf-8") as file:  # mode 'x' = buat file baru saja
            csv.writer(file).writerow(HEADER)  # menulis judul kolom
        return True  # file baru berhasil dibuat
    except FileExistsError:  # file sudah ada
        return False  # file lama dibiarkan, tidak ditimpa


def tambah_baris(transaksi, nama_file=NAMA_FILE):
    """Menambahkan satu transaksi di akhir file CSV (mode 'a').

    Mode 'a' tidak menghapus data lama sehingga lebih aman dan cepat
    dibandingkan menulis ulang seluruh file."""
    buat_file_data(nama_file)  # memastikan file dan judul kolom sudah ada
    with open(nama_file, "a", newline="", encoding="utf-8") as file:  # mode 'a' = tambah di akhir file
        csv.writer(file).writerow(transaksi.ke_list())  # menulis satu baris data


def simpan_data(daftar, nama_file=NAMA_FILE):
    """Menulis ulang seluruh transaksi ke file CSV (mode 'w').
    Dipakai setelah penghapusan karena isi file harus diganti seluruhnya."""
    with open(nama_file, "w", newline="", encoding="utf-8") as file:  # mode 'w' = isi lama diganti
        penulis = csv.writer(file)  # membuat penulis CSV
        penulis.writerow(HEADER)  # menulis judul kolom
        for transaksi in daftar:  # setiap transaksi
            penulis.writerow(transaksi.ke_list())  # menulis satu baris data


def muat_data(nama_file=NAMA_FILE):
    """Memuat transaksi dari file CSV (mode 'r', dibaca baris demi baris).

    - File belum ada -> mengembalikan list kosong (FileNotFoundError)
    - Baris rusak    -> baris dilewati (ValueError / KeyError)
    """
    daftar = []  # menampung transaksi hasil pembacaan
    try:  # mencoba membuka file
        with open(nama_file, "r", newline="", encoding="utf-8") as file:  # membuka file mode baca
            pembaca = csv.DictReader(file)  # membaca setiap baris sebagai dictionary (kunci = judul kolom)
            for baris in pembaca:  # pembacaan iteratif: satu baris pada satu waktu
                try:  # mencoba mengubah baris menjadi objek Transaksi
                    daftar.append(Transaksi(  # membuat objek lalu menambahkannya ke daftar
                        int(baris["id"]), baris["tanggal"], baris["jenis"],  # id diubah menjadi int
                        baris["kategori"], baris["keterangan"],  # teks apa adanya
                        int(baris["jumlah"])))  # jumlah diubah menjadi int
                except (ValueError, KeyError, TypeError):  # baris rusak: angka salah, kolom hilang, atau kolom kurang
                    print("Baris rusak dilewati:", baris)  # menampilkan pemberitahuan lalu lanjut
    except FileNotFoundError:  # file belum ada (misalnya saat pertama kali dijalankan)
        print("File data belum ada, mulai dengan data kosong.")  # program tidak berhenti
    return daftar  # mengembalikan semua transaksi yang berhasil dibaca


def tulis_laporan(teks, nama_file=NAMA_LAPORAN):
    """Menulis teks laporan ke file (mode 'w')."""
    with open(nama_file, "w", encoding="utf-8") as file:  # mode 'w' = laporan lama diganti laporan terbaru
        file.write(teks)  # menulis seluruh teks laporan


if __name__ == "__main__":  # blok uji lokal: hanya berjalan jika storage.py dijalankan langsung
    data_uji = muat_data()  # membaca data yang ada
    print("Jumlah data terbaca:", len(data_uji))  # menampilkan jumlah data untuk pengecekan cepat