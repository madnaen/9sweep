/*
 * Standard USB 2.0 HID Keyboard (Boot Protocol + 6KRO) descriptors for 9sweep.
 * SPDX-License-Identifier: MIT
 */

#include "usb_hid_9sweep.h"

/* 63-byte standard HID 1.11 Keyboard Report Descriptor (1B mods, 1B res, 6B keys) */
const uint8_t k_sweep_hid_report_desc[63] = {
    0x05U, 0x01U, /* Usage Page (Generic Desktop Ctrls) */
    0x09U, 0x06U, /* Usage (Keyboard) */
    0xA1U, 0x01U, /* Collection (Application) */
    0x05U, 0x07U, /*   Usage Page (Kbrd/Keypad) */
    0x19U, 0xE0U, /*   Usage Minimum (0xE0 = LeftControl) */
    0x29U, 0xE7U, /*   Usage Maximum (0xE7 = Right GUI) */
    0x15U, 0x00U, /*   Logical Minimum (0) */
    0x25U, 0x01U, /*   Logical Maximum (1) */
    0x75U, 0x01U, /*   Report Size (1) */
    0x95U, 0x08U, /*   Report Count (8) */
    0x81U, 0x02U, /*   Input (Data,Var,Abs) -- Modifier byte */
    0x95U, 0x01U, /*   Report Count (1) */
    0x75U, 0x08U, /*   Report Size (8) */
    0x81U, 0x01U, /*   Input (Const,Array,Abs) -- Reserved byte */
    0x95U, 0x05U, /*   Report Count (5) */
    0x75U, 0x01U, /*   Report Size (1) */
    0x05U, 0x08U, /*   Usage Page (LEDs) */
    0x19U, 0x01U, /*   Usage Minimum (Num Lock) */
    0x29U, 0x05U, /*   Usage Maximum (Kana) */
    0x91U, 0x02U, /*   Output (Data,Var,Abs) -- LED report */
    0x95U, 0x01U, /*   Report Count (1) */
    0x75U, 0x03U, /*   Report Size (3) */
    0x91U, 0x01U, /*   Output (Const,Array,Abs) -- LED padding */
    0x95U, 0x06U, /*   Report Count (6) */
    0x75U, 0x08U, /*   Report Size (8) */
    0x15U, 0x00U, /*   Logical Minimum (0) */
    0x25U, 0x65U, /*   Logical Maximum (101) */
    0x05U, 0x07U, /*   Usage Page (Kbrd/Keypad) */
    0x19U, 0x00U, /*   Usage Minimum (0x00) */
    0x29U, 0x65U, /*   Usage Maximum (0x65) */
    0x81U, 0x00U, /*   Input (Data,Array,Abs) -- 6KRO keys */
    0xC0U,        /* End Collection */
};

/* 18-byte USB 2.0 Device Descriptor */
const uint8_t k_sweep_device_desc[18] = {
    18U,                                        /* bLength */
    0x01U,                                      /* bDescriptorType (Device) */
    0x00U, 0x02U,                               /* bcdUSB 2.00 */
    0x00U, 0x00U, 0x00U,                        /* Class/SubClass/Proto (in interface) */
    64U,                                        /* bMaxPacketSize0 */
    (uint8_t)(SWEEP_USB_VID & 0xFFU),
    (uint8_t)((SWEEP_USB_VID >> 8) & 0xFFU),
    (uint8_t)(SWEEP_USB_PID & 0xFFU),
    (uint8_t)((SWEEP_USB_PID >> 8) & 0xFFU),
    (uint8_t)(SWEEP_USB_BCD_DEVICE & 0xFFU),
    (uint8_t)((SWEEP_USB_BCD_DEVICE >> 8) & 0xFFU),
    0x01U,                                      /* iManufacturer */
    0x02U,                                      /* iProduct */
    0x03U,                                      /* iSerialNumber */
    0x01U,                                      /* bNumConfigurations */
};

/* 34-byte Configuration Descriptor (Config + HID Interface + HID Desc + EP IN) */
const uint8_t k_sweep_config_desc[34] = {
    /* Configuration (9B) */
    9U, 0x02U, 34U, 0x00U, 1U, 1U, 0U, 0xA0U, 50U, /* 100 mA, Remote Wakeup */
    /* Interface 0: HID Boot Keyboard (9B) */
    9U, 0x04U, 0U, 0U, 1U, 0x03U, 0x01U, 0x01U, 0U,
    /* HID Descriptor (9B) */
    9U, 0x21U, 0x11U, 0x01U, 0U, 1U, 0x22U,
    (uint8_t)(sizeof(k_sweep_hid_report_desc) & 0xFFU),
    (uint8_t)((sizeof(k_sweep_hid_report_desc) >> 8) & 0xFFU),
    /* Endpoint 1 IN Interrupt (7B) */
    7U, 0x05U, SWEEP_USB_HID_EP_IN, 0x03U,
    SWEEP_USB_HID_EP_SIZE, 0x00U, SWEEP_USB_HID_INTERVAL_MS,
};
