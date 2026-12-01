"""Modul services: logika pengolahan data (tanpa UI)."""

from dompetaja.validasi import validasi_transaksi


class Transaksi:
    """Menyimpan data satu transaksi keuangan."""

    def __init__(self, id_transaksi, tanggal, jenis, kategori, keterangan, jumlah):
        self.id = id_transaksi
        self.tanggal = tanggal
        self.jenis = jenis
        self.kategori = kategori
        self.keterangan = keterangan
        self.jumlah = jumlah

    def ke_list(self):
        """Mengubah objek menjadi list (untuk tabel dan file CSV)."""
        return [self.id, self.tanggal, self.jenis,
                self.kategori, self.keterangan, self.jumlah]


# Kunci pengurutan tiap kolom, ditulis dengan lambda
KUNCI_URUT = {
    "id": lambda t: t.id,
    "tanggal": lambda t: t.tanggal,
    "jenis": lambda t: t.jenis,
    "kategori": lambda t: t.kategori.lower(),
    "keterangan": lambda t: t.keterangan.lower(),
    "jumlah": lambda t: t.jumlah,
}


def hitung_total(*args):
    """*args: menjumlahkan sejumlah angka (jumlahnya bebas)."""
    total = 0
    for angka in args:
        total += angka
    return total


def cari_linear(data, kata_kunci):
    """Linear Search: cek transaksi satu per satu."""
    kata = kata_kunci.lower().strip()
    hasil = []
    for transaksi in data:
        teks = f"{transaksi.tanggal} {transaksi.jenis} " \
               f"{transaksi.kategori} {transaksi.keterangan}".lower()
        if kata in teks:
            hasil.append(transaksi)
    return hasil


def insertion_sort(data, key=lambda x: x):
    """Insertion Sort: sisipkan tiap elemen ke posisi yang tepat."""
    for i in range(1, len(data)):
        elemen = data[i]
        j = i - 1
        while j >= 0 and key(data[j]) > key(elemen):
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = elemen
    return data


class PengelolaTransaksi:
    """Mengelola daftar transaksi: tambah, hapus, cari, urut, hitung."""

    def __init__(self):
        self.daftar = []

    def _id_baru(self):
        if not self.daftar:
            return 1
        return max(t.id for t in self.daftar) + 1

    def tambah(self, tanggal, jenis, kategori, keterangan, jumlah):
        """Validasi input lalu menambahkan transaksi baru."""
        jumlah = validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah)
        transaksi = Transaksi(self._id_baru(), tanggal, jenis,
                              kategori.strip(), keterangan.strip(), jumlah)
        self.daftar.append(transaksi)
        return transaksi

    def hapus(self, id_transaksi):
        """Menghapus transaksi berdasarkan ID. True jika berhasil."""
        for transaksi in self.daftar:
            if transaksi.id == id_transaksi:
                self.daftar.remove(transaksi)
                return True
        return False

    def ambil_data(self, kata_kunci="", kolom="id", menurun=False):
        """Cari (Linear Search) lalu urutkan (Insertion Sort)."""
        hasil = cari_linear(self.daftar, kata_kunci)
        hasil = insertion_sort(hasil, key=KUNCI_URUT[kolom])
        if menurun:
            hasil.reverse()
        return hasil

    def filter_data(self, **kwargs):
        """**kwargs: filter bebas, contoh filter_data(jenis="Pemasukan")."""
        hasil = []
        for transaksi in self.daftar:
            cocok = True
            for nama_field, nilai in kwargs.items():
                if getattr(transaksi, nama_field) != nilai:
                    cocok = False
            if cocok:
                hasil.append(transaksi)
        return hasil

    def total_pemasukan(self):
        jumlah = [t.jumlah for t in self.filter_data(jenis="Pemasukan")]
        return hitung_total(*jumlah)

    def total_pengeluaran(self):
        jumlah = [t.jumlah for t in self.filter_data(jenis="Pengeluaran")]
        return hitung_total(*jumlah)

    def saldo(self):
        return self.total_pemasukan() - self.total_pengeluaran()