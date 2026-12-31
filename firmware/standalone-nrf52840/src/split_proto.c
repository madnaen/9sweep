/*
 * 9sweep T5 Split Sync Wire Protocol implementation (zero libc, zero heap).
 * SPDX-License-Identifier: MIT
 */

#include "split_proto.h"

uint8_t split_crc8(const uint8_t *data, uint32_t len) {
    uint8_t crc = 0x00U;
    for (uint32_t i = 0U; i < len; i++) {
        crc ^= data[i];
        for (uint8_t b = 0U; b < 8U; b++) {
            if ((crc & 0x80U) != 0U) {
                crc = (uint8_t)((crc << 1) ^ 0x07U);
            } else {
                crc = (uint8_t)(crc << 1);
            }
        }
    }
    return crc;
}

void split_encode(const SplitPacket *pkt, uint8_t out[SPLIT_PACKET_SIZE]) {
    if (!pkt || !out) {
        return;
    }
    uint32_t m = pkt->half_key_mask & 0x3FFFFUL;
    out[0] = SPLIT_MAGIC;
    out[1] = pkt->seq;
    out[2] = pkt->flags;
    out[3] = (pkt->batt_pct > 100U) ? 100U : pkt->batt_pct;
    out[4] = (uint8_t)(m & 0xFFU);
    out[5] = (uint8_t)((m >> 8) & 0xFFU);
    out[6] = (uint8_t)((m >> 16) & 0x03U);
    out[7] = split_crc8(out, 7U);
}

bool split_decode(const uint8_t in[SPLIT_PACKET_SIZE], SplitPacket *out) {
    if (!in || !out) {
        return false;
    }
    if (in[0] != SPLIT_MAGIC) {
        return false;
    }
    if (split_crc8(in, 7U) != in[7]) {
        return false;
    }
    out->seq = in[1];
    out->flags = in[2];
    out->batt_pct = (in[3] > 100U) ? 100U : in[3];
    out->half_key_mask = ((uint32_t)in[4]) |
                         (((uint32_t)in[5]) << 8) |
                         ((((uint32_t)in[6]) & 0x03U) << 16);
    return true;
}

void split_rx_init(SplitRxState *rx) {
    if (!rx) {
        return;
    }
    rx->has_seen_seq = false;
    rx->last_seq = 0U;
    rx->last_rx_ms = 0U;
    rx->link_alive = false;
    rx->peer_key_mask = 0U;
    rx->peer_batt_pct = 0U;
    rx->peer_vbus = false;
}

bool split_rx_ingest(SplitRxState *rx, const uint8_t raw[SPLIT_PACKET_SIZE], uint32_t now_ms) {
    if (!rx || !raw) {
        return false;
    }
    SplitPacket pkt;
    if (!split_decode(raw, &pkt)) {
        return false;
    }
    if (rx->has_seen_seq && pkt.seq == rx->last_seq) {
        return false; /* Duplicate packet dropped */
    }
    rx->has_seen_seq = true;
    rx->last_seq = pkt.seq;
    rx->last_rx_ms = now_ms;
    rx->link_alive = true;
    rx->peer_batt_pct = pkt.batt_pct;
    rx->peer_vbus = (pkt.flags & SPLIT_FLAG_VBUS_PRESENT) != 0U;
    if ((pkt.flags & SPLIT_FLAG_KEY_STATE) != 0U) {
        rx->peer_key_mask = pkt.half_key_mask;
    }
    return true;
}

bool split_rx_check_stall(SplitRxState *rx, uint32_t now_ms) {
    if (!rx || !rx->link_alive) {
        return false;
    }
    if ((uint32_t)(now_ms - rx->last_rx_ms) > SPLIT_STALL_TIMEOUT_MS) {
        rx->link_alive = false;
        rx->peer_key_mask = 0U; /* Anti-stuck release-all */
        return true;
    }
    return false;
}

SplitRole split_decide_role(bool local_vbus, bool peer_vbus, bool is_left_half) {
    if (local_vbus && !peer_vbus) {
        return SPLIT_ROLE_CENTRAL;
    }
    if (peer_vbus && !local_vbus) {
        return SPLIT_ROLE_PERIPHERAL;
    }
    return is_left_half ? SPLIT_ROLE_CENTRAL : SPLIT_ROLE_PERIPHERAL;
}
