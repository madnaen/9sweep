/*
 * Command dispatcher for framed 9sweep GUI <-> MCU live protocol.
 * Executes PING, GET_STATUS, GET_CONFIG, SET_CONFIG, FACTORY_RESET, ENTER_BOOTLOAD.
 * SPDX-License-Identifier: MIT
 */

#ifndef LIVE_HANDLER_H
#define LIVE_HANDLER_H

#include <stdint.h>
#include <stdbool.h>
#include "live_proto.h"
#include "nvm_ring.h"
#include "keymap_9sweep.h"
#include "9sweep_core_f32.h"

typedef struct {
    NvmRing *nvm;
    SweepConfigBlob *cfg;
    SweepKeymapState *keymap;
    const KaraBareState *kara;
    uint8_t batt_pct;
    bool vbus_connected;
    bool reboot_to_uf2;
} LiveContext;

/*
 * Handles a decoded request frame and encodes the reply frame into `out_buf`.
 * Returns encoded reply byte length (0 if out_buf is null).
 */
uint32_t live_handle_frame(LiveContext *ctx, const LiveFrame *req, uint8_t out_buf[LIVE_MAX_FRAME]);

#endif /* LIVE_HANDLER_H */
