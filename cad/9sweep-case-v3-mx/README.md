# 9sweep v3 MX Case (`rev1.1`, Slim Flat)

Case modular 3D print (`Silver Mono`, **flat tanpa kaki lipat**) khusus untuk PCB **`9sweep v3 MX`** (`Outemu Low-Profile` 3-pin & switch MX 3-pin / 5-pin universal), di-generate parametrik langsung dari [`hardware/9sweep-pcb-v3-mx/spec.py`](../../hardware/9sweep-pcb-v3-mx/spec.py).

## Ringkasan Dimensi & Stackup (`Z = 0` di bawah PCB)
- **Tinggi total (meja ke atas plate):** **`15.50 mm`** (sebelum keycap; turun `1.90 mm` dari versi awal `17.40 mm`)
- `Z = -8.90 .. -7.70`: lantai bawah solid (`1.20 mm`)
- `Z = -7.70 .. -2.60`: ruang baterai **`503048`** (`51.0 x 33.0 x 5.10 mm`)
- `Z = -2.60 .. -2.00`: sekat pelindung drop-in **`0.60 mm`** (`3x 0.20 mm` layer PETG)
- `Z = -2.00 .. 0.00`: ruang socket hot-swap & dioda di bawah PCB
- `Z = 0.00 .. +1.60`: PCB `FR-4`
- `Z = +1.60 .. +5.10`: celah standar MX (`3.50 mm`)
- `Z = +5.10 .. +6.60`: switch plate **`1.50 mm`** (tepat `5.0 mm` dari atas PCB ke atas plate)

## Fitur Utama
- **Tanpa kaki lipat (flat bersih):** bagian bawah rata total dengan `4x` dudukan karet bumpon silikon **`Ø8.0 x 0.45 mm`**. Lebih ringan, kokoh, tanpa engsel/pin bergerak.
- **Ruang baterai `503048` (`~700-800 mAh` protected PCM) + sekat pelindung drop-in `0.6 mm`:** pin socket hot-swap & dioda terpisah aman dari sel LiPo. Termasuk jalur kabel diagonal menuju pad `B+/B-`.
- **Plate MX `1.5 mm` wajib terpisah:** `18x` cutout `14.1 x 14.1 mm` + sudut dogbone `0.3 mm`, `4x` standoff terintegrasi, kursi baut **M2.5 countersunk (`FHCS`)** rata dengan plate.
- **4 rongga penghemat bobot open-top** (bebas overhang/bridge, termasuk rongga belakang penuh di bawah `U1/OLED/EXP/EC11`).
- **Akses penuh:** slot saklar power geser depan `MSK12C02-HB2.0` + chamfer jari, lubang tombol `SW_RST` (`Ø6.8 mm`), arch `USB-C`, penutup **MCU snap-on** dengan 3 celah ventilasi `///`, serta area `OLED 0.91"`, `JP1..JP3`, `EXP 2x4`, dan `EC11` terbuka penuh.
- **Branding:** emblem resmi **Luna-9** + wordmark `9sweep / v3 MX LEFT/RIGHT` ter-deboss `0.35 mm` non-mirrored di bawah (sisa lantai solid `0.85 mm`, aman tanpa tembus) dan logo mini Luna-9 di pojok depan plate.

## Daftar File Produksi (`STEP` & `STL`)
| File | Qty (1 pasang) | Dimensi (mm) | Estimasi Berat* |
|---|---:|---:|---:|
| `9sweep_v3_mx_bottom_LEFT.{step,stl}` | 1 | `104.3 x 105.0 x 14.0` | `~53.2 g` |
| `9sweep_v3_mx_bottom_RIGHT.{step,stl}` | 1 | `104.3 x 105.0 x 14.0` | `~53.2 g` |
| `9sweep_v3_mx_battery_shield.{step,stl}` | 2 | `56.0 x 38.0 x 0.6` | `~1.2 g/pcs` |
| `9sweep_v3_mx_plate_LEFT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_plate_RIGHT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_mcu_cover_LEFT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |
| `9sweep_v3_mx_mcu_cover_RIGHT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |

*\*Estimasi atas dihitung dengan faktor padat `78%` PETG (`1.27 g/cm3`) -> total **`~128.6 g`** (~**Rp62.000** @ Rp480/g). Pada setting infill standar `20-25%` gyroid di slicer, bobot riil biasanya lebih ringan (`~85-100 g`).*

## Hardware Tambahan (BOM)
- `8x` Baut **M2.5 x 10 mm** (atau `12 mm`) **countersunk flat-head (`FHCS`)**
- `2x` Baterai LiPo **`503048`** (`3.7 V`, protected PCM, tebal `<= 5.0 mm`)
- `8x` Karet bumpon silikon **`Ø8 mm`**

## Rekomendasi Setting Cetak FDM
- **Material:** `PETG` (`Silver`/`Abu Terang` untuk tray & plate, `Hitam`/`Abu Tua` untuk MCU cover)
- **Nozzle / Layer:** `0.4 mm` / `0.20 mm` (khusus `battery_shield` cetak `0.20 mm` x `3 layer = 0.6 mm` solid)
- **Walls / Infill:** `3-4` wall, `20-25%` gyroid infill
- **Support:** **OFF**

## Preview & Rebuild
- [`preview/9sweep_v3_mx_case_overview.png`](preview/9sweep_v3_mx_case_overview.png)
- [`preview/9sweep_v3_mx_case_bottom_and_kickstand.png`](preview/9sweep_v3_mx_case_bottom_and_kickstand.png)
- `9sweep_v3_mx_assembly_closed_LEFT.stl`

```bash
.venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py
.venv-cad/bin/python cad/9sweep-case-v3-mx/render_preview.py
```

*(Catatan: kalau suatu saat mau lebih tipis lagi ke `~10.4 mm` total, baterai harus diganti dari `503048` `5 mm` ke `401230` di bawah `nRF52840`.)*
