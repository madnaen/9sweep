# naen-lame v1 (Calibrated Sculpted Chocofi 36-Key Keycaps)

Set keycaps parametrik turunan **[KLP Lame](https://github.com/braindefender/KLP-Lame-Keycaps)** varian `Choc Stem + Choc Size`, di-generate menggunakan [generate_naen_lame.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/generate_naen_lame.py).

## Basis Data Kalibrasi (Terukur)
- `Saddle.stl` resmi: `slope_Y = 0.00°`, `avgZ = 4.704 mm`, *crown* saddle `+0.24 mm`.
- `Saddle_Tilted.stl` resmi: `slope_Y = +20.29°`, `avgZ = 6.740 mm`.
- Sweet spot multi-level tenting case (**`0°` / `10°` / `18°`**, pitch `0°`):
  - **`R0`:** **`+8.5°`** (~42% dari `20.29°` resmi)
  - **`R1`:** **`0.0°`** (mempertahankan *saddle* netral asli)
  - **`R2`:** **`-7.0°`** (~35% dari `20.29°` resmi)

## Jaminan Geometri
- Zona bawah dan kaki stem Kailh Choc v1 (`Z <= 3.35 mm`): **`0.000 mm` tidak berubah**.
- Ukuran luar: **`17.49 x 16.49 mm`** (aman di spacing Chocofi `18 x 17 mm`).
- Ketebalan dinding tengah atas: **`1.35 - 1.72 mm`** (kuat untuk cetak resin `12K ABS`).

## Daftar File & Jumlah Cetak (Total 40 pcs)

| File STL | Qty | Warna | Modifikasi Geometri | Volume / pcs |
| :--- | :--- | :--- | :--- | :--- |
| `01_R0_TopRow_x12.stl` | 12 (10 + 2 cadangan) | Utama (`ALPHA`) | Wave Well `+8.5°` + lift otomatis `+0.98 mm` | `0.68 ml` |
| `02_R1_HomeRow_x10.stl` | 10 (8 + 2 cadangan) | Utama (`ALPHA`) | Netral `0°` + dish *saddle* seimbang | `0.52 ml` |
| `03_R1_Homing_FJ_x2.stl` | 2 (`F` & `J`) | Aksen (`ACCENT`) | Basis KLP Homing + titik taktil Gaussian | `0.53 ml` |
| `04_R2_BotRow_x10.stl` | 10 (baris bawah) | Utama (`ALPHA`) | Wave Well `-7.0°` + lift otomatis `+0.87 mm` | `0.66 ml` |
| `05_Thumb_Outer_x4.stl` | 4 (jempol luar) | Aksen (`ACCENT`) | Thumb Roll + deboss *dash* tipis (`-0.26 mm`) | `0.57 ml` |
| `06_Thumb_Main_Chevron_x2.stl` | 2 (`SPC` & `BSPC`) | Aksen (`ACCENT`) | Thumb Roll + signature *chevron* deboss (`-0.34 mm`) | `0.57 ml` |

## Ringkasan Biaya (Resin 12K ABS @ Rp3.500/ml)
- Volume murni (40 pcs): **`24.46 ml`**
- Estimasi Chitubox (+28% s/d +55% support): **`31.3 - 37.9 ml`**
- Estimasi harga: **`~Rp110.000 - Rp133.000`**

## Regenerasi dengan Sudut Case Kustom

```bash
python3 cad/keycaps/generate_naen_lame.py --r0-deg 8.5 --r2-deg -7.0 --case-pitch-deg 0.0
```

Jika nanti case v2 memiliki *pitch* depan-belakang (mis. `+5°`), isi `--case-pitch-deg 5` agar seluruh baris otomatis terkompensasi dan tetap aman di batas ketebalan dinding.

## Atribusi Upstream
Basis stem dan kontur awal berasal dari [braindefender/KLP-Lame-Keycaps](https://github.com/braindefender/KLP-Lame-Keycaps).
