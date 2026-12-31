#!/usr/bin/env python3
"""Host-side codec & CLI for 9sweep live protocol (0x9E) and config blob ("9SWP").

Shares exact wire format with:
  - firmware/standalone-nrf52840/src/config_blob.{h,c}
  - firmware/standalone-nrf52840/src/live_proto.{h,c}
"""

import argparse
import json
import struct
import sys

SYNC_BYTE = 0x9E
CFG_VERSION = 1
CFG_SIZE = 20

CMD_PING = 0x01
CMD_GET_STATUS = 0x02
CMD_GET_CONFIG = 0x03
CMD_SET_CONFIG = 0x04
CMD_FACTORY_RESET = 0x05
CMD_ENTER_BOOTLOAD = 0x06
CMD_ACK = 0x80
CMD_ERR = 0x8F


def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def encode_config(
    default_layer: int = 0,
    tapping_term_ms: int = 185,
    quick_tap_ms: int = 175,
    combo_timeout_ms: int = 32,
    combo_idle_ms: int = 120,
    debounce_ms: int = 5,
    idle_sleep_s: int = 900,
) -> bytes:
    if not (0 <= default_layer <= 1):
        raise ValueError("default_layer must be 0 (BASE) or 1 (CLMK)")
    if not (100 <= tapping_term_ms <= 400):
        raise ValueError("tapping_term_ms out of range (100..400)")
    if not (50 <= quick_tap_ms <= 300):
        raise ValueError("quick_tap_ms out of range (50..300)")
    if not (15 <= combo_timeout_ms <= 100):
        raise ValueError("combo_timeout_ms out of range (15..100)")
    if not (0 <= combo_idle_ms <= 400):
        raise ValueError("combo_idle_ms out of range (0..400)")
    if not (1 <= debounce_ms <= 25):
        raise ValueError("debounce_ms out of range (1..25)")
    if not (60 <= idle_sleep_s <= 3600):
        raise ValueError("idle_sleep_s out of range (60..3600)")

    body = struct.pack(
        "<4sBBHHHHBBH",
        b"9SWP",
        CFG_VERSION,
        default_layer,
        tapping_term_ms,
        quick_tap_ms,
        combo_timeout_ms,
        combo_idle_ms,
        debounce_ms,
        0,
        idle_sleep_s,
    )
    assert len(body) == 18
    return body + struct.pack("<H", crc16_ccitt(body))


def decode_config(blob: bytes) -> dict:
    if len(blob) != CFG_SIZE:
        raise ValueError(f"expected {CFG_SIZE} bytes, got {len(blob)}")
    magic, ver, layer, tap, qt, cto, cidle, deb, _, sleep_s, crc = struct.unpack(
        "<4sBBHHHHBBHH", blob
    )
    if magic != b"9SWP":
        raise ValueError(f"invalid magic: {magic!r}")
    if ver != CFG_VERSION:
        raise ValueError(f"unsupported version: {ver}")
    if crc16_ccitt(blob[:18]) != crc:
        raise ValueError("CRC-16 mismatch")
    return {
        "version": ver,
        "default_layer": "CLMK" if layer == 1 else "BASE",
        "tapping_term_ms": tap,
        "quick_tap_ms": qt,
        "combo_timeout_ms": cto,
        "combo_idle_ms": cidle,
        "debounce_ms": deb,
        "idle_sleep_s": sleep_s,
    }


def encode_frame(cmd: int, payload: bytes = b"") -> bytes:
    if len(payload) > 32:
        raise ValueError("payload exceeds 32 bytes")
    hdr = bytes([cmd, len(payload)]) + payload
    return bytes([SYNC_BYTE]) + hdr + struct.pack("<H", crc16_ccitt(hdr))


def decode_frame(raw: bytes) -> tuple[int, bytes]:
    if len(raw) < 5 or raw[0] != SYNC_BYTE:
        raise ValueError("missing sync byte")
    cmd, length = raw[1], raw[2]
    if len(raw) != 5 + length:
        raise ValueError("frame length mismatch")
    payload = raw[3 : 3 + length]
    crc = struct.unpack("<H", raw[3 + length :])[0]
    if crc16_ccitt(raw[1 : 3 + length]) != crc:
        raise ValueError("frame CRC-16 mismatch")
    return cmd, payload


def self_test() -> None:
    blob = encode_config(default_layer=1, tapping_term_ms=210)
    assert len(blob) == CFG_SIZE
    decoded = decode_config(blob)
    assert decoded["default_layer"] == "CLMK" and decoded["tapping_term_ms"] == 210

    frame = encode_frame(CMD_SET_CONFIG, blob)
    assert len(frame) == 25 and frame[0] == SYNC_BYTE
    cmd, payload = decode_frame(frame)
    assert cmd == CMD_SET_CONFIG and decode_config(payload)["tapping_term_ms"] == 210

    # Corruption checks
    bad = bytearray(frame)
    bad[-1] ^= 0xFF
    try:
        decode_frame(bytes(bad))
        raise AssertionError("corrupt frame must fail")
    except ValueError:
        pass
    print("OK: sweep_ctl.py Python <-> C99 wire format self-test passed.")


def main() -> None:
    ap = argparse.ArgumentParser(description="9sweep live protocol CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("self-test", help="Verify config blob & frame CRC-16 codecs")
    p_enc = sub.add_parser("encode-set-config", help="Print hex SET_CONFIG frame")
    p_enc.add_argument("--layer", choices=["BASE", "CLMK"], default="BASE")
    p_enc.add_argument("--tapping-term", type=int, default=185)
    p_enc.add_argument("--quick-tap", type=int, default=175)
    p_enc.add_argument("--combo-timeout", type=int, default=32)
    p_enc.add_argument("--combo-idle", type=int, default=120)
    p_enc.add_argument("--debounce", type=int, default=5)
    p_enc.add_argument("--idle-sleep-s", type=int, default=900)
    p_dec = sub.add_parser("decode-frame", help="Decode hex frame to JSON")
    p_dec.add_argument("hex_frame")

    args = ap.parse_args()
    if args.cmd == "self-test":
        self_test()
    elif args.cmd == "encode-set-config":
        blob = encode_config(
            default_layer=1 if args.layer == "CLMK" else 0,
            tapping_term_ms=args.tapping_term,
            quick_tap_ms=args.quick_tap,
            combo_timeout_ms=args.combo_timeout,
            combo_idle_ms=args.combo_idle,
            debounce_ms=args.debounce,
            idle_sleep_s=args.idle_sleep_s,
        )
        print(encode_frame(CMD_SET_CONFIG, blob).hex())
    elif args.cmd == "decode-frame":
        cmd, payload = decode_frame(bytes.fromhex(args.hex_frame))
        out = {"cmd": f"0x{cmd:02x}", "len": len(payload), "payload_hex": payload.hex()}
        if cmd in (CMD_SET_CONFIG, CMD_ACK) and len(payload) == CFG_SIZE:
            out["config"] = decode_config(payload)
        print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
