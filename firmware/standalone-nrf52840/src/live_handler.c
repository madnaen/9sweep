/*
 * Command dispatcher implementation for 9sweep live protocol (zero libc, zero heap).
 * SPDX-License-Identifier: MIT
 */

#include "live_handler.h"

uint32_t live_handle_frame(LiveContext *ctx, const LiveFrame *req, uint8_t out_buf[LIVE_MAX_FRAME]) {
    if (!ctx || !req || !out_buf) {
        return 0U;
    }

    switch (req->cmd) {
        case LIVE_CMD_PING: {
            const uint8_t pong[4] = { '9', 'S', 'W', 'P' };
            return live_frame_encode(LIVE_CMD_ACK, pong, 4U, out_buf);
        }

        case LIVE_CMD_GET_STATUS: {
            uint8_t flags = 0U;
            if (ctx->vbus_connected) flags |= (1U << 0);
            if (ctx->kara && ctx->kara->ble_power_save) flags |= (1U << 1);
            if (ctx->kara && ctx->kara->rule_battery_guard_failsafe) flags |= (1U << 2);
            if (ctx->kara && ctx->kara->hid_release_all) flags |= (1U << 3);
            uint8_t status[4] = {
                SWEEP_CFG_VERSION,
                ctx->batt_pct,
                ctx->keymap ? (uint8_t)keymap_active_layer(ctx->keymap) : 0U,
                flags,
            };
            return live_frame_encode(LIVE_CMD_ACK, status, 4U, out_buf);
        }

        case LIVE_CMD_GET_CONFIG: {
            uint8_t blob[SWEEP_CFG_SIZE];
            if (!ctx->cfg || !config_blob_encode(ctx->cfg, blob)) {
                const uint8_t err = 0x01U;
                return live_frame_encode(LIVE_CMD_ERR, &err, 1U, out_buf);
            }
            return live_frame_encode(LIVE_CMD_ACK, blob, SWEEP_CFG_SIZE, out_buf);
        }

        case LIVE_CMD_SET_CONFIG: {
            SweepConfigBlob next;
            if (req->len != SWEEP_CFG_SIZE || !config_blob_decode(req->payload, &next)) {
                const uint8_t err = 0x02U; /* invalid frame or out-of-range field */
                return live_frame_encode(LIVE_CMD_ERR, &err, 1U, out_buf);
            }
            if (ctx->nvm && !nvm_ring_save(ctx->nvm, &next)) {
                const uint8_t err = 0x03U; /* flash write failed */
                return live_frame_encode(LIVE_CMD_ERR, &err, 1U, out_buf);
            }
            if (ctx->cfg) {
                *ctx->cfg = next;
            }
            if (ctx->keymap) {
                ctx->keymap->base_colemak = (next.default_layer == 1U);
            }
            const uint8_t ok = 0x00U;
            return live_frame_encode(LIVE_CMD_ACK, &ok, 1U, out_buf);
        }

        case LIVE_CMD_FACTORY_RESET: {
            if (ctx->nvm && !nvm_ring_factory_reset(ctx->nvm)) {
                const uint8_t err = 0x04U;
                return live_frame_encode(LIVE_CMD_ERR, &err, 1U, out_buf);
            }
            if (ctx->cfg) {
                config_blob_defaults(ctx->cfg);
            }
            if (ctx->keymap) {
                ctx->keymap->base_colemak = false;
                ctx->keymap->game_mode = false;
            }
            const uint8_t ok = 0x00U;
            return live_frame_encode(LIVE_CMD_ACK, &ok, 1U, out_buf);
        }

        case LIVE_CMD_ENTER_BOOTLOAD: {
            ctx->reboot_to_uf2 = true;
            const uint8_t ok = 0x00U;
            return live_frame_encode(LIVE_CMD_ACK, &ok, 1U, out_buf);
        }

        default: {
            const uint8_t err = 0xFFU; /* unknown command */
            return live_frame_encode(LIVE_CMD_ERR, &err, 1U, out_buf);
        }
    }
}
