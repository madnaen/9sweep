# naen-sweep

Custom 36-key split ergonomic keyboard build built on top of the open-source **[Chocofi](https://github.com/pashutk/chocofi)** PCB (reversible, Kailh Choc v1 hotswap, hybrid USB-C / BLE via `nRF52840`), featuring a B-Rep edited case with integrated 2-level foldable kickstand feet (`cad/naen-case-v2/`), custom parametrically sculpted **`naen-lame v1`** keycaps, a local BOM & CAD web planner (`planner/`), and future **Kara (`.kr`)** hardware-in-the-loop verification.

## Isi Repositori

```text
naen-sweep/
|-- docs/                          # Blueprint & spesifikasi teknis (C.L.E.A.R.)
|-- hardware-refs/chocofi/         # Gerber resmi Chocofi (PCB & plate) + LICENSE CERN-OHL-P v2
|-- cad/
|   |-- chocofi/                   # STL & STEP case Chocofi v1 asli (13.9x13.9 mm cutout)
|   |-- edit_chocofi_case.py       # Skrip CadQuery B-Rep editor langsung dari bottom.step & top.step
|   |-- naen-case-v2/              # Case v2 (LEFT/RIGHT terpisah, kaki lipat L1/L2, cover MCU) + preview
|   `-- keycaps/
|       |-- klp-lame/              # STL basis KLP Lame (Choc Stem + Choc Size)
|       |-- generate_naen_lame.py  # Skrip modifier geometri parametrik (stem Z <= 3.35 mm utuh)
|       `-- naen-lame-v1/          # 6 STL siap cetak resin 12K ABS (40 pcs total) + panduan order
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

## Regenerasi Case `naen-case-v2` (CadQuery B-Rep)

Mengedit langsung `cad/chocofi/bottom.step` dan `top.step` tanpa merusak toleransi baut, lantai dalam, dan cutout switch `13.9x13.9 mm`. Menambahkan 2 engsel belakang micro arah depan-belakang (`13.0 x 14.0 x 2.2 mm`, jarak `68.0 mm`, kaki `L1: 3.96° / 4.45 mm` dan `L2: 7.81° / 8.90 mm`, pin kawat `0.9-1.0 mm`), puck stabilizer `Ø8.0 mm` dengan recess bumpon `Ø6.6 mm`, deboss `NAEN-SWEEP`, serta cover pelindung MCU minimalis (`8.0 mm` di atas deck, muat `401230` + `SuperMini`, arch USB-C, 2 celah tipis sejajar, `~43.6 g` total PETG):

```bash
.venv-cad/bin/python cad/edit_chocofi_case.py
```

## Regenerasi Keycaps `naen-lame v1`

```bash
python3 cad/keycaps/generate_naen_lame.py
```

Skrip mengunci penuh zona bawah dan kaki stem Kailh Choc v1 (`Z <= 3.35 mm`, `0.000 mm` berubah) dan memodifikasi permukaan atas terkalibrasi dari `Saddle.stl` & `Saddle_Tilted.stl` (`R0 +8.5°`, `R1 0.0°`, `R2 -7.0°`), homing taktil `F/J`, *Thumb Roll*, serta *chevron deboss* di tombol jempol utama.

## Dokumentasi

Mulai dari [docs/00-index.md](docs/00-index.md) untuk PRD, arsitektur, skema matriks/BOM, panduan desain, dan roadmap.

## Atribusi Upstream

- **PCB & Case 3D:** [pashutk/chocofi](https://github.com/pashutk/chocofi) (CERN Open Hardware Licence Version 2 - Permissive, salinan notice tersimpan di `hardware-refs/chocofi/LICENSE.txt`).
- **Basis Keycaps:** [braindefender/KLP-Lame-Keycaps](https://github.com/braindefender/KLP-Lame-Keycaps) (`Choc Stem + Choc Size`).
