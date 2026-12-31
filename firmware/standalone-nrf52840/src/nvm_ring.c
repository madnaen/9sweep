/*
 * Wear-leveled append-only NVM Flash Ring Log implementation (zero libc, zero heap).
 * SPDX-License-Identifier: MIT
 */

#include "nvm_ring.h"

static uint32_t rd_u32(const uint8_t *p) {
    return ((uint32_t)p[0]) |
           (((uint32_t)p[1]) << 8) |
           (((uint32_t)p[2]) << 16) |
           (((uint32_t)p[3]) << 24);
}

static void wr_u32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)(v & 0xFFU);
    p[1] = (uint8_t)((v >> 8) & 0xFFU);
    p[2] = (uint8_t)((v >> 16) & 0xFFU);
    p[3] = (uint8_t)((v >> 24) & 0xFFU);
}

static bool slot_is_erased(const uint8_t slot[NVM_SLOT_SIZE]) {
    for (uint32_t i = 0U; i < NVM_SLOT_SIZE; i++) {
        if (slot[i] != 0xFFU) {
            return false;
        }
    }
    return true;
}

void nvm_ring_init(NvmRing *ring, const NvmFlashOps *ops) {
    if (!ring || !ops) {
        return;
    }
    ring->ops = *ops;
    ring->next_slot = 0U;
    ring->last_seq = 0U;
    ring->has_valid = false;
    config_blob_defaults(&ring->active_cfg);

    uint8_t slot[NVM_SLOT_SIZE];
    uint32_t first_erased = NVM_SLOTS_PER_PAGE;

    for (uint32_t idx = 0U; idx < NVM_SLOTS_PER_PAGE; idx++) {
        if (!ring->ops.read(ring->ops.ctx, idx * NVM_SLOT_SIZE, slot, NVM_SLOT_SIZE)) {
            break;
        }
        if (slot_is_erased(slot)) {
            first_erased = idx;
            break;
        }
        uint32_t seq = rd_u32(&slot[0]);
        SweepConfigBlob candidate;
        if (seq != NVM_ERASED_U32 && config_blob_decode(&slot[4], &candidate)) {
            if (!ring->has_valid || (int32_t)(seq - ring->last_seq) > 0) {
                ring->has_valid = true;
                ring->last_seq = seq;
                ring->active_cfg = candidate;
            }
        }
        /* Torn or corrupt slot is safely skipped while advancing past it. */
    }

    ring->next_slot = first_erased;
}

bool nvm_ring_save(NvmRing *ring, const SweepConfigBlob *cfg) {
    if (!ring || !config_blob_validate(cfg)) {
        return false;
    }
    if (ring->next_slot >= NVM_SLOTS_PER_PAGE) {
        if (!ring->ops.erase_page(ring->ops.ctx)) {
            return false;
        }
        ring->next_slot = 0U;
    }

    uint8_t slot[NVM_SLOT_SIZE];
    uint32_t next_seq = ring->has_valid ? (ring->last_seq + 1U) : 1U;
    if (next_seq == NVM_ERASED_U32 || next_seq == 0U) {
        next_seq = 1U;
    }
    wr_u32(&slot[0], next_seq);
    if (!config_blob_encode(cfg, &slot[4])) {
        return false;
    }
    if (!ring->ops.write(ring->ops.ctx, ring->next_slot * NVM_SLOT_SIZE, slot, NVM_SLOT_SIZE)) {
        return false;
    }

    ring->next_slot++;
    ring->last_seq = next_seq;
    ring->has_valid = true;
    ring->active_cfg = *cfg;
    return true;
}

bool nvm_ring_load_latest(NvmRing *ring, SweepConfigBlob *out_cfg) {
    if (!ring || !out_cfg) {
        return false;
    }
    *out_cfg = ring->active_cfg;
    return ring->has_valid;
}

bool nvm_ring_factory_reset(NvmRing *ring) {
    if (!ring) {
        return false;
    }
    if (!ring->ops.erase_page(ring->ops.ctx)) {
        return false;
    }
    ring->next_slot = 0U;
    ring->last_seq = 0U;
    ring->has_valid = false;
    config_blob_defaults(&ring->active_cfg);
    return true;
}
