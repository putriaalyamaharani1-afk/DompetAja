#DompetAja

Aplikasi desktop berbasis Python yang dirancang untuk membantu mahasiswa mencatat, mencari, mengurutkan, dan merekap pemasukan serta pengeluaran harian agar keuangan pribadi lebih terkontrol dan teratur.

Proyek UAS Pemrograman Terstruktur (SIF625204), S1 Sistem Informasi.

Fitur
Catat pemasukan dan pengeluaran (tanggal, jenis, kategori, keterangan, jumlah)
Cari data dengan kata kunci (Linear Search)
Urutkan data berdasarkan kolom, naik atau turun (Insertion Sort)
Ringkasan pemasukan, pengeluaran, dan saldo
Data tersimpan permanen di data_transaksi.csv
Validasi input (jumlah negatif, tanggal salah, kolom kosong)
Struktur
main.py                  titik awal aplikasi
dompetaja/
  ui.py                  tampilan (Tkinter)
  services.py            logika data, searching, sorting
  storage.py             baca/tulis file CSV
  validasi.py            validasi input
tests/test_services.py   unit test (unittest)
data_transaksi.csv       data contoh
Cara menjalankan
python main.py
python -m unittest tests.test_services -v

Library yang dipakai semuanya bawaan Python (tkinter, csv, os, datetime, unittest).

Tabel Refactoring
No	Bagian yang diperbaiki	Teknik refactoring	Alasan
1	insertion_sort() di services.py: urutan turun dulu dilakukan dengan hasil.reverse() setelah sorting	Menambah parameter menurun langsung di algoritma (optimasi algoritma pengurutan)	Satu proses saja tanpa langkah pembalikan tambahan, urutan data yang nilainya sama tetap stabil, dan function bisa dipakai ulang
2	cari_linear(): pembuatan teks yang dicari ditulis di dalam perulangan	Extract Function menjadi teks_pencarian()	Algoritma pencarian lebih mudah dibaca dan kolom yang dicari cukup diubah di satu tempat
3	total_pemasukan() dan total_pengeluaran(): kode hampir sama	Remove Duplicate Code menjadi satu total(jenis)	Menghilangkan pengulangan; aturan hitung total hanya ada di satu tempat
4	Teks "Pemasukan" dan "Pengeluaran" ditulis berulang di banyak file	Replace Magic String dengan konstanta JENIS_PEMASUKAN, JENIS_PENGELUARAN di validasi.py	Mencegah salah ketik dan mempermudah perubahan nama jenis
5	tambah_data() dan hapus_data() di ui.py: kode simpan + refresh tabel ditulis dua kali	Extract Function menjadi simpan_dan_refresh()	Kode lebih ringkas dan tidak duplikat
