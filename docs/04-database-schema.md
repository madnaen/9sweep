# Data Schema: Matrix, Pinout, Keymap & BOM Model

**Project Name:** naen-sweep  
**Base Hardware:** [Chocofi](https://github.com/pashutk/chocofi) (36-Key Reversible, Corne 5-Col Ecosystem)  
**Matrix Topology:** 4 Rows x 5 Columns per Half (18 Keys per Half, 36 Total, 1 Diode per Switch)  

---

## 1. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    KEYBOARD_HALF ||--o{ MATRIX_CELL : contains
    KEYBOARD_HALF ||--o{ MCU_PIN : maps
    MCU_PIN ||--o{ MATRIX_CELL : scans
    MATRIX_CELL ||--|| KEY_NODE : positions
    LAYER ||--o{ KEY_BINDING : defines
    KEY_NODE ||--o{ KEY_BINDING : triggers
    COMBO }o--|{ KEY_NODE : requires
    BOM_ITEM }o--|| KEYBOARD_HALF : equips

    KEYBOARD_HALF {
        string side PK "LEFT or RIGHT"
        boolean is_reversible "true"
        string mode "WIRED or WIRELESS"
        int key_count "18"
    }
    MCU_PIN {
        string pin_id PK "e.g. P0.22 / D4"
        string role "ROW, COL, SERIAL, BATT_ADC, RESERVED"
        string notes
    }
    MATRIX_CELL {
        string cell_id PK "e.g. L_R0_C0"
        string half_side FK
        int row_idx "0..3"
        int col_idx "0..4"
        string diode_type "SMD 1N4148 / SOD-123"
    }
    KEY_NODE {
        string key_id PK "0..35"
        string cell_id FK
        string zone "ALPHA or THUMB"
    }
    LAYER {
        int layer_id PK "0..5"
        string name UK "BASE, COLEMAK, NAV, NUM, SYM, FN"
        string description
    }
    KEY_BINDING {
        string binding_id PK
        int layer_id FK
        string key_id FK
        string action_type "TAP, HOLD_TAP, LAYER_MOMENTARY, TRANSPARENT"
        string tap_code "e.g. KC_A, KC_SPACE"
        string hold_code "e.g. LGUI, MO_NAV"
    }
    COMBO {
        string combo_id PK
        string name UK "e.g. ESC_QW, TAB_AS"
        string key_pair "e.g. Q+W"
        string output_code "e.g. KC_ESC"
        int timeout_ms "40"
    }
    BOM_ITEM {
        string sku_key PK
        string category "PCB, SWITCH, DIODE, MCU, POWER, CASE"
        string part_name
        int qty_per_pair
        string build_variant "ALL, WIRED_ONLY, WIRELESS_ONLY"
    }
```

---

## 2. Skema Logis Matriks 36-Key (Model Kara & Firmware)

Secara logis di model Kara (`.kr`) maupun mapping keymap, setiap sisi terdiri dari **4 baris x 5 kolom** (15 tombol utama + 3 tombol jempol = 18 tombol aktif, 2 slot tidak terpakai).

```text
Left Half (Top View):                 Right Half (Top View):
+------+------+------+------+------+  +------+------+------+------+------+
| C0   | C1   | C2   | C3   | C4   |  | C4   | C3   | C2   | C1   | C0   |
+------+------+------+------+------+  +------+------+------+------+------+
| R0C0 | R0C1 | R0C2 | R0C3 | R0C4 |  | R0C4 | R0C3 | R0C2 | R0C1 | R0C0 |
| R1C0 | R1C1 | R1C2 | R1C3 | R1C4 |  | R1C4 | R1C3 | R1C2 | R1C1 | R1C0 |
| R2C0 | R2C1 | R2C2 | R2C3 | R2C4 |  | R2C4 | R2C3 | R2C2 | R2C1 | R2C0 |
| ---- | ---- | R3C2 | R3C3 | R3C4 |  | R3C4 | R3C3 | R3C2 | ---- | ---- |
+------+------+------+------+------+  +------+------+------+------+------+
                [T0]   [T1]   [T2]      [T2]   [T1]   [T0]
```

> **Catatan Hardware Upstream:** Karena PCB Chocofi mengikuti ekosistem **Corne (`crkbd`) 5-column**, saat mengonfigurasi firmware **QMK / ZMK** di Phase 3, wajib mencocokkan definisi pin baris/kolom tepat dengan *overlay* `corne`/`chocofi` resmi dari repo `pashutk/chocofi` atau konfigurasi ZMK komunitas yang teruji.

---

## 3. Catatan Pin Khusus `nice!nano v2` (Mode Wireless)

Saat merakit mode wireless dengan nice!nano v2, perhatikan pin yang dicadangkan oleh board:

| Pin / Pad | Fungsi Khusus | Aturan Pemakaian |
| :--- | :--- | :--- |
| `B+` / `B-` | Terminal baterai LiPo 3.7V | Cek polaritas merah (`+`) dan hitam (`-`) sebelum menyambung. |
| `P0.04` (`AIN2`) | Pembacaan tegangan baterai (ADC) | Jangan dihubungkan ke switch matriks. |
| `P0.13` | Kontrol daya VCC eksternal (LED/underglow) | Digunakan ZMK untuk menghemat baterai saat idle. |
| `RST` | Reset / Bootloader UF2 (double-tap) | Hubungkan ke tombol reset PCB. |
| TRRS Pads | Tidak digunakan pada mode wireless | **Biarkan kosong; jangan pasang kabel TRRS.** |

---

## 4. Skema Layer Keymap v1 (36-Key)

| Layer ID | Nama | Aktivasi | Fokus Utama |
| :--- | :--- | :--- | :--- |
| `0` | `BASE` | Default | QWERTY standar + 3 tombol jempol dedikasi (tap/hold ringan). |
| `1` | `COLEMAK` | Toggle di `FN` | Alternatif layout ergonomis Colemak-DH untuk latihan bertahap. |
| `2` | `NAV` | Hold jempol kiri tengah | Panah, Home, End, PgUp, PgDn, Delete. |
| `3` | `NUM` | Hold jempol kanan dalam | Numpad 0-9 di sisi kanan + operator aritmatika. |
| `4` | `SYM` | Hold jempol kiri luar | Simbol coding (`( ) { } [ ] < > = ! & | _ - / \ ' "`). |
| `5` | `FN` | Hold jempol kanan luar | F1-F12, Media, Kontrol Bluetooth (ZMK), Toggle QWERTY/COLEMAK, Bootloader. |

### Peta Awal Layer `0` (`BASE` - QWERTY)
```text
Left Hand                                Right Hand
+-----+-----+-----+-----+-----+          +-----+-----+-----+-----+-----+
|  Q  |  W  |  E  |  R  |  T  |          |  Y  |  U  |  I  |  O  |  P  |
|  A  |  S  |  D  |  F  |  G  |          |  H  |  J  |  K  |  L  |  ;  |
|  Z  |  X  |  C  |  V  |  B  |          |  N  |  M  |  ,  |  .  |  /  |
+-----+-----+-----+-----+-----+          +-----+-----+-----+-----+-----+
            | ESC | SPC | TAB |          | ENT | BSPC| DEL |
            | SYM | NAV | SHFT|          | NUM | SHFT| FN  |
            +-----+-----+-----+          +-----+-----+-----+
            (top=tap, bot=hold)          (top=tap, bot=hold)
```

---

## 5. Initial Schema Definition (Konfigurasi Data Kara / JSON Reference)

```json
{
  "project": "naen-sweep",
  "base_hardware": "pashutk/chocofi",
  "version": "1.1.0",
  "matrix": {
    "rows": 4,
    "cols": 5,
    "total_keys": 36,
    "keys_per_half": 18,
    "unused_cells_per_half": ["R3C0", "R3C1"]
  },
  "timing": {
    "debounce_ms": 5,
    "tapping_term_ms": 200,
    "combo_term_ms": 40
  },
  "layers": ["BASE", "COLEMAK", "NAV", "NUM", "SYM", "FN"],
  "combos": [
    { "name": "ESC_QW", "keys": ["Q", "W"], "output": "ESC", "timeout_ms": 40 },
    { "name": "TAB_AS", "keys": ["A", "S"], "output": "TAB", "timeout_ms": 40 },
    { "name": "BSPC_IO", "keys": ["I", "O"], "output": "BSPC", "timeout_ms": 40 }
  ]
}
```

---

## 6. Bill of Materials (BOM) Chocofi per Pasang Keyboard

| Kategori | Nama Komponen | Qty / Pasang | Varian Build | Catatan |
| :--- | :--- | :--- | :--- | :--- |
| PCB | Chocofi Reversible PCB (Gerber `pashutk/chocofi`, 1.6 mm FR-4) | 2 pcs | `ALL` | Order minimum 5 pcs (cukup untuk 2 pasang + 1 cadangan) |
| Case | 2-Piece 3D Printed Case (STL `pashutk/chocofi`) | 1 pasang | `ALL` | Cetak PLA/PETG (rigid) atau TPU |
| Switch | Kailh Choc v1 Switch | 36 pcs | `ALL` | Linear/Tactile sesuai preferensi |
| Socket | Kailh Choc v1 Hotswap Socket (`CPG135001S30`) | 36 pcs | `ALL` | Pastikan tidak tertukar dengan socket MX |
| Keycaps | Choc v1 Keycaps (1U, mis. MBK / blank Choc) | 36 pcs | `ALL` | 36x 1U (tanpa stabilizer) |
| Diode | SMD `1N4148` (`SOD-123`) | 36 pcs | `ALL` | Perhatikan arah band katoda sesuai silkscreen PCB |
| Reset | Tactile Reset Switch (sesuai footprint PCB Chocofi) | 2 pcs | `ALL` | 1 per sisi |
| Header | Controller Socket / Pin Header | 2 set | `ALL` | Sangat disarankan socketed agar MCU bisa dilepas |
| MCU (Wired) | Pro Micro RP2040 / Sea-Picro / Elite-C | 2 pcs | `WIRED_ONLY` | Alternatif ekonomis untuk harian kabel |
| Interconnect | TRRS Jack `PJ-320A` + Kabel TRRS 4-pole | 2 jacks + 1 kabel | `WIRED_ONLY` | Wajib 4-pole (`TRRS`), bukan TRS |
| MCU (Wireless) | `nice!nano v2` | 2 pcs | `WIRELESS_ONLY` | Berbasis nRF52840 untuk ZMK BLE |
| Power | Baterai LiPo 3.7V `100-110 mAh` (`301230`) | 2 pcs | `WIRELESS_ONLY` | Ukuran kecil agar muat rapi di bawah socket nice!nano |
| Anti-Slip | Rubber Bumpons | 8-10 pcs | `ALL` | Dipasang di bawah case 3D |

*(Pastikan verifikasi daftar part tepat dengan README versi terbaru `pashutk/chocofi` sebelum checkout komponen.)*
