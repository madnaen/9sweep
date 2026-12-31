/*
 * Host C99 unit tests for karac --bare-metal generated 9sweep_core.h
 * Compile: cc -std=c99 -O2 -Wall -Wextra -Werror kara/test_9sweep_core.c -o /tmp/test_9sweep_core && /tmp/test_9sweep_core
 */

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "out/9sweep_core.h"

static KaraBareInputs nominal_inputs(void) {
    KaraBareInputs in = {
        .batt_pct = 85.0,
        .batt_pct_ok = true,
        .scan_age_ms = 2.0,
        .scan_age_ms_ok = true,
        .hold_age_ms = 50.0,
        .hold_age_ms_ok = true,
        .combo_gap_ms = 60.0,
        .combo_gap_ms_ok = true,
        .prior_idle_ms = 40.0,
        .prior_idle_ms_ok = true,
        .link_idle_s = 0.0,
        .link_idle_s_ok = true,
    };
    return in;
}

int main(void) {
    KaraBareState st;
    kara_init(&st);
    assert(!st.initialized);
    assert(!st.ble_power_save && !st.hid_release_all);

    /* 1. Nominal first step initializes and evaluates all 6 rules safely */
    KaraBareInputs in = nominal_inputs();
    kara_step(&st, &in, 0U);
    assert(st.initialized);
    assert(!st.ble_power_save);
    assert(!st.key_latch);
    assert(!st.layer_hold);
    assert(!st.combo_armed);
    assert(!st.combo_emit);
    assert(!st.hid_release_all);

    /* 2. battery_guard: < 20% turns ble_power_save ON (60s), hysteresis holds until >= 25% */
    in.batt_pct = 18.0;
    kara_step(&st, &in, 1000U); /* inside 30s interval -> ignored */
    assert(!st.ble_power_save);

    kara_step(&st, &in, 30000U);
    assert(st.ble_power_save && st.rule_battery_guard_active);

    in.batt_pct = 23.0; /* deadband between 20% and 25% -> stay ON */
    kara_step(&st, &in, 60000U);
    assert(st.ble_power_save);

    in.batt_pct = 25.0; /* hits hysteresis threshold -> OFF */
    kara_step(&st, &in, 90000U);
    assert(!st.ble_power_save && !st.rule_battery_guard_active);

    /* 3. battery_guard timer expiry (60s) when remaining in hysteresis deadband */
    in.batt_pct = 15.0;
    kara_eval_battery_guard(&st, in.batt_pct, true, 100000U);
    assert(st.ble_power_save);
    kara_eval_battery_guard(&st, 22.0, true, 160000U);
    assert(!st.rule_battery_guard_active && !st.ble_power_save);

    /* 4. battery_guard NaN failsafe without math.h */
    kara_eval_battery_guard(&st, 15.0, true, 170000U);
    assert(st.ble_power_save);
    kara_eval_battery_guard(&st, 0.0 / 0.0, true, 171000U);
    assert(!st.ble_power_save && st.rule_battery_guard_failsafe);

    /* 5. Timing rules match 9sweep Vibe v1.0 thresholds */
    assert(!kara_eval_debounce_filter(&st, 5.0, true, 180000U));
    assert(kara_eval_debounce_filter(&st, 6.0, true, 180001U) && st.key_latch);

    assert(!kara_eval_taphold_gate(&st, 185.0, true, 180002U));
    assert(kara_eval_taphold_gate(&st, 186.0, true, 180003U) && st.layer_hold);

    assert(!kara_eval_combo_idle_guard(&st, 120.0, true, 180004U));
    assert(kara_eval_combo_idle_guard(&st, 121.0, true, 180005U) && st.combo_armed);

    assert(kara_eval_combo_window(&st, 31.0, true, 180006U) && st.combo_emit);
    assert(!kara_eval_combo_window(&st, 32.0, true, 180007U) && !st.combo_emit);

    /* 6. split_anti_stuck releases all HID keys if link stalls > 5s or fails */
    assert(!kara_eval_split_anti_stuck(&st, 5.0, true, 180008U));
    assert(kara_eval_split_anti_stuck(&st, 6.0, true, 180009U) && st.hid_release_all);
    assert(!kara_eval_split_anti_stuck(&st, 0.0, false, 180010U) && st.rule_split_anti_stuck_failsafe);

    /* 7. uint32_t tick rollover across UINT32_MAX -> 0 */
    kara_init(&st);
    in = nominal_inputs();
    in.batt_pct = 12.0;
    kara_step(&st, &in, UINT32_MAX - 1000U);
    assert(st.ble_power_save);
    in.batt_pct = 50.0;
    kara_step(&st, &in, 2000U); /* only 3001 ms elapsed -> still inside 30s interval */
    assert(st.ble_power_save);
    kara_step(&st, &in, 30000U); /* > 30s elapsed across rollover -> OFF */
    assert(!st.ble_power_save);

    puts("OK: all 7 9sweep_core.h bare-metal test groups passed.");
    return 0;
}
