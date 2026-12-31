/*
 * Bare-metal nRF52840 SAADC battery voltage reader (VDDHDIV5) + LiPo curve.
 * Pure C99 curve helper works identically on host tests and Cortex-M4F.
 * SPDX-License-Identifier: MIT
 */

#ifndef SAADC_NRF52840_H
#define SAADC_NRF52840_H

#include <stdint.h>
#include <stdbool.h>

/* Convert single-cell LiPo voltage (mV) to percentage (0..100). */
uint8_t saadc_lipo_mv_to_pct(uint16_t mv);

/* Convert raw 12-bit SAADC sample (VDDHDIV5, GAIN=1/2, REF=0.6V) to mV. */
uint16_t saadc_raw_to_vbat_mv(int16_t raw);

/* Hardware SAADC routines (nRF52840 register level). */
void saadc_init(void);
bool saadc_read_battery_mv(uint16_t *out_mv);

#endif /* SAADC_NRF52840_H */
