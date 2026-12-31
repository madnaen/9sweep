/*
 * 4x5 col2row matrix scanner + per-key 5 ms debounce for Chocofi / 9sweep.
 * SPDX-License-Identifier: MIT
 */

#ifndef MATRIX_SCAN_H
#define MATRIX_SCAN_H

#include <stdint.h>
#include <stdbool.h>

#define MATRIX_HALF_ROWS    4U
#define MATRIX_HALF_COLS    5U
#define MATRIX_HALF_KEYS    18U /* 3x5 alpha + 3 thumb keys per half */
#define MATRIX_DEBOUNCE_MS  5U

typedef struct {
    uint32_t stable_mask;
    uint32_t pending_mask;
    uint32_t change_ms[MATRIX_HALF_KEYS];
} MatrixDebouncer;

void matrix_debouncer_init(MatrixDebouncer *db);
/*
 * Updates per-key debounce filter and returns bitmask of changed stable keys.
 * Bit layout matches half key index 0..17.
 */
uint32_t matrix_debouncer_update(MatrixDebouncer *db, uint32_t raw_mask, uint32_t now_ms);

void matrix_hw_init(bool is_right_half);
uint32_t matrix_hw_scan_raw(bool is_right_half);

#endif /* MATRIX_SCAN_H */
