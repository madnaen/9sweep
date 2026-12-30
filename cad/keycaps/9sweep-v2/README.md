# 9sweep-v2 Keycaps (3 Pilihan Preset + Kode Dalam)

Set keycaps parametrik kustom untuk **Resin SLA 12K ABS**, turunan **[KLP Lame](https://github.com/braindefender/KLP-Lame-Keycaps)** (`Choc Stem + Choc Size`), di-generate lewat [generate_9sweep_v2.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/generate_9sweep_v2.py).

## Perbandingan 3 Preset

Semua preset sudah memakai **Continuous Spherical Bowl** (kalibrasi tilt `0 / 3.86 / 7.80°`), **1 micro-dot `F/J`**, **Continuous Thumb Fan**, dan **kode identitas cekung di langit-langit dalam (`L00..L42`, `R00..R42`, `LT0..RT2`)**.

| Preset | Lokasi STL | Alpha Surface | `T0` (Luar) | `T1` (Utama) | `T2` (Dalam) | Resin Murni |
|---|---|---|---|---|---|---:|
| **`clean`** *(rekomendasi harian)* | `variants/clean/` (4 plate lengkap) | Polos mulus (tanpa ripple) | Dash cekung `-0.26 mm` | **`9` cekung `-0.28 mm`** | Dash cekung `-0.26 mm` | `27.02 ml` |
| **`tactile`** *(paling beda tiap jempol)* | `variants/tactile/` (accent plates)* | Ripple tipis `0.028 mm` | Dash cekung `-0.26 mm` | **`9` cekung `-0.28 mm`** | Chevron cekung `-0.28 mm` | `~27.03 ml` |
| **`signature`** *(default folder ini)* | `./` (4 plate lengkap) | Ripple `0.055 mm` | Polos | **`9` timbul `+0.34 mm`** | Polos | `27.04 ml` |

*\*Plate alpha `tactile` (`ripple 0.028 mm`) bisa langsung di-generate lewat CLI di bawah tanpa bikin repo penuh duplikat file besar.*

## Cara Generate Preset atau Kombinasi Custom

```bash
# Preset bawaan
.venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py --preset clean
.venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py --preset tactile
.venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py --preset signature

# Kombinasi bebas (contoh: polos mulus + T0 dash + T1 9 cekung + T2 chevron)
.venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py \
  --ripple 0.0 --thumb-outer dash --nine-style recessed --thumb-inner chevron \
  --out-dir cad/keycaps/9sweep-v2/variants/custom
```

## Peta Kode Bagian Dalam (Dilihat dari Atas Saat Dipasang)

Kode diukir **cekung `0.24 mm` ke atas** di strip belakang langit-langit dalam (`Z=3.30 -> 3.54 mm, Y=+2.85..+5.35 mm`, sisa atap `>= 0.66 mm`, bebas tabrakan switch Choc v1). Strip kode selalu berada di sisi belakang/atas keycap dan terbaca normal kiri-ke-kanan saat keycap dibalik menghadap mata.

### Tangan Kiri (`LEFT`)

| Baris | Col 0 (Pinky) | Col 1 (Manis) | Col 2 (Tengah) | Col 3 (Telunjuk) | Col 4 (Dalam) |
|---|---|---|---|---|---|
| **Row 0 (Atas)** | `L00` | `L10` | `L20` | `L30` | `L40` |
| **Row 1 (Home)** | `L01` | `L11` | `L21` | **`L31`** *(F, aksen dot)* | `L41` |
| **Row 2 (Bawah)** | `L02` | `L12` | `L22` | `L32` | `L42` |
| **Thumb (Aksen)** | - | - | `LT0` *(luar)* | **`LT1`** *(utama, `9`)* | `LT2` *(dalam)* |

### Tangan Kanan (`RIGHT`)

| Baris | Col 4 (Dalam) | Col 3 (Telunjuk) | Col 2 (Tengah) | Col 1 (Manis) | Col 0 (Pinky) |
|---|---|---|---|---|---|
| **Row 0 (Atas)** | `R40` | `R30` | `R20` | `R10` | `R00` |
| **Row 1 (Home)** | `R41` | **`R31`** *(J, aksen dot)* | `R21` | `R11` | `R01` |
| **Row 2 (Bawah)** | `R42` | `R32` | `R22` | `R12` | `R02` |
| **Thumb (Aksen)** | `RT2` *(dalam)* | **`RT1`** *(utama, `9`)* | `RT0` *(luar)* | - | - |

## Daftar 4 File Siap Kirim ke Toko Resin 12K (Total 36 pcs)

| File STL | Jumlah | Warna | Keterangan |
|---|---:|---|---|
| `01_Alpha_Bowl_14_LEFT.stl` | 14 pcs (1 plate) | Utama (Ivory ABS) | Alpha kiri (`L00..L42`, tanpa `L31`) |
| `02_Alpha_Bowl_14_RIGHT.stl` | 14 pcs (1 plate) | Utama (Ivory ABS) | Alpha kanan (`R00..R42`, tanpa `R31`) |
| `03_Accent_FJ_Thumb_4_LEFT.stl` | 4 pcs (1 plate) | Aksen (Vermilion / Slate) | `L31` dot + `LT0..LT2` (`LT1` = `9`) |
| `04_Accent_FJ_Thumb_4_RIGHT.stl` | 4 pcs (1 plate) | Aksen (Vermilion / Slate) | `R31` dot + `RT0..RT2` (`RT1` = `9`) |

- **Volume resin murni:** `27.02 - 27.04 ml`
- **Estimasi Chitubox (+28%..+55% support):** `34.6-41.9 ml` (`~Rp121.000 - Rp146.700` @ Rp3.500/ml)
- **Catatan seller:** Jangan ubah skala dan jangan taruh support di dalam kaki stem Choc v1 maupun area teks kode langit-langit dalam. Boleh di-rotate `35-45°` di slicer untuk hasil permukaan paling halus.
