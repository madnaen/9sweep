# Spesifikasi Firmware Mandiri Kara / Wang (Target `nRF52840`)

**Project Name:** 9sweep  
**Status:** Future Optional Track (Deferred; Default Produksi = ZMK)  
**Updated Date:** 2026-12-31  
**Target MCU:** `nRF52840 Pro Micro SuperMini` (ARM Cortex-M4F, bootloader Adafruit/nice!nano UF2)  
**Battery:** `PowerPro 401230` (3.7 V, 110 mAh LiPo)  
**Related Docs:** [03-system-architecture.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/03-system-architecture.md), [08-wangui-configurator-roadmap.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/08-wangui-configurator-roadmap.md), [10-9sweep-keymap-spec.md](file:///Users/mac/Developer/OpenSource/naen-sweep/docs/10-9sweep-keymap-spec.md)

---

## 1. Tujuan & Posisi Dokumen

Dokumen ini menjadi checklist teknis lengkap jika suatu saat **Kara** dan **Wang Lang** ingin diperluas agar `9sweep` bisa berjalan **100% independen dari ZMK / QMK** (mulai dari firmware di `nRF52840`, protokol wireless kiri <-> kanan, sampai aplikasi desktop `9sweep GUI`).

> **Catatan realistis:** Selama daftar wajib di Bagian 3 belum tersedia, **ZMK** (`firmware/zmk-config/`) tetap menjadi firmware produksi utama agar keyboard tetap stabil, hemat baterai, dan langsung bisa dipakai harian.

---

## 2. Pembagian Peran (Arsitektur Lapisan)

```text
+-------------------------------------------------------------------+
|  Lapisan 4: Companion App (Wang + WanGUI -> "9sweep GUI")         |
|  - Live keymap editor, switcher filosofi, heatmap, auto-tuner     |
|  - Hyper Key OS actions (app launcher, screenshot, clipboard)     |
|  - 1-klik USB UF2 updater + backup/restore konfigurasi            |
+-------------------------------------------------------------------+
                                 |
                     USB CDC / Vendor HID (live)
                                 v
+-------------------------------------------------------------------+
|  Lapisan 3: Logic Core (Kara -> kara/9sweep.kr)                   |
|  - Matrix state (4x5 per sisi), debounce (5 ms)                   |
|  - 7-layer stack (9sweep Vibe v1.0: BASE/CLMK/NAV/NUM/SYM/FN/GAME)|
|  - Mod-morph (:/;), Caps Word, 5 combo, tap-hold, Hyper Key       |
|  - Diuji tanpa hardware via karac check / sim / graph / emit-twin |
+-------------------------------------------------------------------+
                                 |
                    C99 no-stdlib / FFI / runtime
                                 v
+-------------------------------------------------------------------+
|  Lapisan 2: Wireless, USB & Power Runtime (Target Baru Kara/Wang) |
|  - USB Device: HID Keyboard (6KRO/NKRO) + CDC / Vendor HID        |
|  - BLE 5.0 HOGP + Battery Service (via SoftDevice S140 / NimBLE)  |
|  - Split Sync Kiri <-> Kanan (BLE atau ESB 2.4 GHz + anti-stuck)  |
|  - NVM Flash storage (bond keys + live keymap + timing)           |
|  - Power management (WFI + System OFF via GPIO SENSE)             |
+-------------------------------------------------------------------+
                                 |
                                 v
+-------------------------------------------------------------------+
|  Lapisan 1: Hardware & Bootloader (nRF52840 SuperMini)            |
|  - GPIO, RTC 32.768 kHz, SAADC (baterai), VBUS detect, UF2 DFU    |
+-------------------------------------------------------------------+
```

Pemisahan ini memastikan **logika keyboard (`kara/9sweep.kr`) tidak perlu ditulis ulang** baik ketika masih menumpang ZMK/C module maupun saat nanti beralih ke runtime penuh Kara/Wang.

---

## 3. Checklist Kebutuhan Wajib Agar Bisa Berdiri Sendiri

### A. Toolchain Kompilasi & Packaging `.uf2`
- [x] Target kompilasi **`ARM Cortex-M4F` (`-mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard`)** via `emit-c --bare-metal` + `arm-none-eabi-gcc` di `firmware/standalone-nrf52840/` (`T3 Stage-A`).
- [x] Linker script (`linker/nrf52840_s140.ld`) dan startup code (`src/startup.c`: `Reset_Handler`, vector table, FPU `CPACR`) untuk bootloader `nice!nano` / Adafruit `nRF52840` (`FLASH 0x26000 / 792 KB`, `RAM 0x20006000 / 232 KB`).
- [x] Konverter output **`.bin` -> `.uf2`** (`scripts/bin2uf2.py`, family ID **`0xADA52840`**) untuk *drag-and-drop* ke drive `NICENANO`.
- [x] Helper **reboot ke bootloader DFU** (`board_reboot_to_uf2()`): tulis magic value **`0x57`** ke **`NRF_POWER->GPREGRET` (`0x4000051C`)** lalu `SCB->AIRCR` *system reset*.

### B. Driver Hardware `nRF52840`
- [x] **`GPIO`**: scan matriks baris/kolom `4x5` + debounce `5 ms` (*rollover-safe*) di `firmware/standalone-nrf52840/src/matrix_scan.{h,c}`. *(Konfigurasi `GPIO SENSE` wake-up masih menunggu tahap deep-sleep `T5`.)*
- [x] **`RTC` (32.768 kHz)**: `LFCLK` RC + `RTC1` (`PRESCALER=31`, `1024 Hz`, menghindari `RTC0` SoftDevice) di `src/power_nrf52840.{h,c}`.
- [x] **`SAADC`**: pembacaan tegangan baterai LiPo `PowerPro 401230` via `VDDHDIV5` + kurva discharge `3000..4200 mV -> 0..100%` di `src/saadc_nrf52840.{h,c}`.
- [x] **`VBUS` detect**: membaca `NRF_POWER->USBREGSTATUS` (`board_vbus_detected()`) di `src/board_nrf52840.c`.

### C. USB Device Stack (Mode Kabel & Live Config)
- [ ] Driver peripheral **`USBD`** `nRF52840` (atau wrapper tipis **TinyUSB**).
- [ ] **USB HID Keyboard** (`6KRO` minimal; `NKRO` opsional) kompatibel macOS, Linux, dan Windows.
- [ ] **USB CDC / Vendor HID** (jalur dua arah ke `9sweep GUI` untuk *live keymap*, streaming heatmap, dan *auto-tuner* tanpa re-flash).
- [ ] Dukungan **Consumer Control** (volume, media, brightness) dan **System Control** bila diperlukan.

### D. Bluetooth LE (BLE) Stack
> **Rekomendasi tegas:** jangan menulis stack BLE (`L2CAP`, `ATT`, `GATT`, `SMP`) dari nol. Buat FFI/binding ke **Nordic SoftDevice `S140`** atau **NimBLE**.

- [ ] Advertising, Pairing, Bonding, dan enkripsi (**Just Works / LESC**).
- [ ] **HID-over-GATT Profile (HOGP)** agar langsung terbaca sebagai keyboard Bluetooth standar di macOS/iOS/Android/Windows/Linux.
- [ ] **Battery Service (BAS)** agar persentase baterai tampil di OS.
- [ ] **Multi-profile slots** (minimal `3-5` slot bonding di flash) beserta perintah `BT_SEL`, `BT_NEXT/PREV`, dan `BT_CLR`.

### E. Protokol Wireless Split Kiri <-> Kanan
- [ ] Transport berlatensi rendah antar dua sisi via **BLE** atau **Nordic ESB (`2.4 GHz`)**.
- [x] CRC/enkripsi + sequence number agar paket tombol tidak duplikat atau hilang (`src/split_proto.{h,c}`: paket 8-byte, `CRC-8/SMBUS`, dedup `seq`). *(Enkripsi radio tetap mengikuti transport BLE/ESB.)*
- [x] **Anti-*stuck-key***: `split_rx_check_stall()` otomatis mengosongkan `peer_key_mask` & memanggil `keymap_release_all()` jika tautan diam `> 5000 ms`.
- [x] **Peluang fitur unggul (tidak ada di ZMK standar):**
  - *Dynamic Central Swap*: helper `split_decide_role(local_vbus, peer_vbus, is_left)` (sisi yang tercolok USB-C otomatis menjadi *Central*).
  - *Hybrid USB Lock*: ketika `VBUS` terdeteksi, kunci output ke `USB` secara deterministik (bisa dioverride manual via shortcut).

### F. Flash Storage Non-Volatile (NVM)
- [x] Abstraksi flash ring log dengan *wear-leveling* (`src/nvm_ring.{h,c}`: `170` slot `24 B` / page `4 KB`, recovery *torn write*). *(Backend register `NRF_NVMC` dipasang saat flashing hardware.)*
- [x] Menyimpan konfigurasi aktif keymap, timing `tap-hold`/`combo`, debounce, idle timeout (`src/config_blob.{h,c}` `"9SWP"` + `CRC-16/CCITT`), serta `nvm_ring_factory_reset()`. *(Bond keys BLE mengikuti stack `S140`/`NimBLE` pada `T4`.)*

### G. Power Management (Target Baterai `110 mAh` Tahan Mingguan)
- [x] **`System ON` (`WFI`)**: CPU tidur di antara tick via `board_sleep_wfi()`.
- [x] **`System OFF` (deep sleep)**: otomatis aktif setelah idle `15 menit` saat kabel USB-C tidak tercolok (`power_enter_system_off()` + `GPIO SENSE_High`).
- [ ] Kebijakan *advertising timeout* agar keyboard tidak terus memancarkan sinyal saat perangkat induk mati.

*(Tanpa manajemen daya yang benar, `nRF52840` bisa menguras `PowerPro 401230` `110 mAh` dalam `8-12` jam alih-alih mingguan.)*

### H. Integrasi Logic Core (`kara/9sweep.kr`)
- [x] Format keluaran `karac emit-c --bare-metal` (`--freestanding`) mendukung mode **no-stdlib / static memory** (`<stdint.h>` & `<stdbool.h>` saja, tanpa `malloc`, `printf`, `math.h`, atau header OS desktop).
- [x] API event sederhana dan deterministik:
  - `kara_init(KaraBareState *st)`
  - `kara_eval_<rule>(KaraBareState *st, ..., uint32_t now_ms)`
  - `kara_step(KaraBareState *st, const KaraBareInputs *in, uint32_t now_ms)`
- [ ] Perluas `9sweep.kr` & bahasa Kara untuk matriks penuh (`sweep_tick(now_ms, pressed_mask, &hid_report_out)` & `sweep_load_config(bytes, len)`).
- [x] Menjaga paritas pengujian antara `karac sim` (desktop), `emit-twin` (browser), `kara/test_9sweep_core.c` (host C99), dan modul ZMK `firmware/zmk-kara-module/` (target `nRF52840`).

---

## 4. Urutan Eksekusi Bertahap (Agar Risiko Kecil)

| Tahap | Target | Hasil Terukur | Status |
| :--- | :--- | :--- | :--- |
| **T0** | `firmware/zmk-config/` + GitHub Actions | File `.uf2` otomatis; keyboard langsung dipakai harian. | **Selesai (CI Hijau)** |
| **T1** | `kara/9sweep.kr` (Logic Core murni) | `karac check --strict`, `sim`, `graph`, `emit-twin`, dan `emit-c` lulus. | **Selesai** |
| **T2** | Eksperimen ZMK + `emit-c --bare-metal` (`firmware/zmk-kara-module/`) | `9sweep_core.h` lulus `cc -ffreestanding -Werror` & `test_9sweep_core.c` (7/7), **6/6 rule** wired ke event/work queue ZMK (`+384 B` flash, `+168 B` RAM). | **Selesai (CI Hijau)** |
| **T3** | Target `nRF52840` standalone tanpa ZMK (`firmware/standalone-nrf52840/`) | **Stage-A:** boot `0x26000`, `SysTick`, `WFI`, `GPREGRET=0x57`, UF2 `0xADA52840`. **Stage-B:** `SAADC` LiPo, matriks `4x5` + debounce `5 ms`, engine 7-layer lengkap (5 combo, mod-morph, tap-hold, Caps Word, 6KRO), deskriptor USB HID, core `float32` FPU. **Stage-C:** `TinyUSB` / `NRF_USBD`. | **Stage-B Aktif** |
| **T4** | Tambah `SoftDevice S140` / `NimBLE` (`BLE HOGP` + `BAS` + `NVM`) | Satu sisi sudah bisa Bluetooth mandiri ke MacBook. | Rencana |
| **T5** | Tambah Split Sync (`BLE` / `ESB`) + `System OFF` sleep | Dua sisi wireless penuh, bebas ZMK, opsi *Dynamic Central Swap*. | Rencana |
| **T6** | Integrasi live ke `9sweep GUI` (Wang + WanGUI) | Edit keymap, heatmap, *auto-tuner*, dan 1-klik update `.uf2`. | Rencana |

---

## 5. Kriteria Siap Produksi (Go / No-Go Sebelum Meninggalkan ZMK)

Firmware mandiri Kara/Wang baru layak menggantikan ZMK sebagai *daily driver* bila semua syarat berikut tercapai:

1. **Stabil mengetik 7 hari penuh** tanpa *dropped key*, *stuck key*, atau *random disconnect*.
2. **Reconnect macOS < 2 detik** setelah wake dari *sleep* / *System OFF*.
3. **Konsumsi daya realistis**: `PowerPro 401230` (`110 mAh`) bertahan minimal **>= 5 hari** pada sisi *Central* dan **>= 14 hari** pada sisi *Peripheral* (pemakaian harian normal).
4. **Update & recovery aman**: double-tap reset selalu masuk mode `NICENANO` UF2, dan ada fallback `settings_reset.uf2` jika konfigurasi/bonding bermasalah.
5. **Tidak ada short / konflik TRRS**: varian visor wireless (`9sweep_mcu_cover_wireless_*.stl`) tetap menjadi standar fisik karena jalur kiri <-> kanan selalu nirkabel.

---

## 6. Catatan Pemeliharaan

Perbarui dokumen ini setiap kali ada rilis baru **Kara (`karac`)** atau **Wang / WanGUI** yang menambahkan salah satu item di Bagian 3 (khususnya: *bare-metal C export*, target `thumbv7em-none-eabihf`, FFI `TinyUSB` / `SoftDevice S140` / `NimBLE`, atau serial/HID host library di Wang).
