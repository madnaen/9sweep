/*
 * Wear-leveled append-only NVM Flash Ring Log for 9sweep configs.
 * Each 4 KB page holds 170 x 24-byte slots (seq + 20B SweepConfigBlob),
 * minimizing flash erase cycles and recovering cleanly from torn writes.
 * SPDX-License-Identifier: MIT
 */

#ifndef NVM_RING_H
#define NVM_RING_H

#include <stdint.h>
#include <stdbool.h>
#include "config_blob.h"

#define NVM_PAGE_SIZE       4096U
#define NVM_SLOT_SIZE       24U /* 4B seq + 20B SweepConfigBlob */
#define NVM_SLOTS_PER_PAGE  (NVM_PAGE_SIZE / NVM_SLOT_SIZE) /* 170 */
#define NVM_ERASED_U32      0xFFFFFFFFUL

typedef struct {
    void *ctx;
    bool (*read)(void *ctx, uint32_t offset, uint8_t *dst, uint32_t len);
    bool (*write)(void *ctx, uint32_t offset, const uint8_t *src, uint32_t len);
    bool (*erase_page)(void *ctx);
} NvmFlashOps;

typedef struct {
    NvmFlashOps ops;
    uint32_t next_slot;
    uint32_t last_seq;
    bool has_valid;
    SweepConfigBlob active_cfg;
} NvmRing;

void nvm_ring_init(NvmRing *ring, const NvmFlashOps *ops);
bool nvm_ring_save(NvmRing *ring, const SweepConfigBlob *cfg);
bool nvm_ring_load_latest(NvmRing *ring, SweepConfigBlob *out_cfg);
bool nvm_ring_factory_reset(NvmRing *ring);

#endif /* NVM_RING_H */
