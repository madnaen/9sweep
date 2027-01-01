<p align="center">
  <img src="docs/assets/9sweep-luna9-logo.svg" alt="9sweep Luna-9 logo" width="112" />
</p>

# 9sweep

Custom 36-key wireless split ergonomic keyboard (`nRF52840` BLE, Kailh Choc v1 hotswap) dengan desain PCB standalone asli **[`9sweep v3`](hardware/9sweep-pcb-v3/README.md)** (`96.6 x 99.6 mm`, reversible, header OLED ganda `J1L`/`J1R`, encoder `EC11`, power-gate MOSFET, ekspansi `EXP 2x4`, logo **`Luna-9`**), keycaps parametrik **`9sweep-v2 Tactile`**, firmware **ZMK** terotomasi via GitHub Actions, local BOM & CAD web planner (`planner/`), dan arsip desain **v2 / Chocofi** (`cad/9sweep-case-v2/`, `hardware-refs/chocofi/`).

## Isi Repositori

```text
9sweep/
|-- docs/                          # Blueprint & spesifikasi teknis (C.L.E.A.R.) + aset logo Luna-9
|-- hardware/
|   |-- 9sweep-pcb-v3/             # PCB standalone 9sweep v3 (Kailh Choc v1, 96.6x99.6 mm)
|   `-- 9sweep-pcb-v3-mx/          # PCB standalone 9sweep v3 MX (Outemu LP / MX 5-pin, 98.9x99.6 mm)
|-- firmware/
|   `-- zmk-config/                # Konfigurasi ZMK (9sweep_v3 & legacy corne) + build.yaml
|-- orders/                        # Panduan order JLCPCB, keycaps 12K, dan daftar part v3
|-- hardware-refs/chocofi/         # Referensi Gerber Chocofi (LICENSE CERN-OHL-P v2)
|-- cad/
|   |-- chocofi/                   # STL & STEP case Chocofi v1 asli (legacy)
|   |-- edit_chocofi_case.py       # Skrip CadQuery B-Rep editor untuk case v2 (Chocofi)
|   |-- 9sweep-case-v2/            # Case v2 khusus Chocofi (tidak kompatibel dengan PCB v3)
|   `-- keycaps/
|       |-- klp-lame/              # STL basis KLP Lame (Choc Stem + Choc Size)
|       |-- generate_9sweep_v2.py  # Generator spherical bowl kontinu + thumb fan + ripple 12K + 9
|       |-- 9sweep-v2/             # 4 file plate STL siap cetak (36 pcs / 27.04 ml murni, kode dalam)
|       |-- generate_9sweep_lame.py # Generator v1 (fallback per baris)
|       `-- 9sweep-lame-v1/        # 6 STL v1 (40 pcs total) + panduan order
|-- research/                      # Kajian matematis keymap (analyze_keymap.py, prompts_benchmark.txt, results.json)
`-- planner/
    |-- styles.css                 # Design system bersama (Obsidian dark / Drafting Bone light)
    |-- index.html                 # Page 1: Planner, anggaran IDR, daftar belanja & panduan rakit
    |-- playground.html            # Page 2: Cara kerja 36-key, typing sandbox, combo & matriks 4x5
    |-- cad-viewer.html            # Page 3: Real WebGL binary STL viewer + tombol salin chat seller
    |-- server.mjs                 # Server lokal ringan (auto-save ke planner/plan.json)
    |-- plan.json                  # Daftar belanja, link toko/referensi, harga, dan catatan
    `-- icon.svg
```

## Menjalankan Planner, Playground & CAD Viewer Lokal

Pastikan Node.js terpasang, lalu jalankan dari root repo:

```bash
node planner/server.mjs
```

- **Planner & BOM** (auto-save ke `planner/plan.json`): `http://127.0.0.1:4173/`
- **Cara Kerja & Playground** (live typing + combo + matriks 4x5): `http://127.0.0.1:4173/playground`
- **CAD STL Viewer** (WebGL asli + compare `Saddle_Tilted`): `http://127.0.0.1:4173/cad`

## Regenerasi Case `9sweep-case-v2` (CadQuery B-Rep)

Mengedit langsung `cad/chocofi/bottom.step` dan `top.step` sambil menjaga siluet ramping asli **`116.5 x 95.2 mm`**, seluruh 6 *screw boss*, lantai dalam, dan 18 cutout switch `13.9x13.9 mm`. Membulatkan langsung seluruh **sudut tajam 90° luar** (`16/16` di `bottom.step` dan `16/16` termasuk *inner lip* konsentris di `top.step`, `R=1.2–2.5 mm`, overlap `0.0000 mm3`), menambahkan **2 engsel belakang FDM-safe** arah depan-belakang (`14.4 x 15.0 x 3.0 mm`, jarak `68.0 mm`, kaki `2.6 mm`, `L1: 3.86° / 4.34 mm` dan `L2: 7.80° / 8.90 mm`, lubang pin `Ø2.0 mm` untuk filamen PETG `1.75 mm` atau kawat `1.5 mm`), puck stabilizer `Ø8.0 mm`, deboss `9sweep` + `github.com/madnaen/9sweep` (`3.3 pt bold`) di bawah, serta **visor terpadu MCU + TRRS bersih ala Apple** (`21.6 x 51.0 mm`, tanpa rail luar & tanpa lubang teks di atas, sudut rounded `R=3.8/2.6 mm`, **logo `9` kecil timbul** `4.6 pt` di pojok kanan atas, *snap skirt* dalam `36.0 mm`, lubang pill USB-C presisi `9.80 x 4.00 mm` dengan *lead-in flare*, bukaan samping TRRS `6.8 x 5.4 mm` pas `MJ-4PP-9`, aman `ResetSW`, `solids=1`, `~45.0 g` total PETG):

```bash
.venv-cad/bin/python cad/edit_chocofi_case.py
```

## Regenerasi Keycaps `9sweep-v2` (Spherical Bowl + Thumb Fan + `9`)

```bash
.venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py
```

Turunan `KLP Lame` khusus Resin SLA 12K dengan **3 pilihan preset** (`--preset clean | tactile | signature`): **continuous spherical bowl** 15 tombol per sisi (kalibrasi tilt `0 / 3.86 / 7.80°` + *column canting* `Rx=460 mm`), 1 micro-dot `F/J`, **continuous thumb fan**, logo **`9`** non-mirror (`recessed` / `raised`), opsi motif `dash`/`chevron` di `T0/T2`, opsi **micro-wave grip** (`0 / 0.028 / 0.055 mm`), dan **kode identitas cekung** `L00..L42`, `R00..R42`, `LT0..RT2` di langit-langit dalam (`0.24 mm`, sisa atap `>= 0.66 mm`, `27.02-27.04 ml` murni, `~Rp121k-147k` di `@Rp3.500/ml`).

## Regenerasi Keycaps `9sweep-lame v1` (Fallback)

```bash
python3 cad/keycaps/generate_9sweep_lame.py
```

Skrip mengunci penuh zona bawah dan kaki stem Kailh Choc v1 (`Z <= 3.35 mm`, `0.000 mm` berubah) dan memodifikasi permukaan atas terkalibrasi dari `Saddle.stl` & `Saddle_Tilted.stl` (`R0 +8.5°`, `R1 0.0°`, `R2 -7.0°`), homing taktil `F/J`, *Thumb Roll*, serta *chevron deboss* di tombol jempol utama.

## Dokumentasi

Mulai dari [docs/00-index.md](docs/00-index.md) untuk PRD, arsitektur, skema matriks/BOM, panduan desain, dan roadmap.

## Atribusi Upstream

- **PCB & Case 3D:** [pashutk/chocofi](https://github.com/pashutk/chocofi) (CERN Open Hardware Licence Version 2 - Permissive, salinan notice tersimpan di `hardware-refs/chocofi/LICENSE.txt`).
- **Basis Keycaps:** [braindefender/KLP-Lame-Keycaps](https://github.com/braindefender/KLP-Lame-Keycaps) (`Choc Stem + Choc Size`).
