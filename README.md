# naen-sweep

Custom 36-key split ergonomic keyboard build built on top of the open-source **[Chocofi](https://github.com/pashutk/chocofi)** PCB (reversible, Kailh Choc v1 hotswap, hybrid USB-C / BLE via `nRF52840`), featuring custom parametrically sculpted **`naen-lame v1`** keycaps, a local BOM & CAD web planner (`planner/`), and future **Kara (`.kr`)** hardware-in-the-loop verification.

## Isi Repositori

```text
naen-sweep/
|-- docs/                          # Blueprint & spesifikasi teknis (C.L.E.A.R.)
|-- hardware-refs/chocofi/         # Gerber resmi Chocofi (PCB & plate) + LICENSE CERN-OHL-P v2
|-- cad/
|   |-- chocofi/                   # STL & STEP case Chocofi v1 (13.9x13.9 mm cutout)
|   `-- keycaps/
|       |-- klp-lame/              # STL basis KLP Lame (Choc Stem + Choc Size)
|       |-- generate_naen_lame.py  # Skrip modifier geometri parametrik (stem Z <= 3.35 mm utuh)
|       `-- naen-lame-v1/          # 6 STL siap cetak resin 12K ABS (40 pcs total) + panduan order
`-- planner/
    |-- index.html                 # Web planner + Preview WebGL 3D + editor BOM IDR
    |-- cad-viewer.html            # WebGL STL viewer langsung untuk file asli di disk
    |-- server.mjs                 # Server lokal ringan (auto-save ke planner/plan.json)
    |-- plan.json                  # Daftar belanja, link toko/referensi, harga, dan desain 3D
    `-- icon.svg
```

## Menjalankan Planner & CAD Viewer Lokal

Pastikan Node.js terpasang, lalu jalankan dari root repo:

```bash
node planner/server.mjs
```

- Planner & BOM (auto-save ke `planner/plan.json`): `http://127.0.0.1:4173`
- Real Binary STL CAD Viewer: `http://127.0.0.1:4173/cad`

## Regenerasi Keycaps `naen-lame v1`

```bash
python3 cad/keycaps/generate_naen_lame.py
```

Skrip mengunci penuh zona bawah dan kaki stem Kailh Choc v1 (`Z <= 3.35 mm`, `0.000 mm` berubah) dan memodifikasi permukaan atas dengan *Wave Well* per baris (`R0 -5.5°`, `R1 0°`, `R2 +5.0°`), homing taktil `F/J`, *Thumb Roll*, serta *chevron deboss* di tombol jempol utama.

## Dokumentasi

Mulai dari [docs/00-index.md](docs/00-index.md) untuk PRD, arsitektur, skema matriks/BOM, panduan desain, dan roadmap.

## Atribusi Upstream

- **PCB & Case 3D:** [pashutk/chocofi](https://github.com/pashutk/chocofi) (CERN Open Hardware Licence Version 2 - Permissive, salinan notice tersimpan di `hardware-refs/chocofi/LICENSE.txt`).
- **Basis Keycaps:** [braindefender/KLP-Lame-Keycaps](https://github.com/braindefender/KLP-Lame-Keycaps) (`Choc Stem + Choc Size`).
