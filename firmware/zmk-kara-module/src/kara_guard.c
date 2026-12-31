/*
 * 9sweep T2 ZMK <-> Kara bare-metal bridge (nRF52840 / Zephyr)
 *
 * Evaluates all 6 karac-generated freestanding C99 supervision rules from
 * `9sweep_core.h` against live ZMK battery and key-matrix events without
 * altering standard ZMK typing, BLE HOGP, or power management paths.
 *
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/init.h>
#include <zephyr/logging/log.h>

#include <zmk/event_manager.h>
#include <zmk/events/position_state_changed.h>

#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
#include <zmk/battery.h>
#endif

#include "9sweep_core.h"

LOG_MODULE_REGISTER(ninesweep_kara, CONFIG_ZMK_LOG_LEVEL);

#define NINESWEEP_MAX_POS 36U

static KaraBareState g_kara_state;
static struct k_work_delayable g_kara_work;

static bool g_last_ble_power_save;
static bool g_last_batt_failsafe;
static bool g_last_stuck_alert;

static uint32_t g_last_pos_event_ms[NINESWEEP_MAX_POS];
static uint32_t g_press_start_ms[NINESWEEP_MAX_POS];
static bool g_pos_pressed[NINESWEEP_MAX_POS];
static uint32_t g_held_count;
static uint32_t g_last_press_ms;
static uint32_t g_last_any_event_ms;
static uint32_t g_last_batt_eval_ms;
static bool g_has_any_event;
static bool g_has_batt_eval;

const KaraBareState *ninesweep_kara_state(void) {
    return &g_kara_state;
}

static int kara_position_listener(const zmk_event_t *eh) {
    const struct zmk_position_state_changed *ev = as_zmk_position_state_changed(eh);
    if (ev == NULL || ev->position >= NINESWEEP_MAX_POS) {
        return ZMK_EV_EVENT_BUBBLE;
    }

    uint32_t now_ms = (uint32_t)ev->timestamp;
    uint32_t pos = ev->position;
    uint32_t scan_age_ms = 0U;

    if (g_last_pos_event_ms[pos] != 0U) {
        scan_age_ms = now_ms - g_last_pos_event_ms[pos];
    } else {
        scan_age_ms = 1000U;
    }
    g_last_pos_event_ms[pos] = now_ms ? now_ms : 1U;

    (void)kara_eval_debounce_filter(&g_kara_state, (double)scan_age_ms, true, now_ms);

    if (ev->state) {
        uint32_t prior_idle_ms = g_has_any_event ? (now_ms - g_last_any_event_ms) : 1000U;
        uint32_t combo_gap_ms = g_has_any_event ? (now_ms - g_last_press_ms) : 1000U;

        (void)kara_eval_combo_idle_guard(&g_kara_state, (double)prior_idle_ms, true, now_ms);
        (void)kara_eval_combo_window(&g_kara_state, (double)combo_gap_ms, true, now_ms);

        if (!g_pos_pressed[pos]) {
            g_pos_pressed[pos] = true;
            g_press_start_ms[pos] = now_ms;
            g_held_count++;
        }
        g_last_press_ms = now_ms;
    } else {
        if (g_pos_pressed[pos]) {
            uint32_t hold_age_ms = now_ms - g_press_start_ms[pos];
            (void)kara_eval_taphold_gate(&g_kara_state, (double)hold_age_ms, true, now_ms);
            g_pos_pressed[pos] = false;
            if (g_held_count > 0U) {
                g_held_count--;
            }
        }
    }

    g_last_any_event_ms = now_ms;
    g_has_any_event = true;

    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(ninesweep_kara, kara_position_listener);
ZMK_SUBSCRIPTION(ninesweep_kara, zmk_position_state_changed);

static void kara_guard_work_handler(struct k_work *work) {
    ARG_UNUSED(work);

    uint32_t now_ms = k_uptime_get_32();

    if (!g_has_batt_eval || (uint32_t)(now_ms - g_last_batt_eval_ms) >= KARA_INTERVAL_battery_guard_MS) {
        g_last_batt_eval_ms = now_ms;
        g_has_batt_eval = true;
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
    }

    double link_idle_s = 0.0;
    if (g_held_count > 0U && g_has_any_event) {
        link_idle_s = (double)((now_ms - g_last_any_event_ms) / 1000U);
    }
    (void)kara_eval_split_anti_stuck(&g_kara_state, link_idle_s, true, now_ms);

    if (g_kara_state.rule_battery_guard_failsafe != g_last_batt_failsafe) {
        g_last_batt_failsafe = g_kara_state.rule_battery_guard_failsafe;
        if (g_last_batt_failsafe) {
            LOG_WRN("kara battery_guard failsafe active (sensor unavailable)");
        }
    }

    if (g_kara_state.ble_power_save != g_last_ble_power_save) {
        g_last_ble_power_save = g_kara_state.ble_power_save;
        LOG_INF("kara ble_power_save -> %s", g_last_ble_power_save ? "ON" : "OFF");
    }

    if (g_kara_state.hid_release_all != g_last_stuck_alert) {
        g_last_stuck_alert = g_kara_state.hid_release_all;
        if (g_last_stuck_alert) {
            LOG_WRN("kara split_anti_stuck triggered (held=%u idle=%u s)",
                    g_held_count, (uint32_t)link_idle_s);
        }
    }

    k_work_schedule(&g_kara_work, K_MSEC(KARA_INTERVAL_split_anti_stuck_MS));
}

static int kara_guard_init(void) {
    kara_init(&g_kara_state);
    g_last_ble_power_save = false;
    g_last_batt_failsafe = false;
    g_last_stuck_alert = false;
    g_held_count = 0U;
    g_last_press_ms = 0U;
    g_last_any_event_ms = 0U;
    g_last_batt_eval_ms = 0U;
    g_has_any_event = false;
    g_has_batt_eval = false;

    for (uint32_t i = 0U; i < NINESWEEP_MAX_POS; i++) {
        g_last_pos_event_ms[i] = 0U;
        g_press_start_ms[i] = 0U;
        g_pos_pressed[i] = false;
    }

    k_work_init_delayable(&g_kara_work, kara_guard_work_handler);
    k_work_schedule(&g_kara_work, K_MSEC(KARA_INTERVAL_split_anti_stuck_MS));

    LOG_INF("9sweep Kara guard initialized (6/6 rules active)");
    return 0;
}

SYS_INIT(kara_guard_init, APPLICATION, CONFIG_APPLICATION_INIT_PRIORITY);
