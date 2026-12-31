# 9sweep `T3` Standalone Bare-Metal `nRF52840` Firmware (No ZMK)

Firmware mandiri **Kara (`9sweep_core_f32.h`)** di `nRF52840 Pro Micro SuperMini` / `nice!nano v2` tanpa Zephyr, tanpa ZMK, tanpa `libc`, dan tanpa alokasi heap.

## Isi & Arsitektur (`T3 Stage-B`)
- `linker/nrf52840_s140.ld`: peta memori aman untuk bootloader UF2 Adafruit / `nice!nano` (`FLASH 0x00026000`, `792 KB`; `RAM 0x20006000`, `232 KB`).
- `src/startup.c`: vector table ARM Cortex-M4F, `Reset_Handler`, copy `.data`, zero `.bss`, dan aktivasi FPU (`CPACR`).
- `src/board_nrf52840.{h,c}`: register `nRF52840` langsung (`SysTick` `1 ms`, LED `P0.15`, deteksi `VBUS`, tidur `WFI`, dan helper reboot UF2 via `NRF_POWER->GPREGRET = 0x57`).
- `src/saadc_nrf52840.{h,c}`: driver `SAADC` `VDDHDIV5` (`12-bit`, `GAIN=1/2`, `TACQ=40us`) + kurva discharge LiPo `PowerPro 401230` (`3000..4200 mV -> 0..100%`).
- `src/matrix_scan.{h,c}`: scanner `4x5` `col2row` GPIO + debouncer per tombol `5 ms` (*rollover-safe*).
- `src/keymap_9sweep.{h,c}`: engine **7-layer `9sweep Vibe v1.0`** (`BASE`, `CLMK`, `NAV`, `NUM`, `SYM`, `FN`, `GAME`), 5 combo khusus `BASE`, `colon_semi` mod-morph dengan supresi Shift, balanced tap-hold `185 ms`, quick-tap `175 ms`, One-Shot Shift `1000 ms`, Caps Word, `GAME` passthrough, `FN+Y` soft UF2 reboot, dan guard `6KRO`.
- `src/usb_hid_9sweep.{h,c}`: deskriptor standar USB 2.0 HID Boot/6KRO Keyboard (`63 B` report descriptor, device `18 B`, config `34 B`).
- `src/hid_consumer.{h,c}`: deskriptor Consumer Control `23 B` (volume, mute, brightness, media).
- `src/power_nrf52840.{h,c}`: `LFCLK` `32.768 kHz` RC + `RTC1` (`1024 Hz`), policy tidur `15 menit` (*USB-aware*), dan `System OFF` (`NRF_POWER->SYSTEMOFF=1`) dengan wake-up `GPIO SENSE_High`.
- `src/split_proto.{h,c}`: protokol split sync 8-byte (`CRC-8/SMBUS`, dedup `seq`, keepalive anti-stuck `> 5000 ms`, dan **Dynamic Central Swap**).
- `src/config_blob.{h,c}`: codec biner `20 B` untuk *live config* / NVM (`"9SWP"`, `CRC-16/CCITT`, validasi batas parameter ketat).
- `src/nvm_ring.{h,c}`: *append-only wear-leveled flash ring log* (`170` slot / page `4 KB`, pemulihan *torn write*, *factory reset*).
- `src/nvm_nrf52840.{h,c}`: backend flash hardware `NRF_NVMC` (`0x4001E000`) pada halaman `0x000EC000`.
- `src/live_proto.{h,c}` & `src/live_handler.{h,c}`: *streaming framing protocol* (`0x9E` + `cmd` + `len` + `payload` + `CRC-16`) dan dispatcher perintah `PING`/`GET_STATUS`/`GET_CONFIG`/`SET_CONFIG`/`FACTORY_RESET`/`ENTER_BOOTLOAD`.
- `scripts/sweep_ctl.py`: CLI host zero-dependency untuk encode/decode frame & `config_blob` (terverifikasi paritas byte-identik Python <-> C99).
- `src/main.c`: menyatukan seluruh driver + core **`9sweep_core_f32.h`** (`float32` hardware FPU, zero double promotion).
- `tests/test_keymap_engine.c`: suite unit test host C99 (`-std=c99 -O2 -Wall -Wextra -Wdouble-promotion -Werror`).
- `scripts/bin2uf2.py`: konverter zero-dependency `.bin -> .uf2` (`family ID 0xADA52840`).

## Test & Build
```bash
cd firmware/standalone-nrf52840
make test   # unit test host C99
make        # build ARM Cortex-M4F .elf/.hex/.bin/.uf2 (butuh arm-none-eabi-gcc)
```

Otomatis dijalankan di GitHub Actions [build-standalone.yml](../../.github/workflows/build-standalone.yml).

## Batas Tahap Saat Ini (`Stage-B`)
- **Sudah selesai & teruji:** boot `0x26000`, `SysTick`, FPU `float32`, `WFI`, `SAADC` LiPo, matriks `4x5` + debounce `5 ms`, engine 7-layer lengkap + 5 combo + mod-morph + tap-hold, deskriptor USB HID 6KRO, soft-DFU `0x57`, dan `9sweep_core_f32.h`.
- **Belum (`T3 Stage-C`):** mengikat `usb_hid_9sweep.{h,c}` ke `TinyUSB` (`OPT_MCU_NRF5X`) atau driver `NRF_USBD` agar paket 6KRO benar-benar terkirim lewat kabel USB-C, lalu verifikasi pin matriks pada PCB fisik. Untuk pemakaian harian tetap gunakan `firmware/zmk-config/`.
