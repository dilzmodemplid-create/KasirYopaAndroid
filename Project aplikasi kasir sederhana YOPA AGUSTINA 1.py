import csv
import json
import os
import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

# ---------- Pengaturan ----------
NAMA_TOKO = "MINI MARKET YOPA AGUSTINA"
ALAMAT_TOKO = "Jalan Meranti Sepakat 9, Kelurahan Sawah Lebar, Kecamatan Ratu Agung"

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_PRODUK = os.path.join(FOLDER, "produk.json")
FILE_RIWAYAT = os.path.join(FOLDER, "riwayat_transaksi.csv")

# ---------- Warna & font ----------
BG = "#1e1e2e"
PANEL = "#2a2a3d"
TEKS = "#e6e6f0"
REDUP = "#8b90a8"
AKSEN = "#7c5cff"
AKSEN_H = "#9578ff"
HIJAU = "#4cc38a"
HIJAU_H = "#66d6a0"
MERAH = "#e05c6f"
MERAH_H = "#ef7487"
ABU = "#3a3a52"
ABU_H = "#4a4a66"

F_JUDUL = ("Segoe UI", 18, "bold")
F_NORMAL = ("Segoe UI", 11)
F_KECIL = ("Segoe UI", 9)
F_TOTAL = ("Segoe UI", 24, "bold")

PRODUK_AWAL = [
    {"kode": "YOPA01", "nama": "Beras Premium Yopa", "harga": 77000, "stok": 700},
    {"kode": "YOPA02", "nama": "Minyak Goreng 1 L Rose Brand", "harga": 23000, "stok": 300},
    {"kode": "YOPA03", "nama": "Gula Pasir 1 kg", "harga": 24000, "stok": 250},
    {"kode": "YOPA04", "nama": "Telur 1 kg Premium", "harga": 69000, "stok": 150},
    {"kode": "YOPA05", "nama": "Mie Indomie isi 2", "harga": 5500, "stok": 1000},
    {"kode": "YOPA06", "nama": "Kopi Torabika Premium", "harga": 20000, "stok": 800},
    {"kode": "YOPA07", "nama": "Air Mineral 600 ml", "harga": 5000, "stok": 600},
    {"kode": "YOPA08", "nama": "Sabun Mandi LiveBoy", "harga": 5500, "stok": 400},
    {"kode": "YOPA09", "nama": "Rokok Malboro Isi 20 Batang","harga":39000, "stok":200},
    {"kode": "YOPA10", "nama": "Power F","harga":1500, "stok": 2000},
    {"kode": "YOPA11", "nama": "Tepung Terigu 1 kg", "harga":23000, "stok":789},
    {"kode": "YOPA12", "nama": "Sarden Dencis", "harga":13000, "stok":763},
    {"kode": "YOPA13", "nama": "Bubuk Sachet Merica", "harga":500,"stok":3000},
    {"kode": "YOPA14", "nama": "Garam Premium","harga":5000, "stok":170},
    {"kode": "YOPA15", "nama": "Isi Ulang Tabung Gas Lpg","harga":27000, "stok":100},
    {"kode": "YOPA16", "nama": "Pepsodent","harga":7000,"stok":77},
]


def rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def ke_angka(teks):
    """Ambil hanya digit dari teks, kembalikan int (0 jika kosong)."""
    digit = re.sub(r"\D", "", teks)
    return int(digit) if digit else 0


class KasirApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Kasir - {NAMA_TOKO}")
        self.root.geometry("1100x680")
        self.root.minsize(980, 600)
        self.root.configure(bg=BG)

        self.produk = []      # list of dict
        self.keranjang = {}   # kode -> jumlah

        self.atur_style()
        self.muat_produk()
        self.buat_tampilan()
        self.refresh_produk()
        self.refresh_keranjang()

    # ============ STYLE ============
    def atur_style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                    foreground=TEKS, rowheight=30, borderwidth=0,
                    font=F_NORMAL)
        s.configure("Treeview.Heading", background=ABU, foreground=TEKS,
                    font=("Segoe UI", 10, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", AKSEN)],
              foreground=[("selected", "white")])
        s.map("Treeview.Heading", background=[("active", ABU_H)])
        s.configure("Vertical.TScrollbar", background=ABU, troughcolor=PANEL,
                    bordercolor=PANEL, arrowcolor=TEKS)

    def tombol(self, parent, teks, perintah, warna=AKSEN, hover=AKSEN_H, **kw):
        b = tk.Button(parent, text=teks, command=perintah, font=F_NORMAL,
                      bg=warna, fg="white", activebackground=hover,
                      activeforeground="white", relief="flat", borderwidth=0,
                      cursor="hand2", padx=12, pady=7, **kw)
        b.bind("<Enter>", lambda e: b.config(bg=hover))
        b.bind("<Leave>", lambda e: b.config(bg=warna))
        return b

    def entry(self, parent, **kw):
        return tk.Entry(parent, font=F_NORMAL, bg=PANEL, fg=TEKS,
                        insertbackground=TEKS, relief="flat",
                        highlightthickness=2, highlightbackground=PANEL,
                        highlightcolor=AKSEN, **kw)

    # ============ TAMPILAN ============
    def buat_tampilan(self):
        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=20, pady=(15, 5))
        tk.Label(header, text=f"🛒 {NAMA_TOKO}", font=F_JUDUL,
                 bg=BG, fg=TEKS).pack(side="left")
        self.label_jam = tk.Label(header, font=F_KECIL, bg=BG, fg=REDUP)
        self.label_jam.pack(side="right")
        self.update_jam()

        # Area utama: kiri (produk) & kanan (keranjang)
        utama = tk.Frame(self.root, bg=BG)
        utama.pack(fill="both", expand=True, padx=20, pady=10)
        utama.columnconfigure(0, weight=5)
        utama.columnconfigure(1, weight=5)
        utama.rowconfigure(0, weight=1)

        self.buat_panel_produk(utama)
        self.buat_panel_keranjang(utama)

    def buat_panel_produk(self, parent):
        kiri = tk.Frame(parent, bg=BG)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        kiri.rowconfigure(1, weight=1)
        kiri.columnconfigure(0, weight=1)

        # Pencarian
        cari = tk.Frame(kiri, bg=BG)
        cari.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        tk.Label(cari, text="🔍", bg=BG, fg=REDUP, font=F_NORMAL).pack(side="left")
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *a: self.refresh_produk())
        self.entry(cari, textvariable=self.var_cari).pack(
            side="left", fill="x", expand=True, ipady=6, padx=8)

        # Tabel produk
        frame = tk.Frame(kiri, bg=PANEL)
        frame.grid(row=1, column=0, sticky="nsew")
        kolom = ("kode", "nama", "harga", "stok")
        self.tree_produk = ttk.Treeview(frame, columns=kolom, show="headings",
                                        selectmode="browse")
        for k, judul, lebar, anchor in [
            ("kode", "Kode", 70, "w"), ("nama", "Nama Produk", 200, "w"),
            ("harga", "Harga", 100, "e"), ("stok", "Stok", 60, "center")]:
            self.tree_produk.heading(k, text=judul)
            self.tree_produk.column(k, width=lebar, anchor=anchor)
        sb = ttk.Scrollbar(frame, orient="vertical",
                           command=self.tree_produk.yview)
        self.tree_produk.configure(yscrollcommand=sb.set)
        self.tree_produk.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree_produk.bind("<Double-Button-1>",
                              lambda e: self.tambah_ke_keranjang())
        self.tree_produk.tag_configure("habis", foreground=MERAH)

        # Tombol
        aksi = tk.Frame(kiri, bg=BG)
        aksi.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.tombol(aksi, "＋ Tambah ke Keranjang", self.tambah_ke_keranjang,
                    HIJAU, HIJAU_H).pack(side="left")
        self.tombol(aksi, "⚙ Kelola Produk", self.dialog_produk,
                    ABU, ABU_H).pack(side="right")

    def buat_panel_keranjang(self, parent):
        kanan = tk.Frame(parent, bg=BG)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        kanan.rowconfigure(1, weight=1)
        kanan.columnconfigure(0, weight=1)

        tk.Label(kanan, text="Keranjang Belanja", font=("Segoe UI", 13, "bold"),
                 bg=BG, fg=TEKS).grid(row=0, column=0, sticky="w", pady=(0, 8))

        # Tabel keranjang
        frame = tk.Frame(kanan, bg=PANEL)
        frame.grid(row=1, column=0, sticky="nsew")
        kolom = ("nama", "qty", "harga", "subtotal")
        self.tree_keranjang = ttk.Treeview(frame, columns=kolom,
                                           show="headings", selectmode="browse")
        for k, judul, lebar, anchor in [
            ("nama", "Produk", 170, "w"), ("qty", "Qty", 50, "center"),
            ("harga", "Harga", 90, "e"), ("subtotal", "Subtotal", 100, "e")]:
            self.tree_keranjang.heading(k, text=judul)
            self.tree_keranjang.column(k, width=lebar, anchor=anchor)
        sb = ttk.Scrollbar(frame, orient="vertical",
                           command=self.tree_keranjang.yview)
        self.tree_keranjang.configure(yscrollcommand=sb.set)
        self.tree_keranjang.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Tombol ubah jumlah
        qty = tk.Frame(kanan, bg=BG)
        qty.grid(row=2, column=0, sticky="ew", pady=8)
        self.tombol(qty, "＋", lambda: self.ubah_qty(1), ABU, ABU_H).pack(side="left")
        self.tombol(qty, "－", lambda: self.ubah_qty(-1), ABU, ABU_H).pack(
            side="left", padx=6)
        self.tombol(qty, "🗑 Hapus Item", self.hapus_item, MERAH, MERAH_H).pack(
            side="left")
        self.tombol(qty, "Kosongkan", self.kosongkan, ABU, ABU_H).pack(side="right")

        # Panel pembayaran
        bayar = tk.Frame(kanan, bg=PANEL)
        bayar.grid(row=3, column=0, sticky="ew")
        bayar.columnconfigure(1, weight=1)

        def baris(r, teks):
            tk.Label(bayar, text=teks, font=F_NORMAL, bg=PANEL, fg=REDUP).grid(
                row=r, column=0, sticky="w", padx=15, pady=4)

        baris(0, "Subtotal")
        self.lbl_subtotal = tk.Label(bayar, font=F_NORMAL, bg=PANEL, fg=TEKS)
        self.lbl_subtotal.grid(row=0, column=1, sticky="e", padx=15)

        baris(1, "Diskon (%)")
        self.var_diskon = tk.StringVar(value="0")
        self.var_diskon.trace_add("write", lambda *a: self.hitung())
        self.entry_diskon = self.entry(bayar, textvariable=self.var_diskon,
                                       width=6, justify="right")
        self.entry_diskon.grid(row=1, column=1, sticky="e", padx=15, ipady=3)

        tk.Label(bayar, text="TOTAL", font=("Segoe UI", 11, "bold"),
                 bg=PANEL, fg=TEKS).grid(row=2, column=0, sticky="w", padx=15)
        self.lbl_total = tk.Label(bayar, font=F_TOTAL, bg=PANEL, fg=HIJAU)
        self.lbl_total.grid(row=2, column=1, sticky="e", padx=15, pady=4)

        baris(3, "Uang Bayar")
        self.var_bayar = tk.StringVar()
        self.var_bayar.trace_add("write", lambda *a: self.hitung())
        self.entry_bayar = self.entry(bayar, textvariable=self.var_bayar,
                                      width=16, justify="right")
        self.entry_bayar.grid(row=3, column=1, sticky="e", padx=15, ipady=3)
        self.entry_bayar.bind("<Return>", lambda e: self.bayar())

        baris(4, "Kembalian")
        self.lbl_kembali = tk.Label(bayar, font=("Segoe UI", 13, "bold"),
                                    bg=PANEL, fg=TEKS)
        self.lbl_kembali.grid(row=4, column=1, sticky="e", padx=15, pady=(4, 8))

        self.tombol(bayar, "💳  BAYAR & CETAK STRUK", self.bayar,
                    AKSEN, AKSEN_H).grid(row=5, column=0, columnspan=2,
                                         sticky="ew", padx=15, pady=(0, 15))

    def update_jam(self):
        self.label_jam.config(
            text=datetime.now().strftime("%A, %d %B %Y  •  %H:%M:%S"))
        self.root.after(1000, self.update_jam)

    # ============ DATA PRODUK ============
    def muat_produk(self):
        if os.path.exists(FILE_PRODUK):
            try:
                with open(FILE_PRODUK, "r", encoding="utf-8") as f:
                    self.produk = json.load(f)
                return
            except (OSError, json.JSONDecodeError):
                pass
        self.produk = [dict(p) for p in PRODUK_AWAL]
        self.simpan_produk()

    def simpan_produk(self):
        try:
            with open(FILE_PRODUK, "w", encoding="utf-8") as f:
                json.dump(self.produk, f, ensure_ascii=False, indent=2)
        except OSError as err:
            messagebox.showerror("Gagal menyimpan", str(err))

    def cari_produk(self, kode):
        return next((p for p in self.produk if p["kode"] == kode), None)

    def refresh_produk(self):
        kata = self.var_cari.get().strip().lower() if hasattr(self, "var_cari") else ""
        self.tree_produk.delete(*self.tree_produk.get_children())
        for p in self.produk:
            if kata and kata not in p["nama"].lower() and kata not in p["kode"].lower():
                continue
            tag = ("habis",) if p["stok"] <= 0 else ()
            self.tree_produk.insert(
                "", "end", iid=p["kode"], tags=tag,
                values=(p["kode"], p["nama"], rupiah(p["harga"]), p["stok"]))

    # ============ KERANJANG ============
    def tambah_ke_keranjang(self):
        sel = self.tree_produk.selection()
        if not sel:
            messagebox.showinfo("Info", "Pilih produk terlebih dahulu.")
            return
        p = self.cari_produk(sel[0])
        jumlah = self.keranjang.get(p["kode"], 0)
        if jumlah + 1 > p["stok"]:
            messagebox.showwarning("Stok tidak cukup",
                                   f"Stok {p['nama']} tersisa {p['stok']}.")
            return
        self.keranjang[p["kode"]] = jumlah + 1
        self.refresh_keranjang()

    def item_terpilih(self):
        sel = self.tree_keranjang.selection()
        if not sel:
            messagebox.showinfo("Info", "Pilih item di keranjang dulu.")
            return None
        return sel[0]

    def ubah_qty(self, delta):
        kode = self.item_terpilih()
        if not kode:
            return
        p = self.cari_produk(kode)
        baru = self.keranjang[kode] + delta
        if baru > p["stok"]:
            messagebox.showwarning("Stok tidak cukup",
                                   f"Stok {p['nama']} tersisa {p['stok']}.")
            return
        if baru <= 0:
            del self.keranjang[kode]
        else:
            self.keranjang[kode] = baru
        self.refresh_keranjang()
        if kode in self.keranjang:
            self.tree_keranjang.selection_set(kode)

    def hapus_item(self):
        kode = self.item_terpilih()
        if kode:
            del self.keranjang[kode]
            self.refresh_keranjang()

    def kosongkan(self):
        if self.keranjang and messagebox.askyesno(
                "Konfirmasi", "Kosongkan seluruh keranjang?"):
            self.reset_transaksi()

    def refresh_keranjang(self):
        self.tree_keranjang.delete(*self.tree_keranjang.get_children())
        for kode, qty in self.keranjang.items():
            p = self.cari_produk(kode)
            self.tree_keranjang.insert(
                "", "end", iid=kode,
                values=(p["nama"], qty, rupiah(p["harga"]),
                        rupiah(p["harga"] * qty)))
        self.hitung()

    # ============ PERHITUNGAN ============
    def subtotal(self):
        return sum(self.cari_produk(k)["harga"] * q
                   for k, q in self.keranjang.items())

    def diskon_persen(self):
        return min(ke_angka(self.var_diskon.get()), 100)

    def total(self):
        sub = self.subtotal()
        return sub - sub * self.diskon_persen() // 100

    def hitung(self):
        self.lbl_subtotal.config(text=rupiah(self.subtotal()))
        total = self.total()
        self.lbl_total.config(text=rupiah(total))
        bayar = ke_angka(self.var_bayar.get())
        if bayar == 0:
            self.lbl_kembali.config(text="-", fg=TEKS)
        elif bayar >= total:
            self.lbl_kembali.config(text=rupiah(bayar - total), fg=HIJAU)
        else:
            self.lbl_kembali.config(
                text=f"Kurang {rupiah(total - bayar)}", fg=MERAH)

    # ============ PEMBAYARAN ============
    def bayar(self):
        if not self.keranjang:
            messagebox.showwarning("Keranjang kosong",
                                   "Tambahkan produk ke keranjang dulu.")
            return
        total = self.total()
        uang = ke_angka(self.var_bayar.get())
        if uang < total:
            messagebox.showerror("Uang kurang",
                                 "Uang bayar kurang dari total belanja.")
            self.entry_bayar.focus()
            return

        waktu = datetime.now()
        no = self.nomor_transaksi()
        sub = self.subtotal()
        diskon = self.diskon_persen()
        item = [(self.cari_produk(k), q) for k, q in self.keranjang.items()]

        # Kurangi stok
        for p, q in item:
            p["stok"] -= q
        self.simpan_produk()

        # Simpan riwayat
        self.simpan_riwayat(no, waktu, item, sub, diskon, total, uang)

        # Tampilkan struk
        self.tampilkan_struk(no, waktu, item, sub, diskon, total, uang)

        self.reset_transaksi()
        self.refresh_produk()

    def reset_transaksi(self):
        self.keranjang.clear()
        self.var_bayar.set("")
        self.var_diskon.set("0")
        self.refresh_keranjang()

    # ============ RIWAYAT & STRUK ============
    def nomor_transaksi(self):
        if not os.path.exists(FILE_RIWAYAT):
            return 1
        with open(FILE_RIWAYAT, "r", encoding="utf-8") as f:
            return max(sum(1 for _ in f) - 1, 0) + 1  # kurangi baris header

    def simpan_riwayat(self, no, waktu, item, sub, diskon, total, uang):
        baru = not os.path.exists(FILE_RIWAYAT)
        ringkas = "; ".join(f"{p['nama']} x{q}" for p, q in item)
        try:
            with open(FILE_RIWAYAT, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if baru:
                    w.writerow(["No", "Waktu", "Item", "Subtotal",
                                "Diskon(%)", "Total", "Bayar", "Kembalian"])
                w.writerow([no, waktu.strftime("%Y-%m-%d %H:%M:%S"), ringkas,
                            sub, diskon, total, uang, uang - total])
        except OSError as err:
            messagebox.showerror("Gagal menyimpan riwayat", str(err))

    def tampilkan_struk(self, no, waktu, item, sub, diskon, total, uang):
        lebar = 38
        garis = "-" * lebar
        baris = [NAMA_TOKO.center(lebar), ALAMAT_TOKO.center(lebar), garis,
                 f"No   : {no:05d}",
                 f"Waktu: {waktu.strftime('%d/%m/%Y %H:%M:%S')}", garis]
        for p, q in item:
            baris.append(p["nama"])
            kiri = f"  {q} x {rupiah(p['harga'])}"
            kanan = rupiah(p["harga"] * q)
            baris.append(kiri + kanan.rjust(lebar - len(kiri)))
        baris.append(garis)

        def kv(k, v):
            return k + v.rjust(lebar - len(k))

        baris.append(kv("Subtotal", rupiah(sub)))
        if diskon:
            baris.append(kv(f"Diskon {diskon}%", "-" + rupiah(sub - total)))
        baris.append(kv("TOTAL", rupiah(total)))
        baris.append(kv("Bayar", rupiah(uang)))
        baris.append(kv("Kembali", rupiah(uang - total)))
        baris += [garis, "Terima kasih Sudah Berbelanja Di MINI MARKET YOPA AGUSTINA!!".center(lebar)]
        isi = "\n".join(baris)

        win = tk.Toplevel(self.root)
        win.title("Struk Belanja")
        win.configure(bg=BG)
        win.resizable(False, False)
        txt = tk.Text(win, width=lebar + 2, height=len(baris) + 2,
                      font=("Courier New", 10), bg="#fdfdf5", fg="#222",
                      relief="flat", padx=10, pady=10)
        txt.insert("1.0", isi)
        txt.config(state="disabled")
        txt.pack(padx=15, pady=(15, 8))

        def salin():
            self.root.clipboard_clear()
            self.root.clipboard_append(isi)
            messagebox.showinfo("Disalin", "Struk disalin ke clipboard.",
                                parent=win)

        btn = tk.Frame(win, bg=BG)
        btn.pack(pady=(0, 15))
        self.tombol(btn, "Salin", salin, ABU, ABU_H).pack(side="left", padx=5)
        self.tombol(btn, "Tutup", win.destroy, AKSEN, AKSEN_H).pack(
            side="left", padx=5)
        win.transient(self.root)
        win.grab_set()

    # ============ KELOLA PRODUK ============
    def dialog_produk(self):
        win = tk.Toplevel(self.root)
        win.title("Kelola Produk")
        win.configure(bg=BG)
        win.geometry("360x420")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Tambah / Ubah Produk", font=("Segoe UI", 14, "bold"),
                 bg=BG, fg=TEKS).pack(pady=(15, 5))
        tk.Label(win, text="Jika kode sudah ada, data produk akan diperbarui.",
                 font=F_KECIL, bg=BG, fg=REDUP).pack()

        form = tk.Frame(win, bg=BG)
        form.pack(fill="x", padx=25, pady=10)
        entri = {}
        for label in ["Kode", "Nama", "Harga", "Stok"]:
            tk.Label(form, text=label, font=F_NORMAL, bg=BG, fg=REDUP).pack(
                anchor="w", pady=(8, 2))
            e = self.entry(form)
            e.pack(fill="x", ipady=5)
            entri[label] = e

        # Isi form otomatis jika produk dipilih di tabel utama
        sel = self.tree_produk.selection()
        if sel:
            p = self.cari_produk(sel[0])
            entri["Kode"].insert(0, p["kode"])
            entri["Nama"].insert(0, p["nama"])
            entri["Harga"].insert(0, str(p["harga"]))
            entri["Stok"].insert(0, str(p["stok"]))

        def simpan():
            kode = entri["Kode"].get().strip().upper()
            nama = entri["Nama"].get().strip()
            harga = ke_angka(entri["Harga"].get())
            stok = ke_angka(entri["Stok"].get())
            if not kode or not nama or harga <= 0:
                messagebox.showwarning(
                    "Data belum lengkap",
                    "Kode, nama, dan harga (lebih dari 0) wajib diisi.",
                    parent=win)
                return
            p = self.cari_produk(kode)
            if p:
                p.update(nama=nama, harga=harga, stok=stok)
            else:
                self.produk.append(
                    {"kode": kode, "nama": nama, "harga": harga, "stok": stok})
            self.simpan_produk()
            self.refresh_produk()
            self.refresh_keranjang()
            win.destroy()

        def hapus():
            kode = entri["Kode"].get().strip().upper()
            p = self.cari_produk(kode)
            if not p:
                messagebox.showinfo("Info", "Kode produk tidak ditemukan.",
                                    parent=win)
                return
            if messagebox.askyesno("Konfirmasi", f"Hapus produk {p['nama']}?",
                                   parent=win):
                self.produk.remove(p)
                self.keranjang.pop(kode, None)
                self.simpan_produk()
                self.refresh_produk()
                self.refresh_keranjang()
                win.destroy()

        btn = tk.Frame(win, bg=BG)
        btn.pack(fill="x", padx=25, pady=15)
        self.tombol(btn, "Simpan", simpan, HIJAU, HIJAU_H).pack(side="left")
        self.tombol(btn, "Hapus", hapus, MERAH, MERAH_H).pack(side="left", padx=8)
        self.tombol(btn, "Batal", win.destroy, ABU, ABU_H).pack(side="right")


if __name__ == "__main__":
    root = tk.Tk()
    KasirApp(root)
    root.mainloop()