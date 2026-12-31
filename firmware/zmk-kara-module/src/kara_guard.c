/*
 * 9sweep T2 ZMK <-> Kara bare-metal bridge (nRF52840 / Zephyr)
 *
 * Wraps the karac-generated freestanding header `9sweep_core.h` inside a
 * low-power Zephyr delayable work queue without altering standard ZMK typing,
 * BLE HOGP, or power management paths.
 *
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/init.h>
#include <zephyr/logging/log.h>

#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
#include <zmk/battery.h>
#endif

#include "9sweep_core.h"

LOG_MODULE_REGISTER(ninesweep_kara, CONFIG_ZMK_LOG_LEVEL);

static KaraBareState g_kara_state;
static bool g_last_ble_power_save;
static bool g_last_failsafe;
static struct k_work_delayable g_kara_work;

const KaraBareState *ninesweep_kara_state(void) {
    return &g_kara_state;
}

static void kara_guard_work_handler(struct k_work *work) {
    ARG_UNUSED(work);

    uint32_t now_ms = k_uptime_get_32();
    double batt_pct = 0.0;
    bool batt_ok = false;

#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
    uint8_t soc = zmk_battery_state_of_charge();
    if (soc <= 100U) {
        batt_pct = (double)soc;
        batt_ok = true;
    }
#endif

    (void)kara_eval_battery_guard(&g_kara_state, batt_pct, batt_ok, now_ms);

    if (g_kara_state.rule_battery_guard_failsafe != g_last_failsafe) {
        g_last_failsafe = g_kara_state.rule_battery_guard_failsafe;
        if (g_last_failsafe) {
            LOG_WRN("kara battery_guard failsafe active (sensor unavailable)");
        }
    }

    if (g_kara_state.ble_power_save != g_last_ble_power_save) {
        g_last_ble_power_save = g_kara_state.ble_power_save;
        LOG_INF("kara ble_power_save -> %s", g_last_ble_power_save ? "ON" : "OFF");
    }

    k_work_schedule(&g_kara_work, K_MSEC(KARA_INTERVAL_battery_guard_MS));
}

static int kara_guard_init(void) {
    kara_init(&g_kara_state);
    g_last_ble_power_save = false;
    g_last_failsafe = false;

    k_work_init_delayable(&g_kara_work, kara_guard_work_handler);
    k_work_schedule(&g_kara_work, K_MSEC(KARA_INTERVAL_battery_guard_MS));

    LOG_INF("9sweep Kara guard initialized (interval %u ms)", KARA_INTERVAL_battery_guard_MS);
    return 0;
}

SYS_INIT(kara_guard_init, APPLICATION, CONFIG_APPLICATION_INIT_PRIORITY);
