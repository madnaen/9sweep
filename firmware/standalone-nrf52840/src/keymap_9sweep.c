/*
 * 9sweep Vibe v1.0 standalone 36-key 7-layer keymap engine implementation.
 * Zero libc, zero heap, deterministic uint32_t rollover-safe timestamps.
 * SPDX-License-Identifier: MIT
 */

#include "keymap_9sweep.h"

#define ACT_NONE           { SWEEP_ACT_NONE, 0U, 0U, 0U }
#define ACT_KP(k)          { SWEEP_ACT_KEY, 0U, (k), 0U }
#define ACT_MKP(m, k)      { SWEEP_ACT_KEY, (m), (k), 0U }
#define ACT_MOD(m)         { SWEEP_ACT_MOD, (m), 0U, 0U }
#define ACT_LT(l, k)       { SWEEP_ACT_LT, 0U, (k), (l) }
#define ACT_MO(l)          { SWEEP_ACT_MO, 0U, 0U, (l) }
#define ACT_SK_KP(m, k)    { SWEEP_ACT_SK_KP, (m), (k), 0U }
#define ACT_COLON_SEMI     { SWEEP_ACT_COLON_SEMI, 0U, 0U, 0U }
#define ACT_TOG(l)         { SWEEP_ACT_TOG_LAYER, 0U, 0U, (l) }
#define ACT_BOOT           { SWEEP_ACT_BOOTLOADER, 0U, 0U, 0U }
#define ACT_RST            { SWEEP_ACT_RESET, 0U, 0U, 0U }

static const SweepAction k_layers[SWEEP_LAYER_COUNT][SWEEP_KEY_COUNT] = {
    /* Layer 0: BASE (QWERTY Vibe) */
    [LAYER_BASE] = {
        ACT_KP(HID_KEY_Q), ACT_KP(HID_KEY_W), ACT_KP(HID_KEY_E), ACT_KP(HID_KEY_R), ACT_KP(HID_KEY_T),
        ACT_KP(HID_KEY_Y), ACT_KP(HID_KEY_U), ACT_KP(HID_KEY_I), ACT_KP(HID_KEY_O), ACT_KP(HID_KEY_P),
        ACT_KP(HID_KEY_A), ACT_KP(HID_KEY_S), ACT_KP(HID_KEY_D), ACT_KP(HID_KEY_F), ACT_KP(HID_KEY_G),
        ACT_KP(HID_KEY_H), ACT_KP(HID_KEY_J), ACT_KP(HID_KEY_K), ACT_KP(HID_KEY_L), ACT_COLON_SEMI,
        ACT_KP(HID_KEY_Z), ACT_KP(HID_KEY_X), ACT_KP(HID_KEY_C), ACT_KP(HID_KEY_V), ACT_KP(HID_KEY_B),
        ACT_KP(HID_KEY_N), ACT_KP(HID_KEY_M), ACT_KP(HID_KEY_COMMA), ACT_KP(HID_KEY_DOT), ACT_KP(HID_KEY_SLASH),
        ACT_LT(LAYER_SYM, HID_KEY_ESC), ACT_LT(LAYER_NAV, HID_KEY_SPACE), ACT_SK_KP(HID_MOD_LSHIFT, HID_KEY_TAB),
        ACT_LT(LAYER_NUM, HID_KEY_BSPC), ACT_SK_KP(HID_MOD_LSHIFT, HID_KEY_ENTER), ACT_LT(LAYER_FN, HID_KEY_DEL),
    },
    /* Layer 1: CLMK (Colemak-DH Vibe) */
    [LAYER_CLMK] = {
        ACT_KP(HID_KEY_Q), ACT_KP(HID_KEY_W), ACT_KP(HID_KEY_F), ACT_KP(HID_KEY_P), ACT_KP(HID_KEY_B),
        ACT_KP(HID_KEY_J), ACT_KP(HID_KEY_L), ACT_KP(HID_KEY_U), ACT_KP(HID_KEY_Y), ACT_COLON_SEMI,
        ACT_KP(HID_KEY_A), ACT_KP(HID_KEY_R), ACT_KP(HID_KEY_S), ACT_KP(HID_KEY_T), ACT_KP(HID_KEY_G),
        ACT_KP(HID_KEY_M), ACT_KP(HID_KEY_N), ACT_KP(HID_KEY_E), ACT_KP(HID_KEY_I), ACT_KP(HID_KEY_O),
        ACT_KP(HID_KEY_Z), ACT_KP(HID_KEY_X), ACT_KP(HID_KEY_C), ACT_KP(HID_KEY_D), ACT_KP(HID_KEY_V),
        ACT_KP(HID_KEY_K), ACT_KP(HID_KEY_H), ACT_KP(HID_KEY_COMMA), ACT_KP(HID_KEY_DOT), ACT_KP(HID_KEY_SLASH),
        ACT_LT(LAYER_SYM, HID_KEY_ESC), ACT_LT(LAYER_NAV, HID_KEY_SPACE), ACT_SK_KP(HID_MOD_LSHIFT, HID_KEY_TAB),
        ACT_LT(LAYER_NUM, HID_KEY_BSPC), ACT_SK_KP(HID_MOD_LSHIFT, HID_KEY_ENTER), ACT_LT(LAYER_FN, HID_KEY_DEL),
    },
    /* Layer 2: NAV */
    [LAYER_NAV] = {
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_KP(HID_KEY_PGUP), ACT_KP(HID_KEY_HOME), ACT_KP(HID_KEY_UP), ACT_KP(HID_KEY_END), ACT_KP(HID_KEY_INS),
        ACT_MOD(HID_MOD_LGUI), ACT_MOD(HID_MOD_LALT), ACT_MOD(HID_MOD_LCTRL), ACT_MOD(HID_MOD_LSHIFT), ACT_NONE,
        ACT_KP(HID_KEY_PGDN), ACT_KP(HID_KEY_LEFT), ACT_KP(HID_KEY_DOWN), ACT_KP(HID_KEY_RIGHT), ACT_KP(HID_KEY_DEL),
        ACT_MKP(HID_MOD_LGUI, HID_KEY_Z), ACT_MKP(HID_MOD_LGUI, HID_KEY_X), ACT_MKP(HID_MOD_LGUI, HID_KEY_C), ACT_MKP(HID_MOD_LGUI, HID_KEY_V), ACT_NONE,
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_MKP(HID_MOD_LALT, HID_KEY_BSPC), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_ENTER), ACT_KP(HID_KEY_DEL),
    },
    /* Layer 3: NUM */
    [LAYER_NUM] = {
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_EQUAL), ACT_KP(HID_KEY_7), ACT_KP(HID_KEY_8), ACT_KP(HID_KEY_9), ACT_KP(HID_KEY_MINUS),
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_8), ACT_KP(HID_KEY_4), ACT_KP(HID_KEY_5), ACT_KP(HID_KEY_6), ACT_KP(HID_KEY_SLASH),
        ACT_NONE, ACT_MOD(HID_MOD_RSHIFT), ACT_MOD(HID_MOD_RCTRL), ACT_MOD(HID_MOD_RALT), ACT_MOD(HID_MOD_RGUI),
        ACT_KP(HID_KEY_EQUAL), ACT_KP(HID_KEY_1), ACT_KP(HID_KEY_2), ACT_KP(HID_KEY_3), ACT_KP(HID_KEY_DOT),
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_KP(HID_KEY_COMMA), ACT_KP(HID_KEY_0), ACT_KP(HID_KEY_BSPC),
        ACT_NONE, ACT_NONE, ACT_NONE,
    },
    /* Layer 4: SYM */
    [LAYER_SYM] = {
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_1), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_2), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_3), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_4), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_5),
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_6), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_7), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_9), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_0), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_BSLASH),
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_MINUS), ACT_KP(HID_KEY_MINUS), ACT_KP(HID_KEY_APOSTROPHE), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_APOSTROPHE), ACT_KP(HID_KEY_GRAVE),
        ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_EQUAL), ACT_KP(HID_KEY_EQUAL), ACT_KP(HID_KEY_LBRACKET), ACT_KP(HID_KEY_RBRACKET), ACT_KP(HID_KEY_BSLASH),
        ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_MKP(HID_MOD_LSHIFT, HID_KEY_LBRACKET), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_RBRACKET), ACT_MKP(HID_MOD_LSHIFT, HID_KEY_GRAVE),
    },
    /* Layer 5: FN */
    [LAYER_FN] = {
        ACT_KP(HID_KEY_F1), ACT_KP(HID_KEY_F2), ACT_KP(HID_KEY_F3), ACT_KP(HID_KEY_F4), ACT_KP(HID_KEY_F5),
        ACT_BOOT, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_KP(HID_KEY_F6), ACT_KP(HID_KEY_F7), ACT_KP(HID_KEY_F8), ACT_KP(HID_KEY_F9), ACT_KP(HID_KEY_F10),
        ACT_TOG(LAYER_CLMK), ACT_TOG(LAYER_GAME), ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_KP(HID_KEY_F11), ACT_KP(HID_KEY_F12), ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_RST, ACT_NONE, ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_NONE, ACT_NONE, ACT_NONE,
        ACT_NONE, ACT_NONE, ACT_NONE,
    },
    /* Layer 6: GAME (pure QWERTY, zero tap-hold, zero combos) */
    [LAYER_GAME] = {
        ACT_KP(HID_KEY_Q), ACT_KP(HID_KEY_W), ACT_KP(HID_KEY_E), ACT_KP(HID_KEY_R), ACT_KP(HID_KEY_T),
        ACT_KP(HID_KEY_Y), ACT_KP(HID_KEY_U), ACT_KP(HID_KEY_I), ACT_KP(HID_KEY_O), ACT_KP(HID_KEY_P),
        ACT_KP(HID_KEY_A), ACT_KP(HID_KEY_S), ACT_KP(HID_KEY_D), ACT_KP(HID_KEY_F), ACT_KP(HID_KEY_G),
        ACT_KP(HID_KEY_H), ACT_KP(HID_KEY_J), ACT_KP(HID_KEY_K), ACT_KP(HID_KEY_L), ACT_KP(HID_KEY_SEMICOLON),
        ACT_KP(HID_KEY_Z), ACT_KP(HID_KEY_X), ACT_KP(HID_KEY_C), ACT_KP(HID_KEY_V), ACT_KP(HID_KEY_B),
        ACT_KP(HID_KEY_N), ACT_KP(HID_KEY_M), ACT_KP(HID_KEY_COMMA), ACT_KP(HID_KEY_DOT), ACT_KP(HID_KEY_SLASH),
        ACT_KP(HID_KEY_ESC), ACT_KP(HID_KEY_SPACE), ACT_KP(HID_KEY_TAB),
        ACT_KP(HID_KEY_BSPC), ACT_KP(HID_KEY_ENTER), ACT_MO(LAYER_FN),
    },
};

typedef struct {
    uint8_t pos_a;
    uint8_t pos_b;
    SweepAction out;
} SweepCombo;

/* BASE-only combos matching corne.keymap (timeout=32ms, require_prior_idle=120ms). */
static const SweepCombo k_combos[SWEEP_COMBO_COUNT] = {
    {  0U,  1U, ACT_KP(HID_KEY_ESC) },                       /* Q + W -> ESC */
    {  6U,  7U, ACT_KP(HID_KEY_TAB) },                       /* U + I -> TAB */
    { 16U, 17U, ACT_MKP(HID_MOD_LALT, HID_KEY_BSPC) },       /* J + K -> Opt+Bspc */
    { 17U, 18U, ACT_MKP(HID_MOD_LSHIFT, HID_KEY_ENTER) },    /* K + L -> Shift+Enter */
    { 13U, 16U, { SWEEP_ACT_CAPS_WORD, 0U, 0U, 0U } },       /* F + J -> Caps Word */
};

static bool is_alpha_key(uint8_t k) {
    return (k >= HID_KEY_A && k <= HID_KEY_Z);
}

static bool caps_word_continues(uint8_t k) {
    return is_alpha_key(k) ||
           (k >= HID_KEY_1 && k <= HID_KEY_0) ||
           k == HID_KEY_MINUS ||
           k == HID_KEY_BSPC ||
           k == HID_KEY_DEL;
}

static void add_hid_key(HidKeyboardReport *r, uint8_t key) {
    if (key == HID_KEY_NONE) {
        return;
    }
    for (uint8_t i = 0U; i < SWEEP_MAX_KRO; i++) {
        if (r->keys[i] == key) {
            return;
        }
        if (r->keys[i] == HID_KEY_NONE) {
            r->keys[i] = key;
            return;
        }
    }
}

static void emit_tap(SweepKeymapState *km, uint8_t mods, uint8_t key, uint32_t now_ms) {
    if (key == HID_KEY_NONE) {
        return;
    }
    uint8_t eff_mods = mods;
    if (km->oneshot_shift) {
        eff_mods |= HID_MOD_LSHIFT;
        km->oneshot_shift = false;
    }
    if (km->caps_word) {
        if (is_alpha_key(key)) {
            eff_mods |= HID_MOD_LSHIFT;
        } else if (!caps_word_continues(key)) {
            km->caps_word = false;
        }
    }
    km->active_tap_mods = eff_mods;
    km->active_tap_key = key;
    km->active_tap_until_ms = now_ms + 15U;
    km->mask_shift_during_tap = false;
}

static bool shift_currently_held(const SweepKeymapState *km) {
    if (km->oneshot_shift) {
        return true;
    }
    for (uint8_t i = 0U; i < 4U; i++) {
        if (km->ht[i].active && km->ht[i].is_hold && km->ht[i].action.kind == SWEEP_ACT_SK_KP) {
            return true;
        }
    }
    SweepLayer lay = keymap_active_layer(km);
    for (uint8_t p = 0U; p < SWEEP_KEY_COUNT; p++) {
        if ((km->pressed_mask & (1ULL << p)) != 0ULL) {
            SweepAction a = k_layers[lay][p];
            if (a.kind == SWEEP_ACT_MOD && ((a.mods & (HID_MOD_LSHIFT | HID_MOD_RSHIFT)) != 0U)) {
                return true;
            }
        }
    }
    return false;
}

void keymap_init(SweepKeymapState *km) {
    if (!km) {
        return;
    }
    uint8_t *raw = (uint8_t *)km;
    for (uint32_t i = 0U; i < sizeof(*km); i++) {
        raw[i] = 0U;
    }
}

void keymap_release_all(SweepKeymapState *km) {
    if (!km) {
        return;
    }
    km->pressed_mask = 0ULL;
    km->held_layer_mask = 0U;
    km->pending_combo_active = false;
    km->active_tap_mods = 0U;
    km->active_tap_key = HID_KEY_NONE;
    km->active_tap_until_ms = 0U;
    km->mask_shift_during_tap = false;
    for (uint8_t i = 0U; i < 4U; i++) {
        km->ht[i].active = false;
        km->ht[i].decided = false;
        km->ht[i].is_hold = false;
    }
}

SweepLayer keymap_active_layer(const SweepKeymapState *km) {
    if (!km) {
        return LAYER_BASE;
    }
    if ((km->held_layer_mask & (1U << LAYER_FN)) != 0U) {
        return LAYER_FN;
    }
    if ((km->held_layer_mask & (1U << LAYER_SYM)) != 0U) {
        return LAYER_SYM;
    }
    if ((km->held_layer_mask & (1U << LAYER_NUM)) != 0U) {
        return LAYER_NUM;
    }
    if ((km->held_layer_mask & (1U << LAYER_NAV)) != 0U) {
        return LAYER_NAV;
    }
    if (km->game_mode) {
        return LAYER_GAME;
    }
    if (km->base_colemak) {
        return LAYER_CLMK;
    }
    return LAYER_BASE;
}

static int find_ht_slot(const SweepKeymapState *km, uint8_t pos) {
    for (uint8_t i = 0U; i < 4U; i++) {
        if (km->ht[i].active && km->ht[i].pos == pos) {
            return (int)i;
        }
    }
    return -1;
}

static int alloc_ht_slot(SweepKeymapState *km) {
    for (uint8_t i = 0U; i < 4U; i++) {
        if (!km->ht[i].active) {
            return (int)i;
        }
    }
    return -1;
}

static void handle_instant_action(SweepKeymapState *km, SweepAction a, uint32_t now_ms) {
    switch (a.kind) {
        case SWEEP_ACT_KEY:
            emit_tap(km, a.mods, a.key, now_ms);
            break;
        case SWEEP_ACT_COLON_SEMI:
            if (shift_currently_held(km)) {
                /* Shift+Tap produces unshifted ';' (mask active Shift for this tap) */
                km->oneshot_shift = false;
                km->active_tap_mods = 0U;
                km->active_tap_key = HID_KEY_SEMICOLON;
                km->active_tap_until_ms = now_ms + 15U;
                km->mask_shift_during_tap = true;
            } else {
                /* Tap produces ':' (Shift + ';') */
                emit_tap(km, HID_MOD_LSHIFT, HID_KEY_SEMICOLON, now_ms);
            }
            break;
        case SWEEP_ACT_TOG_LAYER:
            if (a.layer == LAYER_CLMK) {
                km->base_colemak = !km->base_colemak;
            } else if (a.layer == LAYER_GAME) {
                km->game_mode = !km->game_mode;
            }
            break;
        case SWEEP_ACT_BOOTLOADER:
            km->bootloader_requested = true;
            break;
        case SWEEP_ACT_RESET:
            km->reset_requested = true;
            break;
        case SWEEP_ACT_CAPS_WORD:
            km->caps_word = !km->caps_word;
            break;
        default:
            break;
    }
}

void keymap_event(SweepKeymapState *km, uint8_t pos, bool pressed, uint32_t now_ms) {
    if (!km || pos >= SWEEP_KEY_COUNT) {
        return;
    }

    SweepLayer lay = keymap_active_layer(km);

    if (pressed) {
        /* 1. Try completing a pending BASE combo first */
        if (lay == LAYER_BASE && km->pending_combo_active) {
            if ((uint32_t)(now_ms - km->pending_combo_ms) <= SWEEP_COMBO_TIMEOUT_MS) {
                for (uint8_t c = 0U; c < SWEEP_COMBO_COUNT; c++) {
                    bool match = (k_combos[c].pos_a == km->pending_combo_pos && k_combos[c].pos_b == pos) ||
                                 (k_combos[c].pos_b == km->pending_combo_pos && k_combos[c].pos_a == pos);
                    if (match) {
                        km->pending_combo_active = false;
                        km->pressed_mask |= (1ULL << pos);
                        handle_instant_action(km, k_combos[c].out, now_ms);
                        return;
                    }
                }
            }
            /* Flush unmatched first key as normal press */
            km->pending_combo_active = false;
            handle_instant_action(km, k_layers[LAYER_BASE][km->pending_combo_pos], now_ms);
            km->last_noncombo_press_ms = km->pending_combo_ms;
            km->has_prior_key = true;
        }

        /* 2. Check if this key can start a BASE combo (respecting require_prior_idle_ms) */
        if (lay == LAYER_BASE) {
            bool idle_ok = !km->has_prior_key ||
                           ((uint32_t)(now_ms - km->last_noncombo_press_ms) >= SWEEP_COMBO_IDLE_MS);
            if (idle_ok) {
                for (uint8_t c = 0U; c < SWEEP_COMBO_COUNT; c++) {
                    if (pos == k_combos[c].pos_a || pos == k_combos[c].pos_b) {
                        km->pending_combo_active = true;
                        km->pending_combo_idx = c;
                        km->pending_combo_pos = pos;
                        km->pending_combo_ms = now_ms;
                        km->pressed_mask |= (1ULL << pos);
                        return;
                    }
                }
            }
        }

        km->pressed_mask |= (1ULL << pos);
        SweepAction a = k_layers[lay][pos];

        /* 3. Resolve balanced hold-tap decision on other waiting thumb keys */
        for (uint8_t i = 0U; i < 4U; i++) {
            if (km->ht[i].active && !km->ht[i].decided && km->ht[i].pos != pos) {
                /* Wait for release of this key or timeout; on quick non-combo tap treat thumb as hold */
                km->ht[i].decided = true;
                km->ht[i].is_hold = true;
                if (km->ht[i].action.kind == SWEEP_ACT_LT) {
                    km->held_layer_mask |= (uint8_t)(1U << km->ht[i].action.layer);
                }
                lay = keymap_active_layer(km);
                a = k_layers[lay][pos];
            }
        }

        if (a.kind == SWEEP_ACT_MO) {
            km->held_layer_mask |= (uint8_t)(1U << a.layer);
        } else if (a.kind == SWEEP_ACT_LT || a.kind == SWEEP_ACT_SK_KP) {
            /* Quick-tap forces immediate tap repeat when tapped again within 175 ms */
            if (km->has_last_tap && km->last_tap_pos == pos &&
                (uint32_t)(now_ms - km->last_tap_ms) <= SWEEP_QUICK_TAP_MS) {
                emit_tap(km, 0U, a.key, now_ms);
                km->last_tap_ms = now_ms;
            } else {
                int slot = alloc_ht_slot(km);
                if (slot >= 0) {
                    km->ht[slot].pos = pos;
                    km->ht[slot].layer_at_press = (uint8_t)lay;
                    km->ht[slot].active = true;
                    km->ht[slot].decided = false;
                    km->ht[slot].is_hold = false;
                    km->ht[slot].press_ms = now_ms;
                    km->ht[slot].action = a;
                }
            }
        } else if (a.kind == SWEEP_ACT_COLON_SEMI) {
            handle_instant_action(km, a, now_ms);
            km->last_noncombo_press_ms = now_ms;
            km->has_prior_key = true;
        } else if (a.kind == SWEEP_ACT_KEY) {
            /* Track non-combo press timestamp for require_prior_idle */
            km->last_noncombo_press_ms = now_ms;
            km->has_prior_key = true;
            /* Consume One-Shot Shift / apply Caps Word on press */
            if (km->oneshot_shift) {
                km->active_tap_mods = (uint8_t)(a.mods | HID_MOD_LSHIFT);
                km->active_tap_key = a.key;
                km->active_tap_until_ms = now_ms + 15U;
                km->oneshot_shift = false;
            } else if (km->caps_word && !caps_word_continues(a.key)) {
                km->caps_word = false;
            }
        } else {
            handle_instant_action(km, a, now_ms);
        }
    } else {
        /* Release */
        if (km->pending_combo_active && km->pending_combo_pos == pos) {
            km->pending_combo_active = false;
            handle_instant_action(km, k_layers[LAYER_BASE][pos], now_ms);
            km->last_noncombo_press_ms = km->pending_combo_ms;
            km->has_prior_key = true;
        }

        int slot = find_ht_slot(km, pos);
        if (slot >= 0) {
            HoldTapSlot s = km->ht[slot];
            km->ht[slot].active = false;
            if (s.decided && s.is_hold) {
                if (s.action.kind == SWEEP_ACT_LT) {
                    km->held_layer_mask &= (uint8_t)~(1U << s.action.layer);
                }
            } else {
                /* Released before tapping term -> Tap! */
                if (s.action.kind == SWEEP_ACT_SK_KP) {
                    /* Quick tap emits thumb key; brief SK arming handled via hold-tap */
                    emit_tap(km, 0U, s.action.key, now_ms);
                } else {
                    emit_tap(km, 0U, s.action.key, now_ms);
                }
                km->last_tap_pos = pos;
                km->last_tap_ms = now_ms;
                km->has_last_tap = true;
                km->last_noncombo_press_ms = now_ms;
                km->has_prior_key = true;
            }
        }

        /* Release momentary layer keys */
        SweepAction a_base = k_layers[LAYER_GAME][pos];
        if (a_base.kind == SWEEP_ACT_MO) {
            km->held_layer_mask &= (uint8_t)~(1U << a_base.layer);
        }

        km->pressed_mask &= ~(1ULL << pos);
    }
}

void keymap_tick(SweepKeymapState *km, uint32_t now_ms, HidKeyboardReport *out_report) {
    if (!km || !out_report) {
        return;
    }

    out_report->modifiers = 0U;
    out_report->reserved = 0U;
    for (uint8_t i = 0U; i < SWEEP_MAX_KRO; i++) {
        out_report->keys[i] = HID_KEY_NONE;
    }

    /* 1. Flush timed-out pending BASE combo as single normal key */
    if (km->pending_combo_active &&
        (uint32_t)(now_ms - km->pending_combo_ms) > SWEEP_COMBO_TIMEOUT_MS) {
        uint8_t p = km->pending_combo_pos;
        km->pending_combo_active = false;
        handle_instant_action(km, k_layers[LAYER_BASE][p], now_ms);
        km->last_noncombo_press_ms = km->pending_combo_ms;
        km->has_prior_key = true;
    }

    /* 2. Resolve hold-tap timers reaching tapping term (185 ms) */
    for (uint8_t i = 0U; i < 4U; i++) {
        if (km->ht[i].active && !km->ht[i].decided &&
            (uint32_t)(now_ms - km->ht[i].press_ms) >= SWEEP_TAPPING_TERM_MS) {
            km->ht[i].decided = true;
            km->ht[i].is_hold = true;
            if (km->ht[i].action.kind == SWEEP_ACT_LT) {
                km->held_layer_mask |= (uint8_t)(1U << km->ht[i].action.layer);
            } else if (km->ht[i].action.kind == SWEEP_ACT_SK_KP) {
                km->oneshot_shift = true;
                km->oneshot_set_ms = now_ms;
            }
        }
    }

    /* 3. Expire One-Shot Shift after 1000 ms */
    if (km->oneshot_shift &&
        (uint32_t)(now_ms - km->oneshot_set_ms) >= SWEEP_ONESHOT_MS) {
        km->oneshot_shift = false;
    }

    /* 4. Emit active tap pulse if still live */
    if (km->active_tap_key != HID_KEY_NONE) {
        if ((int32_t)(now_ms - km->active_tap_until_ms) < 0) {
            out_report->modifiers |= km->active_tap_mods;
            add_hid_key(out_report, km->active_tap_key);
        } else {
            km->active_tap_key = HID_KEY_NONE;
            km->active_tap_mods = 0U;
            km->mask_shift_during_tap = false;
        }
    }

    /* 5. Populate currently held keys & mods on active layer */
    SweepLayer lay = keymap_active_layer(km);
    for (uint8_t p = 0U; p < SWEEP_KEY_COUNT; p++) {
        if ((km->pressed_mask & (1ULL << p)) == 0ULL) {
            continue;
        }
        if (km->pending_combo_active && km->pending_combo_pos == p) {
            continue;
        }
        if (find_ht_slot(km, p) >= 0) {
            continue;
        }
        SweepAction a = k_layers[lay][p];
        if (a.kind == SWEEP_ACT_MOD) {
            out_report->modifiers |= a.mods;
        } else if (a.kind == SWEEP_ACT_KEY) {
            out_report->modifiers |= a.mods;
            if (km->caps_word && is_alpha_key(a.key)) {
                out_report->modifiers |= HID_MOD_LSHIFT;
            }
            add_hid_key(out_report, a.key);
        }
    }

    /* 6. Reflect held SK_KP shift */
    for (uint8_t i = 0U; i < 4U; i++) {
        if (km->ht[i].active && km->ht[i].is_hold && km->ht[i].action.kind == SWEEP_ACT_SK_KP) {
            out_report->modifiers |= km->ht[i].action.mods;
        }
    }

    /* 7. Mod-morph shift suppression (e.g., Shift + ':' -> unshifted ';') */
    if (km->mask_shift_during_tap && km->active_tap_key != HID_KEY_NONE) {
        out_report->modifiers &= (uint8_t)~(HID_MOD_LSHIFT | HID_MOD_RSHIFT);
    }
}
