/*
 * Bare-metal hardware definitions for nRF52840 Pro Micro SuperMini / nice!nano v2.
 * SPDX-License-Identifier: MIT
 */

#ifndef BOARD_NRF52840_H
#define BOARD_NRF52840_H

#include <stdint.h>
#include <stdbool.h>

/* nRF52840 register addresses (Product Specification v1.7) */
#define NRF_POWER_BASE       0x40000000UL
#define NRF_POWER_GPREGRET   (*(volatile uint32_t *)(NRF_POWER_BASE + 0x51CUL))
#define NRF_POWER_USBREGSTS  (*(volatile uint32_t *)(NRF_POWER_BASE + 0x438UL))

#define NRF_P0_BASE          0x50000000UL
#define NRF_P1_BASE          0x50000300UL

#define NRF_GPIO_OUTSET(b)   (*(volatile uint32_t *)((b) + 0x508UL))
#define NRF_GPIO_OUTCLR(b)   (*(volatile uint32_t *)((b) + 0x50CUL))
#define NRF_GPIO_IN(b)       (*(volatile uint32_t *)((b) + 0x510UL))
#define NRF_GPIO_DIRSET(b)   (*(volatile uint32_t *)((b) + 0x518UL))
#define NRF_GPIO_PIN_CNF(b,p)(*(volatile uint32_t *)((b) + 0x700UL + ((uint32_t)(p) * 4UL)))

/* Cortex-M4F SysTick & SCB AIRCR */
#define SYST_CSR             (*(volatile uint32_t *)0xE000E010UL)
#define SYST_RVR             (*(volatile uint32_t *)0xE000E014UL)
#define SYST_CVR             (*(volatile uint32_t *)0xE000E018UL)
#define SCB_AIRCR            (*(volatile uint32_t *)0xE000ED0CUL)

/* Adafruit / nice!nano UF2 bootloader DFU magic */
#define UF2_DFU_MAGIC_GPREGRET  0x57U
#define NRF52840_CORE_CLOCK_HZ  64000000UL

/* nice!nano v2 onboard blue LED: P0.15 */
#define BOARD_LED_PORT_BASE  NRF_P0_BASE
#define BOARD_LED_PIN        15U

/* Chocofi 4x5 matrix pinout notes (verify against your PCB revision before T3 Stage-B) */
#define BOARD_MATRIX_ROWS    4U
#define BOARD_MATRIX_COLS    5U

void board_init(void);
uint32_t board_millis(void);
void board_led_set(bool on);
bool board_vbus_detected(void);
void board_reboot_to_uf2(void);
void board_sleep_wfi(void);

#endif /* BOARD_NRF52840_H */
