# Implementation Roadmap & Sprint Checklist

**Project Name:** naen-sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Mature PCB & 3D Case)  
**Execution Target:** Simulasi Kara + Order Hardware + Firmware Siap Pakai dalam 3-4 minggu  
**Updated Date:** 2026-12-30  

---

## Phase 1: Foundation & Upstream Hardware Setup
- [ ] Inisialisasi repository git di `/Users/mac/Developer/OpenSource/naen-sweep` dan buat `.gitignore`.
- [ ] Buat struktur folder proyek: `hardware-refs/`, `cad/`, `kara/`, `firmware/zmk-config/`, `firmware/qmk-config/`.
- [ ] Buat `README.md` root dengan ringkasan proyek, atribusi lisensi ke `pashutk/chocofi`, dan link ke `docs/00-index.md`.
- [ ] Verifikasi ulang `karac doctor` (`cc`, `git`, `karac 1.1.1`) dan siapkan skrip otomasi cek/build Kara.
- [ ] Tentukan varian rakit pertama: **Wired (RP2040/Pro Micro + TRRS)** atau **Wireless (nice!nano v2 + LiPo)**.
- [ ] Unduh/catat versi referensi resmi Gerber PCB dan STL 2-piece case dari `pashutk/chocofi` ke `hardware-refs/` dan `cad/`.

---

## Phase 2: Kara Core Logic Model & Order Hardware / 3D Print
- [ ] Tulis model logika inti keyboard `kara/naen_sweep.kr` (36 tombol, debounce 5 ms, layer state machine `BASE/COLEMAK/NAV/NUM/SYM/FN`, dan combo utama).
- [ ] Jalankan `karac fmt --check`, `karac check --strict --json`, dan `karac sim --json` hingga seluruh skenario uji lulus (tap, bounce reject, hold-layer, combo).
- [ ] Generate visualisasi `karac graph` (Mermaid) dan `karac emit-twin` (1-file HTML digital twin) serta catat hasil uji/temuan bahasa Kara.
- [ ] Pesan PCB Chocofi (minimum 5 pcs, FR-4 1.6 mm, matte black) ke jasa pabrik PCB menggunakan Gerber resmi upstream.
- [ ] Beli seluruh komponen sesuai tabel BOM di [04-database-schema.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/04-database-schema.md) (switch Choc v1, hotswap socket, dioda SMD 1N4148, keycaps, MCU, socket header).
- [ ] Cetak 3D case 2-piece (`cad/`) menggunakan printer FDM atau jasa 3D print lokal (PLA+/PETG).

---

## Phase 3: Production Firmware, Assembly & Daily Driver Testing
- [ ] Buat konfigurasi `firmware/zmk-config/` untuk build wireless (`nice!nano v2`, kompatibel Chocofi/Corne 5-col) dengan QWERTY default + toggle Colemak-DH.
- [ ] Buat konfigurasi `firmware/qmk-config/` untuk build wired (`RP2040` / `Pro Micro` + Vial) yang sinkron dengan keymap & timing di model Kara.
- [ ] Rakit fisik sepasang Chocofi: solder dioda SMD (cek arah katoda), hotswap socket, reset switch, socket header MCU, dan uji kontinuitas multimeter.
- [ ] Pastikan keamanan daya: untuk wireless, cek polaritas `B+`/`B-` dan **jangan memasang kabel TRRS**.
- [ ] Flash firmware, pasang case 3D & rubber bumpons, lalu uji seluruh 36 tombol.
- [ ] Pakai sebagai daily driver minimal 1 minggu dan catat penyesuaian keymap/timing yang meningkatkan kecepatan mengetik.

---

## Phase 4: Open-Source Release & Kara Baremetal Experiment (Stretch Goal)
- [ ] Pasang `arduino-cli` untuk menguji jalur eksperimen **Opsi B**.
- [ ] Gunakan `karac emit-c` dan `karac emit-ino --header` untuk menguji logika keyboard hasil Kara pada MCU wired cadangan.
- [ ] Tulis laporan evaluasi teknis `karac 1.1.1` pada studi kasus keyboard 36-key.
- [ ] Rapikan remix case 3D (bila ada modifikasi), dokumentasi foto build, build guide, dan tag rilis `v1.0.0` di GitHub.
