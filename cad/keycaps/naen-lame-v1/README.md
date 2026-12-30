# naen-lame v1 (Custom Sculpted Chocofi 36-Key Keycaps)

Set keycaps parametrik turunan **[KLP Lame](https://github.com/braindefender/KLP-Lame-Keycaps)** varian `Choc Stem + Choc Size`, di-generate menggunakan [generate_naen_lame.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/generate_naen_lame.py).

## Jaminan Geometri
- Zona bawah dan kaki stem Kailh Choc v1 (`Z <= 3.35 mm`): **`0.000 mm` tidak berubah**.
- Ukuran luar: **`17.49 x 16.49 mm`** (aman di spacing Chocofi `18 x 17 mm`).
- Ketebalan dinding tengah atas: **`1.37 - 1.52 mm`** (kuat untuk cetak resin `12K ABS`).

## Daftar File & Jumlah Cetak (Total 40 pcs)

| File STL | Qty | Warna | Modifikasi Geometri | Volume / pcs |
| :--- | :--- | :--- | :--- | :--- |
| `01_R0_TopRow_x12.stl` | 12 (10 + 2 cadangan) | Utama (`ALPHA`) | Wave Well `-5.5°` menghadap jari + lift `+0.55 mm` | `0.59 ml` |
| `02_R1_HomeRow_x10.stl` | 10 (8 + 2 cadangan) | Utama (`ALPHA`) | Netral `0°` + dish *saddle* seimbang | `0.52 ml` |
| `03_R1_Homing_FJ_x2.stl` | 2 (`F` & `J`) | Aksen (`ACCENT`) | Basis KLP Homing + titik taktil Gaussian | `0.53 ml` |
| `04_R2_BotRow_x10.stl` | 10 (baris bawah) | Utama (`ALPHA`) | Wave Well `+5.0°` menghadap jari menekuk | `0.57 ml` |
| `05_Thumb_Outer_x4.stl` | 4 (jempol luar) | Aksen (`ACCENT`) | Thumb Roll + deboss *dash* tipis (`-0.26 mm`) | `0.58 ml` |
| `06_Thumb_Main_Chevron_x2.stl` | 2 (`SPC` & `BSPC`) | Aksen (`ACCENT`) | Thumb Roll + signature *chevron* deboss (`-0.34 mm`) | `0.57 ml` |

## Ringkasan Biaya (Resin 12K ABS @ Rp3.500/ml)
- Volume murni (40 pcs): **`22.50 ml`**
- Estimasi Chitubox (+28% s/d +55% support): **`28.8 - 34.9 ml`**
- Estimasi harga: **`~Rp101.000 - Rp122.000`**

## Catatan Cetak untuk Seller
- Gunakan resin **`ABS`** (atau `Hard Tough Resin`).
- Hindari menempatkan ujung *support* di bagian dalam kaki stem Choc v1.
- Untuk `01_R0_TopRow` & `04_R2_BotRow`, pasang sesuai arah kemiringan baris (sisi lebih tinggi menghadap ke luar untuk `R0`, dan menghadap ke dalam/jari untuk `R2`).

## Atribusi Upstream
Basis stem dan kontur awal berasal dari [braindefender/KLP-Lame-Keycaps](https://github.com/braindefender/KLP-Lame-Keycaps).
