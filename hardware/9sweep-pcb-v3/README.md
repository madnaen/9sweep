# 9sweep v3 — Standalone Reversible Wireless 36-Key PCB

Desain PCB asli **`9sweep v3`** (berdiri sendiri, lepas dari Chocofi) dengan ukuran sculpted **`96.60 x 99.60 mm`** (`<= 100.0 x 100.0 mm`), **reversible** (1 PCB untuk Kiri dan Kanan, modul `nRF52840` tetap menghadap ke atas di kedua sisi).

## Ringkasan Desain
- **Ukuran PCB:** `96.60 x 99.60 mm` (`Edge.Cuts` sculpted), 2 layer FR-4 `1.6 mm`
- **Jumlah Tombol:** `36-key` (`3x5 + 3 thumb` per sisi), pitch Kailh Choc v1 `18.0 x 17.0 mm` (celah antar keycap `17.5 x 16.5 mm` minimal `0.50 mm`)
- **Stagger & Thumb Arc:** Pinky `-15.5 mm`, Ring `-7.5 mm`, Middle `0.0 mm`, Index `-4.0 mm`, Inner `-7.5 mm`; Thumb `-2 / -9 / -18 deg`
- **Wireless-only:** Tanpa TRRS, area antena `nRF52840` bebas copper di `F.Cu` dan `B.Cu`, dead floating GND islands dibuang otomatis
- **Kompatibel dengan part rencana `9sweep`:**
  - `nRF52840 Pro Micro SuperMini` / `nice!nano v2` (double-row reversible footprint)
  - `Kailh Choc v1` + hotswap socket `CPG135001S30` (koordinat diambil terverifikasi dari PCB referensi)
  - Dioda SMD `1N4148W` (`SOD-123`)
  - Layar `OLED 0.91" I2C SSD1306` **reversible ganda (`J1L` & `J1R`, `1x4`)**: langsung tancap menghadap atas di sisi `LEFT` (`J1L`) maupun `RIGHT` (`J1R`) tanpa kabel silang, dengan `P1/P2` via solder jumper **`JP2/JP3`** pembalik `GND <-> SW_3V3`
  - Saklar power geser SMD `MSK12C02-HB2.0` **mepet tepi bawah PCB** (tuas menghadap keluar `+Y`, memutus `B+` ke pad `TO_B+`, aman terpisah dari `RAW`)
  - Tombol reset SMD `3x6x2.5 mm` `2-pin` (langsung pas, tanpa trik jembatan)
  - Baterai LiPo `503048` (`~700-800 mAh` ber-PCM, rekomendasi case v3) atau `401230` (pad besar `B+ / B-`)
- **Fitur Ekspansi Stage-2 (pengganti mouse/trackpad):**
  - Header ekspansi `2x4` (`SW_3V3`, `GND`, `I2C_SDA`, `I2C_SCL`, `EXP_SCK`, `EXP_MOSI`, `EXP_MISO`, `EXP_CS`) + pad `EXP_IRQ` (`P0.09`)
  - Slot rotary encoder `EC11` (3-pin A/C/B + 2-pin anchor GND) di sisi dalam atas
  - Rangkaian **P-channel MOSFET power-gate** (`Q1: AO3401A / SI2301 SOT-23` + `R1: 100k 0805` + jumper bypass `JP1`) + kapasitor decoupling **`C1: 100 nF 0805`** di rel `SW_3V3`

## Pin Mapping (`nRF52840 Pro Micro SuperMini` / `nice!nano v2`)

| Pro Micro | nRF52840 | Net `9sweep v3` | Fungsi |
| :--- | :--- | :--- | :--- |
| `D4` | `P0.22` | `ROW0` | Matrix Row 0 (Top) |
| `D5` | `P0.24` | `ROW1` | Matrix Row 1 (Home) |
| `D6` | `P1.00` | `ROW2` | Matrix Row 2 (Bottom) |
| `D7` | `P0.11` | `ROW3` | Matrix Row 3 (Thumb) |
| `D8` | `P1.04` | `COL0` | Matrix Col 0 (Pinky) |
| `D9` | `P1.06` | `COL1` | Matrix Col 1 (Ring) |
| `D21` | `P0.31` | `COL2` | Matrix Col 2 (Middle) |
| `D20` | `P0.29` | `COL3` | Matrix Col 3 (Index) |
| `D19` | `P0.02` | `COL4` | Matrix Col 4 (Inner) |
| `D2` | `P0.17` | `I2C_SDA` | OLED + Expansion I2C |
| `D3` | `P0.20` | `I2C_SCL` | OLED + Expansion I2C |
| `D1` | `P0.06` | `ENC_A` | Rotary Encoder A |
| `D0` | `P0.08` | `ENC_B` | Rotary Encoder B |
| `D18` | `P1.15` | `EXP_SCK` | Expansion SPI SCK |
| `D15` | `P1.13` | `EXP_MOSI` | Expansion SPI MOSI |
| `D14` | `P1.11` | `EXP_MISO` | Expansion SPI MISO |
| `D16` | `P0.10` | `EXP_CS` | Expansion SPI CS (NFC2) |
| `D10` | `P0.09` | `EXP_IRQ` | Expansion IRQ pad (NFC1) |
| `VCC` | (switched) | `VCC` | Input ke power-gate `Q1` -> `SW_3V3` |
| `RST` | `RESET` | `RST` | Tombol reset SMD `3x6x2.5mm` |
| `GND` | `GND` | `GND` | Ground plane + `B-` |
| `RAW` | `VBUS` | `RAW` | Tidak disambung ke baterai |

> Catatan firmware: `P0.09` dan `P0.10` adalah pin NFC bawaan. Aktifkan `CONFIG_NFCT_PINS_AS_GPIOS=y` di ZMK saat memakai `EXP_CS` / `EXP_IRQ`.

## Cara Perakitan Aman (Ringkas)
1. **Pastikan sisi:** solder komponen di sisi yang tertulis **`LEFT`** (Front) atau **`RIGHT`** (Back). Modul `nRF52840` selalu menghadap **ke atas** di kedua sisi.
2. **Daya baterai:** solder kabel `B-` ke `B-`, `B+` ke `B+` (melewati saklar `PWR_SW`). Hubungkan 1 kawat pendek dari pad `TO_MCU_B+` ke pad `B+` pada modul `nRF52840` (**jangan** ke `RAW` atau `VCC`).
3. **Power-gate:** jika belum memasang MOSFET `Q1` (`AO3401A`), tutup solder jumper `JP1` (`BYP`) agar OLED tetap menyala dari `VCC` `nice!nano`.
4. **OLED (`J1L` / `J1R` reversible):** untuk papan **`LEFT`**, solder/tancap `OLED 0.91"` di baris **`J1L`** (label `OLED L: G/V C D`, baris atas). Untuk papan **`RIGHT`**, solder/tancap di baris **`J1R`** (label `OLED R: G/V C D`, baris bawah dari arah `RIGHT`). Kedua baris sudah berurutan kiri-ke-kanan `P1 (kotak), P2, SCL, SDA`. Jumper **`JP2` (`P1`)** default jembatan kiri-tengah = **`GND`**, **`JP3` (`P2`)** default jembatan kiri-tengah = **`SW_3V3`** (`GND-VCC-SCL-SDA`). Jika layar `0.91"` fisikmu bertuliskan `VCC-GND-SCL-SDA`, cukup jembatan sisi kanan-tengah pada `JP2` dan `JP3`.
5. **Part SMD pendukung (`Q1`, `JP1`, `JP2`, `JP3`, `R1`, `R2`, `R3`, `C1`):** hanya punya pad di sisi **`F.Cu`** (sisi bertuliskan `LEFT`). Baik saat merakit papan `LEFT` maupun `RIGHT`, solder part kecil ini di sisi `LEFT` (di papan `RIGHT` posisinya ada di bagian bawah/belakang, aman di dalam casing).

## Struktur File
- `spec.py`: sumber kebenaran tunggal untuk dimensi, koordinat, dan netlist
- `generate_kicad.py`: generator `.kicad_pcb` + `.kicad_sch` + routing + silkscreen
- `kicad/`: project KiCad, schematic, PCB, dan hasil DRC
- `gerber/`: hasil export resmi `kicad-cli` siap produksi JLCPCB
- `zmk-shield/`: shield ZMK siap pakai untuk pinout `9sweep v3`
