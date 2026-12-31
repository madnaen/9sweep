/*
 * Framed USB CDC / Vendor HID protocol for live 9sweep GUI <-> MCU control.
 * Frame format: [0x9E][cmd][len][payload[len]][crc16_lo][crc16_hi]
 * Zero heap, deterministic byte-by-byte streaming decoder.
 * SPDX-License-Identifier: MIT
 */

#ifndef LIVE_PROTO_H
#define LIVE_PROTO_H

#include <stdint.h>
#include <stdbool.h>

#define LIVE_SYNC_BYTE      0x9EU
#define LIVE_MAX_PAYLOAD    32U
#define LIVE_OVERHEAD       5U /* sync + cmd + len + crc16 */
#define LIVE_MAX_FRAME      (LIVE_MAX_PAYLOAD + LIVE_OVERHEAD)

typedef enum {
    LIVE_CMD_PING            = 0x01U,
    LIVE_CMD_GET_STATUS      = 0x02U,
    LIVE_CMD_GET_CONFIG      = 0x03U,
    LIVE_CMD_SET_CONFIG      = 0x04U,
    LIVE_CMD_FACTORY_RESET   = 0x05U,
    LIVE_CMD_ENTER_BOOTLOAD  = 0x06U,
    LIVE_CMD_ACK             = 0x80U,
    LIVE_CMD_ERR             = 0x8FU,
} LiveCmd;

typedef struct {
    uint8_t cmd;
    uint8_t len;
    uint8_t payload[LIVE_MAX_PAYLOAD];
} LiveFrame;

typedef enum {
    LIVE_ST_SYNC = 0,
    LIVE_ST_CMD,
    LIVE_ST_LEN,
    LIVE_ST_PAYLOAD,
    LIVE_ST_CRC_LO,
    LIVE_ST_CRC_HI,
} LiveParseState;

typedef struct {
    LiveParseState state;
    uint8_t cmd;
    uint8_t len;
    uint8_t idx;
    uint8_t crc_lo;
    uint8_t buf[LIVE_MAX_PAYLOAD];
} LiveParser;

void live_parser_init(LiveParser *p);
bool live_parser_feed(LiveParser *p, uint8_t byte, LiveFrame *out_frame);
uint32_t live_frame_encode(uint8_t cmd, const uint8_t *payload, uint8_t len, uint8_t out[LIVE_MAX_FRAME]);

#endif /* LIVE_PROTO_H */
