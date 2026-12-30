# naen-case v1 (Custom Multi-Level Tenting Cradle Wedges)

Cradle tenting kustom yang di-slice langsung dari kontur luar asli [cad/chocofi/bottom.stl](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/chocofi/bottom.stl) menggunakan [generate_naen_case.py](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/generate_naen_case.py).

`top.stl` dan `bottom.stl` bawaan Chocofi **0.000 mm tidak diubah** sehingga kompatibilitas PCB, hotswap socket, dan lubang baut tetap terjamin.

## Jaminan Geometri & Kecocokan
- **Watertight 2-manifold:** `bad_edges = 0` di seluruh 4 file STL (siap langsung masuk Bambu Studio / OrcaSlicer / PrusaSlicer tanpa error).
- **Slip-fit pocket:** kontur asli Chocofi + clearance `+0.45 mm` sekeliling agar `bottom.stl` mudah masuk dan tidak goyang.
- **Retention rim:** dinding bibir tebal `2.20 mm` setinggi `2.40 mm` di atas bidang miring agar keyboard tidak meluncur saat mengetik cepat (bahkan di sudut `18°`).
- **Tanpa support:** alas bawah rata sempurna (`Z = 0.000 mm`).
- **Kiri & Kanan terpisah:** tidak perlu khawatir salah *mirror* di jasa 3D print.

## Daftar File & Estimasi Berat PETG

| File STL | Sudut | Ukuran (mm) | Vol Solid | Estimasi PETG (10-12% gyroid) | Estimasi Biaya (`Rp480/g`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `naen_wedge_10deg_LEFT.stl` | `10°` | `121.8 x 100.5 x 27.1` | `137.8 cm3` | `~53 g` | `~Rp25.000` |
| `naen_wedge_10deg_RIGHT.stl` | `10°` | `121.8 x 100.5 x 27.1` | `137.8 cm3` | `~53 g` | `~Rp25.000` |
| `naen_wedge_18deg_LEFT.stl` | `18°` | `121.8 x 100.5 x 45.2` | `227.0 cm3` | `~86 g` | `~Rp41.500` |
| `naen_wedge_18deg_RIGHT.stl` | `18°` | `121.8 x 100.5 x 45.2` | `227.0 cm3` | `~86 g` | `~Rp41.500` |

> Tips hemat: minta **infill `Lightning` atau `Gyroid 8-10%`** + `3 walls` agar bobot lebih ringan dan biaya cetak jauh lebih turun.

## Regenerasi dengan Sudut Kustom

```bash
python3 cad/generate_naen_case.py --angles 10,18 --clearance 0.45 --rim-w 2.2 --rim-h 2.4
```

## Sinkronisasi dengan Keycaps `naen-lame v1`
Level `0°` (hanya `bottom.stl`), `10°` (wedge harian), dan `18°` (coding panjang) adalah rentang desain tempat keycaps [naen-lame v1](file:///Users/mac/Developer/OpenSource/naen-sweep/cad/keycaps/naen-lame-v1/README.md) (`R0 +8.5°`, `R1 0°`, `R2 -7.0°`) dikalibrasi.
