"""Modul services: logika data, pencarian (linear search), dan pengurutan (insertion sort)."""

from dompetaja.validasi import JENIS_PEMASUKAN, JENIS_PENGELUARAN, validasi_transaksi  # konstanta jenis dan function validasi

KOLOM_ANGKA = ("id", "jumlah")  # kolom yang diurutkan sebagai angka; kolom lain diurutkan sebagai teks


class Transaksi:  # class untuk menyimpan satu data transaksi
    """Satu catatan keuangan."""

    def __init__(self, id_transaksi, tanggal, jenis, kategori, keterangan, jumlah):
        """Menyimpan seluruh data transaksi ke dalam atribut objek."""
        self.id = id_transaksi  # nomor unik transaksi
        self.tanggal = tanggal  # tanggal transaksi dengan format YYYY-MM-DD
        self.jenis = jenis  # Pemasukan atau Pengeluaran
        self.kategori = kategori  # kelompok transaksi, contoh: Makan, Transport
        self.keterangan = keterangan  # catatan singkat tentang transaksi
        self.jumlah = jumlah  # nominal transaksi dalam rupiah (bilangan bulat)

    def ke_list(self):
        """Mengubah objek menjadi list nilai dengan urutan yang sama seperti kolom CSV."""
        return [self.id, self.tanggal, self.jenis, self.kategori, self.keterangan, self.jumlah]  # list siap ditulis ke file


def format_rupiah(angka):
    """Mengubah angka menjadi teks Rupiah, contoh 1500000 menjadi Rp 1.500.000."""
    teks = f"{abs(int(angka)):,}".replace(",", ".")  # memberi pemisah ribuan, lalu koma diganti titik
    tanda = "-" if int(angka) < 0 else ""  # tanda minus hanya dipakai jika angka negatif
    return f"{tanda}Rp {teks}"  # menggabungkan tanda, tulisan Rp, dan angka


def hitung_total(*angka):
    """Menjumlahkan angka dalam jumlah berapa pun (*args).

    Jika ada argumen yang bukan angka, assert memicu AssertionError."""
    assert all(isinstance(a, (int, float)) for a in angka), "Semua argumen harus berupa angka"  # memeriksa tipe setiap argumen
    return sum(angka)  # menjumlahkan semua angka


def insertion_sort(data, menurun=False, kunci=lambda x: x):
    """Mengurutkan list dengan algoritma Insertion Sort tanpa mengubah list asli.

    Jika menurun=True, data diurutkan dari besar ke kecil langsung di dalam algoritma.
    Pengurutan ini stabil: data dengan nilai sama tetap berada pada urutan semula."""
    hasil = list(data)  # membuat salinan agar list asli tidak berubah
    for i in range(1, len(hasil)):  # dimulai dari elemen kedua karena elemen pertama dianggap sudah terurut
        sekarang = hasil[i]  # elemen yang akan disisipkan ke bagian yang sudah terurut
        j = i - 1  # posisi elemen tepat di sebelah kirinya
        while j >= 0 and _harus_geser(kunci(hasil[j]), kunci(sekarang), menurun):  # selama elemen kiri harus dipindah
            hasil[j + 1] = hasil[j]  # menggeser elemen kiri satu posisi ke kanan
            j -= 1  # memeriksa elemen berikutnya di sebelah kiri
        hasil[j + 1] = sekarang  # menyisipkan elemen pada posisi yang tepat
    return hasil  # mengembalikan list yang sudah terurut


def _harus_geser(sebelum, sekarang, menurun):
    """Menentukan apakah elemen sebelumnya harus digeser ke kanan."""
    return sebelum < sekarang if menurun else sebelum > sekarang  # urutan turun: geser yang lebih kecil; naik: geser yang lebih besar


def teks_pencarian(transaksi):
    """Menggabungkan kolom yang dicari menjadi satu teks huruf kecil.
    (Hasil refactoring: kolom yang dicari cukup diubah di satu tempat.)"""
    return f"{transaksi.tanggal} {transaksi.jenis} {transaksi.kategori} {transaksi.keterangan}".lower()  # huruf kecil agar pencarian tidak membedakan kapital


def cari_linear(daftar, kata_kunci):
    """Linear Search: memeriksa transaksi satu per satu dari awal sampai akhir."""
    kata = kata_kunci.strip().lower()  # menghapus spasi dan mengubah kata kunci menjadi huruf kecil
    if not kata:  # jika kata kunci kosong
        return list(daftar)  # semua data dikembalikan
    hasil = []  # menampung transaksi yang cocok
    for transaksi in daftar:  # memeriksa setiap transaksi secara berurutan
        if kata in teks_pencarian(transaksi):  # jika kata kunci ditemukan pada teks transaksi
            hasil.append(transaksi)  # transaksi dimasukkan ke hasil
    return hasil  # mengembalikan semua transaksi yang cocok


class PengelolaTransaksi:  # class untuk mengelola seluruh transaksi
    """Mengelola daftar transaksi: tambah, hapus, cari, urut, filter, total, dan laporan."""

    def __init__(self):
        """Menyiapkan daftar transaksi yang masih kosong."""
        self.daftar = []  # menampung semua objek Transaksi

    def _id_baru(self):
        """Menentukan id berikutnya, yaitu id terbesar ditambah 1."""
        return max((t.id for t in self.daftar), default=0) + 1  # jika daftar kosong, dimulai dari 1

    def tambah(self, tanggal, jenis, kategori, keterangan, jumlah):
        """Memvalidasi input lalu menambahkan transaksi baru.

        Jika input salah, ValueError dipicu oleh validasi_transaksi()."""
        jumlah = validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah)  # memeriksa input dan mengubah jumlah menjadi int
        transaksi = Transaksi(self._id_baru(), tanggal.strip(), jenis,  # membuat objek transaksi baru
                            kategori.strip(), keterangan.strip(), jumlah)  # spasi berlebih dihapus
        self.daftar.append(transaksi)  # menambahkan ke daftar
        return transaksi  # dikembalikan agar bisa disimpan ke file

    def hapus(self, id_transaksi):
        """Menghapus transaksi berdasarkan id. Mengembalikan True jika ada data yang terhapus."""
        awal = len(self.daftar)  # jumlah data sebelum penghapusan
        self.daftar = [t for t in self.daftar if t.id != id_transaksi]  # menyimpan semua transaksi kecuali yang id-nya cocok
        return len(self.daftar) < awal  # True jika jumlah data berkurang

    def ambil_data(self, kata_kunci="", kolom="id", menurun=False):
        """Mencari data dengan Linear Search, lalu mengurutkannya dengan Insertion Sort."""
        hasil = cari_linear(self.daftar, kata_kunci)  # tahap pencarian
        if kolom in KOLOM_ANGKA:  # jika kolom berisi angka
            kunci = lambda t: getattr(t, kolom)  # lambda: dibandingkan sebagai angka
        else:  # jika kolom berisi teks
            kunci = lambda t: str(getattr(t, kolom)).lower()  # lambda: dibandingkan sebagai teks huruf kecil
        return insertion_sort(hasil, menurun=menurun, kunci=kunci)  # tahap pengurutan

    def filter_data(self, **kriteria):
        """Menyaring data dengan **kwargs, contoh: filter_data(jenis="Pengeluaran")."""
        hasil = list(self.daftar)  # dimulai dari seluruh data
        for nama, nilai in kriteria.items():  # setiap kriteria berupa pasangan nama atribut dan nilainya
            hasil = [t for t in hasil if getattr(t, nama) == nilai]  # hanya menyimpan transaksi yang nilainya cocok
        return hasil  # mengembalikan data yang lolos semua kriteria

    def total(self, jenis):
        """Menghitung total jumlah untuk satu jenis transaksi.
        (Hasil refactoring: menggantikan total_pemasukan() dan total_pengeluaran().)"""
        return hitung_total(*[t.jumlah for t in self.daftar if t.jenis == jenis])  # tanda * membongkar list menjadi argumen

    def saldo(self):
        """Menghitung saldo, yaitu total pemasukan dikurangi total pengeluaran."""
        return self.total(JENIS_PEMASUKAN) - self.total(JENIS_PENGELUARAN)  # selisih pemasukan dan pengeluaran

    def buat_laporan(self):
        """Menyusun teks laporan berisi ringkasan dan rekap pengeluaran per kategori."""
        baris = ["LAPORAN KEUANGAN DOMPETAJA", "=" * 30,  # judul laporan dan garis pemisah
                f"Total Pemasukan   : {format_rupiah(self.total(JENIS_PEMASUKAN))}",  # baris total pemasukan
                f"Total Pengeluaran : {format_rupiah(self.total(JENIS_PENGELUARAN))}",  # baris total pengeluaran
                f"Saldo             : {format_rupiah(self.saldo())}",  # baris saldo
                "", "Rekap Pengeluaran per Kategori:"]  # baris kosong dan judul rekap
        rekap = {}  # dictionary: kunci = kategori, nilai = total pengeluaran
        for t in self.filter_data(jenis=JENIS_PENGELUARAN):  # hanya transaksi pengeluaran
            rekap[t.kategori] = rekap.get(t.kategori, 0) + t.jumlah  # menambah total kategori; mulai dari 0 jika belum ada
        if not rekap:  # jika belum ada pengeluaran
            baris.append("- (belum ada pengeluaran)")  # menampilkan keterangan kosong
        for kategori, jumlah in rekap.items():  # setiap kategori beserta totalnya
            baris.append(f"- {kategori}: {format_rupiah(jumlah)}")  # menambahkan satu baris rekap
        return "\n".join(baris)  # menggabungkan semua baris menjadi satu teks