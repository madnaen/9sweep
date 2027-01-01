# Panduan Order 9sweep v3 (`Silver Mono` + `Tactile` + `Bluetooth + OLED`)

Paket aktif saat ini memiliki **2 varian PCB standalone `9sweep v3`** (keduanya `<= 100 x 100 mm`, reversible, wireless-only, logo `Luna-9`, dan memakai **firmware ZMK yang sama persis** `9sweep_v3_left` / `9sweep_v3_right`):
- **Opsi Hemat (direkomendasikan): `9sweep v3 MX`** (`98.9 x 99.6 mm`, pitch MX standar `19.05 x 19.05 mm`) untuk **`Outemu Low-Profile` (`Rp3.600/pcs`) + socket `Outemu MX Black` (`Rp1.200/pcs`) = `Rp172.800`**, atau **semua switch MX 3-pin/5-pin**.
- **Opsi Ultra-Tipis: `9sweep v3` (`Choc v1`)** (`96.6 x 99.6 mm`, pitch Choc `18.0 x 17.0 mm`) untuk `Kailh Choc v1` (`CPG135001S30`) + keycaps `9sweep-v2 Tactile`.

## File ZIP Lokal Siap Kirim (tidak di-push ke git)
Tersimpan lokal di `orders/local/`:
1. `9sweep_v3_MX_PCB_JLCPCB.zip` -> upload langsung ke **JLCPCB** (**varian `Outemu Low-Profile / MX`**, `14` file Gerber/Drill)
2. `9sweep_v3_PCB_JLCPCB.zip` -> upload langsung ke **JLCPCB** (**varian `Kailh Choc v1`**, `14` file Gerber/Drill)
3. `03_Keycaps_12K_Tactile.zip` -> khusus varian **`Choc v1`** (`9sweep-v2 Tactile`); untuk varian `MX` bisa pakai keycap MX low-profile / XDA / Cherry komersial murah
4. `02_Case_PETG_Silver_OLED.zip` -> **hanya untuk referensi v2/Chocofi** (jangan dicetak untuk PCB v3; case `v3` akan dibuat menyusul sesuai varian yang dipilih)

---

## 1. PCB `9sweep v3` / `9sweep v3 MX` (Upload Langsung ke JLCPCB)

Upload salah satu file lokal:
- **`Outemu Low-Profile / MX`:** `orders/local/9sweep_v3_MX_PCB_JLCPCB.zip` (`~98.9 x 99.6 mm`)
- **`Kailh Choc v1`:** `orders/local/9sweep_v3_PCB_JLCPCB.zip` (`~96.6 x 99.6 mm`)

Sumber Gerber di repo:
- `https://github.com/madnaen/9sweep/tree/main/hardware/9sweep-pcb-v3-mx/gerber`
- `https://github.com/madnaen/9sweep/tree/main/hardware/9sweep-pcb-v3/gerber`

**Setting wajib di JLCPCB:**
- **Dimensions:** otomatis terbaca `<= 100 x 100 mm`
- **Layers:** **`2 Layers`** (jangan pilih `1 Layer`)
- **PCB Qty:** `5` (disarankan untuk prototipe `rev1.0` pertama)
- **Base Material / Thickness:** `FR-4`, `1.6 mm`
- **Outer Copper Weight:** `1 oz`
- **PCB Color:** `Black`
- **Silkscreen:** `White`
- **Surface Finish:** `HASL (with lead)`
- **Mark on PCB:** `Remove Mark`

Sebelum bayar, buka **JLCPCB Gerber Viewer** dan pastikan kedua sisi tampil rapi (`Luna-9`, `9sweep v3`, `github.com/madnaen/9sweep`, `L` / `R`, `OLED L` / `OLED R`, `ANT`, `PWR`).

---

## 2. Daftar Part Tambahan Khusus `9sweep v3`

Di luar switch Kailh Choc v1 (`36 pcs`), hotswap socket `CPG135001S30` (`36 pcs`), dioda `1N4148W SOD-123` (`36 pcs`), dan `nRF52840 Pro Micro SuperMini` / `nice!nano v2` (`2 pcs`):
- **Baterai:** LiPo `503048` `3.7V` (`~700-800 mAh`, protected PCM) `2 pcs`
- **OLED 0.91" I2C SSD1306 (Putih, 4-pin):** `2 pcs` (opsi pasang kiri saja atau kiri + kanan di `J1L` / `J1R`)
- **Saklar power geser SMD:** `MSK12C02-HB2.0` `2 pcs` (mepet tepi bawah PCB)
- **Tombol reset SMD:** `3x6x2.5 mm` 2-pin `2 pcs`
- **Rotary encoder (opsional):** `EC11` compact + knob `2 pcs`
- **Power-gate Stage-2 (opsional di Stage-1):** `Q1` (`AO3401A` / `SI2301` `SOT-23`), `R1` (`100k` `0805`), `C1` (`100nF` `0805`). Jika belum dipasang, cukup tutup solder jumper `JP1` (`BYP`).
- **Pull-up I2C (untuk OLED/EXP):** `R2`, `R3` (`4.7k` `0805`) `4 pcs` total (2 per sisi)

Catatan rakit `rev1.0`:
- Papan `LEFT`: tancap OLED di baris **`J1L`**. Papan `RIGHT`: tancap OLED di baris **`J1R`**.
- Cek urutan pin OLED fisik sebelum menjembatani `JP2`/`JP3`.
- Part SMD kecil (`Q1`, `JP1`, `JP2`, `JP3`, `R1`, `R2`, `R3`, `C1`) disolder **1x di sisi `F.Cu` (`LEFT`)** untuk papan kiri maupun kanan.
- Kawat pendek dari pad `TO_B+` disambung ke pad `B+` modul `nRF52840` (bukan ke `RAW` atau `VCC`).

---

## 3. Seller Keycaps (`Resin ABS 12K`, `Tactile`, Kompatibel `9sweep v3`)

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

**Link download langsung per file (varian `Tactile`):**
- Alpha L (14 pcs): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/01_Alpha_Bowl_14_LEFT.stl`
- Alpha R (14 pcs): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/02_Alpha_Bowl_14_RIGHT.stl`
- Accent L (4 pcs, `- / 9 / ^` cekung): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/variants/tactile/03_Accent_FJ_Thumb_4_LEFT.stl`
- Accent R (4 pcs, `- / 9 / ^` cekung): `https://github.com/madnaen/9sweep/raw/main/cad/keycaps/9sweep-v2/variants/tactile/04_Accent_FJ_Thumb_4_RIGHT.stl`

---

## 4. Case `9sweep-case-v3` (Belum Dibuat)

Case `cad/9sweep-case-v2/` dibuat khusus untuk PCB **Chocofi** (`111.3 x 90.0 mm`) dan **tidak kompatibel** dengan PCB `9sweep v3` (`96.6 x 99.6 mm`). Tunggu `cad/9sweep-case-v3/` sebelum mencetak case PETG baru.
