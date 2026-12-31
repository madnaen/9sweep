/*
 * USB 2.0 HID Boot/6KRO Keyboard descriptors for standalone 9sweep (nRF52840).
 * Ready for TinyUSB (tud_descriptor_*) or native NRF_USBD integration (T3 Stage-C).
 * SPDX-License-Identifier: MIT
 */

#ifndef USB_HID_9SWEEP_H
#define USB_HID_9SWEEP_H

#include <stdint.h>

#define SWEEP_USB_VID               0x1209U /* pid.codes open-source test VID */
#define SWEEP_USB_PID               0x9536U /* 9sweep 36-key placeholder PID */
#define SWEEP_USB_BCD_DEVICE        0x0100U
#define SWEEP_USB_HID_EP_IN         0x81U
#define SWEEP_USB_HID_EP_SIZE       8U
#define SWEEP_USB_HID_INTERVAL_MS   1U

extern const uint8_t k_sweep_hid_report_desc[63];
extern const uint8_t k_sweep_device_desc[18];
extern const uint8_t k_sweep_config_desc[34];

#endif /* USB_HID_9SWEEP_H */
