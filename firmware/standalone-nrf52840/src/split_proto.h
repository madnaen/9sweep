/*
 * 9sweep T5 Split Sync Wire Protocol (8-byte packet, CRC-8/SMBUS, dedup seq,
 * keepalive anti-stuck-key timeout, and Dynamic Central Swap role helper).
 *
 * Transport-agnostic: runs over Nordic ESB 2.4 GHz, BLE GATT, or UART.
 * SPDX-License-Identifier: MIT
 */

#ifndef SPLIT_PROTO_H
#define SPLIT_PROTO_H

#include <stdint.h>
#include <stdbool.h>

#define SPLIT_PACKET_SIZE       8U
#define SPLIT_MAGIC             0x95U
#define SPLIT_STALL_TIMEOUT_MS  5000U /* Matches kara/9sweep.kr split_anti_stuck */

#define SPLIT_FLAG_KEY_STATE    (1U << 0)
#define SPLIT_FLAG_HEARTBEAT    (1U << 1)
#define SPLIT_FLAG_VBUS_PRESENT (1U << 2)

typedef struct {
    uint8_t seq;
    uint8_t flags;
    uint8_t batt_pct;
    uint32_t half_key_mask; /* 18-bit half matrix mask */
} SplitPacket;

typedef struct {
    bool has_seen_seq;
    uint8_t last_seq;
    uint32_t last_rx_ms;
    bool link_alive;
    uint32_t peer_key_mask;
    uint8_t peer_batt_pct;
    bool peer_vbus;
} SplitRxState;

typedef enum {
    SPLIT_ROLE_CENTRAL = 0,
    SPLIT_ROLE_PERIPHERAL = 1,
} SplitRole;

uint8_t split_crc8(const uint8_t *data, uint32_t len);
void split_encode(const SplitPacket *pkt, uint8_t out[SPLIT_PACKET_SIZE]);
bool split_decode(const uint8_t in[SPLIT_PACKET_SIZE], SplitPacket *out);

void split_rx_init(SplitRxState *rx);
/* Returns true if packet was valid & fresh (not duplicate seq). */
bool split_rx_ingest(SplitRxState *rx, const uint8_t raw[SPLIT_PACKET_SIZE], uint32_t now_ms);
/* Returns true (and clears peer_key_mask) if link stalled > SPLIT_STALL_TIMEOUT_MS. */
bool split_rx_check_stall(SplitRxState *rx, uint32_t now_ms);

/*
 * Dynamic Central Swap: whichever side has USB-C VBUS becomes Central;
 * if both or neither have VBUS, Left half defaults to Central.
 */
SplitRole split_decide_role(bool local_vbus, bool peer_vbus, bool is_left_half);

#endif /* SPLIT_PROTO_H */
