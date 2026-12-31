/*
 * Bare-metal 4x5 col2row GPIO scanner and per-key 5 ms debouncer for nRF52840.
 * SPDX-License-Identifier: MIT
 */

#include "matrix_scan.h"
#include "board_nrf52840.h"

void matrix_debouncer_init(MatrixDebouncer *db) {
    if (!db) {
        return;
    }
    db->stable_mask = 0U;
    db->pending_mask = 0U;
    for (uint32_t i = 0U; i < MATRIX_HALF_KEYS; i++) {
        db->change_ms[i] = 0U;
    }
}

uint32_t matrix_debouncer_update(MatrixDebouncer *db, uint32_t raw_mask, uint32_t now_ms) {
    if (!db) {
        return 0U;
    }
    uint32_t changed = 0U;
    for (uint32_t i = 0U; i < MATRIX_HALF_KEYS; i++) {
        uint32_t bit = (1UL << i);
        bool raw_on = (raw_mask & bit) != 0U;
        bool stable_on = (db->stable_mask & bit) != 0U;
        bool pending_on = (db->pending_mask & bit) != 0U;

        if (raw_on != pending_on) {
            if (raw_on) {
                db->pending_mask |= bit;
            } else {
                db->pending_mask &= ~bit;
            }
            db->change_ms[i] = now_ms;
        } else if (raw_on != stable_on) {
            if ((uint32_t)(now_ms - db->change_ms[i]) >= MATRIX_DEBOUNCE_MS) {
                if (raw_on) {
                    db->stable_mask |= bit;
                } else {
                    db->stable_mask &= ~bit;
                }
                changed |= bit;
            }
        }
    }
    return changed;
}

#if defined(__arm__)

typedef struct {
    uint32_t port_base;
    uint8_t pin;
} NrfPin;

/*
 * Standard nice!nano v2 / Pro Micro matrix pin mapping for Chocofi (5-col Corne).
 * Verify against PCB silkscreen before flashing Stage-B hardware builds.
 */
static const NrfPin k_row_pins[MATRIX_HALF_ROWS] = {
    { NRF_P0_BASE, 22U }, /* D4 */
    { NRF_P0_BASE, 24U }, /* D5 */
    { NRF_P1_BASE,  0U }, /* D6 */
    { NRF_P0_BASE, 11U }, /* D7 */
};

static const NrfPin k_col_pins_left[MATRIX_HALF_COLS] = {
    { NRF_P0_BASE, 29U }, /* D20 / A2 */
    { NRF_P0_BASE,  2U }, /* D19 / A1 */
    { NRF_P1_BASE, 15U }, /* D18 / A0 */
    { NRF_P1_BASE, 13U }, /* D15 */
    { NRF_P1_BASE, 11U }, /* D14 */
};

static const NrfPin k_col_pins_right[MATRIX_HALF_COLS] = {
    { NRF_P1_BASE, 11U }, /* D14 */
    { NRF_P1_BASE, 13U }, /* D15 */
    { NRF_P1_BASE, 15U }, /* D18 / A0 */
    { NRF_P0_BASE,  2U }, /* D19 / A1 */
    { NRF_P0_BASE, 29U }, /* D20 / A2 */
};

/* Maps (row, col) to half key index 0..17; 0xFF = unpopulated thumb slot. */
static const uint8_t k_half_pos[MATRIX_HALF_ROWS][MATRIX_HALF_COLS] = {
    {  0U,  1U,  2U,  3U,  4U },
    {  5U,  6U,  7U,  8U,  9U },
    { 10U, 11U, 12U, 13U, 14U },
    { 0xFFU, 0xFFU, 15U, 16U, 17U },
};

static void gpio_set_output(const NrfPin *p) {
    NRF_GPIO_PIN_CNF(p->port_base, p->pin) = (1UL << 0) | (1UL << 1); /* Output, disconnect input buf */
    NRF_GPIO_OUTCLR(p->port_base) = (1UL << p->pin);
}

static void gpio_set_input_pulldown(const NrfPin *p) {
    NRF_GPIO_PIN_CNF(p->port_base, p->pin) = (1UL << 2); /* Input, buffer connected, PULLDOWN */
}

void matrix_hw_init(bool is_right_half) {
    const NrfPin *cols = is_right_half ? k_col_pins_right : k_col_pins_left;
    for (uint32_t r = 0U; r < MATRIX_HALF_ROWS; r++) {
        gpio_set_input_pulldown(&k_row_pins[r]);
    }
    for (uint32_t c = 0U; c < MATRIX_HALF_COLS; c++) {
        gpio_set_output(&cols[c]);
    }
}

uint32_t matrix_hw_scan_raw(bool is_right_half) {
    const NrfPin *cols = is_right_half ? k_col_pins_right : k_col_pins_left;
    uint32_t raw_mask = 0U;

    for (uint32_t c = 0U; c < MATRIX_HALF_COLS; c++) {
        NRF_GPIO_OUTSET(cols[c].port_base) = (1UL << cols[c].pin);
        for (volatile uint32_t d = 0U; d < 16U; d++) {
            __asm volatile("nop");
        }

        for (uint32_t r = 0U; r < MATRIX_HALF_ROWS; r++) {
            uint8_t idx = k_half_pos[r][c];
            if (idx == 0xFFU) {
                continue;
            }
            if ((NRF_GPIO_IN(k_row_pins[r].port_base) & (1UL << k_row_pins[r].pin)) != 0U) {
                raw_mask |= (1UL << idx);
            }
        }

        NRF_GPIO_OUTCLR(cols[c].port_base) = (1UL << cols[c].pin);
    }

    return raw_mask;
}

#else

void matrix_hw_init(bool is_right_half) { (void)is_right_half; }
uint32_t matrix_hw_scan_raw(bool is_right_half) { (void)is_right_half; return 0U; }

#endif
