/*
 * nRF52840 NVMC hardware flash backend for NvmRing.
 * Uses dedicated 4 KB page at 0x000EC000 (immediately after 792 KB app FLASH
 * and safely before the nice!nano UF2 bootloader at 0x000F4000).
 * SPDX-License-Identifier: MIT
 */

#ifndef NVM_NRF52840_H
#define NVM_NRF52840_H

#include "nvm_ring.h"

#define NRF52840_NVM_PAGE_ADDR  0x000EC000UL

const NvmFlashOps *nvm_nrf52840_ops(void);

#endif /* NVM_NRF52840_H */
