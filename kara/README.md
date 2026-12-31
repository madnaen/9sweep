# 9sweep Kara Model (`T1`: Supervision & Timing Rules)

Model logika pengawasan dan parameter timing **`9sweep Vibe v1.0`** yang ditulis dalam **Kara (`karac 1.1.1`)**.

Dokumen target jangka panjang (firmware 100% lepas dari ZMK): [11-kara-wang-standalone-firmware.md](../docs/11-kara-wang-standalone-firmware.md).

## Isi File
- `9sweep.kr`: 3 unit, 6 sensor, 6 aktuator, 6 aturan (`battery_guard`, `debounce_filter`, `taphold_gate`, `combo_idle_guard`, `combo_window`, `split_anti_stuck`).
- `out/9sweep.mmd`: flowchart Mermaid hasil `karac graph kara/9sweep.kr`.
- `out/9sweep.twin.html`: digital twin HTML offline (3.9 KB) hasil `karac emit-twin kara/9sweep.kr`.
- `out/9sweep.c`: C99 hasil `karac emit-c kara/9sweep.kr` (terverifikasi `cc -std=c99 -Wall -Wextra`).

## Status Verifikasi (`karac 1.1.1`)

| Perintah | Hasil | Catatan |
| :--- | :--- | :--- |
| `karac fmt --check kara/9sweep.kr` | **Lulus** | Format kanonik |
| `karac check --strict kara/9sweep.kr` | **Lulus (0 warning)** | 3 units, 6 sensors, 6 actuators, 6 rules |
| `karac sim kara/9sweep.kr` | **Lulus** | Simulasi `battery_guard` (`t=0..8`, termasuk `[ANOMALY]` dan `FAILSAFE`) |
| `karac graph kara/9sweep.kr` | **Lulus** | 6 rule tergambar ke `out/9sweep.mmd` |
| `karac emit-twin kara/9sweep.kr` | **Lulus** | 6 sensor/aktuator/rule ke `out/9sweep.twin.html` |
| `karac emit-c kara/9sweep.kr` + `cc -std=c99` | **Lulus (0 warning)** | Setelah fix scope `{ ... }` per rule di `kara/src/02_emit.wg` (39/39 smoke test lulus) |

## Temuan di `karac 1.1.1` (Status & Feedback untuk Rilis Kara Berikutnya)

1. **[SUDAH DIPERBAIKI LOKAL] Bug `emit-c` multi-rule (`redefinition of 'action'` & `'z'`):** diperbaiki dengan membungkus tiap rule dalam blok `{ ... }` di `/Users/mac/Developer/KarawangDev/kara/src/02_emit.wg` + regression test `[39/39]` di `tests/smoke.sh`, di-install ulang ke `~/.local/bin/karac` (39/39 smoke test lulus).
2. **Mode `emit-c` belum *bare-metal / no-stdlib*:** keluaran saat ini berupa CLI desktop (`stdio.h`, `stdlib.h`, `string.h`, `math.h`, `printf`), belum berupa fungsi statis siap MCU (`sweep_init`, `sweep_tick`, `sweep_load_config`).
3. **Keterbatasan `sim` & `failsafe`:** `karac sim` baru mensimulasikan rule pertama dengan deret mock tetap (`20..95`), dan label `FAILSAFE` di `sim`/`graph` selalu mencetak `.off()`.
4. **Primitif bahasa untuk matriks keyboard penuh belum ada:** bitmask (`uint32_t`/`uint64_t`), array/lookup table (`7 x 36` keymap), `enum`/`struct`, fungsi helper, dan interval `every 1ms`. *(Catatan: kondisi majemuk `&&` sudah didukung `karac`.)*

## Cara Menjalankan Ulang

```bash
karac fmt --check kara/9sweep.kr
karac check --strict kara/9sweep.kr
karac sim kara/9sweep.kr
karac graph kara/9sweep.kr > kara/out/9sweep.mmd
karac emit-twin kara/9sweep.kr > kara/out/9sweep.twin.html
karac emit-c kara/9sweep.kr > kara/out/9sweep.c
cc -std=c99 -Wall -Wextra kara/out/9sweep.c -lm -o /tmp/9sweep_sim
/tmp/9sweep_sim 15
```
