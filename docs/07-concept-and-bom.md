# Dokumentasi Konsep & Review Komponen (IDR)

**Project Name:** naen-sweep  
**Status:** Concept & Sourcing Review  
**Updated Date:** 2026-12-30  

---

## 1. Konsep Inti Proyek

`naen-sweep` adalah proyek split keyboard ergonomis open-source yang menggabungkan tiga tujuan praktis:

1. **Belajar & Daily Driver Cepat:** Membangun keyboard split ringkas (tanpa mendesain PCB dari nol) agar segera dapat dipakai mengetik dan coding setiap hari dengan pergerakan jari minimal.
2. **Efisiensi Biaya & Sourcing Lokal:** Memanfaatkan PCB open-source matang yang tersedia di marketplace Indonesia (atau mudah dicetak dari Gerber resmi) dengan total anggaran rakit awal yang realistis.
3. **Laboratorium Uji Bahasa Kara (`karac 1.1.1`):** Memakai bahasa Kara (`.kr`) untuk memodelkan logika matriks, debounce, layer switching, tap-hold, combo, dan simulasi *digital twin* (`karac sim`, `karac emit-twin`, `karac graph`, `emit-c`, dan eksperimen opsional `emit-ino`).

---

## 2. Catatan Penting: Pilihan Basis Hardware (34-Key vs 36-Key)

Saat ini ada dua kandidat basis PCB matang yang sama-sama kuat:

| Aspek | Ferris Sweep (34-Key) | Chocofi (36-Key) |
| :--- | :--- | :--- |
| **Jumlah Tombol** | 34 (3x5 + 2 jempol/sisi) | 36 (3x5 + 3 jempol/sisi) |
| **Ketersediaan PCB Lokal** | Lebih mudah ditemukan ready stock di Tokopedia/Shopee (Bandung/Bekasi) | Umumnya perlu cetak Gerber sendiri via jasa JLCPCB lokal |
| **Solder Dioda** | Tidak perlu (diode-less, lebih cepat dirakit) | Perlu 36x dioda SMD `1N4148` (`SOD-123`) |
| **Kenyamanan Jempol** | 2 jempol/sisi (butuh lebih banyak *tap-hold* / *home-row mods*) | 3 jempol/sisi (transisi lebih nyaman untuk daily driver) |
| **Kesesuaian dengan Daftar BOM Pengguna** | **Cocok langsung** (34 switch, 34 keycaps, tanpa dioda) | Perlu +2 switch, +2 keycaps, dan +36 dioda |

> **Keputusan yang masih perlu dikunci:** Pilih **Ferris Sweep (34-key)** jika ingin paling cepat beli lokal, paling minim solder, dan sesuai daftar harga di bawah. Pilih **Chocofi (36-key)** jika tetap memprioritaskan 3 tombol jempol per sisi dan siap menambah dioda serta cetak Gerber.

---

## 3. Review Komponen yang Disarankan (Estimasi Harga Lokal Indonesia)

### A. Tabel Komponen Awal (Referensi Ferris Sweep 34-Key Wired)

| Komponen | Qty | Estimasi Harga (IDR) | Review & Rekomendasi Teknis |
| :--- | :--- | :--- | :--- |
| **PCB Ferris Sweep (sepasang)** | 1 set (2 pcs) | Rp85.000 - Rp192.000 | Sangat masuk akal dan praktis jika ready stock lokal. **Pastikan cek deskripsi seller:** (1) versi `Choc v1` atau `MX`, (2) versi `hotswap` atau `soldered`, dan (3) apakah mendukung pinout Pro Micro/RP2040. |
| **Mikrokontroler Pro Micro USB-C** (`ATmega32U4` / `RP2040`) | 2 pcs | Rp154.000 - Rp220.000 | Pilihan bagus untuk satu ekosistem kabel dengan MacBook Air M1. **Prioritaskan `RP2040`** dibanding `ATmega32U4`: memori flash jauh lebih lega untuk QMK/Vial/combo dan flashing cukup drag-and-drop `.uf2`. Pastikan varian *pinout* cocok dengan PCB. |
| **Switch (`Kailh Choc v1` atau `MX`)** | 34 pcs | Rp100.000 - Rp250.000 | Wajib dicocokkan dengan tipe PCB. Untuk anggaran hemat di Indonesia, switch **MX** jauh lebih mudah ditemukan & murah; **Choc v1** lebih tipis/portabel tapi harga sering sedikit lebih tinggi. Beli minimal **36-40 pcs** sebagai cadangan pin bengkok/rusak. |
| **Keycaps 1u Blank** | 34 pcs | Rp50.000 - Rp100.000 | Langkah sangat tepat untuk menekan biaya dan bebas gonta-ganti keymap (QWERTY/Colemak-DH). Untuk Choc v1 pastikan stem-nya benar-benar **Choc**, bukan stem silang MX. |
| **Socket TRRS 3.5mm (`PJ-320A`) + Kabel TRRS** | 2 socket + 1 kabel | Rp25.000 - Rp35.000 | Wajib kabel **4-kutub (TRRS)**, bukan TRS. **Aturan keselamatan:** jangan mencabut/memasang kabel TRRS saat kabel USB-C masih terhubung ke MacBook. |
| **Tactile Reset Switch (2-pin kecil)** | 2 pcs | Rp3.000 | Wajib ada (pada RP2040 juga sangat memudahkan masuk mode bootloader UF2). |

**Subtotal dari daftar di atas:** **~Rp417.000 - Rp800.000** (sebelum ongkos kirim, case 3D, dan komponen kecil tambahan di bawah).

---

### B. Komponen Tambahan yang Belum Tercantum (Wajib Dicek)

Agar tidak gagal rakit saat paket datang, cek apakah daftar berikut sudah termasuk paket seller atau perlu dibeli terpisah:

| Komponen Tambahan | Qty | Estimasi Harga (IDR) | Kapan Dibutuhkan |
| :--- | :--- | :--- | :--- |
| **Hotswap Socket** (`Choc` atau `MX`) | 34 pcs | Rp50.000 - Rp120.000 | **Wajib** jika PCB bertipe hotswap (tanyakan seller apakah sudah disolder atau belum). |
| **Pin Header 12-pin** (atau low-profile socket MCU) | 4 strip (2 per sisi) | Rp10.000 - Rp60.000 | **Wajib** untuk memasang Pro Micro ke PCB. Socketed lebih aman agar MCU mudah dilepas bila rusak. |
| **Kabel USB-C to USB-C (Data)** | 1 pcs | Rp35.000 - Rp85.000 | Wajib kabel yang mendukung **transfer data** (bukan *charge-only*) untuk koneksi ke MacBook Air M1. |
| **3D Print Case / Bottom Plate + Rubber Bumpons** | 1 set | Rp40.000 - Rp120.000 | Melindungi solderan bawah PCB dan mencegah keyboard licin saat mengetik cepat. |
| **Perlengkapan Solder Dasar** (jika rakit sendiri) | 1 set | Opsional | Solder, timah, flux, pinset. *(Alternatif: cari jasa rakit/solder lokal bila belum punya alat.)* |
| **Dioda SMD `1N4148` (`SOD-123`)** | 36 pcs | Rp10.000 - Rp25.000 | **Hanya jika memilih Chocofi (36-key)**; tidak perlu untuk Ferris Sweep (34-key). |

**Estimasi total realistis siap pakai (wired, dengan case 3D):** **~Rp560.000 - Rp1.100.000** (di luar alat solder).

---

## 4. Saran Praktis Sebelum Checkout

1. **Tanyakan 3 hal ke seller PCB** sebelum bayar:
   - Apakah PCB untuk switch **Choc v1** atau **MX**?
   - Apakah versi **hotswap** (dan socketnya sudah terpasang atau belum) atau **soldered**?
   - Apakah kompatibel langsung dengan **Pro Micro RP2040 USB-C**?
2. **Untuk pemula, pilih versi Wired (`RP2040`) dulu.** Lebih murah, bebas masalah baterai/charging, langsung satu kabel ke MacBook Air M1, dan cocok juga untuk eksperimen langsung `karac emit-ino` nanti. Upgrade wireless (`nice!nano` + baterai) bisa dilakukan di build kedua.
3. **Beli cadangan switch** (mis. 40 pcs untuk layout 34/36 tombol) agar aman bila ada kaki switch yang tertekuk saat pemasangan.
4. **Catat versi PCB** begitu sudah dibeli, agar folder `kara/` dan `firmware/` bisa dikunci tepat ke satu definisi layout (34 tombol atau 36 tombol).
