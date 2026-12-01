"""Modul validasi: memeriksa input sebelum data disimpan."""

from datetime import datetime

JENIS_VALID = ("Pemasukan", "Pengeluaran")


def validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah):
    """Cek input. Salah -> raise ValueError. Benar -> return jumlah (int)."""
    if not tanggal.strip():
        raise ValueError("Tanggal wajib diisi")
    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Format tanggal harus YYYY-MM-DD, contoh 2026-11-19")

    if jenis not in JENIS_VALID:
        raise ValueError("Jenis harus Pemasukan atau Pengeluaran")

    if not kategori.strip():
        raise ValueError("Kategori wajib diisi")

    try:
        # buang "Rp", titik, koma, dan spasi supaya "500.000" tetap terbaca
        bersih = str(jumlah).replace("Rp", "").replace(".", "")
        bersih = bersih.replace(",", "").strip()
        jumlah = int(bersih)
    except (TypeError, ValueError):
        raise ValueError("Jumlah harus berupa angka")
    if jumlah <= 0:
        raise ValueError("Jumlah harus lebih dari 0")

    return jumlah