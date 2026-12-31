# 9sweep `T3` Standalone Bare-Metal `nRF52840` Firmware (No ZMK)

Tahap awal (**T3 Stage-A**) menuju firmware mandiri **Kara (`9sweep_core.h`)** di `nRF52840 Pro Micro SuperMini` / `nice!nano v2` tanpa Zephyr, tanpa ZMK, tanpa `libc`, dan tanpa alokasi heap.

## Isi & Arsitektur
- `linker/nrf52840_s140.ld`: peta memori aman untuk bootloader UF2 Adafruit / `nice!nano` (`FLASH 0x00026000`, `792 KB`; `RAM 0x20006000`, `232 KB`).
- `src/startup.c`: vector table ARM Cortex-M4F, `Reset_Handler`, copy `.data`, zero `.bss`, dan aktivasi FPU (`CPACR`).
- `src/board_nrf52840.{h,c}`: register `nRF52840` langsung (`SysTick` `1 ms`, LED `P0.15`, deteksi `VBUS`, tidur `WFI`, dan helper reboot UF2 via `NRF_POWER->GPREGRET = 0x57`).
- `src/main.c`: menjalankan `kara_init()` dan `kara_step()` langsung dari [9sweep_core.h](../../kara/out/9sweep_core.h).
- `scripts/bin2uf2.py`: konverter zero-dependency `.bin -> .uf2` (`family ID 0xADA52840`).

## Build
Dengan `arm-none-eabi-gcc` terpasang (otomatis dijalankan di GitHub Actions [build-standalone.yml](../../.github/workflows/build-standalone.yml)):

```bash
cd firmware/standalone-nrf52840
make
```

Output: `build/9sweep_t3.elf`, `build/9sweep_t3.hex`, `build/9sweep_t3.bin`, dan `build/9sweep_t3_standalone.uf2`.

## Batas Tahap Saat Ini (`Stage-A`)
- **Sudah jalan:** boot `0x26000`, `SysTick`, FPU, deteksi `VBUS`, `WFI`, heartbeat LED, soft-DFU `0x57`, dan eksekusi `9sweep_core.h` murni tanpa ZMK.
- **Belum (`T3 Stage-B`):** scan matriks `4x5`, `SAADC` baterai, serta stack `TinyUSB` (USB HID keyboard + CDC live config). Untuk pemakaian harian tetap gunakan `firmware/zmk-config/`.
