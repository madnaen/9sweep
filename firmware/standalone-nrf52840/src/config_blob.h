/*
 * 9sweep T6 Live Config / NVM Blob Codec (magic "9SWP", version 1, CRC-16/CCITT).
 * Shared binary contract between bare-metal firmware and future 9sweep GUI.
 * SPDX-License-Identifier: MIT
 */

#ifndef CONFIG_BLOB_H
#define CONFIG_BLOB_H

#include <stdint.h>
#include <stdbool.h>

#define SWEEP_CFG_SIZE      20U
#define SWEEP_CFG_VERSION   1U

typedef struct {
    uint16_t tapping_term_ms;   /* 100..400 */
    uint16_t quick_tap_ms;      /* 50..300 */
    uint16_t combo_timeout_ms;  /* 15..100 */
    uint16_t combo_idle_ms;     /* 0..400 */
    uint16_t debounce_ms;       /* 1..25 */
    uint32_t idle_sleep_ms;     /* 60000..3600000 */
    uint8_t default_layer;      /* 0=BASE, 1=CLMK */
} SweepConfigBlob;

uint16_t config_crc16_ccitt(const uint8_t *data, uint32_t len);
void config_blob_defaults(SweepConfigBlob *cfg);
bool config_blob_validate(const SweepConfigBlob *cfg);
bool config_blob_encode(const SweepConfigBlob *cfg, uint8_t out[SWEEP_CFG_SIZE]);
bool config_blob_decode(const uint8_t in[SWEEP_CFG_SIZE], SweepConfigBlob *out);

#endif /* CONFIG_BLOB_H */
