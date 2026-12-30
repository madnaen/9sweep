# naen-kickstand v1 (2-Level Foldable Flip-Out Feet)

Kaki lipat **2 level** ala keyboard mekanikal modern (bisa dilipat rata saat dibawa, dan dibuka ke Level 1 atau Level 2 saat mengetik), di-generate dari [generate_naen_kickstand.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/generate_naen_kickstand.py).

Ditempel di bawah [cad/chocofi/bottom.stl](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/chocofi/bottom.stl) pakai **3M VHB double tape** (tanpa mengebor atau mengubah `top.stl` / `bottom.stl` asli Chocofi).

## Daftar File (Cetak 2x Semua -> Total ~11.5 g PETG / ~Rp5.500!)

| File STL | Qty | Ukuran (mm) | Fungsi |
| :--- | :--- | :--- | :--- |
| `naen_kickstand_bracket.stl` | `2 pcs` | `56.0 x 16.0 x 8.2` | Dudukan engsel 2-slot + bevel + detent + stopper `90°` + lubang as `2.36 mm` |
| `naen_kickstand_leg_L1_15mm.stl` | `2 pcs` | `21.2 x 17.8 x 4.9` | **Level 1 (`15 mm`):** grip ridges + pull lip (`~8°` tent / `~10°` tilt) |
| `naen_kickstand_leg_L2_25mm.stl` | `2 pcs` | `21.2 x 27.8 x 4.9` | **Level 2 (`25 mm`):** grip ridges + pull lip (`~13°` tent / `~17°` tilt) |
| `naen_kickstand_assembled_preview.stl` | *Preview saja* | `56.0 x 19.8 x 30.1` | Jangan dicetak — khusus preview di `/cad` (`L1` terlipat + `L2` terbuka `90°`) |

## Jaminan Geometri & Perakitan
- **Watertight 2-manifold:** `bad_edges = 0` di semua 3 file STL.
- **Ruang ayun engsel:** pusat as `Z = 5.1 mm`, radius kepala kaki `2.8 mm`, sisa celah bersih **`+0.5 mm`** dari pelat dasar (`Z = 1.8 mm`) sehingga berputar mulus tanpa mentok.
- **Stopper `90°`:** jarak palang penahan `2.1 mm` dari pusat as (setengah tebal kaki `2.0 mm`) agar kaki berhenti tegak saat dibuka.
- **As engsel:** masukkan potongan **filamen PETG `1.75 mm`** (panjang ~`58 mm`, ujungnya dilelehkan tipis atau ditetes lem) atau **baut panjang / kawat `M2`**.
- **Tanpa support:** semua file sudah pada orientasi cetak datar (`Z = 0`).

## Posisi Pemasangan (Pilih Salah Satu Sesuai Selera)
- **Tenting (miring kiri-kanan):** tempel di sepanjang tepi dalam `bottom.stl` (ruang datar `83.6 mm`).
- **Keyboard biasa (miring depan-belakang):** tempel di sepanjang tepi belakang `bottom.stl` (ruang datar `96.8 mm`).

*(Alternatif logam ultra-tipis: bila nanti ingin kekuatan engsel metal siap pakai, di Shopee/Tokopedia juga tersedia **flip-out aluminum keyboard riser 2-level** tempel 3M sekitar Rp15rb - Rp30rb/pasang.)*
