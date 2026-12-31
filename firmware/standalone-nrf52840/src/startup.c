/*
 * Minimal ARM Cortex-M4F startup & vector table for nRF52840 (zero libc).
 * SPDX-License-Identifier: MIT
 */

#include <stdint.h>

extern uint32_t _estack;
extern uint32_t _sidata;
extern uint32_t _sdata;
extern uint32_t _edata;
extern uint32_t _sbss;
extern uint32_t _ebss;

extern int main(void);

void Reset_Handler(void);
void Default_Handler(void);
void SysTick_Handler(void) __attribute__((weak, alias("Default_Handler")));

__attribute__((section(".isr_vector"), used))
const uint32_t g_isr_vector[16] = {
    (uint32_t)&_estack,
    (uint32_t)Reset_Handler,
    (uint32_t)Default_Handler, /* NMI */
    (uint32_t)Default_Handler, /* HardFault */
    (uint32_t)Default_Handler, /* MemManage */
    (uint32_t)Default_Handler, /* BusFault */
    (uint32_t)Default_Handler, /* UsageFault */
    0U, 0U, 0U, 0U,            /* Reserved */
    (uint32_t)Default_Handler, /* SVCall */
    (uint32_t)Default_Handler, /* DebugMon */
    0U,                        /* Reserved */
    (uint32_t)Default_Handler, /* PendSV */
    (uint32_t)SysTick_Handler, /* SysTick */
};

/* SCB CPACR register to enable Cortex-M4F single/double FPU access. */
#define SCB_CPACR (*(volatile uint32_t *)0xE000ED88UL)

void Reset_Handler(void) {
    /* Copy .data from FLASH to RAM */
    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;
    while (dst < &_edata) {
        *dst++ = *src++;
    }

    /* Zero .bss */
    dst = &_sbss;
    while (dst < &_ebss) {
        *dst++ = 0U;
    }

    /* Enable CP10 and CP11 full access (FPU) */
    SCB_CPACR |= (0xFUL << 20);
    __asm volatile("dsb");
    __asm volatile("isb");

    (void)main();

    for (;;) {
        __asm volatile("wfi");
    }
}

void Default_Handler(void) {
    for (;;) {
        __asm volatile("wfi");
    }
}
