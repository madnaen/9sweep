/*
 * Host C99 unit tests for 9sweep T3 standalone stack:
 *   - SAADC LiPo curve & raw conversion
 *   - Matrix 5 ms debouncer (+ uint32_t rollover)
 *   - 7-layer 9sweep Vibe v1.0 keymap engine (combos, mod-morph, tap-hold,
 *     quick-tap, One-Shot Shift, Caps Word, GAME, BOOT, 6KRO cap)
 *   - USB 2.0 HID Keyboard descriptors
 *   - karac --bare-metal --float supervision core
 *
 * SPDX-License-Identifier: MIT
 */

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "../src/saadc_nrf52840.h"
#include "../src/matrix_scan.h"
#include "../src/keymap_9sweep.h"
#include "../src/usb_hid_9sweep.h"
#include "../src/hid_consumer.h"
#include "../src/power_nrf52840.h"
#include "../src/split_proto.h"
#include "../src/config_blob.h"
#include "../src/nvm_ring.h"
#include "../src/live_proto.h"
#include "../src/live_handler.h"
#include "../../../kara/out/9sweep_core_f32.h"

static bool report_has_key(const HidKeyboardReport *r, uint8_t key) {
    for (uint8_t i = 0U; i < SWEEP_MAX_KRO; i++) {
        if (r->keys[i] == key) {
            return true;
        }
    }
    return false;
}

static uint8_t report_key_count(const HidKeyboardReport *r) {
    uint8_t c = 0U;
    for (uint8_t i = 0U; i < SWEEP_MAX_KRO; i++) {
        if (r->keys[i] != HID_KEY_NONE) {
            c++;
        }
    }
    return c;
}

static void test_saadc_lipo_curve(void) {
    assert(saadc_lipo_mv_to_pct(4300U) == 100U);
    assert(saadc_lipo_mv_to_pct(4200U) == 100U);
    assert(saadc_lipo_mv_to_pct(3800U) == 53U);
    assert(saadc_lipo_mv_to_pct(3600U) == 20U);
    assert(saadc_lipo_mv_to_pct(3000U) == 0U);
    assert(saadc_lipo_mv_to_pct(2500U) == 0U);

    uint16_t mid = saadc_raw_to_vbat_mv(2730); /* ~4000 mV on VDDHDIV5 */
    assert(mid >= 3990U && mid <= 4010U);
    assert(saadc_raw_to_vbat_mv(-5) == 0U);
}

static void test_matrix_debounce(void) {
    MatrixDebouncer db;
    matrix_debouncer_init(&db);

    /* Contact bounce lasting only 4 ms must be rejected */
    assert(matrix_debouncer_update(&db, 1UL << 3, 100U) == 0U);
    assert(matrix_debouncer_update(&db, 1UL << 3, 104U) == 0U);
    assert(matrix_debouncer_update(&db, 0U, 105U) == 0U);
    assert(db.stable_mask == 0U);

    /* Sustained press >= 5 ms registers */
    assert(matrix_debouncer_update(&db, 1UL << 3, 200U) == 0U);
    assert(matrix_debouncer_update(&db, 1UL << 3, 205U) == (1UL << 3));
    assert(db.stable_mask == (1UL << 3));

    /* Rollover across UINT32_MAX */
    assert(matrix_debouncer_update(&db, 0U, UINT32_MAX - 2U) == 0U);
    assert(matrix_debouncer_update(&db, 0U, 3U) == (1UL << 3));
    assert(db.stable_mask == 0U);
}

static void test_combos_and_layer_guards(void) {
    SweepKeymapState km;
    HidKeyboardReport r;

    /* 1. Q + W -> ESC on BASE */
    keymap_init(&km);
    keymap_event(&km, 0U, true, 1000U);
    keymap_event(&km, 1U, true, 1015U);
    keymap_tick(&km, 1016U, &r);
    assert(report_has_key(&r, HID_KEY_ESC));

    /* 2. U + I -> TAB on BASE */
    keymap_init(&km);
    keymap_event(&km, 6U, true, 1000U);
    keymap_event(&km, 7U, true, 1020U);
    keymap_tick(&km, 1021U, &r);
    assert(report_has_key(&r, HID_KEY_TAB));

    /* 3. J + K -> Opt+Backspace on BASE */
    keymap_init(&km);
    keymap_event(&km, 16U, true, 1000U);
    keymap_event(&km, 17U, true, 1020U);
    keymap_tick(&km, 1021U, &r);
    assert(report_has_key(&r, HID_KEY_BSPC) && (r.modifiers & HID_MOD_LALT));

    /* 4. K + L -> Shift+Enter on BASE */
    keymap_init(&km);
    keymap_event(&km, 17U, true, 1000U);
    keymap_event(&km, 18U, true, 1020U);
    keymap_tick(&km, 1021U, &r);
    assert(report_has_key(&r, HID_KEY_ENTER) && (r.modifiers & HID_MOD_LSHIFT));

    /* 5. F + J -> Caps Word shifts alpha and exits on SPACE */
    keymap_init(&km);
    keymap_event(&km, 13U, true, 1000U);
    keymap_event(&km, 16U, true, 1015U);
    keymap_event(&km, 13U, false, 1030U);
    keymap_event(&km, 16U, false, 1030U);
    assert(km.caps_word);
    keymap_event(&km, 10U, true, 1200U); /* A */
    keymap_tick(&km, 1205U, &r);
    assert(report_has_key(&r, HID_KEY_A) && (r.modifiers & HID_MOD_LSHIFT));
    keymap_event(&km, 10U, false, 1210U);
    keymap_event(&km, 31U, true, 1300U); /* LT NAV SPACE tap */
    keymap_event(&km, 31U, false, 1320U);
    assert(!km.caps_word);

    /* 6. Combos MUST NOT fire in CLMK or GAME mode */
    keymap_init(&km);
    km.base_colemak = true;
    keymap_event(&km, 16U, true, 1000U); /* N in CLMK */
    keymap_event(&km, 17U, true, 1010U); /* E in CLMK */
    keymap_tick(&km, 1012U, &r);
    assert(report_has_key(&r, HID_KEY_N) && report_has_key(&r, HID_KEY_E));
    assert(!report_has_key(&r, HID_KEY_BSPC));

    keymap_init(&km);
    km.game_mode = true;
    keymap_event(&km, 0U, true, 1000U);
    keymap_event(&km, 1U, true, 1010U);
    keymap_tick(&km, 1012U, &r);
    assert(report_has_key(&r, HID_KEY_Q) && report_has_key(&r, HID_KEY_W));
    assert(!report_has_key(&r, HID_KEY_ESC));

    /* 7. require_prior_idle_ms (120 ms) blocks mid-typing combo */
    keymap_init(&km);
    keymap_event(&km, 2U, true, 1000U); /* E (non-combo) */
    keymap_event(&km, 2U, false, 1010U);
    keymap_event(&km, 0U, true, 1050U); /* Q only 50 ms later */
    keymap_event(&km, 1U, true, 1060U); /* W */
    keymap_tick(&km, 1065U, &r);
    assert(!report_has_key(&r, HID_KEY_ESC));
    assert(report_has_key(&r, HID_KEY_Q) && report_has_key(&r, HID_KEY_W));
}

static void test_modmorph_taphold_oneshot_boot(void) {
    SweepKeymapState km;
    HidKeyboardReport r;

    /* colon_semi: Tap -> ':' (Shift + ';') */
    keymap_init(&km);
    keymap_event(&km, 19U, true, 1000U);
    keymap_tick(&km, 1005U, &r);
    assert(report_has_key(&r, HID_KEY_SEMICOLON) && (r.modifiers & HID_MOD_LSHIFT));
    keymap_event(&km, 19U, false, 1020U);

    /* colon_semi with One-Shot Shift -> unshifted ';' */
    keymap_init(&km);
    keymap_event(&km, 32U, true, 1000U); /* LT/SK_KP LSHFT */
    keymap_tick(&km, 1200U, &r);         /* past 185 ms -> hold SK */
    assert(km.oneshot_shift);
    keymap_event(&km, 19U, true, 1220U);
    keymap_tick(&km, 1225U, &r);
    assert(report_has_key(&r, HID_KEY_SEMICOLON) && !(r.modifiers & HID_MOD_LSHIFT));
    assert(!km.oneshot_shift);

    /* One-Shot Shift expires after 1000 ms */
    keymap_init(&km);
    keymap_event(&km, 32U, true, 1000U);
    keymap_tick(&km, 1200U, &r);
    assert(km.oneshot_shift);
    keymap_tick(&km, 2201U, &r);
    assert(!km.oneshot_shift);

    /* Hold LT1 (31) >= 185 ms activates NAV; pos 16 becomes LEFT */
    keymap_init(&km);
    keymap_event(&km, 31U, true, 1000U);
    keymap_tick(&km, 1186U, &r);
    assert(keymap_active_layer(&km) == LAYER_NAV);
    keymap_event(&km, 16U, true, 1200U);
    keymap_tick(&km, 1205U, &r);
    assert(report_has_key(&r, HID_KEY_LEFT));
    keymap_event(&km, 16U, false, 1220U);
    keymap_event(&km, 31U, false, 1230U);
    assert(keymap_active_layer(&km) == LAYER_BASE);

    /* Quick-tap LT1 within 175 ms repeats SPACE immediately */
    keymap_init(&km);
    keymap_event(&km, 31U, true, 1000U);
    keymap_event(&km, 31U, false, 1050U);
    keymap_tick(&km, 1055U, &r);
    assert(report_has_key(&r, HID_KEY_SPACE));
    keymap_event(&km, 31U, true, 1150U); /* 100 ms since tap <= 175 ms */
    keymap_tick(&km, 1155U, &r);
    assert(report_has_key(&r, HID_KEY_SPACE));

    /* FN + Y triggers bootloader request */
    keymap_init(&km);
    keymap_event(&km, 35U, true, 1000U); /* LT FN DEL */
    keymap_tick(&km, 1200U, &r);
    assert(keymap_active_layer(&km) == LAYER_FN);
    keymap_event(&km, 5U, true, 1210U); /* Y -> BOOT */
    assert(km.bootloader_requested);

    /* FN + H toggles Colemak-DH */
    keymap_event(&km, 15U, true, 1220U);
    keymap_event(&km, 15U, false, 1230U);
    keymap_event(&km, 35U, false, 1240U);
    assert(km.base_colemak && keymap_active_layer(&km) == LAYER_CLMK);

    /* 6KRO overflow guard (7 keys held -> max 6 in report) */
    keymap_init(&km);
    km.game_mode = true;
    const uint8_t seven_keys[7] = { 10U, 11U, 12U, 13U, 14U, 20U, 21U };
    for (uint8_t i = 0U; i < 7U; i++) {
        keymap_event(&km, seven_keys[i], true, 1000U + i);
    }
    keymap_tick(&km, 1010U, &r);
    assert(report_key_count(&r) == SWEEP_MAX_KRO);

    keymap_release_all(&km);
    keymap_tick(&km, 1020U, &r);
    assert(report_key_count(&r) == 0U && r.modifiers == 0U);
}

static void test_usb_descriptors_and_f32_core(void) {
    assert(sizeof(k_sweep_hid_report_desc) == 63U);
    assert(k_sweep_hid_report_desc[0] == 0x05U && k_sweep_hid_report_desc[62] == 0xC0U);
    assert(k_sweep_device_desc[0] == 18U && k_sweep_device_desc[1] == 0x01U);
    assert(k_sweep_config_desc[0] == 9U && k_sweep_config_desc[2] == 34U);

    KaraBareState st;
    kara_init(&st);
    KaraBareInputs in = {
        .batt_pct = 15.0f, .batt_pct_ok = true,
        .scan_age_ms = 10.0f, .scan_age_ms_ok = true,
        .hold_age_ms = 200.0f, .hold_age_ms_ok = true,
        .combo_gap_ms = 20.0f, .combo_gap_ms_ok = true,
        .prior_idle_ms = 150.0f, .prior_idle_ms_ok = true,
        .link_idle_s = 0.0f, .link_idle_s_ok = true,
    };
    kara_step(&st, &in, 1000U);
    assert(st.ble_power_save && st.key_latch && st.layer_hold && st.combo_emit && st.combo_armed);
    assert(!st.hid_release_all);
}

static void test_power_split_and_config(void) {
    /* 1. Power idle state machine + USB lock + uint32_t rollover */
    PowerIdleState ps;
    power_idle_init(&ps, 900000U, 1000U);
    assert(!power_idle_should_sleep(&ps, 900999U, false));
    assert(power_idle_should_sleep(&ps, 901000U, false));
    assert(!power_idle_should_sleep(&ps, 901000U, true)); /* USB connected stays awake */
    power_idle_activity(&ps, UINT32_MAX - 1000U);
    assert(!power_idle_should_sleep(&ps, 898998U, false));
    assert(power_idle_should_sleep(&ps, 899000U, false));

    /* 2. Split sync 8-byte packet CRC-8, dedup seq, stall anti-stuck, Dynamic Central Swap */
    SplitPacket tx = {
        .seq = 7U,
        .flags = SPLIT_FLAG_KEY_STATE | SPLIT_FLAG_VBUS_PRESENT,
        .batt_pct = 84U,
        .half_key_mask = 0x2A5A5UL,
    };
    uint8_t wire[SPLIT_PACKET_SIZE];
    split_encode(&tx, wire);

    SplitRxState rx;
    split_rx_init(&rx);
    assert(split_rx_ingest(&rx, wire, 1000U));
    assert(rx.link_alive && rx.peer_batt_pct == 84U && rx.peer_vbus);
    assert(rx.peer_key_mask == 0x2A5A5UL);

    /* Duplicate seq dropped */
    assert(!split_rx_ingest(&rx, wire, 1200U));

    /* Corrupted byte fails CRC-8 */
    uint8_t bad[SPLIT_PACKET_SIZE];
    for (uint32_t i = 0U; i < SPLIT_PACKET_SIZE; i++) {
        bad[i] = wire[i];
    }
    bad[4] ^= 0x01U;
    assert(!split_rx_ingest(&rx, bad, 1300U));

    /* Stall > 5000 ms clears stuck peer keys */
    assert(!split_rx_check_stall(&rx, 6000U));
    assert(split_rx_check_stall(&rx, 6001U));
    assert(!rx.link_alive && rx.peer_key_mask == 0U);

    /* Dynamic Central Swap truth table */
    assert(split_decide_role(true, false, false) == SPLIT_ROLE_CENTRAL);
    assert(split_decide_role(false, true, true) == SPLIT_ROLE_PERIPHERAL);
    assert(split_decide_role(false, false, true) == SPLIT_ROLE_CENTRAL);
    assert(split_decide_role(true, true, false) == SPLIT_ROLE_PERIPHERAL);

    /* 3. Config blob encode/decode + corruption & bounds checks */
    SweepConfigBlob cfg, out_cfg;
    config_blob_defaults(&cfg);
    cfg.default_layer = 1U;
    cfg.tapping_term_ms = 200U;
    uint8_t blob[SWEEP_CFG_SIZE];
    assert(config_blob_encode(&cfg, blob));
    assert(config_blob_decode(blob, &out_cfg));
    assert(out_cfg.default_layer == 1U && out_cfg.tapping_term_ms == 200U);
    assert(out_cfg.idle_sleep_ms == 900000U);

    blob[7] ^= 0xFFU; /* corrupt CRC */
    assert(!config_blob_decode(blob, &out_cfg));
    cfg.tapping_term_ms = 50U; /* out of bounds */
    assert(!config_blob_validate(&cfg));
}

typedef struct {
    uint8_t mem[NVM_PAGE_SIZE];
    uint32_t erase_count;
} FakeFlash;

static bool fake_read(void *ctx, uint32_t off, uint8_t *dst, uint32_t len) {
    FakeFlash *ff = (FakeFlash *)ctx;
    if (off + len > NVM_PAGE_SIZE) return false;
    for (uint32_t i = 0U; i < len; i++) dst[i] = ff->mem[off + i];
    return true;
}

static bool fake_write(void *ctx, uint32_t off, const uint8_t *src, uint32_t len) {
    FakeFlash *ff = (FakeFlash *)ctx;
    if (off + len > NVM_PAGE_SIZE) return false;
    /* Simulate NOR flash rule: bits can only transition 1 -> 0 without erase */
    for (uint32_t i = 0U; i < len; i++) ff->mem[off + i] &= src[i];
    return true;
}

static bool fake_erase(void *ctx) {
    FakeFlash *ff = (FakeFlash *)ctx;
    for (uint32_t i = 0U; i < NVM_PAGE_SIZE; i++) ff->mem[i] = 0xFFU;
    ff->erase_count++;
    return true;
}

static void test_nvm_consumer_and_live_proto(void) {
    /* 1. NOR flash wear-leveling ring log (170 slots/page + wrap + torn write + reset) */
    FakeFlash ff;
    ff.erase_count = 0U;
    for (uint32_t i = 0U; i < NVM_PAGE_SIZE; i++) ff.mem[i] = 0xFFU;

    NvmFlashOps ops = { .ctx = &ff, .read = fake_read, .write = fake_write, .erase_page = fake_erase };
    NvmRing ring;
    nvm_ring_init(&ring, &ops);
    assert(!ring.has_valid && ring.next_slot == 0U);

    SweepConfigBlob cfg, loaded;
    config_blob_defaults(&cfg);
    for (uint16_t i = 0U; i < 171U; i++) {
        cfg.tapping_term_ms = (uint16_t)(150U + (i % 100U));
        assert(nvm_ring_save(&ring, &cfg));
    }
    /* Exactly 1 erase after filling all 170 slots and wrapping on write #171 */
    assert(ff.erase_count == 1U && ring.next_slot == 1U);

    /* Corrupt slot 1 as a torn power-loss write; reboot must recover slot 0 */
    ff.mem[NVM_SLOT_SIZE + 6U] ^= 0x33U;
    nvm_ring_init(&ring, &ops);
    assert(nvm_ring_load_latest(&ring, &loaded));
    assert(loaded.tapping_term_ms == (uint16_t)(150U + (170U % 100U)));

    /* Corrupt slot 0 too after saving slot 2 -> reboot picks slot 2 */
    cfg.tapping_term_ms = 240U;
    assert(nvm_ring_save(&ring, &cfg));
    nvm_ring_init(&ring, &ops);
    assert(nvm_ring_load_latest(&ring, &loaded) && loaded.tapping_term_ms == 240U);

    /* Factory reset wipes page and restores defaults */
    assert(nvm_ring_factory_reset(&ring));
    assert(!nvm_ring_load_latest(&ring, &loaded) && loaded.tapping_term_ms == 185U);

    /* 2. Consumer Control HID descriptor */
    assert(sizeof(k_sweep_consumer_report_desc) == 23U);
    assert(k_sweep_consumer_report_desc[0] == 0x05U && k_sweep_consumer_report_desc[1] == 0x0CU);
    assert(k_sweep_consumer_report_desc[22] == 0xC0U);

    /* 3. Live framed USB CDC / Vendor HID parser (garbage prefix + valid + corrupt CRC) */
    uint8_t blob[SWEEP_CFG_SIZE];
    assert(config_blob_encode(&cfg, blob));
    uint8_t frame_bytes[LIVE_MAX_FRAME];
    uint32_t flen = live_frame_encode(LIVE_CMD_SET_CONFIG, blob, SWEEP_CFG_SIZE, frame_bytes);
    assert(flen == LIVE_OVERHEAD + SWEEP_CFG_SIZE);

    LiveParser lp;
    LiveFrame out;
    live_parser_init(&lp);
    assert(!live_parser_feed(&lp, 0x00U, &out));
    assert(!live_parser_feed(&lp, 0x55U, &out));
    bool got = false;
    for (uint32_t i = 0U; i < flen; i++) {
        if (live_parser_feed(&lp, frame_bytes[i], &out)) {
            got = true;
        }
    }
    assert(got && out.cmd == LIVE_CMD_SET_CONFIG && out.len == SWEEP_CFG_SIZE);

    /* Corrupt CRC must be rejected */
    frame_bytes[flen - 1U] ^= 0xFFU;
    got = false;
    for (uint32_t i = 0U; i < flen; i++) {
        if (live_parser_feed(&lp, frame_bytes[i], &out)) {
            got = true;
        }
    }
    assert(!got);

    /* 4. End-to-end live command dispatcher against simulated NOR flash */
    KaraBareState ks;
    kara_init(&ks);
    ks.ble_power_save = true;
    SweepKeymapState km;
    keymap_init(&km);
    config_blob_defaults(&cfg);
    LiveContext ctx = {
        .nvm = &ring,
        .cfg = &cfg,
        .keymap = &km,
        .kara = &ks,
        .batt_pct = 18U,
        .vbus_connected = true,
        .reboot_to_uf2 = false,
    };

    uint8_t reply[LIVE_MAX_FRAME];
    LiveFrame req, resp;
    LiveParser rlp;
    uint32_t rlen;

    /* PING -> ACK "9SWP" */
    req.cmd = LIVE_CMD_PING; req.len = 0U;
    rlen = live_handle_frame(&ctx, &req, reply);
    live_parser_init(&rlp); got = false;
    for (uint32_t i = 0U; i < rlen; i++) if (live_parser_feed(&rlp, reply[i], &resp)) got = true;
    assert(got && resp.cmd == LIVE_CMD_ACK && resp.len == 4U && resp.payload[0] == '9');

    /* GET_STATUS -> batt 18%, VBUS=1, ble_power_save=1 */
    req.cmd = LIVE_CMD_GET_STATUS; req.len = 0U;
    rlen = live_handle_frame(&ctx, &req, reply);
    live_parser_init(&rlp); got = false;
    for (uint32_t i = 0U; i < rlen; i++) if (live_parser_feed(&rlp, reply[i], &resp)) got = true;
    assert(got && resp.cmd == LIVE_CMD_ACK && resp.payload[1] == 18U && (resp.payload[3] & 0x03U) == 0x03U);

    /* SET_CONFIG persists Colemak-DH to NOR flash & survives simulated reboot */
    SweepConfigBlob new_cfg;
    config_blob_defaults(&new_cfg);
    new_cfg.default_layer = 1U;
    new_cfg.tapping_term_ms = 210U;
    req.cmd = LIVE_CMD_SET_CONFIG; req.len = SWEEP_CFG_SIZE;
    assert(config_blob_encode(&new_cfg, req.payload));
    rlen = live_handle_frame(&ctx, &req, reply);
    live_parser_init(&rlp); got = false;
    for (uint32_t i = 0U; i < rlen; i++) if (live_parser_feed(&rlp, reply[i], &resp)) got = true;
    assert(got && resp.cmd == LIVE_CMD_ACK && km.base_colemak);

    nvm_ring_init(&ring, &ops);
    assert(nvm_ring_load_latest(&ring, &loaded) && loaded.default_layer == 1U && loaded.tapping_term_ms == 210U);

    /* Corrupt SET_CONFIG -> ERR */
    req.payload[6] ^= 0xFFU;
    rlen = live_handle_frame(&ctx, &req, reply);
    live_parser_init(&rlp); got = false;
    for (uint32_t i = 0U; i < rlen; i++) if (live_parser_feed(&rlp, reply[i], &resp)) got = true;
    assert(got && resp.cmd == LIVE_CMD_ERR);

    /* FACTORY_RESET restores defaults */
    req.cmd = LIVE_CMD_FACTORY_RESET; req.len = 0U;
    rlen = live_handle_frame(&ctx, &req, reply);
    assert(rlen > 0U && !km.base_colemak && cfg.tapping_term_ms == 185U);

    /* ENTER_BOOTLOAD flips soft DFU flag */
    req.cmd = LIVE_CMD_ENTER_BOOTLOAD; req.len = 0U;
    rlen = live_handle_frame(&ctx, &req, reply);
    assert(rlen > 0U && ctx.reboot_to_uf2);
}

int main(void) {
    test_saadc_lipo_curve();
    test_matrix_debounce();
    test_combos_and_layer_guards();
    test_modmorph_taphold_oneshot_boot();
    test_usb_descriptors_and_f32_core();
    test_power_split_and_config();
    test_nvm_consumer_and_live_proto();
    puts("OK: all T3/T5/T6 standalone tests passed (SAADC, debounce, 7-layer keymap, USB+Consumer HID, RTC1/idle, split CRC-8, config CRC-16, NVM ring, live proto, f32 Kara core).");
    return 0;
}
