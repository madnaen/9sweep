/*
 * Standard 23-byte USB HID Consumer Control Report Descriptor (16-bit usage).
 * SPDX-License-Identifier: MIT
 */

#include "hid_consumer.h"

const uint8_t k_sweep_consumer_report_desc[23] = {
    0x05U, 0x0CU,       /* Usage Page (Consumer) */
    0x09U, 0x01U,       /* Usage (Consumer Control) */
    0xA1U, 0x01U,       /* Collection (Application) */
    0x15U, 0x00U,       /*   Logical Minimum (0) */
    0x26U, 0xFFU, 0x03U,/*   Logical Maximum (0x03FF) */
    0x19U, 0x00U,       /*   Usage Minimum (0) */
    0x2AU, 0xFFU, 0x03U,/*   Usage Maximum (0x03FF) */
    0x75U, 0x10U,       /*   Report Size (16) */
    0x95U, 0x01U,       /*   Report Count (1) */
    0x81U, 0x00U,       /*   Input (Data,Array,Abs) */
    0xC0U,              /* End Collection */
};
