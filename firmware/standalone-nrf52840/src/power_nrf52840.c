/*
 * nRF52840 low-power RTC1 + System OFF (GPIO SENSE wake) driver.
 * SPDX-License-Identifier: MIT
 */

#include "power_nrf52840.h"
#include "board_nrf52840.h"

void power_idle_init(PowerIdleState *ps, uint32_t timeout_ms, uint32_t now_ms) {
    if (!ps) {
        return;
    }
    ps->last_activity_ms = now_ms;
    ps->timeout_ms = (timeout_ms > 0U) ? timeout_ms : SWEEP_IDLE_SLEEP_MS;
    ps->initialized = true;
}

void power_idle_activity(PowerIdleState *ps, uint32_t now_ms) {
    if (!ps) {
        return;
    }
    ps->last_activity_ms = now_ms;
    ps->initialized = true;
}

bool power_idle_should_sleep(const PowerIdleState *ps, uint32_t now_ms, bool vbus_connected) {
    if (!ps || !ps->initialized || vbus_connected) {
        return false;
    }
    return (uint32_t)(now_ms - ps->last_activity_ms) >= ps->timeout_ms;
}

#if defined(__arm__)

#define NRF_CLOCK_BASE              0x40000000UL
#define CLOCK_TASKS_LFCLKSTART      (*(volatile uint32_t *)(NRF_CLOCK_BASE + 0x008UL))
#define CLOCK_EVENTS_LFCLKSTARTED   (*(volatile uint32_t *)(NRF_CLOCK_BASE + 0x104UL))
#define CLOCK_LFCLKSRC              (*(volatile uint32_t *)(NRF_CLOCK_BASE + 0x518UL))

#define NRF_POWER_SYSTEMOFF         (*(volatile uint32_t *)(NRF_POWER_BASE + 0x500UL))

#define NRF_RTC1_BASE               0x40011000UL
#define RTC1_TASKS_START            (*(volatile uint32_t *)(NRF_RTC1_BASE + 0x000UL))
#define RTC1_TASKS_STOP             (*(volatile uint32_t *)(NRF_RTC1_BASE + 0x004UL))
#define RTC1_TASKS_CLEAR            (*(volatile uint32_t *)(NRF_RTC1_BASE + 0x008UL))
#define RTC1_COUNTER                (*(volatile uint32_t *)(NRF_RTC1_BASE + 0x504UL))
#define RTC1_PRESCALER              (*(volatile uint32_t *)(NRF_RTC1_BASE + 0x508UL))

static uint32_t g_last_rtc_raw;
static uint32_t g_rtc_ms_accum;

void power_rtc1_init(void) {
    /* Use internal 32.768 kHz RC oscillator (works with or without external XTAL). */
    CLOCK_LFCLKSRC = 0U; /* RC */
    CLOCK_EVENTS_LFCLKSTARTED = 0U;
    CLOCK_TASKS_LFCLKSTART = 1U;
    uint32_t timeout = 200000U;
    while (!CLOCK_EVENTS_LFCLKSTARTED && --timeout > 0U) { }

    RTC1_TASKS_STOP = 1U;
    RTC1_TASKS_CLEAR = 1U;
    RTC1_PRESCALER = 31U; /* 32768 / (31 + 1) = 1024 Hz (~0.9765 ms/tick) */
    g_last_rtc_raw = 0U;
    g_rtc_ms_accum = 0U;
    RTC1_TASKS_START = 1U;
}

uint32_t power_rtc1_millis(void) {
    uint32_t raw = RTC1_COUNTER & 0x00FFFFFFUL;
    uint32_t delta = (raw - g_last_rtc_raw) & 0x00FFFFFFUL;
    g_last_rtc_raw = raw;
    /* Convert 1024 Hz ticks -> ms using exact integer math: (delta * 1000) / 1024 */
    g_rtc_ms_accum += (delta * 1000UL) >> 10;
    return g_rtc_ms_accum;
}

void power_enter_system_off(bool is_right_half) {
    (void)is_right_half;

    /* Drive all matrix columns HIGH so any keypress asserts row SENSE_High wake. */
    static const uint32_t col_ports[5] = { NRF_P0_BASE, NRF_P0_BASE, NRF_P1_BASE, NRF_P1_BASE, NRF_P1_BASE };
    static const uint8_t col_pins[5]   = { 29U, 2U, 15U, 13U, 11U };
    for (uint32_t c = 0U; c < 5U; c++) {
        NRF_GPIO_PIN_CNF(col_ports[c], col_pins[c]) = (1UL << 0) | (1UL << 1);
        NRF_GPIO_OUTSET(col_ports[c]) = (1UL << col_pins[c]);
    }

    /* Configure all 4 row pins with input buffer, pulldown, and SENSE_High (2 << 16). */
    static const uint32_t row_ports[4] = { NRF_P0_BASE, NRF_P0_BASE, NRF_P1_BASE, NRF_P0_BASE };
    static const uint8_t row_pins[4]   = { 22U, 24U, 0U, 11U };
    for (uint32_t r = 0U; r < 4U; r++) {
        NRF_GPIO_PIN_CNF(row_ports[r], row_pins[r]) = (1UL << 2) | (2UL << 16);
    }

    board_led_set(false);
    __asm volatile("dsb");
    NRF_POWER_SYSTEMOFF = 1U;
    for (;;) {
        __asm volatile("wfi");
    }
}

#else

void power_rtc1_init(void) { }
uint32_t power_rtc1_millis(void) { return 0U; }
void power_enter_system_off(bool is_right_half) { (void)is_right_half; }

#endif
