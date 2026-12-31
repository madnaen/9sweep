/*
 * Bare-metal nRF52840 SAADC driver (VDDHDIV5, 12-bit, GAIN=1/2, REF=0.6V, TACQ=40us).
 * SPDX-License-Identifier: MIT
 */

#include "saadc_nrf52840.h"

/* Piecewise-linear 3.7V LiPo discharge table (PowerPro 401230, 110 mAh). */
typedef struct {
    uint16_t mv;
    uint8_t pct;
} LipoPoint;

static const LipoPoint k_lipo_curve[] = {
    { 4200U, 100U },
    { 4100U,  92U },
    { 4000U,  82U },
    { 3900U,  69U },
    { 3800U,  53U },
    { 3700U,  35U },
    { 3600U,  20U },
    { 3500U,  10U },
    { 3400U,   4U },
    { 3300U,   1U },
    { 3000U,   0U },
};

uint8_t saadc_lipo_mv_to_pct(uint16_t mv) {
    const uint32_t n = (uint32_t)(sizeof(k_lipo_curve) / sizeof(k_lipo_curve[0]));
    if (mv >= k_lipo_curve[0].mv) {
        return 100U;
    }
    if (mv <= k_lipo_curve[n - 1U].mv) {
        return 0U;
    }
    for (uint32_t i = 0U; i < n - 1U; i++) {
        uint16_t hi_mv = k_lipo_curve[i].mv;
        uint16_t lo_mv = k_lipo_curve[i + 1U].mv;
        if (mv <= hi_mv && mv >= lo_mv) {
            uint32_t span_mv = (uint32_t)(hi_mv - lo_mv);
            uint32_t span_pct = (uint32_t)(k_lipo_curve[i].pct - k_lipo_curve[i + 1U].pct);
            uint32_t off_mv = (uint32_t)(mv - lo_mv);
            return (uint8_t)(k_lipo_curve[i + 1U].pct + (off_mv * span_pct) / span_mv);
        }
    }
    return 0U;
}

uint16_t saadc_raw_to_vbat_mv(int16_t raw) {
    if (raw <= 0) {
        return 0U;
    }
    /*
     * REF = 600 mV, GAIN = 1/2 => input full-scale = 1200 mV at 12-bit (4096 steps).
     * VDDHDIV5 divides VDDH by 5 => Vbat full-scale = 6000 mV.
     */
    uint32_t mv = ((uint32_t)raw * 6000UL) / 4096UL;
    return (mv > 65535UL) ? 65535U : (uint16_t)mv;
}

#if defined(__arm__)

#define NRF_SAADC_BASE          0x40007000UL
#define SAADC_TASKS_START       (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x000UL))
#define SAADC_TASKS_SAMPLE      (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x004UL))
#define SAADC_TASKS_STOP        (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x008UL))
#define SAADC_EVENTS_STARTED    (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x100UL))
#define SAADC_EVENTS_END        (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x104UL))
#define SAADC_EVENTS_STOPPED    (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x114UL))
#define SAADC_ENABLE            (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x500UL))
#define SAADC_CH0_PSELP         (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x510UL))
#define SAADC_CH0_PSELN         (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x514UL))
#define SAADC_CH0_CONFIG        (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x518UL))
#define SAADC_RESOLUTION        (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x5F0UL))
#define SAADC_RESULT_PTR        (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x62CUL))
#define SAADC_RESULT_MAXCNT     (*(volatile uint32_t *)(NRF_SAADC_BASE + 0x630UL))

static volatile int16_t g_saadc_sample;

void saadc_init(void) {
    SAADC_ENABLE = 0U;
    SAADC_RESOLUTION = 2U; /* 12-bit */
    SAADC_CH0_PSELP = 0x0DU; /* VDDHDIV5 */
    SAADC_CH0_PSELN = 0x00U; /* NC (single-ended) */
    /* GAIN=1/2 (4 << 8), REFSEL=Internal 0.6V (0 << 12), TACQ=40us (5 << 16), MODE=SE (0 << 20) */
    SAADC_CH0_CONFIG = (4UL << 8) | (0UL << 12) | (5UL << 16) | (0UL << 20);
    SAADC_RESULT_PTR = (uint32_t)&g_saadc_sample;
    SAADC_RESULT_MAXCNT = 1U;
    SAADC_ENABLE = 1U;
}

bool saadc_read_battery_mv(uint16_t *out_mv) {
    if (!out_mv) {
        return false;
    }

    uint32_t timeout = 100000U;
    SAADC_EVENTS_STARTED = 0U;
    SAADC_EVENTS_END = 0U;
    SAADC_EVENTS_STOPPED = 0U;

    SAADC_TASKS_START = 1U;
    while (!SAADC_EVENTS_STARTED && --timeout > 0U) { }
    if (timeout == 0U) {
        return false;
    }

    timeout = 100000U;
    SAADC_TASKS_SAMPLE = 1U;
    while (!SAADC_EVENTS_END && --timeout > 0U) { }
    if (timeout == 0U) {
        return false;
    }

    timeout = 100000U;
    SAADC_TASKS_STOP = 1U;
    while (!SAADC_EVENTS_STOPPED && --timeout > 0U) { }

    *out_mv = saadc_raw_to_vbat_mv(g_saadc_sample);
    return (*out_mv >= 2000U && *out_mv <= 5500U);
}

#else

void saadc_init(void) { }
bool saadc_read_battery_mv(uint16_t *out_mv) {
    if (!out_mv) {
        return false;
    }
    *out_mv = 0U;
    return false;
}

#endif
