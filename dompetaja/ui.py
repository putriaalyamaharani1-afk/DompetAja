"""Modul ui: tampilan aplikasi memakai Tkinter."""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from dompetaja import storage
from dompetaja.services import PengelolaTransaksi

KOLOM = ("id", "tanggal", "jenis", "kategori", "keterangan", "jumlah")


def format_rupiah(angka):
    """15000 -> 'Rp 15.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


class AplikasiDompet:
    """Class UI utama: jendela, form, tabel, dan tombol."""

    def __init__(self, root):
        self.root = root
        self.root.title("DompetAja - Catatan Keuangan Mahasiswa")
        self.root.geometry("900x560")

        self.pengelola = PengelolaTransaksi()
        self.pengelola.daftar = storage.muat_data()

        self.kolom_urut = "id"
        self.menurun = False

        self.buat_form()
        self.buat_pencarian()
        self.buat_tabel()
        self.buat_ringkasan()
        self.refresh_tabel()

    # ---------- Membuat komponen UI ----------
    def buat_form(self):
        frame = ttk.LabelFrame(self.root, text="Tambah Transaksi")
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Tanggal").grid(row=0, column=0, padx=5, pady=3)
        self.e_tanggal = ttk.Entry(frame, width=12)
        self.e_tanggal.insert(0, date.today().isoformat())
        self.e_tanggal.grid(row=0, column=1)

        ttk.Label(frame, text="Jenis").grid(row=0, column=2, padx=5)
        self.c_jenis = ttk.Combobox(frame, width=12, state="readonly",
                                    values=["Pemasukan", "Pengeluaran"])
        self.c_jenis.current(1)
        self.c_jenis.grid(row=0, column=3)

        ttk.Label(frame, text="Kategori").grid(row=0, column=4, padx=5)
        self.e_kategori = ttk.Entry(frame, width=14)
        self.e_kategori.grid(row=0, column=5)

        ttk.Label(frame, text="Keterangan").grid(row=1, column=0, padx=5, pady=3)
        self.e_keterangan = ttk.Entry(frame, width=30)
        self.e_keterangan.grid(row=1, column=1, columnspan=3, sticky="w")

        ttk.Label(frame, text="Jumlah (Rp)").grid(row=1, column=4, padx=5)
        self.e_jumlah = ttk.Entry(frame, width=14)
        self.e_jumlah.grid(row=1, column=5)

        ttk.Button(frame, text="Tambah", command=self.tambah_data
                   ).grid(row=0, column=6, padx=10)
        ttk.Button(frame, text="Hapus Terpilih", command=self.hapus_data
                   ).grid(row=1, column=6, padx=10)

    def buat_pencarian(self):
        frame = ttk.LabelFrame(self.root, text="Cari & Urutkan")
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Kata kunci").pack(side="left", padx=5)
        self.e_cari = ttk.Entry(frame, width=25)
        self.e_cari.pack(side="left")
        ttk.Button(frame, text="Cari", command=self.refresh_tabel
                   ).pack(side="left", padx=5)
        ttk.Button(frame, text="Reset", command=self.reset_pencarian
                   ).pack(side="left")

        ttk.Label(frame, text="Urutkan").pack(side="left", padx=(20, 5))
        self.c_urut = ttk.Combobox(frame, width=11, state="readonly",
                                   values=list(KOLOM))
        self.c_urut.current(0)
        self.c_urut.pack(side="left")
        self.c_arah = ttk.Combobox(frame, width=9, state="readonly",
                                   values=["Naik", "Turun"])
        self.c_arah.current(0)
        self.c_arah.pack(side="left", padx=5)
        ttk.Button(frame, text="Urutkan", command=self.urutkan_dari_combo
                   ).pack(side="left")

    def buat_tabel(self):
        """Tabel data. Klik judul kolom untuk mengurutkan."""
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tabel = ttk.Treeview(frame, columns=KOLOM, show="headings")
        for nama in KOLOM:
            # lambda: tiap judul kolom membawa namanya sendiri
            self.tabel.heading(nama, text=nama.capitalize(),
                               command=lambda k=nama: self.urutkan_kolom(k))
            self.tabel.column(nama, width=110, anchor="w")
        self.tabel.column("id", width=40)
        self.tabel.column("keterangan", width=230)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def buat_ringkasan(self):
        self.l_ringkasan = ttk.Label(self.root, font=("Arial", 11, "bold"))
        self.l_ringkasan.pack(pady=8)

    # ---------- Aksi tombol ----------
    def tambah_data(self):
        try:
            self.pengelola.tambah(
                tanggal=self.e_tanggal.get(),
                jenis=self.c_jenis.get(),
                kategori=self.e_kategori.get(),
                keterangan=self.e_keterangan.get(),
                jumlah=self.e_jumlah.get(),
            )
        except ValueError as pesan:
            messagebox.showerror("Input tidak valid", str(pesan))
            return
        storage.simpan_data(self.pengelola.daftar)
        self.e_kategori.delete(0, "end")
        self.e_keterangan.delete(0, "end")
        self.e_jumlah.delete(0, "end")
        self.refresh_tabel()

    def hapus_data(self):
        terpilih = self.tabel.selection()
        if not terpilih:
            messagebox.showinfo("Info", "Pilih dulu baris yang mau dihapus")
            return
        id_transaksi = int(self.tabel.item(terpilih[0])["values"][0])
        self.pengelola.hapus(id_transaksi)
        storage.simpan_data(self.pengelola.daftar)
        self.refresh_tabel()

    def reset_pencarian(self):
        self.e_cari.delete(0, "end")
        self.refresh_tabel()

    def urutkan_dari_combo(self):
        self.kolom_urut = self.c_urut.get()
        self.menurun = self.c_arah.get() == "Turun"
        self.refresh_tabel()

    def urutkan_kolom(self, kolom):
        """Klik judul kolom: urutkan, klik lagi untuk membalik arah."""
        if self.kolom_urut == kolom:
            self.menurun = not self.menurun
        else:
            self.kolom_urut = kolom
            self.menurun = False
        self.refresh_tabel()

    # ---------- Menampilkan data ----------
    def refresh_tabel(self):
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        data = self.pengelola.ambil_data(
            kata_kunci=self.e_cari.get(),
            kolom=self.kolom_urut,
            menurun=self.menurun,
        )
        for transaksi in data:
            nilai = transaksi.ke_list()
            nilai[5] = format_rupiah(nilai[5])
            self.tabel.insert("", "end", values=nilai)

        self.l_ringkasan.config(
            text=f"Pemasukan: {format_rupiah(self.pengelola.total_pemasukan())}"
                 f"   |   Pengeluaran: {format_rupiah(self.pengelola.total_pengeluaran())}"
                 f"   |   Saldo: {format_rupiah(self.pengelola.saldo())}")


def jalankan():
    root = tk.Tk()
    AplikasiDompet(root)
    root.mainloop()