# 9sweep Firmware Options

Repo ini dirancang agar siapa pun yang mereproduksi `9sweep` bisa memilih jalur firmware sesuai kebutuhan dan hardware.

| Jalur | Folder / Dokumen | Koneksi Split | Status | Cocok Untuk |
| :--- | :--- | :--- | :--- | :--- |
| **1. ZMK Wireless (Rekomendasi)** | `firmware/zmk-config/` | BLE (tanpa TRRS) + USB-C Kiri | **Siap Build (GitHub Actions)** | Build wireless `nRF52840 SuperMini` / `nice!nano v2` + baterai `401230` |
| **2. QMK / Vial Wired** | `firmware/qmk/` *(rencana)* | Kabel TRRS 4-kutub | Rencana | Build kabel `RP2040` / `Pro Micro` **tanpa baterai** |
| **3. ZMK + Kara Module (`T2`)** | `firmware/zmk-kara-module/` + `config/kara.conf` | BLE (tanpa TRRS) + USB-C Kiri | **Hijau di CI (6/6 rule)** | Evaluasi `9sweep_core.h` live dari event tombol & baterai ZMK (`+384 B` flash) |
| **4. Standalone `nRF52840` (`T3 Stage-B`)** | `firmware/standalone-nrf52840/` | Bare-metal tanpa ZMK | **Stage-B (test + CI `.uf2`)** | `SAADC`, matriks `4x5`, engine 7-layer + 5 combo + 6KRO, deskriptor USB HID, core `float32` |
| **5. Kara / Wang Full (`T3-C..T6`)** | [11-kara-wang-standalone-firmware.md](../docs/11-kara-wang-standalone-firmware.md) | USB `TinyUSB` / BLE custom | Rencana | Lepas total dari ZMK pada `nRF52840` |

---

## Cara Build & Flash ZMK Wireless (`firmware/zmk-config/`)

Konfigurasi di `firmware/zmk-config/` memakai **ZMK `main` (Zephyr 4.1 / HWMv2, board `nice_nano//zmk`)** dengan shield `corne_left` / `corne_right` dan `zmk,physical-layout = &foostan_corne_5col_layout` (36 tombol, identik dengan matriks [Chocofi](https://github.com/pashutk/chocofi)).

### 1. Ambil file `.uf2`
1. Buka tab **Actions** di repository GitHub (`madnaen/9sweep`).
2. Pilih workflow **Build 9sweep ZMK Firmware** yang hijau (atau klik **Run workflow** secara manual).
3. Unduh artifact `.uf2` sesuai varian yang kamu cetak/uji:
   - **Standar (hemat baterai, visor polos wireless):** `9sweep_left.uf2` & `9sweep_right.uf2`
   - **Opsional OLED `0.91"` (`SSD1306`, visor OLED):** `9sweep_oled_left.uf2` & `9sweep_oled_right.uf2` *(catatan: OLED standar menguras baterai `110 mAh` lebih cepat)*
   - **Eksperimental `T2` (ZMK + modul C `9sweep_core.h` dari Kara):** `9sweep_kara_left.uf2` & `9sweep_kara_right.uf2` *(menjalankan `kara_eval_battery_guard` tiap 30 detik di work queue berdaya rendah tanpa mengubah perilaku ketik/BLE standar)*
   - **Reset pairing Bluetooth:** `settings_reset.uf2`

### 2. Flash ke `nRF52840 SuperMini` / `nice!nano v2`
1. Sambungkan **setengah kiri** ke komputer via kabel **data** USB-C.
2. Tekan tombol **Reset 2x cepat** sampai muncul drive `NICENANO`.
3. Seret `9sweep_left.uf2` ke dalam drive `NICENANO` (otomatis *eject* & *reboot*).
4. Ulangi untuk **setengah kanan** dengan `9sweep_right.uf2`.
5. **Penting:** pada build wireless dengan baterai aktif, **jangan pernah pasang kabel TRRS**.

### 3. Pindah Mode USB / Bluetooth (`Layer 5: FN`)
Tahan tombol jempol kanan luar **`RT0` (`-`)** untuk membuka Layer `FN`:
- **`BT0..BT4`**: pindah profil Bluetooth (5 perangkat).
- **`BTCLR`**: hapus pairing profil aktif.
- **`OUT_TOG`**: pindah output utama **USB <-> BLE** (kabel USB-C dicolok ke sisi **kiri**).
- **`TG_C`**: toggle `QWERTY Vibe` <-> `Colemak-DH Vibe`.
- **`TG_G`**: toggle mode `GAME` (tanpa *tap-hold* dan tanpa *combo*).
- **`BOOT`**: masuk bootloader UF2 tanpa bongkar case.
- **`RST`**: *software reset*.

---

## Pemetaan Keymap
Seluruh 7 layer, *mod-morph* `:` / `;`, *One-Shot Shift*, dan 5 *combo* aman mengikuti [10-9sweep-keymap-spec.md](../docs/10-9sweep-keymap-spec.md).
Catatan keamanan *combo*: 5 *combo* (`Q+W`, `U+I`, `J+K`, `K+L`, `F+J`) dibatasi ke `layers = <BASE>` (`QWERTY`) agar mengetik bigram seperti `ne` atau `ei` di mode `Colemak-DH` tidak memicu *delete word* / *shift+enter*.
