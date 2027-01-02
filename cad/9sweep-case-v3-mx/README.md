# 9sweep v3 MX Case (`rev1.2`, Slim Flat + Undercut)

Case modular 3D print (`Silver Mono`, **flat tanpa kaki lipat**, bevel undercut 45° di tepi bawah) khusus untuk PCB **`9sweep v3 MX`** (`Outemu Low-Profile` 3-pin & switch MX 3-pin / 5-pin universal), di-generate parametrik langsung dari [`hardware/9sweep-pcb-v3-mx/spec.py`](../../hardware/9sweep-pcb-v3-mx/spec.py).

## Preset Baterai yang Sudah Terverifikasi (`--battery`)
| Preset | Lokasi & Tebal LiPo | Tinggi Total | Visual Rim (dengan undercut) | Estimasi Berat* | Estimasi Harga PETG* |
|---|---|---:|---:|---:|---:|
| **`503048` (default)** | Bawah PCB (`5.0 mm`, `~600-800 mAh`) | `15.50 mm` | `~13.00 mm` | `~126.8 g` | `~Rp61.000` |
| `303048` | Bawah PCB (`3.0 mm`, `~350-500 mAh`) | `13.55 mm` | `~11.15 mm` | `~104.0 g` | `~Rp50.000` |
| `401230` (`AIR`) | Bawah `nRF52840` (`3-4 mm`, `~100-150 mAh`, tanpa shield) | `10.40 mm` | `~8.60 mm` | `~71.6 g` | `~Rp34.000` |

*\*Estimasi batas atas (`78%` PETG @ `Rp480/g`). Pada infill standar `20-25%` gyroid di slicer, bobot riil biasanya lebih ringan sekitar 20-30%.*

## Ringkasan Dimensi & Stackup Default `503048` (`Z = 0` di bawah PCB)
- **Tinggi total (meja ke atas plate):** **`15.50 mm`** (sebelum keycap; bevel undercut bawah **`2.50 mm` 45°** membuat dinding samping terbaca `~13.00 mm`, support-free saat cetak FDM)
- `Z = -8.90 .. -7.70`: lantai bawah solid (`1.20 mm`; sisa `0.85 mm` solid di atas deboss `Luna-9`)
- `Z = -7.70 .. -2.60`: ruang baterai **`503048`** (`51.0 x 33.0 x 5.10 mm`)
- `Z = -2.60 .. -2.00`: sekat pelindung drop-in **`0.60 mm`** (`3x 0.20 mm` layer PETG)
- `Z = -2.00 .. 0.00`: ruang socket hot-swap & dioda di bawah PCB
- `Z = 0.00 .. +1.60`: PCB `FR-4`
- `Z = +1.60 .. +5.10`: celah standar MX (`3.50 mm`)
- `Z = +5.10 .. +6.60`: switch plate **`1.50 mm`** (tepat `5.0 mm` dari atas PCB ke atas plate)

## Fitur Utama
- **Tanpa kaki lipat (flat bersih) + undercut 45°:** bagian bawah rata total dengan `4x` dudukan karet bumpon silikon **`Ø8.0 x 0.45 mm`**. Lebih ringan, kokoh, tanpa engsel/pin bergerak.
- **Ruang baterai `503048` (`~600-800 mAh` protected PCM) + sekat pelindung drop-in `0.6 mm`:** pin socket hot-swap & dioda terpisah aman dari sel LiPo. Termasuk jalur kabel diagonal menuju pad `B+/B-`.
- **Plate MX `1.5 mm` wajib terpisah:** `18x` cutout `14.1 x 14.1 mm` + sudut dogbone `0.3 mm`, `4x` standoff terintegrasi, kursi baut **M2.5 countersunk (`FHCS`)** rata dengan plate.
- **4 rongga penghemat bobot open-top** (bebas overhang/bridge, termasuk rongga belakang penuh di bawah `U1/OLED/EXP/EC11`).
- **Akses penuh:** slot saklar power geser depan `MSK12C02-HB2.0` + chamfer jari, lubang tombol `SW_RST` (`Ø6.8 mm`), arch `USB-C`, penutup **MCU snap-on** dengan 3 celah ventilasi `///`, serta area `OLED 0.91"`, `JP1..JP3`, `EXP 2x4`, dan `EC11` terbuka penuh.
- **Branding:** emblem resmi **Luna-9** + wordmark `9sweep / v3 MX LEFT/RIGHT` ter-deboss `0.35 mm` non-mirrored di bawah (`338.00 / 338.00 mm3`, `100.0% solid`) dan logo mini Luna-9 di pojok depan plate.

## Daftar File Produksi (`STEP` & `STL`, preset `503048`)
| File | Qty (1 pasang) | Dimensi (mm) | Estimasi Berat* |
|---|---:|---:|---:|
| `9sweep_v3_mx_bottom_LEFT.{step,stl}` | 1 | `104.3 x 105.0 x 14.1` | `~52.3 g` |
| `9sweep_v3_mx_bottom_RIGHT.{step,stl}` | 1 | `104.3 x 105.0 x 14.1` | `~52.3 g` |
| `9sweep_v3_mx_battery_shield.{step,stl}` | 2 | `56.0 x 38.0 x 0.6` | `~1.2 g/pcs` |
| `9sweep_v3_mx_plate_LEFT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_plate_RIGHT.{step,stl}` | 1 | `104.3 x 88.9 x 5.0` | `~7.2 g` |
| `9sweep_v3_mx_mcu_cover_LEFT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |
| `9sweep_v3_mx_mcu_cover_RIGHT.{step,stl}` | 1 | `40.8 x 25.6 x 8.1` | `~2.6 g` |
| `9sweep_v3_mx_acc_cover_LEFT.{step,stl}` | 1 | `63.5 x 21.2 x 8.1` | `~2.7 g` |
| `9sweep_v3_mx_acc_cover_RIGHT.{step,stl}` | 1 | `63.5 x 21.2 x 8.1` | `~2.7 g` |
| `9sweep_v3_mx_acc_cover_blank_LEFT.{step,stl}` | opsional | `63.5 x 21.2 x 8.1` | `~3.2 g` |
| `9sweep_v3_mx_acc_cover_blank_RIGHT.{step,stl}` | opsional | `63.5 x 21.2 x 8.1` | `~3.2 g` |

*\*Visor kanan presisi (`acc_cover`) duduk sejajar `0.20 mm` di kanan `mcu_cover`, mengikuti kontur stepped plate `M0/I0/N0` dan chamfer diagonal PCB, serta tetap membuka baut `H3` (`>= 1.25 mm`). Tersedia dua opsi: `OLED+EC11` (window bevel `27.0 x 8.2 mm` + lubang `EC11 Ø10.5 mm`) dan `blank` (bar polos motif `///`). Total 1 pasang lengkap dengan `acc_cover OLED+EC11`: `~132.3 g` (`~Rp63.000` max @ 78% PETG).*

## Hardware Tambahan (BOM)
- `8x` Baut **M2.5 x 10 mm** (atau `12 mm`) **countersunk flat-head (`FHCS`)**
- `2x` Baterai LiPo sesuai preset (`503048` / `303048` / `401230`, `3.7 V` protected PCM)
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
# Default (503048, 15.50 mm)
.venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py --battery 503048

# Alternatif lebih tipis (303048 -> 13.55 mm, atau 401230 under-MCU -> 10.40 mm)
.venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py --battery 303048
.venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py --battery 401230

.venv-cad/bin/python cad/9sweep-case-v3-mx/render_preview.py
```
