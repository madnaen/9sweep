# Design Specification (DESIGN.md)

**Project Name:** naen-sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Split)  
**Design System:** Minimalist Matte Enclosure & Industrial Digital Twin  
**Status:** Blueprint Finalized  
**Version:** 1.1.0  
**Updated Date:** 2026-12-30  

---

## 1. Visual Identity & Brand Voice

- **Brand Tone:** Fungsional, ringkas, fokus pada kecepatan & kenyamanan mengetik tanpa ornamen berlebihan.
- **Physical Concept:** PCB hitam matte (`ENIG` atau `HASL` standar ekonomis) dengan case 3D print matte gelap (hitam/abu charcoal), keycaps Choc v1 low-profile kontras netral, tanpa RGB.
- **Anti-Slop Directives:** Hindari dekorasi tidak fungsional pada case 3D maupun antarmuka digital twin. Setiap label, badge, dan detail visual harus membantu perakitan, pemahaman layer, atau diagnostik simulasi.
- **Strictly No Emoji:** Dilarang menggunakan emoji pada label case, README, output simulator `karac emit-twin`, nama layer, maupun dokumentasi.

---

## 2. Panduan Cetak & Estetika 3D Case (`cad/`)

Karena PCB mengikuti Gerber resmi **Chocofi**, ruang kustomisasi fisik utama berada pada **case 3D print**:

| Parameter | Rekomendasi Awal | Catatan |
| :--- | :--- | :--- |
| **Base Geometry** | 2-piece FDM case dari `pashutk/chocofi` | Tidak perlu mulai dari kotak kosong |
| **Material Utama** | **PETG** atau **PLA+** (matte black / slate grey) | PETG lebih tahan panas jika sering dibawa; PLA+ paling mudah dicetak |
| **Layer Height** | `0.16 mm` atau `0.20 mm` | `0.16 mm` memberi tepi lebih halus di sekitar jari |
| **Wall / Perimeter** | `3-4 walls` + `15-20% gyroid infill` | Kokoh dan meredam bunyi kopong |
| **Ruang Baterai (Wireless)** | Pastikan ruang cukup untuk LiPo `301230` | Verifikasi tinggi standoff/socket sebelum menutup case |
| **Akses Tombol Reset & USB** | Pastikan lubang USB-C dan reset button tidak terhalang | Gunakan test print tipis bila memodifikasi STL |
| **Ergonomi Meja** | Tambahkan 4-5 rubber bumpons per sisi | Mencegah keyboard bergeser saat mengetik cepat |

---

## 3. Color Palette & Design Tokens (Digital Twin HTML & Docs UI)

Token ini digunakan untuk styling kustom *companion digital twin* (`karac emit-twin`), halaman dokumentasi, dan visualisasi keymap.

| Category | Token / Tailwind Class | Hex Code | Usage & Semantic Meaning |
| :--- | :--- | :--- | :--- |
| Background Canvas | `bg-zinc-950` | `#09090b` | Canvas utama aplikasi digital twin / nuansa matte black |
| Surface / Keycap | `bg-zinc-900` | `#18181b` | Surface card dan bodi keycap tidak aktif |
| Keycap Border | `border-zinc-700` | `#3f3f46` | Outline batas tombol dan pemisah panel |
| Text Primary | `text-zinc-100` | `#f4f4f5` | Legenda utama tombol dan judul |
| Text Muted | `text-zinc-400` | `#a1a1aa` | Metadata timing, layer subtitle, status bantu |
| Accent Primary (Active Key) | `bg-emerald-500` | `#10b981` | Indikator tombol aktif atau simulasi lulus |
| Accent Hover | `bg-emerald-600` | `#059669` | Interaksi hover pada tombol uji |
| Layer Hold Indicator | `bg-amber-500` / `text-amber-400` | `#f59e0b` | Indikator layer sementara aktif (`NAV`, `NUM`, `SYM`) |
| Combo / Tap-Hold Badge | `bg-sky-500` / `text-sky-400` | `#0ea5e9` | Penanda tombol dual-role dan combo aktif |
| Fault / Debounce Reject | `bg-rose-500` / `text-rose-400` | `#f43f5e` | Glitch bounce yang ditolak filter atau error validasi |

---

## 4. Typography & Hierarchy

- **Primary Font Family:** Inter / System Sans-serif (judul panel, dokumentasi, keterangan status).
- **Monospace Font Family:** JetBrains Mono / Fira Code (legenda keycap, tabel pinout, output `karac sim`).
- **Scale:**
  - H1: `text-2xl font-bold tracking-tight` (Judul Digital Twin / Docs)
  - H2: `text-lg font-semibold tracking-tight` (Judul Panel / Seksi)
  - Keycap Legend Primary: `font-mono text-sm font-semibold` (Huruf utama)
  - Keycap Legend Secondary: `font-mono text-[10px] tracking-wide uppercase` (Fungsi hold/layer)
  - Metadata / Status: `font-mono text-xs leading-normal`

---

## 5. Key UI Component Wireframe (Digital Twin Layout)

```text
+-------------------------------------------------------------------+
| naen-sweep (Chocofi 36k) | Kara HIL Twin    [Layer: BASE] [SIM OK]|
+-------------------------------------------------------------------+
|  Left Half (18 keys)              Right Half (18 keys)            |
|  [Q][W][E][R][T]                  [Y][U][I][O][P]                 |
|  [A][S][D][F][G]                  [H][J][K][L][;]                 |
|  [Z][X][C][V][B]                  [N][M][,][.][/]                 |
|           [ESC][SPC][TAB]   [ENT][BSPC][DEL]                      |
+-------------------------------------------------------------------+
|  Event Log (Debounce: 5ms | TapTerm: 200ms)                       |
|  > [00:01.005] R1C0 PRESS  -> BASE: A (accepted)                  |
|  > [00:01.007] R1C0 BOUNCE -> REJECTED (< 5ms)                    |
+-------------------------------------------------------------------+
```

---

## 6. Responsive & Accessibility (a11y) Standards

- **Digital Twin Viewport:** Split horizontal pada desktop (`>= 1024px`); menumpuk vertikal (*stacked*) pada layar mobile (`< 640px`) tanpa horizontal overflow.
- **Color Contrast:** Minimum rasio kontras 4.5:1 untuk teks legenda utama dan badge status (WCAG AA).
- **Focus & Keyboard Operability:** Kontrol layer/tombol simulasi mendukung fokus keyboard jelas (`focus-visible:ring-2 focus-visible:ring-emerald-400 focus-visible:outline-none`).
- **Status Redundancy:** Status aktif/ditolak wajib dilengkapi label teks (`PRESSED`, `BOUNCE REJECTED`, `LAYER ACTIVE`), bukan hanya warna.
