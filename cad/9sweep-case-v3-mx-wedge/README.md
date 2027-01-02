# 9sweep v3 MX Wedge Case (`3.05°`, `303048` Rear Bay)

Varian case ergonomis **miring bawaan `3.05°`** untuk PCB **`9sweep v3 MX`** dengan bagian bawah rata miring penuh (**tanpa kaki lipat, tanpa goyang/rocker**). Re-use langsung `PCB` silhouette, `1.5 mm` MX switch plate, dan snap-on MCU cover dari [`cad/9sweep-case-v3-mx/`](../9sweep-case-v3-mx/).

## Kenapa Wedge?
- **Tepi depan (area jempol / pergelangan tangan):** tipis **`10.20 mm`** (sebelum keycap)
- **Tepi belakang (area MCU / OLED / EC11):** **`15.50 mm`**
- **Sudut ketik bawaan:** **`3.05°`** (`atan(5.30 / 99.6)`)
- **Posisi baterai `303048` (`3.0 x 30 x 48 mm`):** di **strip belakang** `X = 38.0 .. 88.0`, `Y = 63.0 .. 94.5` (kanan antena `nRF52840`, bebas boss `H3`), dengan sekat pelindung drop-in `0.60 mm`.
- **Lantai solid terverifikasi:**
  - Depan kantong baterai (`Y = 63.0`): **`1.20 mm`** (`150.00 / 150.00 mm3`, `100.0% solid`)
  - Belakang kantong baterai (`Y = 94.5`): **`2.88 mm`**
  - Di atas deboss `Luna-9`: **`129.60 / 129.60 mm3` (`100.0% solid`)**

## Catatan Perakitan
- Potong rata ujung pin **`EXP 2x4`** dan **`EC11`** di bawah PCB sebelum memasang `battery_shield` `0.6 mm` di atas baterai `303048`.
- **Hardware tambahan:** `8x M2.5 x 10-12 mm FHCS`, `2x LiPo 303048` (`3.7 V` protected PCM), `8x` bumpon silikon `Ø8 mm`.
- **Estimasi cetak (`78%` PETG @ `Rp480/g`):** **`~105.0 g`** (`~Rp50.000`).

## File Produksi (`STEP` & `STL`)
- `9sweep_v3_mx_wedge_bottom_{LEFT,RIGHT}.{step,stl}` (`x1` masing-masing, `~41.5 g/pcs`)
- `9sweep_v3_mx_wedge_battery_shield.{step,stl}` (`x2`, `~1.1 g/pcs`)
- `9sweep_v3_mx_wedge_plate_{LEFT,RIGHT}.{step,stl}` (`x1` masing-masing, `~7.2 g/pcs`)
- `9sweep_v3_mx_wedge_mcu_cover_{LEFT,RIGHT}.{step,stl}` (`x1` masing-masing, `~2.6 g/pcs`)
- `9sweep_v3_mx_wedge_assembly_desk_LEFT.stl` (preview posisi duduk rata di meja dengan sudut `3.05°`)

## Rebuild
```bash
.venv-cad/bin/python cad/9sweep-case-v3-mx-wedge/generate_wedge.py
.venv-cad/bin/python cad/9sweep-case-v3-mx-wedge/render_preview.py
```

Preview: [`preview/9sweep_v3_mx_wedge_overview.png`](preview/9sweep_v3_mx_wedge_overview.png)
