"""Modul validasi: memeriksa input sebelum data disimpan."""

from datetime import datetime  # library untuk tanggal; dipakai strptime() untuk memeriksa format tanggal

JENIS_PEMASUKAN = "Pemasukan"  # konstanta jenis pemasukan, ditulis satu kali agar tidak salah ketik
JENIS_PENGELUARAN = "Pengeluaran"  # konstanta jenis pengeluaran
JENIS_VALID = (JENIS_PEMASUKAN, JENIS_PENGELUARAN)  # jenis transaksi yang diperbolehkan
FORMAT_TANGGAL = "%Y-%m-%d"  # format tanggal: tahun-bulan-hari


def validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah):
    """Memeriksa input transaksi.

    Jika ada input yang salah, function memicu ValueError menggunakan raise.
    Jika semua input benar, function mengembalikan jumlah bertipe int.
    """
    if not tanggal.strip():  # strip() menghapus spasi; hasil kosong berarti tanggal belum diisi
        raise ValueError("Tanggal wajib diisi")  # raise digunakan untuk memicu error secara manual
    try:  # mencoba mengubah teks menjadi tanggal
        datetime.strptime(tanggal, FORMAT_TANGGAL)  # menimbulkan error jika format tidak sesuai
    except ValueError:  # menangkap error format tanggal
        raise ValueError("Format tanggal harus YYYY-MM-DD, contoh 2026-11-19")  # menampilkan pesan yang jelas

    if jenis not in JENIS_VALID:  # jenis harus Pemasukan atau Pengeluaran
        raise ValueError("Jenis harus Pemasukan atau Pengeluaran")  # menolak jenis yang tidak dikenal

    if not kategori.strip():  # kategori tidak boleh kosong
        raise ValueError("Kategori wajib diisi")  # menolak kategori kosong

    try:  # mencoba mengubah jumlah menjadi angka
        bersih = str(jumlah).replace("Rp", "").replace(".", "")  # menghapus tulisan Rp dan titik pemisah ribuan
        bersih = bersih.replace(",", "").strip()  # menghapus koma dan spasi
        jumlah = int(bersih)  # mengubah teks menjadi bilangan bulat
    except (TypeError, ValueError):  # menangkap error jika bukan angka
        raise ValueError("Jumlah harus berupa angka")  # menolak jumlah yang bukan angka
    if jumlah <= 0:  # jumlah harus lebih dari 0
        raise ValueError("Jumlah harus lebih dari 0")  # menolak nilai nol atau negatif

    return jumlah  # mengembalikan jumlah yang sudah valid