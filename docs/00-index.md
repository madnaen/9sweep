# 9sweep Documentation Index

**Project Name:** 9sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Split Ergonomic PCB, Reversible, Mature Open-Source Gerber & 3D Case)  
**Tagline:** Custom 36-Key Split Keyboard Build & Keymap Distribution Powered by Mature Chocofi Hardware and Kara (`.kr`) Logic Verification  
**Status:** Blueprint Finalized (Ready for Phase 1)  
**Version:** 1.1.0  
**Updated Date:** 2026-12-30  
**License Target:** Open Source (MIT untuk firmware/kara/docs; menghormati lisensi upstream Chocofi untuk PCB/case)  

---

## Ringkasan Proyek

`9sweep` adalah proyek pengembangan dan kustomisasi split keyboard ergonomis **36 tombol** (3x5 + 3 tombol jempol per sisi) yang **tidak mendesain PCB dari nol**. Proyek ini menggunakan PCB open-source matang **[Chocofi](https://github.com/pashutk/chocofi)** (sudah tersedia Gerber siap cetak dan STL case 3D) sehingga fokus pengerjaan terarah pada:

1. **Daily Driver Cepat & Nyaman:** Keymap ergonomis 36 tombol (QWERTY default + layers produktif + toggle opsional Colemak-DH) dengan opsi cetak 3D case sendiri/remix.
2. **Belajar Perakitan & Firmware:** Menggunakan Gerber resmi Chocofi (hotswap Choc v1, dioda SMD, reversible) dan footprint hybrid (wired RP2040/Pro Micro via TRRS atau wireless nice!nano via BLE/ZMK).
3. **Pengujian Bahasa Kara (`karac 1.1.1`):** Memanfaatkan compiler Kara (`.kr`) untuk memodelkan logika inti keyboard (*matrix scan, debounce, layer switching, tap-hold, combo*), validasi simulasi (`karac sim`), visualisasi digital twin HTML (`karac emit-twin`), dan eksperimen export C99/Arduino (`emit-c`, `emit-ino`).

---

## Daftar Dokumen Blueprint

| No | Dokumen | Deskripsi |
| :--- | :--- | :--- |
| 00 | [00-index.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/00-index.md) | Indeks utama, base hardware Chocofi, ringkasan stack, dan status milestone. |
| 01 | [01-prd.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/01-prd.md) | Product Requirements Document: masalah, scope MVP tanpa desain PCB dari nol, FR/NFR. |
| 02 | [02-user-personas.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/02-user-personas.md) | Profil pengguna target dan user journey dari unduh Gerber hingga daily driver. |
| 03 | [03-system-architecture.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/03-system-architecture.md) | Arsitektur adopsi Chocofi, firmware ZMK/QMK, pipeline Kara (`.kr`), dan struktur repo. |
| 04 | [04-database-schema.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/04-database-schema.md) | Skema matriks 4x5/Corne-compatible, pinout referensi, ERD keymap, dan BOM Chocofi. |
| 05 | [05-design-guidelines.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/05-design-guidelines.md) | Panduan 3D case/print, estetika fisik, serta token UI dan wireframe digital twin. |
| 06 | [06-implementation-roadmap.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/06-implementation-roadmap.md) | Checklist pengerjaan bertahap (Phase 1 s/d Phase 4) tanpa tugas desain KiCad dari nol. |
| 07 | [07-concept-and-bom.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/07-concept-and-bom.md) | Dokumentasi konsep ringkas, review BOM Rupiah lokal (Ferris Sweep 34 vs Chocofi 36), dan daftar komponen tambahan wajib cek. |
| 08 | [08-wangui-configurator-roadmap.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/08-wangui-configurator-roadmap.md) | Pengingat & rencana aplikasi pendamping `9sweep` berbasis Wang (`.wg`) + WanGUI (ganti mode key, editor layer, key tester, export ZMK). |
| 09 | [09-9sweep-keymap-study.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/09-9sweep-keymap-study.md) | Kajian ergonomi & evaluasi matematis keymap `9sweep Vibe v1.0` (2 korpus ID+EN, 3 model biaya, 6 layout, skrip reproduksibel `research/analyze_keymap.py`). |
| 10 | [10-9sweep-keymap-spec.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/10-9sweep-keymap-spec.md) | Spesifikasi lengkap `9sweep Vibe v1.0` (7 layer: `BASE`, `CLMK`, `NAV`, `NUM`, `SYM`, `FN`, `GAME`, combo aman, mod-morph `:/;`, & timing ZMK). |
| 11 | [11-kara-wang-standalone-firmware.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/11-kara-wang-standalone-firmware.md) | Checklist & arsitektur firmware mandiri Kara/Wang di `nRF52840` agar kelak bisa 100% lepas dari ZMK (USB HID, BLE HOGP, Split Sync, NVM, Sleep, UF2). |
| App | [planner/index.html](file:///Users/mac/Developer/OpenSource/naen-sweep/planner/index.html) | Web planner interaktif lokal (Ghostex App / browser): visual 36-key Chocofi, 6 layer, editor & checklist BOM, preset MCU, dan kalkulasi anggaran IDR. |

---

## Quick Summary: Stack & Toolchain

| Komponen | Pilihan Teknis | Status Lokal (`2026-12-30`) |
| :--- | :--- | :--- |
| **Upstream PCB & Plate** | `pashutk/chocofi` Gerber (36-key, reversible, Choc v1 hotswap) | Siap diunduh & dipesan |
| **3D Print Case Base** | STL 2-piece FDM case dari `pashutk/chocofi` (siap cetak/remix) | Siap diunduh & dimodifikasi |
| **MCU Footprint (Hybrid)** | Pro Micro / RP2040 / Sea-Picro (wired) atau nice!nano v2 (wireless) | Terdokumentasi |
| **Logic & Verification** | Kara `.kr` via `karac 1.1.1` (`check`, `sim`, `graph`, `emit-twin`, `emit-c`) | Terpasang (`/Users/mac/.local/bin/karac`) |
| **C Compiler & VCS** | `cc` dan `git` | Terpasang (`karac doctor` OK) |
| **Production Firmware** | ZMK (wireless BLE) dan QMK / Vial (wired USB) | Rencana Phase 3 |
| **Optional CAD Slicer** | OrcaSlicer / PrusaSlicer (untuk cetak STL case) | Sesuai printer / jasa 3D print |
| **Experimental Firmware** | `arduino-cli` + `karac emit-ino` | Opsional (Phase 4) |

---

## Target Milestone

1. **Phase 1:** Inisialisasi repo, struktur folder (`hardware-refs/`, `cad/`, `kara/`, `firmware/`), serta unduh/tautkan Gerber & STL resmi Chocofi.
2. **Phase 2:** Model lengkap logika keyboard di Kara (`sim`, `graph`, `emit-twin`) + persiapan order PCB, komponen BOM, dan remix/penyiapan STL case 3D.
3. **Phase 3:** Konfigurasi firmware produksi (ZMK & QMK/Vial), perakitan fisik Chocofi, uji ketik harian (QWERTY + layer Colemak-DH).
4. **Phase 4:** Dokumentasi open-source lengkap, laporan evaluasi `karac 1.1.1`, serta eksperimen lanjutan `karac emit-ino` pada MCU wired cadangan.
