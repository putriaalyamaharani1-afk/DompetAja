"""Modul validasi: memeriksa input sebelum data disimpan."""

from datetime import datetime  # library bawaan untuk tanggal; dipakai strptime() untuk cek format tanggal

JENIS_PEMASUKAN = "Pemasukan"  # konstanta: teks jenis pemasukan (ditulis sekali, dipakai di banyak file)
JENIS_PENGELUARAN = "Pengeluaran"  # konstanta: teks jenis pengeluaran
JENIS_VALID = (JENIS_PEMASUKAN, JENIS_PENGELUARAN)  # tuple berisi jenis yang diperbolehkan
FORMAT_TANGGAL = "%Y-%m-%d"  # format tanggal: tahun-bulan-hari


def validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah):
    """Memeriksa input transaksi.

    Jika ada yang salah, function ini memicu ValueError (pakai raise).
    Jika semua benar, function mengembalikan jumlah dalam bentuk int.
    """
    if not tanggal.strip():  # strip() membuang spasi; hasil kosong berarti tanggal tidak diisi
        raise ValueError("Tanggal wajib diisi")  # raise: memicu error secara manual
    try:  # coba ubah teks menjadi tanggal
        datetime.strptime(tanggal, FORMAT_TANGGAL)  # akan error jika format tanggal tidak cocok
    except ValueError:  # tangkap error format tanggal
        raise ValueError("Format tanggal harus YYYY-MM-DD, contoh 2026-11-19")  # ganti dengan pesan yang jelas

    if jenis not in JENIS_VALID:  # jenis harus salah satu dari Pemasukan / Pengeluaran
        raise ValueError("Jenis harus Pemasukan atau Pengeluaran")  # tolak jika bukan

    if not kategori.strip():  # kategori tidak boleh kosong
        raise ValueError("Kategori wajib diisi")  # tolak jika kosong

    try:  # coba ubah jumlah menjadi angka
        bersih = str(jumlah).replace("Rp", "").replace(".", "")  # buang tulisan "Rp" dan titik ribuan
        bersih = bersih.replace(",", "").strip()  # buang koma dan spasi di pinggir
        jumlah = int(bersih)  # ubah teks menjadi bilangan bulat (int)
    except (TypeError, ValueError):  # tangkap jika bukan angka
        raise ValueError("Jumlah harus berupa angka")  # tolak dengan pesan jelas
    if jumlah <= 0:  # jumlah harus lebih dari 0 (tidak boleh nol/negatif)
        raise ValueError("Jumlah harus lebih dari 0")  # tolak jumlah tidak valid

    return jumlah  # semua benar: kembalikan jumlah dalam bentuk int