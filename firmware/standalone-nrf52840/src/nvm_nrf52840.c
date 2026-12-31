/*
 * nRF52840 NVMC flash backend implementation (word-aligned writes, page erase).
 * SPDX-License-Identifier: MIT
 */

#include "nvm_nrf52840.h"

#if defined(__arm__)

#define NRF_NVMC_BASE       0x4001E000UL
#define NVMC_READY          (*(volatile uint32_t *)(NRF_NVMC_BASE + 0x400UL))
#define NVMC_CONFIG         (*(volatile uint32_t *)(NRF_NVMC_BASE + 0x504UL))
#define NVMC_ERASEPAGE      (*(volatile uint32_t *)(NRF_NVMC_BASE + 0x508UL))

#define NVMC_CONFIG_REN     0UL
#define NVMC_CONFIG_WEN     1UL
#define NVMC_CONFIG_EEN     2UL

static void nvmc_wait_ready(void) {
    while ((NVMC_READY & 0x1UL) == 0U) { }
}

static bool hw_read(void *ctx, uint32_t offset, uint8_t *dst, uint32_t len) {
    (void)ctx;
    if (!dst || offset + len > NVM_PAGE_SIZE) {
        return false;
    }
    const volatile uint8_t *src = (const volatile uint8_t *)(NRF52840_NVM_PAGE_ADDR + offset);
    for (uint32_t i = 0U; i < len; i++) {
        dst[i] = src[i];
    }
    return true;
}

static bool hw_write(void *ctx, uint32_t offset, const uint8_t *src, uint32_t len) {
    (void)ctx;
    if (!src || offset + len > NVM_PAGE_SIZE) {
        return false;
    }
    if ((offset & 3U) != 0U || (len & 3U) != 0U) {
        return false; /* nRF52840 NVMC requires 32-bit aligned writes */
    }
    nvmc_wait_ready();
    NVMC_CONFIG = NVMC_CONFIG_WEN;
    nvmc_wait_ready();

    volatile uint32_t *dst_w = (volatile uint32_t *)(NRF52840_NVM_PAGE_ADDR + offset);
    uint32_t words = len / 4U;
    for (uint32_t i = 0U; i < words; i++) {
        uint32_t w = ((uint32_t)src[i * 4U]) |
                     (((uint32_t)src[i * 4U + 1U]) << 8) |
                     (((uint32_t)src[i * 4U + 2U]) << 16) |
                     (((uint32_t)src[i * 4U + 3U]) << 24);
        dst_w[i] = w;
        nvmc_wait_ready();
    }

    NVMC_CONFIG = NVMC_CONFIG_REN;
    nvmc_wait_ready();
    return true;
}

static bool hw_erase_page(void *ctx) {
    (void)ctx;
    nvmc_wait_ready();
    NVMC_CONFIG = NVMC_CONFIG_EEN;
    nvmc_wait_ready();
    NVMC_ERASEPAGE = NRF52840_NVM_PAGE_ADDR;
    nvmc_wait_ready();
    NVMC_CONFIG = NVMC_CONFIG_REN;
    nvmc_wait_ready();
    return true;
}

#else

static bool hw_read(void *ctx, uint32_t offset, uint8_t *dst, uint32_t len) {
    (void)ctx; (void)offset; (void)dst; (void)len;
    return false;
}

static bool hw_write(void *ctx, uint32_t offset, const uint8_t *src, uint32_t len) {
    (void)ctx; (void)offset; (void)src; (void)len;
    return false;
}

static bool hw_erase_page(void *ctx) {
    (void)ctx;
    return false;
}

#endif

static const NvmFlashOps k_hw_ops = {
    .ctx = (void *)0,
    .read = hw_read,
    .write = hw_write,
    .erase_page = hw_erase_page,
};

const NvmFlashOps *nvm_nrf52840_ops(void) {
    return &k_hw_ops;
}
