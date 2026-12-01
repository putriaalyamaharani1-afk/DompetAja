"""Modul ui: tampilan aplikasi memakai Tkinter."""

import tkinter as tk  # library GUI bawaan Python, dipanggil dengan nama pendek tk
from datetime import date  # untuk mengambil tanggal hari ini
from tkinter import messagebox, ttk  # messagebox = kotak pesan, ttk = komponen bergaya modern

from dompetaja import storage  # modul penyimpanan file (buatan sendiri)
from dompetaja.services import PengelolaTransaksi  # class pengelola data (buatan sendiri)
from dompetaja.validasi import JENIS_PEMASUKAN, JENIS_PENGELUARAN, JENIS_VALID  # konstanta jenis transaksi

KOLOM = ("id", "tanggal", "jenis", "kategori", "keterangan", "jumlah")  # nama kolom tabel


def format_rupiah(angka):
    """Mengubah 15000 menjadi 'Rp 15.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")  # {angka:,} memberi koma ribuan, lalu koma diganti titik


class AplikasiDompet:  # class UI utama
    """Class UI utama: membuat jendela, form, tabel, dan tombol."""

    def __init__(self, root):
        """Menyiapkan jendela, memuat data dari file, lalu menggambar UI."""
        self.root = root  # simpan jendela utama
        self.root.title("DompetAja - Catatan Keuangan Mahasiswa")  # judul jendela
        self.root.geometry("900x560")  # ukuran jendela (lebar x tinggi)

        self.pengelola = PengelolaTransaksi()  # objek pengelola data (logika)
        self.pengelola.daftar = storage.muat_data()  # isi daftar dari file CSV

        self.kolom_urut = "id"  # kolom pengurutan saat ini
        self.menurun = False  # arah urutan: False = naik

        self.buat_form()  # gambar form input
        self.buat_pencarian()  # gambar bar cari & urutkan
        self.buat_tabel()  # gambar tabel
        self.buat_ringkasan()  # gambar label ringkasan
        self.refresh_tabel()  # isi tabel dengan data

    def buat_form(self):
        """Membuat form input transaksi baru beserta tombol Tambah/Hapus."""
        frame = ttk.LabelFrame(self.root, text="Tambah Transaksi")  # kotak berjudul untuk form
        frame.pack(fill="x", padx=10, pady=5)  # taruh di jendela, melebar ke samping

        ttk.Label(frame, text="Tanggal").grid(row=0, column=0, padx=5, pady=3)  # label tanggal (baris 0, kolom 0)
        self.e_tanggal = ttk.Entry(frame, width=12)  # kotak isian tanggal
        self.e_tanggal.insert(0, date.today().isoformat())  # isi otomatis dengan tanggal hari ini
        self.e_tanggal.grid(row=0, column=1)  # letakkan di baris 0, kolom 1

        ttk.Label(frame, text="Jenis").grid(row=0, column=2, padx=5)  # label jenis
        self.c_jenis = ttk.Combobox(frame, width=12, state="readonly",  # pilihan dropdown, tidak bisa diketik
                                    values=list(JENIS_VALID))  # isi pilihan: Pemasukan, Pengeluaran
        self.c_jenis.current(1)  # pilihan awal: Pengeluaran (indeks 1)
        self.c_jenis.grid(row=0, column=3)  # letakkan di baris 0, kolom 3

        ttk.Label(frame, text="Kategori").grid(row=0, column=4, padx=5)  # label kategori
        self.e_kategori = ttk.Entry(frame, width=14)  # kotak isian kategori
        self.e_kategori.grid(row=0, column=5)  # letakkan di baris 0, kolom 5

        ttk.Label(frame, text="Keterangan").grid(row=1, column=0, padx=5, pady=3)  # label keterangan
        self.e_keterangan = ttk.Entry(frame, width=30)  # kotak isian keterangan
        self.e_keterangan.grid(row=1, column=1, columnspan=3, sticky="w")  # melebar 3 kolom, rata kiri

        ttk.Label(frame, text="Jumlah (Rp)").grid(row=1, column=4, padx=5)  # label jumlah
        self.e_jumlah = ttk.Entry(frame, width=14)  # kotak isian jumlah
        self.e_jumlah.grid(row=1, column=5)  # letakkan di baris 1, kolom 5

        ttk.Button(frame, text="Tambah", command=self.tambah_data  # tombol; klik menjalankan tambah_data
                   ).grid(row=0, column=6, padx=10)  # letakkan di baris 0, kolom 6
        ttk.Button(frame, text="Hapus Terpilih", command=self.hapus_data  # klik menjalankan hapus_data
                   ).grid(row=1, column=6, padx=10)  # letakkan di baris 1, kolom 6

    def buat_pencarian(self):
        """Membuat kotak pencarian dan pilihan pengurutan."""
        frame = ttk.LabelFrame(self.root, text="Cari & Urutkan")  # kotak berjudul untuk cari & urut
        frame.pack(fill="x", padx=10, pady=5)  # taruh di jendela

        ttk.Label(frame, text="Kata kunci").pack(side="left", padx=5)  # label, disusun dari kiri
        self.e_cari = ttk.Entry(frame, width=25)  # kotak kata kunci pencarian
        self.e_cari.pack(side="left")  # susun di sebelah kiri
        ttk.Button(frame, text="Cari", command=self.refresh_tabel  # klik: tampilkan hasil pencarian
                   ).pack(side="left", padx=5)  # susun di kiri
        ttk.Button(frame, text="Reset", command=self.reset_pencarian  # klik: kosongkan pencarian
                   ).pack(side="left")  # susun di kiri

        ttk.Label(frame, text="Urutkan").pack(side="left", padx=(20, 5))  # label urutkan
        self.c_urut = ttk.Combobox(frame, width=11, state="readonly",  # dropdown pilihan kolom
                                   values=list(KOLOM))  # isi pilihan: semua nama kolom
        self.c_urut.current(0)  # pilihan awal: kolom id
        self.c_urut.pack(side="left")  # susun di kiri
        self.c_arah = ttk.Combobox(frame, width=9, state="readonly",  # dropdown arah urutan
                                   values=["Naik", "Turun"])  # pilihan arah
        self.c_arah.current(0)  # pilihan awal: Naik
        self.c_arah.pack(side="left", padx=5)  # susun di kiri
        ttk.Button(frame, text="Urutkan", command=self.urutkan_dari_combo  # klik: urutkan sesuai pilihan
                   ).pack(side="left")  # susun di kiri

    def buat_tabel(self):
        """Membuat tabel data (Treeview). Klik judul kolom untuk mengurutkan."""
        frame = ttk.Frame(self.root)  # wadah untuk tabel dan scrollbar
        frame.pack(fill="both", expand=True, padx=10, pady=5)  # memenuhi sisa ruang jendela

        self.tabel = ttk.Treeview(frame, columns=KOLOM, show="headings")  # tabel dengan kolom sesuai KOLOM
        for nama in KOLOM:  # atur tiap kolom
            self.tabel.heading(nama, text=nama.capitalize(),  # judul kolom (huruf pertama kapital)
                               command=lambda k=nama: self.urutkan_kolom(k))  # lambda: klik judul mengurutkan kolom itu
            self.tabel.column(nama, width=110, anchor="w")  # lebar kolom 110, teks rata kiri
        self.tabel.column("id", width=40)  # kolom id dibuat sempit
        self.tabel.column("keterangan", width=230)  # kolom keterangan dibuat lebar

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabel.yview)  # scrollbar vertikal
        self.tabel.configure(yscrollcommand=scroll.set)  # hubungkan tabel dengan scrollbar
        self.tabel.pack(side="left", fill="both", expand=True)  # tabel di kiri, memenuhi ruang
        scroll.pack(side="right", fill="y")  # scrollbar di kanan

    def buat_ringkasan(self):
        """Membuat label ringkasan (pemasukan, pengeluaran, saldo)."""
        self.l_ringkasan = ttk.Label(self.root, font=("Arial", 11, "bold"))  # label teks tebal
        self.l_ringkasan.pack(pady=8)  # taruh di bagian bawah jendela

    def simpan_dan_refresh(self):
        """Menyimpan data ke file lalu menggambar ulang tabel.
        (Hasil refactoring: dulu kode ini ditulis berulang di tambah & hapus.)"""
        storage.simpan_data(self.pengelola.daftar)  # simpan semua data ke CSV
        self.refresh_tabel()  # perbarui tampilan tabel

    def tambah_data(self):
        """Mengambil isi form, mengirim ke pengelola, lalu menyimpan ke file.
        Jika input salah, tampilkan pesan error (UI tidak crash)."""
        try:  # coba tambah data
            self.pengelola.tambah(  # kirim isi form ke pengelola
                tanggal=self.e_tanggal.get(),  # get() mengambil teks dari kotak isian
                jenis=self.c_jenis.get(),  # ambil pilihan jenis
                kategori=self.e_kategori.get(),  # ambil kategori
                keterangan=self.e_keterangan.get(),  # ambil keterangan
                jumlah=self.e_jumlah.get(),  # ambil jumlah
            )
        except ValueError as pesan:  # jika validasi memicu error
            messagebox.showerror("Input tidak valid", str(pesan))  # tampilkan kotak pesan merah
            return  # berhenti, data tidak disimpan
        self.e_kategori.delete(0, "end")  # kosongkan kotak kategori
        self.e_keterangan.delete(0, "end")  # kosongkan kotak keterangan
        self.e_jumlah.delete(0, "end")  # kosongkan kotak jumlah
        self.simpan_dan_refresh()  # simpan ke file dan perbarui tabel

    def hapus_data(self):
        """Menghapus baris yang sedang dipilih di tabel."""
        terpilih = self.tabel.selection()  # ambil baris yang dipilih pengguna
        if not terpilih:  # jika belum ada baris dipilih
            messagebox.showinfo("Info", "Pilih dulu baris yang mau dihapus")  # beri tahu pengguna
            return  # berhenti
        id_transaksi = int(self.tabel.item(terpilih[0])["values"][0])  # ambil nilai kolom pertama (id)
        self.pengelola.hapus(id_transaksi)  # hapus transaksi dengan id tersebut
        self.simpan_dan_refresh()  # simpan ke file dan perbarui tabel

    def reset_pencarian(self):
        """Mengosongkan kotak pencarian sehingga semua data tampil lagi."""
        self.e_cari.delete(0, "end")  # kosongkan kotak kata kunci
        self.refresh_tabel()  # tampilkan semua data

    def urutkan_dari_combo(self):
        """Mengurutkan sesuai pilihan kolom dan arah di combobox."""
        self.kolom_urut = self.c_urut.get()  # simpan kolom yang dipilih
        self.menurun = self.c_arah.get() == "Turun"  # True jika arah yang dipilih "Turun"
        self.refresh_tabel()  # tampilkan data dengan urutan baru

    def urutkan_kolom(self, kolom):
        """Klik judul kolom: urutkan, klik lagi untuk membalik arah."""
        if self.kolom_urut == kolom:  # jika kolom yang sama diklik lagi
            self.menurun = not self.menurun  # balik arah (naik <-> turun)
        else:  # jika kolom berbeda
            self.kolom_urut = kolom  # ganti kolom pengurutan
            self.menurun = False  # mulai dari urutan naik
        self.refresh_tabel()  # tampilkan data dengan urutan baru

    def refresh_tabel(self):
        """Mengisi ulang tabel sesuai kata kunci dan urutan saat ini,
        lalu memperbarui ringkasan pemasukan, pengeluaran, dan saldo."""
        for baris in self.tabel.get_children():  # ambil semua baris lama di tabel
            self.tabel.delete(baris)  # hapus satu per satu

        data = self.pengelola.ambil_data(  # minta data yang sudah dicari dan diurutkan
            kata_kunci=self.e_cari.get(),  # kata kunci dari kotak pencarian
            kolom=self.kolom_urut,  # kolom pengurutan saat ini
            menurun=self.menurun,  # arah pengurutan saat ini
        )
        for transaksi in data:  # tiap transaksi hasil
            nilai = transaksi.ke_list()  # ubah objek menjadi list nilai
            nilai[5] = format_rupiah(nilai[5])  # ubah jumlah (indeks 5) ke format Rupiah
            self.tabel.insert("", "end", values=nilai)  # tambahkan sebagai baris baru di akhir tabel

        masuk = self.pengelola.total(JENIS_PEMASUKAN)  # hitung total pemasukan
        keluar = self.pengelola.total(JENIS_PENGELUARAN)  # hitung total pengeluaran
        self.l_ringkasan.config(  # ubah teks label ringkasan
            text=f"Pemasukan: {format_rupiah(masuk)}"  # bagian pemasukan
                 f"   |   Pengeluaran: {format_rupiah(keluar)}"  # bagian pengeluaran
                 f"   |   Saldo: {format_rupiah(self.pengelola.saldo())}")  # bagian saldo


def jalankan():
    """Membuat jendela utama lalu menjalankan aplikasi."""
    root = tk.Tk()  # buat jendela utama Tkinter
    AplikasiDompet(root)  # bangun seluruh tampilan di jendela itu
    root.mainloop()  # jalankan terus sampai jendela ditutup