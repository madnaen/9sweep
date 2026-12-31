/*
 * 9sweep T3 Stage-A: standalone bare-metal nRF52840 firmware (zero ZMK, zero libc).
 *
 * Boots directly from the nice!nano / Adafruit S140 UF2 bootloader (0x26000),
 * initializes SysTick 1 ms timer, executes the karac-generated `9sweep_core.h`
 * supervision loop inside WFI sleep, and exposes soft UF2 reboot (GPREGRET=0x57).
 *
 * Next milestone (T3 Stage-B): attach TinyUSB HID keyboard + CDC live config.
 * SPDX-License-Identifier: MIT
 */

#include "board_nrf52840.h"
#include "9sweep_core.h"

static KaraBareState g_kara_state;

int main(void) {
    board_init();
    kara_init(&g_kara_state);

    uint32_t last_blink_ms = 0U;
    bool led_on = false;

    for (;;) {
        uint32_t now_ms = board_millis();

        /* Stage-A placeholder inputs until SAADC + 4x5 matrix scan are wired. */
        KaraBareInputs in = {
            .batt_pct = board_vbus_detected() ? 100.0 : 50.0,
            .batt_pct_ok = true,
            .scan_age_ms = 10.0,
            .scan_age_ms_ok = true,
            .hold_age_ms = 0.0,
            .hold_age_ms_ok = true,
            .combo_gap_ms = 100.0,
            .combo_gap_ms_ok = true,
            .prior_idle_ms = 200.0,
            .prior_idle_ms_ok = true,
            .link_idle_s = 0.0,
            .link_idle_s_ok = true,
        };

        kara_step(&g_kara_state, &in, now_ms);

        /* Heartbeat LED (faster pulse when ble_power_save is active). */
        uint32_t period_ms = g_kara_state.ble_power_save ? 250U : 1000U;
        if ((uint32_t)(now_ms - last_blink_ms) >= period_ms) {
            last_blink_ms = now_ms;
            led_on = !led_on;
            board_led_set(led_on);
        }

        board_sleep_wfi();
    }
}
