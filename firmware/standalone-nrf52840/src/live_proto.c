/*
 * Framed USB CDC / Vendor HID protocol implementation (zero libc, zero heap).
 * SPDX-License-Identifier: MIT
 */

#include "live_proto.h"
#include "config_blob.h"

void live_parser_init(LiveParser *p) {
    if (!p) {
        return;
    }
    p->state = LIVE_ST_SYNC;
    p->cmd = 0U;
    p->len = 0U;
    p->idx = 0U;
    p->crc_lo = 0U;
}

uint32_t live_frame_encode(uint8_t cmd, const uint8_t *payload, uint8_t len, uint8_t out[LIVE_MAX_FRAME]) {
    if (!out || len > LIVE_MAX_PAYLOAD) {
        return 0U;
    }
    out[0] = LIVE_SYNC_BYTE;
    out[1] = cmd;
    out[2] = len;
    for (uint8_t i = 0U; i < len; i++) {
        out[3U + i] = payload ? payload[i] : 0U;
    }
    uint16_t crc = config_crc16_ccitt(&out[1], (uint32_t)(2U + len));
    out[3U + len] = (uint8_t)(crc & 0xFFU);
    out[4U + len] = (uint8_t)((crc >> 8) & 0xFFU);
    return (uint32_t)(LIVE_OVERHEAD + len);
}

bool live_parser_feed(LiveParser *p, uint8_t byte, LiveFrame *out_frame) {
    if (!p || !out_frame) {
        return false;
    }
    switch (p->state) {
        case LIVE_ST_SYNC:
            if (byte == LIVE_SYNC_BYTE) {
                p->state = LIVE_ST_CMD;
            }
            return false;

        case LIVE_ST_CMD:
            p->cmd = byte;
            p->state = LIVE_ST_LEN;
            return false;

        case LIVE_ST_LEN:
            if (byte > LIVE_MAX_PAYLOAD) {
                p->state = LIVE_ST_SYNC;
                return false;
            }
            p->len = byte;
            p->idx = 0U;
            p->state = (byte == 0U) ? LIVE_ST_CRC_LO : LIVE_ST_PAYLOAD;
            return false;

        case LIVE_ST_PAYLOAD:
            p->buf[p->idx++] = byte;
            if (p->idx >= p->len) {
                p->state = LIVE_ST_CRC_LO;
            }
            return false;

        case LIVE_ST_CRC_LO:
            p->crc_lo = byte;
            p->state = LIVE_ST_CRC_HI;
            return false;

        case LIVE_ST_CRC_HI: {
            uint16_t rx_crc = (uint16_t)(((uint16_t)p->crc_lo) | (((uint16_t)byte) << 8));
            uint8_t check[2U + LIVE_MAX_PAYLOAD];
            check[0] = p->cmd;
            check[1] = p->len;
            for (uint8_t i = 0U; i < p->len; i++) {
                check[2U + i] = p->buf[i];
            }
            p->state = LIVE_ST_SYNC;
            if (config_crc16_ccitt(check, (uint32_t)(2U + p->len)) != rx_crc) {
                return false;
            }
            out_frame->cmd = p->cmd;
            out_frame->len = p->len;
            for (uint8_t i = 0U; i < p->len; i++) {
                out_frame->payload[i] = p->buf[i];
            }
            return true;
        }

        default:
            p->state = LIVE_ST_SYNC;
            return false;
    }
}
