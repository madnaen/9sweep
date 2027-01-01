# 9sweep v3 MX — Standalone Reversible Wireless 36-Key PCB (`Outemu LP` / `MX`)

Varian ke-2 PCB standalone **`9sweep v3`** untuk switch **Outemu Low-Profile (MX-pin)** dan **seluruh switch MX standar (3-pin / 5-pin)**, sambil menjaga ukuran tetap **`98.92 x 99.62 mm <= 100.0 x 100.0 mm`** (tetap harga minimum JLCPCB!).

> Varian **`9sweep v3` (`Kailh Choc v1`)** tetap tersimpan utuh di [`../9sweep-pcb-v3/`](../9sweep-pcb-v3/). Kedua PCB memakai **pinout dan firmware ZMK yang 100% identik** (`9sweep_v3_left` / `9sweep_v3_right`).

## Ringkasan Desain
- **Ukuran PCB:** `98.92 x 99.62 mm` (`Edge.Cuts` sculpted, termasuk stroke `0.12 mm`), 2 layer FR-4 `1.6 mm`
- **Pitch Switch:** **standar MX `19.05 x 19.05 mm` (1u penuh)** — cocok dengan semua keycap MX komersial (low-profile `XVX`/`LSA`/`nSA`, `XDA`, `DSA`, `Cherry`, `OEM`)
- **Celah Keycap (`18.0 x 18.0 mm`):** minimal `0.692 mm` (aman untuk keycap PBT murah sekalipun)
- **Footprint Switch:** reversible hotswap **`CPG151101S11` / Outemu MX Black** (`5-pin universal`) dengan **2x slot oval NPTH `3.00 x 5.84 mm` non-overlapping** (verified dari `KiCad 10 SW_Cherry_MX_1.00u_PCB.kicad_mod` & `ergogen/ergogen`)
- **DRC resmi KiCad 10:** **`0` error**, **`0` unconnected**, `59` warning hanya `lib_footprint_issues` (tidak ada warning silkscreen, drill, maupun clearance)
- **Fitur identik dengan `9sweep v3` Choc v1:**
  - `36-key` (`3x5 + 3 thumb`), wireless-only, area antena `nRF52840` bebas copper
  - Dual reversible `OLED 0.91" I2C SSD1306` (**`J1L`** kiri / **`J1R`** kanan) + jumper pembalik polaritas `JP2`/`JP3`
  - Header ekspansi `2x4` (`EXP`) + pad `TP2 EXP_IRQ` (`P0.09`)
  - Slot rotary encoder `EC11`
  - Power-gate `Q1` (`AO3401A`) + `R1` (`100k`) + `JP1` (`BYP`) + `C1` (`100nF`)
  - Saklar power geser SMD `MSK12C02-HB2.0` mepet tepi bawah (`B+` -> `TP1 TO_B+`, aman terpisah dari `RAW`)
  - Tombol reset SMD `3x6x2.5 mm` 2-pin
  - Baterai LiPo `503048` (`~700-800 mAh` protected PCM)
  - Silkscreen **`Luna-9`**, `9sweep v3 MX`, `github.com/madnaen/9sweep`, `L` / `R`, `///`

## Kenapa Varian Ini Lebih Hemat?
Estimasi biaya `36 pcs` di Shopee/Tokopedia (di luar PCB, MCU, baterai, keycap):
- Switch `Outemu Low-Profile Dustproof Brown`: `36 x Rp3.600 = Rp129.600`
- Socket `Outemu Hot-Swap PCB Socket (Black)`: `36 x Rp1.200 = Rp43.200`
- **Total switch + socket: `Rp172.800`** *(jauh lebih murah dibanding `Kailh Choc v1` `~Rp340k-450k`, dan bahkan lebih murah daripada `Gateron KS-33` yang `Rp176.4k` baru switch-nya saja)*
- Keycap stem `+` universal juga bisa memakai set MX low-profile / XDA / Cherry komersial murah.

## Catatan Wajib Sebelum Order & Rakit (`rev1.0`)
1. **Konfirmasi ke seller sebelum checkout switch:** pastikan pin bawah `Outemu Low-Profile` versi yang kamu beli masuk & menggigit kencang di socket `Outemu Hot-Swap PCB Socket (Black)` `Rp1.200`.
2. **Karena `Outemu Low-Profile` umumnya `3-pin` (`plate mount`):** nanti pada case `9sweep-case-v3-mx` pastikan tetap memakai **switch plate tipis** agar switch kencang dan tidak goyang. (Kalau nanti dipasang switch `5-pin` standar MX, lubang stabilizer `Ø1.70 mm` sudah tersedia.)
3. **Di JLCPCB:** upload `orders/local/9sweep_v3_MX_PCB_JLCPCB.zip`, pilih **`2 Layers`** (bukan 1 Layer), `FR-4 1.6 mm`, `Black`, silkscreen `White`, `HASL(with lead)`, `Qty 5`, dan cek kedua sisi di Gerber Viewer.
4. **Orientasi perakitan:** sama dengan `9sweep v3` Choc v1 (`J1L` untuk `LEFT`, `J1R` untuk `RIGHT`, `Q1/JP1/JP2/JP3/R1/R2/R3/C1` disolder 1x di sisi `F.Cu`/`LEFT`, `TO_B+` disambung ke pad `B+` MCU bukan `RAW`).

## File
- `spec.py`: koordinat, ukuran (`99.20 x 99.60 mm`), dan pinout identik `9sweep v3`
- `check_spec.py`: validasi bounds, keycap clearance (`>= 0.692 mm`), dan pinout
- `generate_kicad.py`: generator KiCad + router 2-layer `0.20 mm` + silkscreen + preview
- `kicad/`: project KiCad, PCB (`0/0` DRC), schematic, `drc_report.json`
- `gerber/`: `14` file Gerber/Drill resmi `kicad-cli` (termasuk 2x slotted NPTH `3.00 x 5.84 mm`)
- `preview/`: render 3D KiCad (`TOP`/`BOT`) dan Matplotlib (`FRONT`/`BACK`)
