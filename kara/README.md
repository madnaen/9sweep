# 9sweep Kara Model (`T1` & `T2`: Supervision Core + ZMK Module)

Model logika pengawasan dan parameter timing **`9sweep Vibe v1.0`** yang ditulis dalam **Kara (`karac 1.1.1`)**, lengkap dengan keluaran C99 *bare-metal / freestanding* (`out/9sweep_core.h`) yang terhubung ke modul Zephyr/ZMK (`firmware/zmk-kara-module/`).

Dokumen target jangka panjang (firmware 100% lepas dari ZMK): [11-kara-wang-standalone-firmware.md](../docs/11-kara-wang-standalone-firmware.md).

## Isi File
- `9sweep.kr`: 3 unit, 6 sensor, 6 aktuator, 6 aturan (`battery_guard`, `debounce_filter`, `taphold_gate`, `combo_idle_guard`, `combo_window`, `split_anti_stuck`).
- `out/9sweep.mmd`: flowchart Mermaid hasil `karac graph kara/9sweep.kr`.
- `out/9sweep.twin.html`: digital twin HTML offline (3.9 KB) hasil `karac emit-twin kara/9sweep.kr`.
- `out/9sweep.c`: C99 CLI hasil `karac emit-c kara/9sweep.kr` (terverifikasi `cc -std=c99 -Wall -Wextra`).
- `out/9sweep_core.h`: C99 *freestanding / bare-metal* (`<stdint.h>` & `<stdbool.h>` saja, zero heap, zero `stdio`/`stdlib`/`math`, rollover-safe `uint32_t`) hasil `karac emit-c --bare-metal kara/9sweep.kr`.
- `test_9sweep_core.c`: unit test host C99 (`-Wall -Wextra -Werror`) untuk seluruh 6 rule, hysteresis, timer expiry, NaN failsafe, dan rollover `uint32_t`.

## Status Verifikasi (`karac 1.1.1`)

| Perintah | Hasil | Catatan |
| :--- | :--- | :--- |
| `karac fmt --check kara/9sweep.kr` | **Lulus** | Format kanonik |
| `karac check --strict kara/9sweep.kr` | **Lulus (0 warning)** | 3 units, 6 sensors, 6 actuators, 6 rules |
| `karac sim kara/9sweep.kr` | **Lulus** | Simulasi `battery_guard` (`t=0..8`, termasuk `[ANOMALY]` dan `FAILSAFE`) |
| `karac graph kara/9sweep.kr` | **Lulus** | 6 rule tergambar ke `out/9sweep.mmd` |
| `karac emit-twin kara/9sweep.kr` | **Lulus** | 6 sensor/aktuator/rule ke `out/9sweep.twin.html` |
| `karac emit-c kara/9sweep.kr` + `cc -std=c99` | **Lulus (0 warning)** | Fix scope `{ ... }` per rule di `kara/src/02_emit.wg` (40/40 smoke test lulus) |
| `karac emit-c --bare-metal kara/9sweep.kr` + `cc -ffreestanding -Werror` | **Lulus (0 warning)** | API `kara_init`, `kara_eval_<rule>`, `kara_step` (zero stdlib) |
| `kara/test_9sweep_core.c` | **Lulus (7/7 grup)** | Cek semua 6 rule, hysteresis, expiry `60s`, NaN failsafe, rollover |

## Temuan & Perbaikan di `karac 1.1.1`

1. **[SUDAH DIPERBAIKI LOKAL] Bug `emit-c` multi-rule (`redefinition of 'action'` & `'z'`):** diperbaiki dengan membungkus tiap rule dalam blok `{ ... }` di `/Users/mac/Developer/KarawangDev/kara/src/02_emit.wg`.
2. **[SUDAH DIPERBAIKI LOKAL] Tabrakan nama fungsi `jstr` dengan runtime `wangc 0.1.187` (`wg_jstr`):** diganti menjadi `kjstr` di `src/01_parse.wg`, `src/02_emit.wg`, dan `src/03_main.wg`.
3. **[SUDAH DITAMBAHKAN LOKAL] Mode `emit-c --bare-metal` (`--freestanding`):** mengeluarkan header statis tanpa `libc`/`libm`/`malloc`, dengan `kara_init`, `kara_eval_<rule>`, dan `kara_step` (40/40 smoke test lulus).
4. **Keterbatasan `sim` & `failsafe`:** `karac sim` baru mensimulasikan rule pertama dengan deret mock tetap (`20..95`), dan label `FAILSAFE` di `sim`/`graph` selalu mencetak `.off()`.
5. **Primitif bahasa untuk matriks keyboard penuh belum ada:** bitmask (`uint32_t`/`uint64_t`), array/lookup table (`7 x 36` keymap), `enum`/`struct`, dan fungsi helper. *(Interval `ms` seperti `every 1ms` sudah didukung parser `parse_interval_ms`.)*

## Cara Menjalankan Ulang

```bash
karac fmt --check kara/9sweep.kr
karac check --strict kara/9sweep.kr
karac sim kara/9sweep.kr
karac graph kara/9sweep.kr > kara/out/9sweep.mmd
karac emit-twin kara/9sweep.kr > kara/out/9sweep.twin.html
karac emit-c kara/9sweep.kr > kara/out/9sweep.c
karac emit-c --bare-metal kara/9sweep.kr > kara/out/9sweep_core.h
cp kara/out/9sweep_core.h firmware/zmk-kara-module/include/9sweep_core.h
cc -std=c99 -ffreestanding -Wall -Wextra -Werror -Wno-unused-function -x c -fsyntax-only kara/out/9sweep_core.h
cc -std=c99 -O2 -Wall -Wextra -Werror kara/test_9sweep_core.c -o /tmp/test_9sweep_core && /tmp/test_9sweep_core
```
