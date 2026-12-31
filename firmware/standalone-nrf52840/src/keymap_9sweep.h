/*
 * 9sweep Vibe v1.0 — standalone 36-key 7-layer keymap engine (zero ZMK, zero libc).
 * Matches firmware/zmk-config/config/corne.keymap & docs/10-9sweep-keymap-spec.md.
 * SPDX-License-Identifier: MIT
 */

#ifndef KEYMAP_9SWEEP_H
#define KEYMAP_9SWEEP_H

#include <stdint.h>
#include <stdbool.h>

#define SWEEP_KEY_COUNT         36U
#define SWEEP_LAYER_COUNT       7U
#define SWEEP_COMBO_COUNT       5U
#define SWEEP_MAX_KRO           6U

#define SWEEP_TAPPING_TERM_MS   185U
#define SWEEP_QUICK_TAP_MS      175U
#define SWEEP_ONESHOT_MS        1000U
#define SWEEP_COMBO_TIMEOUT_MS  32U
#define SWEEP_COMBO_IDLE_MS     120U

/* Layers */
typedef enum {
    LAYER_BASE = 0,
    LAYER_CLMK = 1,
    LAYER_NAV  = 2,
    LAYER_NUM  = 3,
    LAYER_SYM  = 4,
    LAYER_FN   = 5,
    LAYER_GAME = 6,
} SweepLayer;

/* USB HID modifier bits */
#define HID_MOD_LCTRL   (1U << 0)
#define HID_MOD_LSHIFT  (1U << 1)
#define HID_MOD_LALT    (1U << 2)
#define HID_MOD_LGUI    (1U << 3)
#define HID_MOD_RCTRL   (1U << 4)
#define HID_MOD_RSHIFT  (1U << 5)
#define HID_MOD_RALT    (1U << 6)
#define HID_MOD_RGUI    (1U << 7)

/* Standard USB HID keyboard usage IDs (subset used by 9sweep) */
#define HID_KEY_NONE        0x00U
#define HID_KEY_A           0x04U
#define HID_KEY_B           0x05U
#define HID_KEY_C           0x06U
#define HID_KEY_D           0x07U
#define HID_KEY_E           0x08U
#define HID_KEY_F           0x09U
#define HID_KEY_G           0x0AU
#define HID_KEY_H           0x0BU
#define HID_KEY_I           0x0CU
#define HID_KEY_J           0x0DU
#define HID_KEY_K           0x0EU
#define HID_KEY_L           0x0FU
#define HID_KEY_M           0x10U
#define HID_KEY_N           0x11U
#define HID_KEY_O           0x12U
#define HID_KEY_P           0x13U
#define HID_KEY_Q           0x14U
#define HID_KEY_R           0x15U
#define HID_KEY_S           0x16U
#define HID_KEY_T           0x17U
#define HID_KEY_U           0x18U
#define HID_KEY_V           0x19U
#define HID_KEY_W           0x1AU
#define HID_KEY_X           0x1BU
#define HID_KEY_Y           0x1CU
#define HID_KEY_Z           0x1DU
#define HID_KEY_1           0x1EU
#define HID_KEY_2           0x1FU
#define HID_KEY_3           0x20U
#define HID_KEY_4           0x21U
#define HID_KEY_5           0x22U
#define HID_KEY_6           0x23U
#define HID_KEY_7           0x24U
#define HID_KEY_8           0x25U
#define HID_KEY_9           0x26U
#define HID_KEY_0           0x27U
#define HID_KEY_ENTER       0x28U
#define HID_KEY_ESC         0x29U
#define HID_KEY_BSPC        0x2AU
#define HID_KEY_TAB         0x2BU
#define HID_KEY_SPACE       0x2CU
#define HID_KEY_MINUS       0x2DU
#define HID_KEY_EQUAL       0x2EU
#define HID_KEY_LBRACKET    0x2FU
#define HID_KEY_RBRACKET    0x30U
#define HID_KEY_BSLASH      0x31U
#define HID_KEY_SEMICOLON   0x33U
#define HID_KEY_APOSTROPHE  0x34U
#define HID_KEY_GRAVE       0x35U
#define HID_KEY_COMMA       0x36U
#define HID_KEY_DOT         0x37U
#define HID_KEY_SLASH       0x38U
#define HID_KEY_F1          0x3AU
#define HID_KEY_F2          0x3BU
#define HID_KEY_F3          0x3CU
#define HID_KEY_F4          0x3DU
#define HID_KEY_F5          0x3EU
#define HID_KEY_F6          0x3FU
#define HID_KEY_F7          0x40U
#define HID_KEY_F8          0x41U
#define HID_KEY_F9          0x42U
#define HID_KEY_F10         0x43U
#define HID_KEY_F11         0x44U
#define HID_KEY_F12         0x45U
#define HID_KEY_INS         0x49U
#define HID_KEY_HOME        0x4AU
#define HID_KEY_PGUP        0x4BU
#define HID_KEY_DEL         0x4CU
#define HID_KEY_END         0x4DU
#define HID_KEY_PGDN        0x4EU
#define HID_KEY_RIGHT       0x4FU
#define HID_KEY_LEFT        0x50U
#define HID_KEY_DOWN        0x51U
#define HID_KEY_UP          0x52U

typedef struct {
    uint8_t modifiers;
    uint8_t reserved;
    uint8_t keys[SWEEP_MAX_KRO];
} HidKeyboardReport;

typedef enum {
    SWEEP_ACT_NONE = 0,
    SWEEP_ACT_KEY,
    SWEEP_ACT_MOD,
    SWEEP_ACT_LT,         /* Hold: layer | Tap: keycode */
    SWEEP_ACT_MO,         /* Momentary layer */
    SWEEP_ACT_SK_KP,      /* Hold: One-Shot Shift | Tap: keycode */
    SWEEP_ACT_COLON_SEMI, /* Tap: ':' | Shift+Tap: ';' */
    SWEEP_ACT_TOG_LAYER,
    SWEEP_ACT_BOOTLOADER,
    SWEEP_ACT_RESET,
    SWEEP_ACT_CAPS_WORD,
} SweepActionKind;

typedef struct {
    uint8_t kind;
    uint8_t mods;
    uint8_t key;
    uint8_t layer;
} SweepAction;

typedef struct {
    uint8_t pos;
    uint8_t layer_at_press;
    bool active;
    bool decided;
    bool is_hold;
    uint32_t press_ms;
    SweepAction action;
} HoldTapSlot;

typedef struct {
    bool base_colemak;
    bool game_mode;
    uint8_t held_layer_mask;

    bool oneshot_shift;
    uint32_t oneshot_set_ms;

    bool caps_word;

    uint64_t pressed_mask;
    uint32_t last_noncombo_press_ms;
    bool has_prior_key;

    uint8_t pending_combo_idx;
    bool pending_combo_active;
    uint8_t pending_combo_pos;
    uint32_t pending_combo_ms;

    uint8_t last_tap_pos;
    uint32_t last_tap_ms;
    bool has_last_tap;

    bool bootloader_requested;
    bool reset_requested;

    uint8_t active_tap_mods;
    uint8_t active_tap_key;
    uint32_t active_tap_until_ms;
    bool mask_shift_during_tap;

    HoldTapSlot ht[4];
} SweepKeymapState;

void keymap_init(SweepKeymapState *km);
SweepLayer keymap_active_layer(const SweepKeymapState *km);
void keymap_event(SweepKeymapState *km, uint8_t pos, bool pressed, uint32_t now_ms);
void keymap_tick(SweepKeymapState *km, uint32_t now_ms, HidKeyboardReport *out_report);
void keymap_release_all(SweepKeymapState *km);

#endif /* KEYMAP_9SWEEP_H */
