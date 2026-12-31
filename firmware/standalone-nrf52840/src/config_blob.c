/*
 * 9sweep T6 Live Config / NVM Blob Codec implementation (zero libc, zero heap).
 * SPDX-License-Identifier: MIT
 */

#include "config_blob.h"

uint16_t config_crc16_ccitt(const uint8_t *data, uint32_t len) {
    uint16_t crc = 0xFFFFU;
    for (uint32_t i = 0U; i < len; i++) {
        crc ^= (uint16_t)((uint16_t)data[i] << 8);
        for (uint8_t b = 0U; b < 8U; b++) {
            if ((crc & 0x8000U) != 0U) {
                crc = (uint16_t)((crc << 1) ^ 0x1021U);
            } else {
                crc = (uint16_t)(crc << 1);
            }
        }
    }
    return crc;
}

void config_blob_defaults(SweepConfigBlob *cfg) {
    if (!cfg) {
        return;
    }
    cfg->tapping_term_ms = 185U;
    cfg->quick_tap_ms = 175U;
    cfg->combo_timeout_ms = 32U;
    cfg->combo_idle_ms = 120U;
    cfg->debounce_ms = 5U;
    cfg->idle_sleep_ms = 900000U;
    cfg->default_layer = 0U;
}

bool config_blob_validate(const SweepConfigBlob *cfg) {
    if (!cfg) {
        return false;
    }
    if (cfg->tapping_term_ms < 100U || cfg->tapping_term_ms > 400U) return false;
    if (cfg->quick_tap_ms < 50U || cfg->quick_tap_ms > 300U) return false;
    if (cfg->combo_timeout_ms < 15U || cfg->combo_timeout_ms > 100U) return false;
    if (cfg->combo_idle_ms > 400U) return false;
    if (cfg->debounce_ms < 1U || cfg->debounce_ms > 25U) return false;
    if (cfg->idle_sleep_ms < 60000U || cfg->idle_sleep_ms > 3600000U) return false;
    if (cfg->default_layer > 1U) return false;
    return true;
}

static void put_u16(uint8_t *p, uint16_t v) {
    p[0] = (uint8_t)(v & 0xFFU);
    p[1] = (uint8_t)((v >> 8) & 0xFFU);
}

static uint16_t get_u16(const uint8_t *p) {
    return (uint16_t)(((uint16_t)p[0]) | (((uint16_t)p[1]) << 8));
}

bool config_blob_encode(const SweepConfigBlob *cfg, uint8_t out[SWEEP_CFG_SIZE]) {
    if (!config_blob_validate(cfg) || !out) {
        return false;
    }
    out[0] = '9';
    out[1] = 'S';
    out[2] = 'W';
    out[3] = 'P';
    out[4] = SWEEP_CFG_VERSION;
    out[5] = cfg->default_layer;
    put_u16(&out[6], cfg->tapping_term_ms);
    put_u16(&out[8], cfg->quick_tap_ms);
    put_u16(&out[10], cfg->combo_timeout_ms);
    put_u16(&out[12], cfg->combo_idle_ms);
    out[14] = (uint8_t)cfg->debounce_ms;
    out[15] = 0U;
    /* Store idle_sleep_ms in seconds so packet stays compact (20B total). */
    put_u16(&out[16], (uint16_t)(cfg->idle_sleep_ms / 1000U));
    put_u16(&out[18], config_crc16_ccitt(out, 18U));
    return true;
}

bool config_blob_decode(const uint8_t in[SWEEP_CFG_SIZE], SweepConfigBlob *out) {
    if (!in || !out) {
        return false;
    }
    if (in[0] != '9' || in[1] != 'S' || in[2] != 'W' || in[3] != 'P') {
        return false;
    }
    if (in[4] != SWEEP_CFG_VERSION) {
        return false;
    }
    if (config_crc16_ccitt(in, 18U) != get_u16(&in[18])) {
        return false;
    }
    SweepConfigBlob tmp;
    tmp.default_layer = in[5];
    tmp.tapping_term_ms = get_u16(&in[6]);
    tmp.quick_tap_ms = get_u16(&in[8]);
    tmp.combo_timeout_ms = get_u16(&in[10]);
    tmp.combo_idle_ms = get_u16(&in[12]);
    tmp.debounce_ms = (uint16_t)in[14];
    tmp.idle_sleep_ms = ((uint32_t)get_u16(&in[16])) * 1000U;
    if (!config_blob_validate(&tmp)) {
        return false;
    }
    *out = tmp;
    return true;
}
