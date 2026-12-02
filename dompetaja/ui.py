"""Modul ui: tampilan aplikasi menggunakan Tkinter."""

import tkinter as tk  # library GUI bawaan Python, disingkat tk
from datetime import date  # untuk mengambil tanggal hari ini
from tkinter import messagebox, ttk  # messagebox = kotak pesan, ttk = komponen bergaya modern

from dompetaja import storage  # modul penyimpanan file
from dompetaja.services import PengelolaTransaksi, format_rupiah  # class pengelola data dan function format Rupiah
from dompetaja.validasi import JENIS_PEMASUKAN, JENIS_PENGELUARAN, JENIS_VALID  # konstanta jenis transaksi

KOLOM = ("id", "tanggal", "jenis", "kategori", "keterangan", "jumlah")  # nama kolom tabel

WARNA_LATAR = "#F4F6FA"  # warna latar jendela (abu-abu muda)
WARNA_UTAMA = "#1F4E79"  # warna utama: tombol, judul kolom, saldo (biru tua)
WARNA_SOROT = "#2E75B6"  # warna tombol saat disorot kursor (biru lebih terang)
WARNA_PEMASUKAN = "#1B8A3E"  # warna teks pemasukan (hijau)
WARNA_PENGELUARAN = "#C62828"  # warna teks pengeluaran (merah)


class AplikasiDompet:  # class utama untuk tampilan
    """Class utama tampilan: membuat jendela, form, tabel, dan tombol."""

    def __init__(self, root):
        """Menyiapkan jendela, memuat data dari file, lalu menampilkan UI."""
        self.root = root  # menyimpan jendela utama
        self.root.title("DompetAja - Catatan Keuangan Mahasiswa")  # judul jendela
        self.root.geometry("900x560")  # ukuran jendela (lebar x tinggi)
        self.atur_gaya()  # mengatur warna dan gaya komponen

        self.pengelola = PengelolaTransaksi()  # objek pengelola data
        self.pengelola.daftar = storage.muat_data()  # mengisi daftar dari file CSV
        storage.buat_file_data()  # membuat file data pertama kali (mode 'x'); file lama tidak ditimpa

        self.kolom_urut = "id"  # kolom pengurutan saat ini
        self.menurun = False  # arah pengurutan, False berarti naik

        self.buat_form()  # membuat form input
        self.buat_pencarian()  # membuat bagian cari dan urutkan
        self.buat_tabel()  # membuat tabel
        self.buat_ringkasan()  # membuat label ringkasan
        self.refresh_tabel()  # mengisi tabel dengan data

    def atur_gaya(self):
        """Mengatur warna latar, tombol, dan judul kolom tabel."""
        gaya = ttk.Style()  # objek pengatur gaya komponen ttk
        gaya.theme_use("clam")  # tema "clam" agar warna komponen bisa diubah
        self.root.configure(bg=WARNA_LATAR)  # warna latar jendela
        gaya.configure("TFrame", background=WARNA_LATAR)  # latar frame
        gaya.configure("TLabel", background=WARNA_LATAR)  # latar label
        gaya.configure("TLabelframe", background=WARNA_LATAR)  # latar kotak berjudul
        gaya.configure("TLabelframe.Label", background=WARNA_LATAR,  # judul kotak
                       foreground=WARNA_UTAMA, font=("Arial", 10, "bold"))  # warna biru dan tebal
        gaya.configure("TButton", background=WARNA_UTAMA,  # tombol biasa berlatar biru
                       foreground="white", padding=4)  # teks putih
        gaya.map("TButton", background=[("active", WARNA_SOROT)])  # warna saat disorot kursor
        gaya.configure("Hapus.TButton", background=WARNA_PENGELUARAN,  # tombol hapus berlatar merah
                       foreground="white", padding=4)  # teks putih
        gaya.map("Hapus.TButton", background=[("active", "#E53935")])  # warna merah terang saat disorot
        gaya.configure("Treeview", rowheight=24)  # tinggi setiap baris tabel
        gaya.configure("Treeview.Heading", background=WARNA_UTAMA,  # judul kolom berlatar biru
                       foreground="white", font=("Arial", 10, "bold"))  # teks putih dan tebal
        gaya.map("Treeview.Heading", background=[("active", WARNA_SOROT)])  # warna saat disorot kursor

    def buat_form(self):
        """Membuat form input transaksi baru beserta tombol Tambah dan Hapus."""
        frame = ttk.LabelFrame(self.root, text="Tambah Transaksi")  # kotak berjudul untuk form
        frame.pack(fill="x", padx=10, pady=5)  # menempatkan di jendela, melebar ke samping

        ttk.Label(frame, text="Tanggal").grid(row=0, column=0, padx=5, pady=3)  # label tanggal (baris 0, kolom 0)
        self.e_tanggal = ttk.Entry(frame, width=12)  # kotak isian tanggal
        self.e_tanggal.insert(0, date.today().isoformat())  # diisi otomatis dengan tanggal hari ini
        self.e_tanggal.grid(row=0, column=1)  # baris 0, kolom 1

        ttk.Label(frame, text="Jenis").grid(row=0, column=2, padx=5)  # label jenis
        self.c_jenis = ttk.Combobox(frame, width=12, state="readonly",  # dropdown yang tidak bisa diketik
                                    values=list(JENIS_VALID))  # pilihan: Pemasukan dan Pengeluaran
        self.c_jenis.current(1)  # pilihan awal Pengeluaran (indeks 1)
        self.c_jenis.grid(row=0, column=3)  # baris 0, kolom 3

        ttk.Label(frame, text="Kategori").grid(row=0, column=4, padx=5)  # label kategori
        self.e_kategori = ttk.Entry(frame, width=14)  # kotak isian kategori
        self.e_kategori.grid(row=0, column=5)  # baris 0, kolom 5

        ttk.Label(frame, text="Keterangan").grid(row=1, column=0, padx=5, pady=3)  # label keterangan
        self.e_keterangan = ttk.Entry(frame, width=30)  # kotak isian keterangan
        self.e_keterangan.grid(row=1, column=1, columnspan=3, sticky="w")  # melebar 3 kolom, rata kiri

        ttk.Label(frame, text="Jumlah (Rp)").grid(row=1, column=4, padx=5)  # label jumlah
        self.e_jumlah = ttk.Entry(frame, width=14)  # kotak isian jumlah
        self.e_jumlah.grid(row=1, column=5)  # baris 1, kolom 5

        ttk.Button(frame, text="Tambah", command=self.tambah_data  # tombol; saat diklik menjalankan tambah_data
                   ).grid(row=0, column=6, padx=10)  # baris 0, kolom 6
        ttk.Button(frame, text="Hapus Terpilih", command=self.hapus_data,  # saat diklik menjalankan hapus_data
                   style="Hapus.TButton").grid(row=1, column=6, padx=10)  # gaya tombol merah, baris 1, kolom 6

    def buat_pencarian(self):
        """Membuat kotak pencarian dan pilihan pengurutan."""
        frame = ttk.LabelFrame(self.root, text="Cari & Urutkan")  # kotak berjudul untuk cari dan urutkan
        frame.pack(fill="x", padx=10, pady=5)  # menempatkan di jendela

        ttk.Label(frame, text="Kata kunci").pack(side="left", padx=5)  # label kata kunci, disusun dari kiri
        self.e_cari = ttk.Entry(frame, width=25)  # kotak kata kunci pencarian
        self.e_cari.pack(side="left")  # disusun di sebelah kiri
        ttk.Button(frame, text="Cari", command=self.refresh_tabel  # saat diklik, tabel menampilkan hasil pencarian
                   ).pack(side="left", padx=5)  # disusun di kiri
        ttk.Button(frame, text="Reset", command=self.reset_pencarian  # saat diklik, pencarian dikosongkan
                   ).pack(side="left")  # disusun di kiri

        ttk.Label(frame, text="Urutkan").pack(side="left", padx=(20, 5))  # label urutkan
        self.c_urut = ttk.Combobox(frame, width=11, state="readonly",  # dropdown pilihan kolom
                                   values=list(KOLOM))  # pilihan: semua nama kolom
        self.c_urut.current(0)  # pilihan awal kolom id
        self.c_urut.pack(side="left")  # disusun di kiri
        self.c_arah = ttk.Combobox(frame, width=9, state="readonly",  # dropdown arah urutan
                                   values=["Naik", "Turun"])  # pilihan arah
        self.c_arah.current(0)  # pilihan awal Naik
        self.c_arah.pack(side="left", padx=5)  # disusun di kiri
        ttk.Button(frame, text="Urutkan", command=self.urutkan_dari_combo  # saat diklik, data diurutkan sesuai pilihan
                   ).pack(side="left")  # disusun di kiri

    def buat_tabel(self):
        """Membuat tabel data (Treeview). Klik judul kolom untuk mengurutkan."""
        frame = ttk.Frame(self.root)  # wadah untuk tabel dan scrollbar
        frame.pack(fill="both", expand=True, padx=10, pady=5)  # memenuhi sisa ruang jendela

        self.tabel = ttk.Treeview(frame, columns=KOLOM, show="headings")  # tabel dengan kolom sesuai KOLOM
        for nama in KOLOM:  # mengatur setiap kolom
            self.tabel.heading(nama, text=nama.capitalize(),  # judul kolom (huruf pertama kapital)
                               command=lambda k=nama: self.urutkan_kolom(k))  # lambda: klik judul mengurutkan kolom tersebut
            self.tabel.column(nama, width=110, anchor="w")  # lebar kolom 110, teks rata kiri
        self.tabel.column("id", width=40)  # kolom id dibuat sempit
        self.tabel.column("keterangan", width=230)  # kolom keterangan dibuat lebar

        self.tabel.tag_configure("pemasukan", foreground=WARNA_PEMASUKAN)  # baris pemasukan berwarna hijau
        self.tabel.tag_configure("pengeluaran", foreground=WARNA_PENGELUARAN)  # baris pengeluaran berwarna merah

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabel.yview)  # scrollbar vertikal
        self.tabel.configure(yscrollcommand=scroll.set)  # menghubungkan tabel dengan scrollbar
        self.tabel.pack(side="left", fill="both", expand=True)  # tabel di kiri, memenuhi ruang
        scroll.pack(side="right", fill="y")  # scrollbar di kanan

    def buat_ringkasan(self):
        """Membuat tiga label ringkasan (pemasukan, pengeluaran, saldo) berwarna."""
        frame = ttk.Frame(self.root)  # wadah untuk tiga label
        frame.pack(pady=8)  # ditempatkan di bagian bawah jendela
        huruf = ("Arial", 11, "bold")  # jenis huruf ringkasan
        self.l_masuk = ttk.Label(frame, font=huruf, foreground=WARNA_PEMASUKAN)  # label pemasukan (hijau)
        self.l_masuk.pack(side="left", padx=15)  # disusun dari kiri
        self.l_keluar = ttk.Label(frame, font=huruf, foreground=WARNA_PENGELUARAN)  # label pengeluaran (merah)
        self.l_keluar.pack(side="left", padx=15)  # disusun di sebelah kanannya
        self.l_saldo = ttk.Label(frame, font=huruf, foreground=WARNA_UTAMA)  # label saldo (biru)
        self.l_saldo.pack(side="left", padx=15)  # disusun paling kanan
        ttk.Button(frame, text="Buat Laporan", command=self.buat_laporan  # saat diklik menjalankan buat_laporan
                   ).pack(side="left", padx=15)  # disusun di sebelah kanan saldo

    def kosongkan_form(self):
        """Mengosongkan kotak kategori, keterangan, dan jumlah setelah data ditambahkan.
        (Hasil refactoring: dipisahkan dari tambah_data agar function lebih pendek.)"""
        self.e_kategori.delete(0, "end")  # mengosongkan kotak kategori
        self.e_keterangan.delete(0, "end")  # mengosongkan kotak keterangan
        self.e_jumlah.delete(0, "end")  # mengosongkan kotak jumlah

    def buat_laporan(self):
        """Menyusun laporan, menulisnya ke file (mode 'w'), lalu menampilkannya di layar."""
        teks = self.pengelola.buat_laporan()  # menyusun teks laporan
        storage.tulis_laporan(teks)  # menulis laporan ke file laporan_keuangan.txt
        messagebox.showinfo("Laporan Keuangan", teks)  # menampilkan isi laporan di layar

    def tambah_data(self):
        """Mengambil isi form, mengirimnya ke pengelola, lalu menyimpan ke file.
        Jika input salah, ditampilkan pesan error (aplikasi tidak crash)."""
        try:  # mencoba menambah data
            transaksi = self.pengelola.tambah(  # mengirim isi form ke pengelola
                tanggal=self.e_tanggal.get(),  # get() mengambil teks dari kotak isian
                jenis=self.c_jenis.get(),  # mengambil pilihan jenis
                kategori=self.e_kategori.get(),  # mengambil kategori
                keterangan=self.e_keterangan.get(),  # mengambil keterangan
                jumlah=self.e_jumlah.get(),  # mengambil jumlah
            )
        except ValueError as pesan:  # jika validasi memicu error
            messagebox.showerror("Input tidak valid", str(pesan))  # menampilkan kotak pesan error
            return  # berhenti, data tidak disimpan
        storage.tambah_baris(transaksi)  # menambahkan satu baris di akhir file CSV (mode 'a')
        self.kosongkan_form()  # mengosongkan isian form
        self.refresh_tabel()  # memperbarui tampilan tabel

    def hapus_data(self):
        """Menghapus baris yang sedang dipilih pada tabel."""
        terpilih = self.tabel.selection()  # mengambil baris yang dipilih
        if not terpilih:  # jika belum ada baris yang dipilih
            messagebox.showinfo("Info", "Pilih dulu baris yang mau dihapus")  # menampilkan pemberitahuan
            return  # berhenti
        id_transaksi = int(self.tabel.item(terpilih[0])["values"][0])  # mengambil nilai kolom pertama (id)
        self.pengelola.hapus(id_transaksi)  # menghapus transaksi dengan id tersebut
        storage.simpan_data(self.pengelola.daftar)  # menulis ulang file CSV tanpa data yang dihapus (mode 'w')
        self.refresh_tabel()  # memperbarui tampilan tabel

    def reset_pencarian(self):
        """Mengosongkan kotak pencarian agar semua data tampil kembali."""
        self.e_cari.delete(0, "end")  # mengosongkan kotak kata kunci
        self.refresh_tabel()  # menampilkan semua data

    def urutkan_dari_combo(self):
        """Mengurutkan data sesuai kolom dan arah yang dipilih pada dropdown."""
        self.kolom_urut = self.c_urut.get()  # menyimpan kolom yang dipilih
        self.menurun = self.c_arah.get() == "Turun"  # True jika arah yang dipilih "Turun"
        self.refresh_tabel()  # menampilkan data dengan urutan baru

    def urutkan_kolom(self, kolom):
        """Klik judul kolom untuk mengurutkan, klik lagi untuk membalik arah."""
        if self.kolom_urut == kolom:  # jika kolom yang sama diklik lagi
            self.menurun = not self.menurun  # membalik arah (naik <-> turun)
        else:  # jika kolom berbeda
            self.kolom_urut = kolom  # mengganti kolom pengurutan
            self.menurun = False  # dimulai dari urutan naik
        self.refresh_tabel()  # menampilkan data dengan urutan baru

    def refresh_tabel(self):
        """Mengisi ulang tabel sesuai kata kunci dan urutan saat ini,
        lalu memperbarui ringkasan pemasukan, pengeluaran, dan saldo."""
        for baris in self.tabel.get_children():  # mengambil semua baris lama pada tabel
            self.tabel.delete(baris)  # menghapus baris satu per satu

        data = self.pengelola.ambil_data(  # meminta data yang sudah dicari dan diurutkan
            kata_kunci=self.e_cari.get(),  # kata kunci dari kotak pencarian
            kolom=self.kolom_urut,  # kolom pengurutan saat ini
            menurun=self.menurun,  # arah pengurutan saat ini
        )
        for transaksi in data:  # setiap transaksi hasil
            nilai = transaksi.ke_list()  # mengubah objek menjadi list nilai
            nilai[5] = format_rupiah(nilai[5])  # mengubah jumlah (indeks 5) ke format Rupiah
            warna = "pemasukan" if transaksi.jenis == JENIS_PEMASUKAN else "pengeluaran"  # memilih tag warna baris
            self.tabel.insert("", "end", values=nilai, tags=(warna,))  # menambahkan baris baru dengan warnanya

        masuk = self.pengelola.total(JENIS_PEMASUKAN)  # menghitung total pemasukan
        keluar = self.pengelola.total(JENIS_PENGELUARAN)  # menghitung total pengeluaran
        self.l_masuk.config(text=f"Pemasukan: {format_rupiah(masuk)}")  # teks pemasukan
        self.l_keluar.config(text=f"Pengeluaran: {format_rupiah(keluar)}")  # teks pengeluaran
        self.l_saldo.config(text=f"Saldo: {format_rupiah(self.pengelola.saldo())}")  # teks saldo


def jalankan():
    """Membuat jendela utama lalu menjalankan aplikasi."""
    root = tk.Tk()  # membuat jendela utama Tkinter
    AplikasiDompet(root)  # membangun seluruh tampilan pada jendela
    root.mainloop()  # menjalankan jendela sampai ditutup