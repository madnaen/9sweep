/*
 * Minimal bare-metal board support for nRF52840 SuperMini / nice!nano v2.
 * SPDX-License-Identifier: MIT
 */

#include "board_nrf52840.h"

static volatile uint32_t g_ms_ticks;

void SysTick_Handler(void) {
    g_ms_ticks++;
}

void board_init(void) {
    g_ms_ticks = 0U;

    /* Configure onboard LED (P0.15) as output, initially OFF */
    NRF_GPIO_DIRSET(BOARD_LED_PORT_BASE) = (1UL << BOARD_LED_PIN);
    NRF_GPIO_OUTCLR(BOARD_LED_PORT_BASE) = (1UL << BOARD_LED_PIN);

    /* Configure SysTick for 1 ms tick @ 64 MHz core clock */
    SYST_RVR = (NRF52840_CORE_CLOCK_HZ / 1000UL) - 1UL;
    SYST_CVR = 0U;
    SYST_CSR = (1UL << 2) | (1UL << 1) | (1UL << 0); /* CLKSOURCE | TICKINT | ENABLE */
}

uint32_t board_millis(void) {
    return g_ms_ticks;
}

void board_led_set(bool on) {
    if (on) {
        NRF_GPIO_OUTSET(BOARD_LED_PORT_BASE) = (1UL << BOARD_LED_PIN);
    } else {
        NRF_GPIO_OUTCLR(BOARD_LED_PORT_BASE) = (1UL << BOARD_LED_PIN);
    }
}

bool board_vbus_detected(void) {
    /* Bit 0 (VBUSDETECT) in NRF_POWER->USBREGSTATUS */
    return (NRF_POWER_USBREGSTS & 0x1UL) != 0U;
}

void board_reboot_to_uf2(void) {
    NRF_POWER_GPREGRET = UF2_DFU_MAGIC_GPREGRET;
    __asm volatile("dsb");
    SCB_AIRCR = (0x5FAUL << 16) | (1UL << 2); /* VECTKEY | SYSRESETREQ */
    for (;;) {
        __asm volatile("nop");
    }
}

void board_sleep_wfi(void) {
    __asm volatile("wfi");
}
