/*
 * USB HID Consumer Control (media, volume, brightness) descriptors & usage IDs.
 * SPDX-License-Identifier: MIT
 */

#ifndef HID_CONSUMER_H
#define HID_CONSUMER_H

#include <stdint.h>

/* Standard USB HID Consumer Page (0x0C) usage IDs */
#define HID_CONSUMER_NONE           0x0000U
#define HID_CONSUMER_BRI_UP         0x006FU
#define HID_CONSUMER_BRI_DN         0x0070U
#define HID_CONSUMER_NEXT_TRACK     0x00B5U
#define HID_CONSUMER_PREV_TRACK     0x00B6U
#define HID_CONSUMER_PLAY_PAUSE     0x00CDU
#define HID_CONSUMER_MUTE           0x00E2U
#define HID_CONSUMER_VOL_UP         0x00E9U
#define HID_CONSUMER_VOL_DN         0x00EAU

extern const uint8_t k_sweep_consumer_report_desc[23];

#endif /* HID_CONSUMER_H */
