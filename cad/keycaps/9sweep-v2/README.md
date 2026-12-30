# 9sweep-v2 Keycaps (Continuous Spherical Bowl + Thumb Fan + ID Codes)

Set keycaps parametrik kustom untuk **Resin SLA 12K ABS**, turunan **[KLP Lame](https://github.com/braindefender/KLP-Lame-Keycaps)** (`Choc Stem + Choc Size`), di-generate lewat [generate_9sweep_v2.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/generate_9sweep_v2.py).

## Yang Unik (Nggak Ada di Pasaran)

1. **Continuous Spherical Bowl (28 keycaps utama):** tiap tombol di 3x5 kiri & kanan punya kemiringan X/Y dan tinggi Z unik hasil fungsi parabola kontinu (kalibrasi untuk tilt case `0 / 3.86 / 7.80°`, *column canting* ala Dactyl).
2. **Micro-Wave Top Grip Texture:** riak konsentris mikro `0.055 mm` (pitch `1.15 mm`) dengan *conformal local subdivision* (`edge <= 0.21 mm`) supaya gelombang tetap halus di SLA 12K.
3. **Minimal Tactile Code:** 1 micro-dot dome (`Ø1.25 mm`, `+0.30 mm`) di `F` dan `J`.
4. **Continuous Thumb Fan + Twin Raised `9`:** 6 tombol jempol membentuk kurva landai menyambung, dengan logo **`9` timbul** (`+0.34 mm`, non-mirror di kiri & kanan, mesh lokal `edge <= 0.14 mm`) di 2 tombol jempol utama.
5. **Internal Keycap ID Codes (`L00..L42`, `R00..R42`, `LT0..RT2`):** ukir cekung **`0.24 mm` ke atas** di langit-langit dalam strip belakang (`Z=3.30 mm, Y=+2.85..+5.35 mm`, sisa atap `>= 0.66 mm`, 100% bebas tabrakan switch Choc v1). Sekaligus jadi penanda orientasi: **strip kode selalu = sisi belakang/atas keycap**, dan terbaca normal saat keycap dibalik menghadap ke atas.

## Peta Kode Bagian Dalam (Dilihat dari Atas Saat Dipasang)

Kolom `0` = jari kelingking (paling luar), kolom `4` = telunjuk dalam. Baris `0` = paling atas, baris `2` = paling bawah.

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

| File STL | Jumlah | Triangles | Warna | Keterangan |
|---|---:|---:|---|---|
| `01_Alpha_Bowl_14_LEFT.stl` | 14 pcs (1 plate) | 815.500 | Utama (Ivory ABS) | Alpha kiri (`L00..L42`, tanpa `L31`) |
| `02_Alpha_Bowl_14_RIGHT.stl` | 14 pcs (1 plate) | 815.500 | Utama (Ivory ABS) | Alpha kanan (`R00..R42`, tanpa `R31`) |
| `03_Accent_FJ_Thumb_4_LEFT.stl` | 4 pcs (1 plate) | 248.108 | Aksen (Vermilion / Slate) | `L31` dot + `LT0..LT2` (`LT1` = `9`) |
| `04_Accent_FJ_Thumb_4_RIGHT.stl` | 4 pcs (1 plate) | 248.108 | Aksen (Vermilion / Slate) | `R31` dot + `RT0..RT2` (`RT1` = `9`) |

- **Volume resin murni:** `20.88 ml`
- **Estimasi Chitubox (+28%..+55% support):** `26.7-32.4 ml` (`~Rp93.500 - Rp113.300` @ Rp3.500/ml)
- **Catatan seller:** Jangan ubah skala dan jangan taruh support di dalam kaki stem Choc v1 maupun area teks kode langit-langit dalam. Boleh di-rotate `35-45°` di slicer untuk hasil permukaan paling halus.
