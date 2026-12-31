# System Architecture & Technical Specifications

**Project Name:** 9sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (Pre-Proven 36-Key Open-Source PCB & 3D Case)  
**Architecture Pattern:** Upstream Hardware Adoption + Kara Logic Verification + Dual Production Firmware (ZMK/QMK)  
**Last Updated:** 2026-12-30  

---

## 1. Tech Stack & Toolchain Overview

| Layer | Technology | Justification |
| :--- | :--- | :--- |
| **Hardware PCB & Plate** | `pashutk/chocofi` Gerber (Reversible, FR-4 1.6 mm) | Sudah matang di komunitas, tidak perlu desain skematik/routing KiCad dari nol. |
| **Case / Enclosure** | `pashutk/chocofi` 2-Piece FDM `.stl` (siap cetak / remix) | Praktis dicetak dengan printer FDM (PLA/PETG/TPU) atau jasa 3D print lokal. |
| **Switch Interface** | Kailh Choc v1 Hotswap (`CPG135001S30`) | Tipis, sesuai spesifikasi Chocofi, memudahkan ganti switch tanpa solder ulang. |
| **MCU Ecosystem (Hybrid)** | Pro Micro Footprint (24 pin) | Mendukung wired (RP2040 Pro Micro / Sea-Picro / Elite-C) dan wireless (nice!nano v2). |
| **Logic Modeling & HIL** | Kara `.kr` (`karac 1.1.1`) | Verifikasi *debounce*, *layer state machine*, *tap-hold*, dan *combo* via `check`, `sim`, `graph`, `emit-twin`, `emit-c`, dan `emit-ino`. |
| **Production Firmware (Wireless)** | ZMK Firmware (profil kompatibel Corne/crkbd 5-col / Chocofi) | Stabil, hemat daya, standar komunitas untuk nice!nano v2 BLE split. |
| **Production Firmware (Wired)** | QMK / Vial Firmware | Matang untuk wired USB-C + TRRS dengan dukungan live remapping via Vial. |
| **Host Build Tooling** | `cc`, `git`, `karac` (opsional `arduino-cli` di Phase 4) | Build dan simulasi lokal ringan di macOS. |

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph Upstream["Mature Open-Source Base (pashutk/chocofi)"]
        Gerber["PCB & Plate Gerber (Ready to Order)"]
        CaseSTL["2-Piece 3D Print Case (.stl)"]
    end

    subgraph Repo["9sweep Repository"]
        Docs["docs/ (Spec, BOM, Build Guide)"]
        CAD["cad/ (Case References & Remixes)"]
        KrSource["kara/9sweep.kr"]
        ZMK["firmware/zmk-config/ (Wireless)"]
        QMK["firmware/qmk-config/ (Wired)"]
    end

    subgraph KaraTrack["Kara Verification & Digital Twin (.kr)"]
        KrCheck["karac check --strict"]
        KrSim["karac sim (HIL Tests)"]
        KrTwin["karac emit-twin (HTML Simulator)"]
        KrGraph["karac graph (Mermaid Flow)"]
        KrCCore["karac emit-c / emit-ino"]
    end

    subgraph Fabrication["Physical Build"]
        PCBFab["PCB Order (JLCPCB / PCBWay)"]
        Print3D["FDM 3D Print (PLA / PETG / TPU)"]
        LeftHalf["Left Half (Master / Central)"]
        RightHalf["Right Half (Slave / Peripheral)"]
    end

    Gerber --> PCBFab
    CaseSTL --> CAD
    CAD --> Print3D
    PCBFab --> LeftHalf
    PCBFab --> RightHalf
    Print3D --> LeftHalf
    Print3D --> RightHalf

    Docs --> KrSource
    KrSource --> KrCheck
    KrCheck --> KrSim
    KrCheck --> KrTwin
    KrCheck --> KrGraph
    KrCheck --> KrCCore

    KrSim -.->|"Verified Keymap & Timing"| ZMK
    KrSim -.->|"Verified Keymap & Timing"| QMK
    ZMK --> LeftHalf
    ZMK --> RightHalf
    QMK --> LeftHalf
    QMK --> RightHalf
    KrCCore -.->|"Experimental Wired Test (Phase 4)"| LeftHalf
```

---

## 3. Dual-Mode Build Architecture (Wired vs Wireless)

Pada PCB Chocofi yang sama, builder memilih satu mode operasi:

| Sub-sistem | Mode Wired (USB-C + TRRS) | Mode Wireless (BLE + LiPo) |
| :--- | :--- | :--- |
| **MCU** | Pro Micro / RP2040 / Sea-Picro / Elite-C | nice!nano v2 (`nRF52840`) |
| **Socket Header** | Pin header standar atau spring socket | Sangat disarankan **spring/machine socket** agar baterai mudah diakses |
| **Inter-half Link** | Jack TRRS + kabel TRRS 4-pole | Bluetooth Low Energy internal (tanpa kabel TRRS!) |
| **Power Source** | USB-C 5V dari komputer | Baterai LiPo 3.7V (100-110 mAh, mis. 301230 di bawah MCU) ke pad `B+` / `B-` |
| **Firmware** | QMK / Vial | ZMK (via GitHub Actions cloud build) |

> [!CAUTION]
> **Peringatan Keselamatan Kritis (TRRS + nice!nano):**
> Jika merakit mode wireless menggunakan dua **nice!nano** dengan baterai LiPo masing-masing, **JANGAN PERNAH** memasang kabel TRRS di antara kedua sisi. Menghubungkan kabel TRRS pada build wireless dapat menyebabkan arus pendek tegangan dan merusak pin I/O kontroler secara permanen.

---

## 4. Arsitektur Pipeline Kara (`.kr`)

Integrasi `karac 1.1.1` ditempatkan di folder `kara/` untuk menguji kemampuan nyata compiler Kara:

1. **Model Logika:** Matriks 36 tombol (`3x5 + 3` per sisi), debounce filter (`5 ms`), layer state machine (`BASE`, `COLEMAK`, `NAV`, `NUM`, `SYM`, `FN`), *tap-hold*, dan *combo*.
2. **Validasi Otomatis:**
   - `karac fmt --check kara/*.kr`
   - `karac check --strict --json kara/*.kr`
3. **Hardware-in-the-Loop Simulation:**
   - `karac sim --json kara/*.kr` (pengujian bounce rejection, single tap, layer shift, combo).
4. **Digital Twin & Dokumentasi Visual:**
   - `karac emit-twin kara/*.kr` (menghasilkan 1 file HTML mandiri untuk uji/demo di browser).
   - `karac graph kara/*.kr` (diagram Mermaid otomatis).
5. **Export Embedded:**
   - `karac emit-c kara/*.kr` (referensi logika C99 standalone).
   - `karac emit-ino --header kara/*.kr` (eksperimen lanjutan Phase 4 di MCU wired via `arduino-cli`).

### 4.1 Opsi Masa Depan: Firmware Penuh Kara / Wang (Opsional)

- **Default produksi saat ini:** **ZMK** (`firmware/zmk-config/`) tetap menjadi pilihan utama untuk wireless `nRF52840` (BLE HID, *split sync*, *deep sleep*, dan UF2 bootloader).
- **Syarat migrasi opsional ke firmware *from scratch* Kara/Wang:** jika pembaruan **Kara / Wang** di masa depan sudah menyediakan *binding* / target untuk **USB HID**, **BLE HID**, **split radio sync**, dan **manajemen daya / deep-sleep `nRF52840`** (atau integrasi HAL Zephyr/Nordic SDK via `emit-c`).
- **Strategi tanpa kerja ganda:** pisahkan *logic core* (`kara/9sweep.kr` -> *matrix scan, debounce, layer stack, combo, mod-morph `:/;`, Caps Word*) dari driver radio/hardware. Jika stack BLE Kara/Wang siap suatu saat nanti, driver ZMK dapat diganti; jika belum, proyek tetap berjalan stabil di **ZMK**.
- **Checklist teknis lengkap:** lihat [11-kara-wang-standalone-firmware.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/11-kara-wang-standalone-firmware.md) (tahap `T0..T6`, target `thumbv7em-none-eabihf`, `USBD`, `BLE HOGP`, *Split Sync*, *NVM*, *power management*, dan kriteria Go/No-Go).

---

## 5. Rencana Struktur Repositori

```text
9sweep/
|-- docs/                          # Blueprint & panduan build (C.L.E.A.R.)
|   |-- 00-index.md
|   |-- 01-prd.md
|   |-- 02-user-personas.md
|   |-- 03-system-architecture.md
|   |-- 04-database-schema.md
|   |-- 05-design-guidelines.md
|   `-- 06-implementation-roadmap.md
|-- hardware-refs/                 # Link/catatan versi Gerber Chocofi & BOM
|-- cad/                           # Referensi STL case Chocofi & hasil remix 3D
|-- kara/                          # Model logika .kr, simulasi, & catatan evaluasi karac
|   `-- generated/                 # Output emit-c, emit-twin, graph (opsional gitignored)
|-- firmware/
|   |-- zmk-config/                # Konfigurasi ZMK wireless (nice!nano v2)
|   `-- qmk-config/                # Konfigurasi QMK/Vial wired (RP2040 / Pro Micro)
`-- README.md                      # Panduan build open-source & atribusi upstream
```
