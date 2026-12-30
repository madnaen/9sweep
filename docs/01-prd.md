# Product Requirements Document (PRD)

**Project Name:** naen-sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Open-Source Reversible PCB)  
**Status:** Blueprint Finalized  
**Version:** 1.1.0  
**Updated Date:** 2026-12-30  
**Lead Architect:** Project Owner & AI Systems Architect  

---

## 1. Problem Statement & Kebutuhan Inti

- **The Problem:**
  - Merancang PCB split keyboard dari nol (skematik, footprint, routing, DRC) membutuhkan waktu panjang dan rawan kesalahan bagi pemula yang hanya ingin segera memiliki daily driver ergonomis dan belajar firmware/logika input.
  - Ferris Sweep standar (34 tombol) menuntut penggunaan *tap-hold* dan *home-row mods* yang agresif sehingga kurva belajarnya lebih curam.
  - Belum banyak repositori distribusi keymap/build 36-key yang menyertakan simulasi logika formal dan *digital twin* berbasis bahasa **Kara (`karac`)**.
- **Kebutuhan Nyata (Core Need):**
  - Menggunakan **PCB open-source 36-key yang sudah matang** (Gerber siap pesan dan STL case 3D siap cetak), lalu memfokuskan energi pada optimasi pengetikan cepat, kustomisasi case 3D, konfigurasi firmware ZMK/QMK, dan pengujian nyata bahasa **Kara (`karac 1.1.1`)**.
- **Why Now:**
  - Resource `pashutk/chocofi` sudah sangat matang di komunitas, dan toolchain lokal `karac 1.1.1` sudah terpasang untuk diuji pada skenario *hardware-in-the-loop* nyata.
- **Value Proposition:**
  - Jalur tercepat dan paling minim risiko untuk membangun split keyboard 36-key harian: PCB terbukti berhasil di komunitas, case 3D siap print/remix, keymap teroptimasi untuk coding, dan logika input terverifikasi melalui Kara.

---

## 2. Target Pengguna & Kebutuhan Pengguna (User Personas)

### Persona 1: Developer & Pembelajar Split Keyboard (Primary)
- **Profil:** Programmer yang ingin beralih ke split keyboard 36-key untuk mempercepat pengetikan dan mengurangi beban tangan tanpa harus belajar layout KiCad dari nol.
- **Kebutuhan Utama:** Daftar komponen (BOM) jelas, panduan pesan PCB dari Gerber Chocofi, file STL case siap cetak, dan keymap siap pakai.
- **Pain Points:** Takut salah desain PCB, bingung memilih wired vs wireless, dan kewalahan dengan kurva adaptasi keyboard 34 tombol.

### Persona 2: Penguji & Kontributor Bahasa Kara (Secondary)
- **Profil:** Developer yang ingin mengevaluasi kemampuan compiler `karac 1.1.1` pada logika *state machine*, *debounce*, *tap-hold*, *combo*, dan *digital twin*.
- **Kebutuhan Utama:** Kode `.kr` rapi, lolos `karac check --strict`, bisa dijalankan via `karac sim`, dan dapat divisualisasikan di browser via `karac emit-twin`.
- **Pain Points:** Kekurangan studi kasus sistem input real-time di luar contoh bawaan compiler.

### Persona 3: Komunitas Maker Open-Source (Tertiary)
- **Profil:** Pengguna lain yang tertarik memakai paket keymap, konfigurasi firmware, remix case 3D, dan simulator digital twin `naen-sweep` untuk build Chocofi mereka.
- **Kebutuhan Utama:** Dokumentasi build yang bersih, atribusi upstream yang jelas, serta file siap pakai.
- **Pain Points:** Repositori fork yang tidak menyertakan panduan perakitan, peringatan keselamatan baterai/TRRS, dan konfigurasi keymap yang sulit dipahami.

---

## 3. Goals & Success Metrics

### Project Goals
1. Menghilangkan risiko desain PCB dengan mengadopsi Gerber resmi **[Chocofi](https://github.com/pashutk/chocofi)** (36-key reversible, Kailh Choc v1 hotswap).
2. Menyiapkan paket cetak 3D case siap produksi (dari STL upstream dan/atau hasil remix ringan).
3. Menyediakan konfigurasi firmware produksi (ZMK wireless & QMK/Vial wired) dengan QWERTY default, layer simbol/navigasi efisien, dan toggle opsional Colemak-DH.
4. Membuktikan dan mendokumentasikan kemampuan `karac 1.1.1` pada model logika keyboard 36-key.

### Key Success Metrics (KPIs)
- **Zero PCB Design Overhead:** 0 jam dihabiskan untuk routing KiCad dari nol; Gerber upstream siap diunggah ke jasa fabrikasi (JLCPCB/PCBWay).
- **Kara Model Verification:** 100% file `.kr` lolos `karac fmt --check` dan `karac check --strict --json`, seluruh skenario uji (*tap, bounce reject, hold layer, combo*) lulus di `karac sim`.
- **Typing Readiness:** 3 tombol jempol per sisi aktif untuk Space, Backspace, Enter, Shift, dan akses layer; dapat langsung dipakai mengetik QWERTY sejak hari pertama.
- **Build Clarity:** Dokumentasi BOM memisahkan komponen `ALL`, `WIRED_ONLY`, dan `WIRELESS_ONLY` secara tegas.

---

## 4. Scope of Work (Batasan Kebutuhan)

### In-Scope (MVP v1.0)
- **Adopsi Hardware Chocofi (36-Key):** Menggunakan Gerber PCB & plate resmi `pashutk/chocofi` (3x5 + 3 thumb per sisi, reversible, Kailh Choc v1 hotswap, dioda SMD 1N4148).
- **3D Printable Case:** Menyiapkan STL case 2-piece berbasis upstream Chocofi di `cad/` (dengan opsi penyesuaian tinggi baterai atau tenting di iterasi lanjut).
- **Hybrid Build Documentation:** Mendukung panduan rakit dua varian pada PCB yang sama: wired (Pro Micro/RP2040 + TRRS) atau wireless (nice!nano v2 + baterai LiPo + ZMK).
- **Kara Core Logic & Digital Twin (Opsi A):** Model `.kr` untuk *matrix scan*, *debounce*, *layer state machine*, *tap-hold*, dan *combo* (`karac check`, `sim`, `graph`, `emit-twin`, `emit-c`).
- **Production Firmware Config:** Konfigurasi ZMK (wireless) dan QMK/Vial (wired) siap *flash*, default QWERTY + layer NAV/NUM/SYM/FN + toggle opsional Colemak-DH.
- **Open-Source Build Guide:** Panduan pesan PCB, cetak 3D case, solder dioda/hotswap, uji kontinuitas, dan flashing firmware.

### Non-Goals (Out of Scope untuk MVP v1.0)
- Mendesain skematik atau routing PCB sendiri di KiCad dari nol.
- Membuat konfigurasi Ergogen kustom dari nol.
- Menambahkan RGB LED per tombol, layar OLED/nice!view, atau rotary encoder di build pertama.
- Mengembangkan BLE stack custom di Kara (wireless harian tetap memakai ZMK).
- Modifikasi berat PCB upstream (kecuali muncul kebutuhan nyata setelah unit v1 dipakai harian).

---

## 5. Kebutuhan Fungsional (Functional Requirements)

- **FR-1 (Mature 36-Key PCB Adoption):** Repositori merujuk dan mendokumentasikan versi/commit Gerber `pashutk/chocofi` yang digunakan beserta pengaturan order pabrik (ketebalan 1.6 mm, kuantitas 5 pcs).
- **FR-2 (3D Print Case Readiness):** Tersedia panduan dan/atau file referensi STL case 2-piece (dan opsional tenting/kaki karet) siap dikirim ke printer FDM atau jasa 3D print.
- **FR-3 (Hybrid Controller Support Guide):** Dokumentasi dan config firmware mencakup opsi wired (RP2040 Pro Micro / Sea-Picro + TRRS) maupun wireless (nice!nano v2 + LiPo + ZMK).
- **FR-4 (Kara Logic Model):** Sumber `.kr` mendefinisikan konstanta debounce, matriks 4x5/Corne-compatible 36-key, layer state (`BASE`, `COLEMAK`, `NAV`, `NUM`, `SYM`, `FN`), dan skenario uji deterministik untuk `karac sim`.
- **FR-5 (Kara Artifacts Generation):** Output pipeline dapat menghasilkan diagram Mermaid (`karac graph`), simulator HTML 1-file (`karac emit-twin`), dan kode C99 (`karac emit-c`).
- **FR-6 (Production Keymap Sync):** Keymap pada ZMK dan QMK selaras dengan tabel layer dan combo yang dimodelkan di Kara.
- **FR-7 (Stretch Goal - Kara Baremetal Experiment):** Eksperimen terpisah di Phase 4 menggunakan `karac emit-ino --header` pada MCU wired cadangan.

---

## 6. User Stories & Acceptance Criteria

### US-01: Pesan PCB & Cetak Case Tanpa Desain Dari Nol
- **As a** pembelajar split keyboard,
- **I want to** memakai file Gerber dan STL resmi dari proyek open-source matang (Chocofi),
- **So that** saya bisa langsung fokus merakit, menguji firmware, dan mengetik lebih cepat tanpa risiko salah routing PCB.

**Acceptance Criteria:**
- [ ] Panduan order memuat tautan resmi/versi Gerber Chocofi dan parameter fabrikasi PCB.
- [ ] Panduan cetak 3D memuat rekomendasi material (PLA/PETG/TPU) dan toleransi dasar case 2-piece.
- [ ] Atribusi dan kepatuhan lisensi upstream tercatat rapi di `README.md` dan `docs/`.

### US-02: Validasi Logika Keyboard di Kara Sebelum Merakit
- **As a** penguji bahasa Kara,
- **I want to** mensimulasikan penekanan tombol, debounce filter, layer switching, dan combo lewat `karac sim`,
- **So that** keymap dan timing sudah terverifikasi sebelum saya mem-flash firmware ke keyboard fisik.

**Acceptance Criteria:**
- [ ] File `.kr` utama lolos `karac fmt --check` dan `karac check --strict --json`.
- [ ] `karac sim --json` memverifikasi skenario tap normal, bounce rejection (< 5 ms), hold layer, dan combo.
- [ ] `karac emit-twin` menghasilkan 1 file HTML valid yang dapat dibuka langsung di browser.

### US-03: Mengetik Cepat & Efisien Sebagai Daily Driver
- **As a** programmer,
- **I want to** memiliki 3 tombol jempol per sisi dan akses cepat ke simbol coding, angka, serta navigasi panah,
- **So that** kecepatan mengetik meningkat dan tangan tidak perlu sering meninggalkan home row.

**Acceptance Criteria:**
- [ ] Tersedia konfigurasi ZMK (wireless) dan QMK/Vial (wired) untuk 36 tombol.
- [ ] Tersedia peta keymap ASCII untuk seluruh layer (`BASE` QWERTY, `COLEMAK`, `NAV`, `NUM`, `SYM`, `FN`).

---

## 7. Kebutuhan Non-Fungsional (Non-Functional Requirements)

- **Electrical Safety:** Peringatan tegas agar **tidak pernah memasang kabel TRRS saat menggunakan dua nice!nano dengan baterai LiPo**, karena dapat menyebabkan short circuit dan merusak pin I/O.
- **Reproducibility:** Seluruh langkah cek dan ekspor artefak Kara dapat dijalankan dengan satu perintah lokal.
- **Licensing Hygiene:** Repositori menghormati lisensi asli `pashutk/chocofi` dan mencantumkan atribusi jelas pada setiap file upstream yang direferensikan atau di-remix.
- **Performance (Logic & Typing):** Debounce target <= 5 ms dan responsif untuk pengetikan cepat tanpa dropped keystroke.
- **Documentation & Tone:** Ringkas, teknis, praktis untuk pemula, dan **strictly no emoji** di seluruh dokumen, firmware, dan antarmuka digital twin.
