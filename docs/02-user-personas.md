# User Personas & User Journey Map

**Project Name:** naen-sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Split)  
**Version:** 1.1.0  
**Updated Date:** 2026-12-30  

---

## 1. Profil Persona

### Persona 1: Pembelajar Split Keyboard & Daily Driver (Primary)
- **Peran:** Software engineer yang mengetik dan coding 6-10 jam sehari.
- **Latar Belakang:** Belum pernah mencoba Ferris Sweep atau merancang PCB; ingin keyboard 36-key yang langsung jadi dan matang secara hardware supaya bisa fokus ke kenyamanan mengetik, perakitan, firmware, dan eksperimen software.
- **Motivasi:**
  - Memiliki keyboard split 36-key tipis untuk mengetik lebih cepat dan ergonomis.
  - Tidak membuang waktu mendesain PCB dari nol; cukup pesan Gerber dan 3D print case yang sudah terbukti.
  - Belajar dasar perakitan (dioda SMD, hotswap socket, ZMK/QMK) dan berbagi dokumentasi open-source.
- **Pain Points:**
  - Khawatir salah routing jika mendesain PCB sendiri.
  - Bingung membedakan opsi wired (RP2040/TRRS) dan wireless (nice!nano/ZMK).
  - Kurva adaptasi keyboard minimalis tanpa tombol panah dan angka fisik.

### Persona 2: Eksperimenter Bahasa Kara (`karac`) (Secondary)
- **Peran:** Developer yang sudah memiliki `karac 1.1.1` terpasang di mesin lokal dan ingin mengujinya pada proyek nyata.
- **Motivasi:**
  - Mengevaluasi ergonomi bahasa `.kr` dan tooling-nya (`check --strict`, `sim`, `graph`, `emit-twin`, `emit-c`, `emit-ino`).
  - Memastikan logika keymap, debounce, dan combo dapat disimulasikan secara deterministik.
- **Pain Points:**
  - Keterbatasan ekosistem USB HID/BLE native sehingga Kara perlu dijalankan berdampingan secara pragmatis dengan ZMK/QMK.

### Persona 3: Komunitas Maker Open-Source (Tertiary)
- **Peran:** Enthusiast mechanical keyboard yang ingin mereplikasi build Chocofi dengan keymap, case 3D, dan simulator Kara dari repositori ini.
- **Motivasi:**
  - Mendapat panduan perakitan yang ringkas, akurat, dan bebas asumsi tersirat.
  - Mencoba simulator HTML `emit-twin` sebelum memutuskan merakit keyboard 36-key.
- **Pain Points:**
  - Dokumentasi vendor/fork yang tersebar dan minim peringatan keselamatan (seperti bahaya kabel TRRS pada build wireless).

---

## 2. User Journey Map (End-to-End Flow)

| Tahap | Aktivitas Utama | Touchpoint | Ekspektasi Hasil | Risiko & Mitigasi |
| :--- | :--- | :--- | :--- | :--- |
| **1. Base Selection** | Mengunci base hardware ke **Chocofi** (36-key, Gerber & STL matang). | `docs/`, GitHub `pashutk/chocofi` | Tidak perlu desain PCB dari nol. | Cek kompatibilitas BOM & lisensi upstream sejak awal. |
| **2. Logic & Simulation** | Menulis model matriks, debounce, layer, dan combo di `.kr`. | `karac check`, `karac sim`, `karac emit-twin` | Logika lulus uji HIL dan tampil di browser. | Catat keterbatasan/feedback bahasa Kara untuk evaluasi. |
| **3. Sourcing & 3D Print** | Pesan PCB dari Gerber resmi, beli komponen BOM, cetak STL case 2-piece. | JLCPCB/PCBWay, marketplace, jasa 3D print | Seluruh part fisik terkumpul lengkap. | Pisahkan checklist BOM `WIRED_ONLY` vs `WIRELESS_ONLY`. |
| **4. Assembly & Safety Check** | Solder dioda SMD, hotswap, socket MCU, reset, opsional baterai/TRRS. | Meja solder, multimeter | Tidak ada short circuit; seluruh switch terdeteksi. | Peringatan keras: jangan colok TRRS pada build wireless nice!nano. |
| **5. Firmware & Daily Driver** | Flash ZMK (wireless) atau QMK/Vial (wired) dengan QWERTY + layers. | GitHub Actions (ZMK), QMK/Vial | Keyboard langsung produktif dipakai kerja harian. | Mulai dari QWERTY; aktifkan Colemak-DH hanya saat siap latihan. |
| **6. Experiment & Release** | Publikasi build guide, remix case, dan uji `karac emit-ino` wired. | GitHub repo, `arduino-cli` | Repositori open-source lengkap + laporan uji Kara. | Pisahkan branch/folder eksperimen agar firmware harian tetap aman. |
