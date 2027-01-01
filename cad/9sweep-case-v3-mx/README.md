# 9sweep v3 MX Case (`rev1.0`)

Case modular 3D print (`Silver Mono`) khusus untuk PCB **`9sweep v3 MX`** (`Outemu Low-Profile` 3-pin & switch MX 3-pin / 5-pin universal), di-generate parametrik langsung dari [`hardware/9sweep-pcb-v3-mx/spec.py`](../../hardware/9sweep-pcb-v3-mx/spec.py).

## Fitur Utama
- **Struktur 2-bagian terpisah + plate 1.5 mm wajib:** sesuai standar Cherry MX (`5.0 mm` dari atas PCB ke atas plate, `3.5 mm` celah + `1.5 mm` plate). Mengunci switch `Outemu Low-Profile` `3-pin` plate-mount dengan kuat agar tidak goyang.
- **Ruang baterai `503048` (`~700-800 mAh` protected PCM) + sekat pelindung:** kantong baterai `51.0 x 33.0 x 5.4 mm` di bawah PCB, ditutup **drop-in shield `1.0 mm`** supaya pin socket hot-swap & dioda tidak pernah menyentuh sel LiPo. Termasuk jalur kabel diagonal menuju pad `B+/B-`.
- **Kaki lipat 2-level 100% flush (`0.0 mm` menonjol saat tertutup):** 2 kantong recessed di lantai belakang (`Z = -10.80 .. -7.80`), menampung kaki nested:
  - `L1` (blade dalam): `~4.2 deg` (`~5.8 mm` lift)
  - `L2` (U-frame luar): `~7.9 deg` (`~11.0 mm` lift)
  - Pin engsel horizontal pakai potongan filamen PETG **`1.75 mm`** (atau kawat/klip kertas `~1.5-1.7 mm`), dimasukkan lewat lubang samping `Ø2.1 mm`.
- **5 rongga penghemat bobot (open-top, bebas overhang/bridge):** lantai sekitar baterai dilubangi terbuka ke atas agar bobot hemat dan cetak FDM tanpa support.
- **Akses penuh tanpa terhalang:**
  - Slot saklar power geser depan `MSK12C02-HB2.0` + chamfer jari
  - Akses tombol `SW_RST` (`Ø6.8 mm` di plate)
  - Bukaan `USB-C` arch di sisi luar + penutup **MCU snap-on** dengan 3 celah ventilasi miring (`///`)
  - Area `OLED 0.91"`, `JP1..JP3`, `EXP 2x4`, dan `EC11` terbuka penuh
- **Branding:** emblem resmi **Luna-9** + wordmark `9sweep` / `v3 MX LEFT/RIGHT` ter-deboss non-mirrored di sisi bawah (terbaca normal saat keyboard dibalik) dan logo mini Luna-9 di pojok depan plate.

## Daftar File Produksi (`STEP` & `STL`)
| File | Qty (1 pasang) | Dimensi (mm) | Estimasi Berat* |
|---|---:|---:|---:|
| `9sweep_v3_mx_bottom_LEFT.{step,stl}` | 1 | `104.3 x 105.0 x 15.9` | `~66.7 g` |
| `9sweep_v3_mx_bottom_RIGHT.{step,stl}` | 1 | `104.3 x 105.0 x 15.9` | `~66.7 g` |
| `9sweep_v3_mx_battery_shield.{step,stl}` | 2 | `56.0 x 38.0 x 1.0` | `~2.1 g/pcs` |
| `9sweep_v3_mx_plate_LEFT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_plate_RIGHT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_mcu_cover_LEFT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |
| `9sweep_v3_mx_mcu_cover_RIGHT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |
| `9sweep_v3_mx_foot_L1_short.{step,stl}` | 4 | `4.6 x 8.6 x 2.6` | `~0.1 g/pcs` |
| `9sweep_v3_mx_foot_L2_tall.{step,stl}` | 4 | `10.2 x 13.8 x 2.6` | `~0.2 g/pcs` |

*\*Estimasi atas dihitung dengan faktor padat `78%` PETG (`1.27 g/cm3`) -> total **`~158 g`** (~**Rp76.000** @ Rp480/g). Pada setting infill standar `20-25%` gyroid di slicer, bobot riil biasanya lebih ringan (`~105-125 g`).*

## Hardware Tambahan (BOM)
- `8x` Baut **M2.5 x 10 mm** (atau `12 mm`) **countersunk flat-head (`FHCS`)** supaya kepala baut rata dengan plate dan tidak menyentuh keycap `P0`
- `2x` Baterai LiPo **`503048`** (`3.7 V`, protected PCM, tebal `<= 5.0 mm`)
- `8x` Karet bumpon silikon **`Ø8 mm`** (dudukan recess `Ø8.0 x 0.5 mm`)
- Potongan filamen **`1.75 mm`** (atau kawat kuningan `1.5 mm`) untuk 4 poros engsel kaki lipat

## Rekomendasi Setting Cetak FDM
- **Material:** `PETG` (`Silver`/`Abu Terang` untuk tray & plate, `Hitam`/`Abu Tua` untuk MCU cover)
- **Nozzle / Layer:** `0.4 mm` / `0.20 mm` (khusus `plate` & `battery_shield` bagus di `0.15-0.20 mm`)
- **Walls / Infill:** `3-4` wall, `20-25%` gyroid infill
- **Support:** **OFF** (semua bagian dirancang rata di bed tanpa overhang berat; `foot_L1/L2` dicetak tidur rata)

## Preview & Rebuild
- [`preview/9sweep_v3_mx_case_overview.png`](preview/9sweep_v3_mx_case_overview.png)
- [`preview/9sweep_v3_mx_case_bottom_and_kickstand.png`](preview/9sweep_v3_mx_case_bottom_and_kickstand.png)
- `9sweep_v3_mx_assembly_closed_LEFT.stl` (tertutup flush `0.0 mm`)
- `9sweep_v3_mx_assembly_open_L2_LEFT.stl` (kaki `L2` terbuka `98 deg`)

```bash
.venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py
.venv-cad/bin/python cad/9sweep-case-v3-mx/render_preview.py
```
