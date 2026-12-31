# Panduan Order 9sweep (`Silver Mono` + `Tactile` + `Bluetooth + OLED`)

Paket file ini dibuat persis sesuai konfigurasi pilihan terakhir:
- **Tema warna:** `Silver Mono` (Case Silver/Abu terang, Alpha Putih tulang/Abu terang, Aksen Hitam/Abu tua)
- **Koneksi:** `Bluetooth` (tanpa lubang TRRS samping!)
- **Layar:** `OLED 0.91" Putih` (SSD1306)
- **Keycaps:** `Tactile` (Alpha ripple `0.055 mm` + Jempol `- / 9 / ^` cekung)

## File ZIP Lokal Siap Kirim (Google Drive / WA / Email Seller)
Tersimpan lokal di `orders/local/` (tidak di-push ke git agar repo tetap ringan):
1. `01_PCB_Chocofi.zip` -> kirim ke seller **Jasa Cetak PCB JLCPCB**
2. `02_Case_PETG_Silver_OLED.zip` -> kirim ke seller **3D Print Case PETG** (`WNG`)
3. `03_Keycaps_12K_Tactile.zip` -> kirim ke seller **3D Print Resin ABS 12K**

---

## 1. Seller PCB (`JLCPCB`)

**Draft chat siap copy-paste:**
```text
Halo kak, mau cetak PCB custom (file Gerber sudah siap produksi).

Link file gerber.zip:
https://github.com/madnaen/9sweep/raw/main/hardware-refs/chocofi/gerber.zip

Detail pesanan:
- Nama project : Chocofi 36-key split keyboard (reversible)
- Ukuran       : 111.3 x 90.0 mm
- Layer        : 2 Layer
- Qty          : 5 pcs
- Bahan        : FR-4, ketebalan 1.6 mm
- Copper       : 1 oz
- Solder mask  : Hitam
- Silkscreen   : Putih
- Surface finish : HASL (with lead)

Boleh bantu cek file, estimasi harga total, dan estimasi waktu sampai ya kak? Terima kasih.
```

---

## 2. Seller Case (`3D Print PETG`)

**Draft chat siap copy-paste:**
```text
Halo kak, mau cetak case split keyboard 9sweep v2 versi Bluetooth + OLED 0.91".
Kiri dan kanan sudah terpisah, tidak perlu di-mirror manual.

File yang dicetak (8 part utama + 2 visor polos cadangan):
- 9sweep_bottom_LEFT.stl : 1 pcs
- 9sweep_bottom_RIGHT.stl : 1 pcs
- 9sweep_top_wireless_LEFT.stl : 1 pcs
- 9sweep_top_wireless_RIGHT.stl : 1 pcs
- 9sweep_foot_L1_short.stl : 4 pcs
- 9sweep_foot_L2_tall.stl : 4 pcs
- 9sweep_mcu_cover_oled_LEFT.stl : 1 pcs
- 9sweep_mcu_cover_oled_RIGHT.stl : 1 pcs
- 9sweep_mcu_cover_wireless_LEFT.stl : 1 pcs (cadangan polos)
- 9sweep_mcu_cover_wireless_RIGHT.stl : 1 pcs (cadangan polos)

Spesifikasi:
- Bahan : PETG
- Warna : Silver / Abu-abu (Grey)
- Layer height : 0.16 mm
- Walls : 3-4 walls
- Infill : 20%
- Skala : jangan diubah

Boleh minta screenshot estimasi total berat di slicer dan total harganya ya kak? Terima kasih.
```

**Link download langsung per file (kalau seller tidak terima ZIP):**
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_bottom_LEFT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_bottom_RIGHT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_top_wireless_LEFT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_top_wireless_RIGHT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_foot_L1_short.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_foot_L2_tall.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_mcu_cover_oled_LEFT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_mcu_cover_oled_RIGHT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_mcu_cover_wireless_LEFT.stl`
- `https://github.com/madnaen/9sweep/raw/main/cad/9sweep-case-v2/9sweep_mcu_cover_wireless_RIGHT.stl`

---

## 3. Seller Keycaps (`Resin ABS 12K`, `Tactile`)

**Draft chat siap copy-paste:**
```text
Halo kak, mau cetak 4 plate STL keycaps Choc v1 (9sweep-v2 Tactile, total 36 pcs).

File yang dicetak:
- 01_Alpha_Bowl_14_LEFT.stl : 1 set (14 pcs, warna Putih / Abu Terang)
- 02_Alpha_Bowl_14_RIGHT.stl : 1 set (14 pcs, warna Putih / Abu Terang)
- 03_Accent_FJ_Thumb_4_LEFT.stl : 1 set (4 pcs, warna Hitam / Abu Tua)
- 04_Accent_FJ_Thumb_4_RIGHT.stl : 1 set (4 pcs, warna Hitam / Abu Tua)

Spesifikasi:
- Bahan : ABS-like / Hard Tough Resin 12K
- Skala : jangan diubah
- Mohon support tidak menempel di bagian dalam kaki stem Choc v1 dan area teks kode dalam
- Boleh di-rotate 35-45 deg di slicer agar permukaan ripple halus

Boleh minta screenshot estimasi total ml di Chitubox dan total harganya ya kak? Terima kasih.
```

**Link download langsung per file (sudah persis varian `Tactile`):**
- Alpha L (14 pcs): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/01_Alpha_Bowl_14_LEFT.stl`
- Alpha R (14 pcs): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/02_Alpha_Bowl_14_RIGHT.stl`
- Accent L (4 pcs, `- / 9 / ^` cekung): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/variants/tactile/03_Accent_FJ_Thumb_4_LEFT.stl`
- Accent R (4 pcs, `- / 9 / ^` cekung): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/variants/tactile/04_Accent_FJ_Thumb_4_RIGHT.stl`
