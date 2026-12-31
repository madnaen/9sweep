/*
 * nRF52840 low-power timing (RTC1 @ 32.768 kHz LFRC) and idle System OFF policy.
 * Matches ZMK CONFIG_ZMK_IDLE_SLEEP_TIMEOUT=900000 (15 min) when unplugged.
 * SPDX-License-Identifier: MIT
 */

#ifndef POWER_NRF52840_H
#define POWER_NRF52840_H

#include <stdint.h>
#include <stdbool.h>

#define SWEEP_IDLE_SLEEP_MS  900000U /* 15 minutes */

typedef struct {
    uint32_t last_activity_ms;
    uint32_t timeout_ms;
    bool initialized;
} PowerIdleState;

void power_idle_init(PowerIdleState *ps, uint32_t timeout_ms, uint32_t now_ms);
void power_idle_activity(PowerIdleState *ps, uint32_t now_ms);
bool power_idle_should_sleep(const PowerIdleState *ps, uint32_t now_ms, bool vbus_connected);

/* Hardware RTC1 (32.768 kHz / 32 = 1024 Hz) & System OFF helpers (nRF52840). */
void power_rtc1_init(void);
uint32_t power_rtc1_millis(void);
void power_enter_system_off(bool is_right_half);

#endif /* POWER_NRF52840_H */
