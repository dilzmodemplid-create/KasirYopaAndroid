
import os
import json
import csv
from datetime import datetime

from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


NAMA_TOKO = "MINI MARKET YOPA AGUSTINA"
ALAMAT_TOKO = (
    "Jalan Meranti Sepakat 9, Kelurahan Sawah Lebar, "
    "Kecamatan Ratu Agung"
)

PRODUK_AWAL = [
    {"kode": "YOPA01", "nama": "Beras Premium Yopa", "harga": 77000, "stok": 700},
    {"kode": "YOPA02", "nama": "Minyak Goreng 1 L Rose Brand", "harga": 23000, "stok": 300},
    {"kode": "YOPA03", "nama": "Gula Pasir 1 kg", "harga": 24000, "stok": 250},
    {"kode": "YOPA04", "nama": "Telur 1 kg Premium", "harga": 69000, "stok": 150},
    {"kode": "YOPA05", "nama": "Mie Indomie isi 2", "harga": 5500, "stok": 1000},
    {"kode": "YOPA06", "nama": "Kopi Torabika Premium", "harga": 20000, "stok": 800},
    {"kode": "YOPA07", "nama": "Air Mineral 600 ml", "harga": 5000, "stok": 600},
    {"kode": "YOPA08", "nama": "Sabun Mandi LiveBoy", "harga": 5500, "stok": 400},
    {"kode": "YOPA09", "nama": "Rokok Malboro Isi 20 Batang", "harga": 39000, "stok": 200},
    {"kode": "YOPA10", "nama": "Power F", "harga": 1500, "stok": 2000},
    {"kode": "YOPA11", "nama": "Tepung Terigu 1 kg", "harga": 23000, "stok": 789},
    {"kode": "YOPA12", "nama": "Sarden Dencis", "harga": 13000, "stok": 763},
    {"kode": "YOPA13", "nama": "Bubuk Sachet Merica", "harga": 500, "stok": 3000},
    {"kode": "YOPA14", "nama": "Garam Premium", "harga": 5000, "stok": 170},
    {"kode": "YOPA15", "nama": "Isi Ulang Tabung Gas LPG", "harga": 27000, "stok": 100},
    {"kode": "YOPA16", "nama": "Pepsodent", "harga": 7000, "stok": 77},
]


def rupiah(angka):
    return "Rp " + format(int(angka), ",").replace(",", ".")


class KasirYopa(App):

    def build(self):
        self.title = NAMA_TOKO
        self.produk = self.muat_produk()
        self.keranjang = {}
        self.warna_latar = (0.09, 0.09, 0.15, 1)
        self.warna_panel = (0.15, 0.15, 0.23, 1)
        self.warna_aksen = (0.38, 0.27, 0.95, 1)

        root = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        header = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(85)
        )
        header.add_widget(Label(
            text="[b]MINI MARKET YOPA AGUSTINA[/b]",
            markup=True,
            font_size=sp(20),
            color=(1, 1, 1, 1)
        ))
        header.add_widget(Label(
            text="Aplikasi Kasir Android",
            font_size=sp(13),
            color=(0.7, 0.7, 0.8, 1)
        ))
        root.add_widget(header)

        self.cari = TextInput(
            hint_text="Cari nama atau kode produk...",
            size_hint_y=None,
            height=dp(45),
            multiline=False
        )
        self.cari.bind(text=lambda *_: self.tampilkan_produk())
        root.add_widget(self.cari)

        root.add_widget(Label(
            text="[b]DAFTAR PRODUK[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(30),
            halign="left"
        ))

        scroll = ScrollView()
        self.daftar = GridLayout(
            cols=1,
            spacing=dp(6),
            size_hint_y=None
        )
        self.daftar.bind(minimum_height=self.daftar.setter("height"))
        scroll.add_widget(self.daftar)
        root.add_widget(scroll)

        root.add_widget(Label(
            text="[b]KERANJANG BELANJA[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(30)
        ))

        self.label_keranjang = Label(
            text="Belum ada produk dipilih",
            size_hint_y=None,
            height=dp(80),
            halign="left",
            valign="middle"
        )
        self.label_keranjang.bind(
            size=lambda obj, size: setattr(obj, "text_size", size)
        )
        root.add_widget(self.label_keranjang)

        baris_diskon = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(6)
        )
        baris_diskon.add_widget(Label(text="Diskon (%)"))
        self.diskon = TextInput(
            text="0",
            input_filter="int",
            multiline=False,
            size_hint_x=0.5
        )
        self.diskon.bind(text=lambda *_: self.hitung())
        baris_diskon.add_widget(self.diskon)
        root.add_widget(baris_diskon)

        self.label_total = Label(
            text="TOTAL: Rp 0",
            font_size=sp(20),
            bold=True,
            size_hint_y=None,
            height=dp(40)
        )
        root.add_widget(self.label_total)

        self.bayar_input = TextInput(
            hint_text="Masukkan uang pembayaran",
            input_filter="int",
            multiline=False,
            size_hint_y=None,
            height=dp(45)
        )
        self.bayar_input.bind(text=lambda *_: self.hitung())
        root.add_widget(self.bayar_input)

        self.label_kembali = Label(
            text="Kembalian: Rp 0",
            size_hint_y=None,
            height=dp(30)
        )
        root.add_widget(self.label_kembali)

        tombol_bayar = Button(
            text="BAYAR DAN BUAT STRUK",
            size_hint_y=None,
            height=dp(50),
            background_color=self.warna_aksen
        )
        tombol_bayar.bind(on_press=self.bayar)
        root.add_widget(tombol_bayar)

        tombol_kelola = Button(
            text="TAMBAH PRODUK",
            size_hint_y=None,
            height=dp(42)
        )
        tombol_kelola.bind(on_press=self.form_produk)
        root.add_widget(tombol_kelola)

        self.tampilkan_produk()
        self.perbarui_keranjang()
        return root

    def muat_produk(self):
        path = os.path.join(self.user_data_dir, "produk.json")
        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, ValueError):
            return [dict(p) for p in PRODUK_AWAL]

    def simpan_produk(self):
        path = os.path.join(self.user_data_dir, "produk.json")
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.produk, file, ensure_ascii=False, indent=2)

    def tampilkan_produk(self):
        self.daftar.clear_widgets()
        kata = self.cari.text.lower()

        for p in self.produk:
            if kata and kata not in p["nama"].lower() and kata not in p["kode"].lower():
                continue

            tombol = Button(
                text=(
                    f'{p["nama"]} | {rupiah(p["harga"])} '
                    f'| Stok: {p["stok"]}'
                ),
                size_hint_y=None,
                height=dp(55),
                background_color=self.warna_panel
            )
            tombol.bind(
                on_press=lambda btn, kode=p["kode"]: self.tambah(kode)
            )
            self.daftar.add_widget(tombol)

    def cari_produk(self, kode):
        for p in self.produk:
            if p["kode"] == kode:
                return p
        return None

    def tambah(self, kode):
        p = self.cari_produk(kode)
        jumlah = self.keranjang.get(kode, 0)

        if p and jumlah < p["stok"]:
            self.keranjang[kode] = jumlah + 1
            self.perbarui_keranjang()
        else:
            self.pesan("Stok produk tidak mencukupi.")

    def perbarui_keranjang(self):
        baris = []

        for kode, jumlah in self.keranjang.items():
            p = self.cari_produk(kode)
            if p:
                baris.append(
                    f'{p["nama"]} x {jumlah} = '
                    f'{rupiah(p["harga"] * jumlah)}'
                )

        self.label_keranjang.text = (
            "\n".join(baris) if baris else "Belum ada produk dipilih"
        )
        self.hitung()

    def subtotal(self):
        total = 0
        for kode, jumlah in self.keranjang.items():
            p = self.cari_produk(kode)
            if p:
                total += p["harga"] * jumlah
        return total

    def hitung(self):
        sub = self.subtotal()

        try:
            diskon = min(int(self.diskon.text or "0"), 100)
        except ValueError:
            diskon = 0

        total = sub - (sub * diskon // 100)

        if hasattr(self, "label_total"):
            self.label_total.text = "TOTAL: " + rupiah(total)

        if hasattr(self, "bayar_input"):
            try:
                uang = int(self.bayar_input.text or "0")
            except ValueError:
                uang = 0

            kembali = uang - total
            self.label_kembali.text = (
                "Kembalian: " + rupiah(max(0, kembali))
                if kembali >= 0 else "Uang kurang: " + rupiah(-kembali)
            )

        return total

    def bayar(self, *_):
        if not self.keranjang:
            self.pesan("Keranjang masih kosong.")
            return

        total = self.hitung()

        try:
            uang = int(self.bayar_input.text or "0")
        except ValueError:
            uang = 0

        if uang < total:
            self.pesan("Uang pembayaran belum mencukupi.")
            return

        for kode, jumlah in self.keranjang.items():
            p = self.cari_produk(kode)
            if not p or jumlah > p["stok"]:
                self.pesan("Stok berubah. Periksa kembali keranjang.")
                return

        sub = self.subtotal()
        diskon = int(self.diskon.text or "0")
        waktu = datetime.now()

        isi = [
            NAMA_TOKO,
            ALAMAT_TOKO,
            "================================",
            "Waktu: " + waktu.strftime("%d/%m/%Y %H:%M:%S"),
            "--------------------------------"
        ]

        for kode, jumlah in self.keranjang.items():
            p = self.cari_produk(kode)
            isi.append(p["nama"])
            isi.append(
                f'{jumlah} x {rupiah(p["harga"])} = '
                f'{rupiah(jumlah * p["harga"])}'
            )
            p["stok"] -= jumlah

        isi.extend([
            "--------------------------------",
            "Subtotal: " + rupiah(sub),
            f"Diskon: {diskon}%",
            "TOTAL: " + rupiah(total),
            "Bayar: " + rupiah(uang),
            "Kembali: " + rupiah(uang - total),
            "================================",
            "Terima kasih telah berbelanja!"
        ])

        self.simpan_produk()
        self.simpan_riwayat(waktu, sub, diskon, total, uang)

        self.keranjang.clear()
        self.bayar_input.text = ""
        self.diskon.text = "0"
        self.tampilkan_produk()
        self.perbarui_keranjang()

        self.pesan("\n".join(isi), judul="STRUK BELANJA")

    def simpan_riwayat(self, waktu, sub, diskon, total, uang):
        path = os.path.join(self.user_data_dir, "riwayat_transaksi.csv")
        baru = not os.path.exists(path)

        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if baru:
                writer.writerow([
                    "Waktu", "Subtotal", "Diskon",
                    "Total", "Bayar", "Kembalian"
                ])
            writer.writerow([
                waktu.strftime("%Y-%m-%d %H:%M:%S"),
                sub, diskon, total, uang, uang - total
            ])

    def form_produk(self, *_):
        layout = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )
        kode = TextInput(hint_text="Kode produk", multiline=False)
        nama = TextInput(hint_text="Nama produk", multiline=False)
        harga = TextInput(hint_text="Harga", input_filter="int", multiline=False)
        stok = TextInput(hint_text="Stok", input_filter="int", multiline=False)

        for item in (kode, nama, harga, stok):
            layout.add_widget(item)

        popup = Popup(
            title="Tambah Produk",
            content=layout,
            size_hint=(0.9, 0.75)
        )

        simpan = Button(text="SIMPAN", size_hint_y=None, height=dp(45))

        def proses(_):
            if not kode.text.strip() or not nama.text.strip() or not harga.text:
                self.pesan("Lengkapi kode, nama, dan harga.")
                return

            if self.cari_produk(kode.text.strip().upper()):
                self.pesan("Kode produk sudah digunakan.")
                return

            self.produk.append({
                "kode": kode.text.strip().upper(),
                "nama": nama.text.strip(),
                "harga": int(harga.text),
                "stok": int(stok.text or "0")
            })

            self.simpan_produk()
            self.tampilkan_produk()
            popup.dismiss()

        simpan.bind(on_press=proses)
        layout.add_widget(simpan)
        popup.open()

    def pesan(self, teks, judul="Informasi"):
        label = Label(text=teks)
        popup = Popup(
            title=judul,
            content=label,
            size_hint=(0.9, 0.7)
        )
        label.bind(on_touch_down=lambda *_: popup.dismiss())
        popup.open()


if __name__ == "__main__":
    KasirYopa().run()

