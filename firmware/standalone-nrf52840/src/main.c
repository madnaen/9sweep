/*
 * 9sweep T3 Stage-B: standalone bare-metal nRF52840 firmware (zero ZMK, zero libc).
 *
 * Wires together:
 *   - SAADC VDDHDIV5 battery reader + LiPo curve
 *   - 4x5 col2row GPIO scanner + 5 ms debouncer
 *   - 7-layer 9sweep Vibe v1.0 keymap engine (combos, mod-morph, tap-hold, 6KRO)
 *   - karac --bare-metal --float supervision core (9sweep_core_f32.h)
 *   - Soft DFU bootloader reboot (GPREGRET=0x57)
 *
 * Next milestone (T3 Stage-C): bind TinyUSB / NRF_USBD using usb_hid_9sweep.{h,c}.
 * SPDX-License-Identifier: MIT
 */

#include "board_nrf52840.h"
#include "saadc_nrf52840.h"
#include "matrix_scan.h"
#include "keymap_9sweep.h"
#include "usb_hid_9sweep.h"
#include "hid_consumer.h"
#include "power_nrf52840.h"
#include "split_proto.h"
#include "config_blob.h"
#include "nvm_ring.h"
#include "nvm_nrf52840.h"
#include "live_proto.h"
#include "live_handler.h"
#include "9sweep_core_f32.h"

static KaraBareState g_kara_state;
static MatrixDebouncer g_debouncer;
static SweepKeymapState g_keymap;
static HidKeyboardReport g_last_report;
static PowerIdleState g_idle_state;
static SplitRxState g_split_rx;
static SweepConfigBlob g_config;
static NvmRing g_nvm;
static LiveParser g_live_parser;
static LiveContext g_live_ctx;

int main(void) {
    board_init();
    power_rtc1_init();
    saadc_init();
    matrix_hw_init(false); /* Left half default (central USB-C) */
    matrix_debouncer_init(&g_debouncer);
    keymap_init(&g_keymap);
    kara_init(&g_kara_state);
    split_rx_init(&g_split_rx);
    nvm_ring_init(&g_nvm, nvm_nrf52840_ops());
    (void)nvm_ring_load_latest(&g_nvm, &g_config);
    g_keymap.base_colemak = (g_config.default_layer == 1U);
    live_parser_init(&g_live_parser);
    g_live_ctx.nvm = &g_nvm;
    g_live_ctx.cfg = &g_config;
    g_live_ctx.keymap = &g_keymap;
    g_live_ctx.kara = &g_kara_state;
    g_live_ctx.batt_pct = 100U;
    g_live_ctx.vbus_connected = false;
    g_live_ctx.reboot_to_uf2 = false;
    power_idle_init(&g_idle_state, g_config.idle_sleep_ms, board_millis());

    uint32_t last_blink_ms = 0U;
    uint32_t last_batt_ms = 0U;
    bool has_batt_sample = false;
    float batt_pct = 100.0f;
    bool batt_ok = false;
    bool led_on = false;

    for (;;) {
        uint32_t now_ms = board_millis();

        /* 1. Scan & debounce 4x5 left matrix (18 keys) */
        uint32_t raw_mask = matrix_hw_scan_raw(false);
        uint32_t changed = matrix_debouncer_update(&g_debouncer, raw_mask, now_ms);
        if (changed != 0U) {
            power_idle_activity(&g_idle_state, now_ms);
            for (uint8_t pos = 0U; pos < MATRIX_HALF_KEYS; pos++) {
                uint32_t bit = (1UL << pos);
                if ((changed & bit) != 0U) {
                    bool pressed = (g_debouncer.stable_mask & bit) != 0U;
                    keymap_event(&g_keymap, pos, pressed, now_ms);
                }
            }
        }

        /* Release all keys if peer wireless link stalls > 5 s */
        if (split_rx_check_stall(&g_split_rx, now_ms)) {
            keymap_release_all(&g_keymap);
        }

        /* Enter System OFF deep sleep after idle timeout when unplugged */
        if (power_idle_should_sleep(&g_idle_state, now_ms, board_vbus_detected())) {
            power_enter_system_off(false);
        }

        /* 2. Tick keymap engine & produce 6KRO USB HID report */
        keymap_tick(&g_keymap, now_ms, &g_last_report);

        /* Soft UF2 bootloader jump triggered by FN + Y or live GUI command */
        if (g_keymap.bootloader_requested || g_live_ctx.reboot_to_uf2) {
            board_reboot_to_uf2();
        }

        /* 3. Sample battery voltage every 30 s (or immediately on boot) */
        if (!has_batt_sample || (uint32_t)(now_ms - last_batt_ms) >= KARA_INTERVAL_battery_guard_MS) {
            last_batt_ms = now_ms;
            has_batt_sample = true;
            uint16_t vbat_mv = 0U;
            if (saadc_read_battery_mv(&vbat_mv)) {
                batt_pct = (float)saadc_lipo_mv_to_pct(vbat_mv);
                batt_ok = true;
            } else if (board_vbus_detected()) {
                batt_pct = 100.0f;
                batt_ok = true;
            } else {
                batt_ok = false;
            }
        }

        g_live_ctx.batt_pct = (uint8_t)batt_pct;
        g_live_ctx.vbus_connected = board_vbus_detected();

        /* 4. Step Kara float32 supervision core */
        KaraBareInputs in = {
            .batt_pct = batt_pct,
            .batt_pct_ok = batt_ok,
            .scan_age_ms = (float)MATRIX_DEBOUNCE_MS,
            .scan_age_ms_ok = true,
            .hold_age_ms = 0.0f,
            .hold_age_ms_ok = true,
            .combo_gap_ms = 0.0f,
            .combo_gap_ms_ok = true,
            .prior_idle_ms = 0.0f,
            .prior_idle_ms_ok = true,
            .link_idle_s = 0.0f,
            .link_idle_s_ok = true,
        };
        kara_step(&g_kara_state, &in, now_ms);

        /* Heartbeat LED (faster pulse when ble_power_save is active) */
        uint32_t period_ms = g_kara_state.ble_power_save ? 250U : 1000U;
        if ((uint32_t)(now_ms - last_blink_ms) >= period_ms) {
            last_blink_ms = now_ms;
            led_on = !led_on;
            board_led_set(led_on);
        }

        (void)k_sweep_hid_report_desc;
        (void)k_sweep_consumer_report_desc;
        board_sleep_wfi();
    }
}
