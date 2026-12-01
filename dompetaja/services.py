"""Modul services: logika pengolahan data (tanpa UI).

Isi modul:
- Class Transaksi          : objek satu baris data
- Class PengelolaTransaksi : mengelola kumpulan transaksi
- cari_linear()            : algoritma Linear Search
- insertion_sort()         : algoritma Insertion Sort
- hitung_total(*args)      : contoh penggunaan *args
"""

from dompetaja.validasi import (JENIS_PEMASUKAN, JENIS_PENGELUARAN,  # konstanta jenis transaksi
                                validasi_transaksi)  # function pengecek input (buatan sendiri)


class Transaksi:  # class = cetakan untuk satu baris data transaksi
    """Menyimpan data satu transaksi keuangan."""

    def __init__(self, id_transaksi, tanggal, jenis, kategori, keterangan, jumlah):  # constructor, jalan otomatis saat objek dibuat
        """Constructor: mengisi atribut objek Transaksi."""
        self.id = id_transaksi  # simpan id ke atribut objek
        self.tanggal = tanggal  # simpan tanggal
        self.jenis = jenis  # simpan jenis (Pemasukan/Pengeluaran)
        self.kategori = kategori  # simpan kategori
        self.keterangan = keterangan  # simpan keterangan
        self.jumlah = jumlah  # simpan jumlah uang

    def ke_list(self):
        """Mengubah objek menjadi list (untuk tabel dan file CSV)."""
        return [self.id, self.tanggal, self.jenis,  # susun semua atribut menjadi satu list
                self.kategori, self.keterangan, self.jumlah]  # urutannya sama dengan kolom tabel


KUNCI_URUT = {  # dictionary: nama kolom -> lambda pengambil nilai untuk pengurutan
    "id": lambda t: t.id,  # urut berdasarkan id (angka)
    "tanggal": lambda t: t.tanggal,  # urut berdasarkan tanggal (format YYYY-MM-DD aman diurut sebagai teks)
    "jenis": lambda t: t.jenis,  # urut berdasarkan jenis
    "kategori": lambda t: t.kategori.lower(),  # lower() supaya huruf besar/kecil tidak mempengaruhi
    "keterangan": lambda t: t.keterangan.lower(),  # sama, abaikan huruf besar/kecil
    "jumlah": lambda t: t.jumlah,  # urut berdasarkan jumlah uang (angka)
}


def hitung_total(*args):
    """Menjumlahkan sejumlah angka.

    *args mengumpulkan semua argumen menjadi tuple, sehingga jumlah
    angka yang dikirim bebas. Contoh: hitung_total(10, 20, 30) -> 60.
    """
    total = 0  # wadah hasil penjumlahan, mulai dari 0
    for angka in args:  # ambil tiap angka dari tuple args
        total += angka  # tambahkan ke total
    return total  # kembalikan hasil penjumlahan


def teks_pencarian(transaksi):
    """Menggabungkan kolom yang boleh dicari menjadi satu teks huruf kecil.
    (Hasil refactoring: dipisah dari cari_linear supaya lebih rapi.)"""
    return (f"{transaksi.tanggal} {transaksi.jenis} "  # gabung tanggal dan jenis
            f"{transaksi.kategori} {transaksi.keterangan}").lower()  # gabung kategori+keterangan, jadikan huruf kecil


def cari_linear(data, kata_kunci):
    """Linear Search: memeriksa transaksi satu per satu dari awal sampai
    akhir. Transaksi dipilih jika kata kunci ada di teks pencariannya."""
    kata = kata_kunci.lower().strip()  # huruf kecil + buang spasi pinggir agar pencarian fleksibel
    hasil = []  # list penampung transaksi yang cocok
    for transaksi in data:  # periksa satu per satu dari awal sampai akhir
        if kata in teks_pencarian(transaksi):  # cek apakah kata kunci ada di dalam teks transaksi
            hasil.append(transaksi)  # jika cocok, masukkan ke hasil
    return hasil  # kembalikan semua yang cocok (kata kosong = semua cocok)


def insertion_sort(data, key=lambda x: x, menurun=False):
    """Insertion Sort: mengambil satu elemen lalu menyisipkannya ke posisi
    yang tepat di bagian kiri yang sudah terurut.

    key     : function (lambda) yang menentukan nilai yang dibandingkan.
    menurun : False = naik (kecil ke besar), True = turun (besar ke kecil).
    """
    for i in range(1, len(data)):  # mulai dari elemen kedua (elemen pertama dianggap sudah terurut)
        elemen = data[i]  # elemen yang akan disisipkan
        j = i - 1  # posisi elemen di sebelah kirinya
        while j >= 0:  # bandingkan ke kiri sampai ujung list
            if menurun:  # mode urutan turun (besar ke kecil)
                harus_geser = key(data[j]) < key(elemen)  # geser jika elemen kiri lebih kecil
            else:  # mode urutan naik (kecil ke besar)
                harus_geser = key(data[j]) > key(elemen)  # geser jika elemen kiri lebih besar
            if not harus_geser:  # kalau posisi sudah benar
                break  # berhenti membandingkan
            data[j + 1] = data[j]  # geser elemen kiri satu langkah ke kanan
            j -= 1  # lanjut membandingkan dengan elemen yang lebih kiri
        data[j + 1] = elemen  # taruh elemen di posisi yang tepat
    return data  # kembalikan list yang sudah terurut


class PengelolaTransaksi:  # class pengelola: otak pengolahan data
    """Mengelola daftar transaksi: tambah, hapus, cari, urut, hitung."""

    def __init__(self):
        """Membuat daftar kosong untuk menyimpan objek Transaksi."""
        self.daftar = []  # list berisi objek Transaksi

    def _id_baru(self):
        """Membuat ID baru = ID terbesar + 1 (atau 1 jika daftar kosong)."""
        if not self.daftar:  # jika belum ada data sama sekali
            return 1  # id pertama adalah 1
        return max(t.id for t in self.daftar) + 1  # cari id terbesar lalu tambah 1

    def tambah(self, tanggal, jenis, kategori, keterangan, jumlah):
        """Validasi input lalu menambahkan transaksi baru.
        Memicu ValueError jika input tidak valid."""
        jumlah = validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah)  # cek input; error jika salah
        transaksi = Transaksi(self._id_baru(), tanggal, jenis,  # buat objek Transaksi baru
                              kategori.strip(), keterangan.strip(), jumlah)  # strip() membuang spasi berlebih
        self.daftar.append(transaksi)  # masukkan ke daftar
        return transaksi  # kembalikan transaksi yang baru dibuat

    def hapus(self, id_transaksi):
        """Menghapus transaksi berdasarkan ID. Mengembalikan True jika berhasil."""
        for transaksi in self.daftar:  # periksa tiap transaksi
            if transaksi.id == id_transaksi:  # jika id-nya cocok
                self.daftar.remove(transaksi)  # hapus dari daftar
                return True  # berhasil dihapus
        return False  # id tidak ditemukan

    def ambil_data(self, kata_kunci="", kolom="id", menurun=False):
        """Mengambil data yang sudah dicari (Linear Search) lalu diurutkan
        (Insertion Sort) sesuai kolom dan arah yang dipilih."""
        hasil = cari_linear(self.daftar, kata_kunci)  # langkah 1: cari dengan Linear Search
        return insertion_sort(hasil, key=KUNCI_URUT[kolom], menurun=menurun)  # langkah 2: urutkan hasilnya

    def filter_data(self, **kwargs):
        """Menyaring data. **kwargs menampung filter yang bebas dalam bentuk
        dictionary. Contoh: filter_data(jenis="Pengeluaran", kategori="Makan")."""
        hasil = []  # penampung transaksi yang lolos filter
        for transaksi in self.daftar:  # periksa tiap transaksi
            cocok = True  # anggap cocok dulu
            for nama_field, nilai in kwargs.items():  # ambil tiap pasangan filter (nama=nilai)
                if getattr(transaksi, nama_field) != nilai:  # getattr: ambil isi atribut berdasarkan namanya
                    cocok = False  # satu saja tidak cocok, transaksi ditolak
            if cocok:  # jika semua filter cocok
                hasil.append(transaksi)  # masukkan ke hasil
        return hasil  # kembalikan hasil penyaringan

    def total(self, jenis):
        """Total jumlah untuk satu jenis transaksi (Pemasukan/Pengeluaran).
        (Hasil refactoring: menggantikan dua function yang kodenya mirip.)"""
        jumlah = [t.jumlah for t in self.filter_data(jenis=jenis)]  # list jumlah uang untuk jenis tersebut
        return hitung_total(*jumlah)  # tanda * membongkar list menjadi argumen untuk *args

    def saldo(self):
        """Saldo = total pemasukan dikurangi total pengeluaran."""
        return self.total(JENIS_PEMASUKAN) - self.total(JENIS_PENGELUARAN)  # selisih pemasukan dan pengeluaran