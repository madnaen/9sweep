#!/usr/bin/env python3
"""Pack a flat ARM binary into an Adafruit nRF52840 UF2 image (family 0xADA52840)."""

import argparse
import pathlib
import struct

UF2_MAGIC_START0 = 0x0A324655
UF2_MAGIC_START1 = 0x9E5D5157
UF2_MAGIC_END = 0x0AB16F30
UF2_FLAG_FAMILY_ID = 0x00002000
NRF52840_FAMILY_ID = 0xADA52840
PAYLOAD_SIZE = 256
BLOCK_SIZE = 512


def pack_uf2(bin_data: bytes, base_addr: int, family_id: int) -> bytes:
    num_blocks = max(1, (len(bin_data) + PAYLOAD_SIZE - 1) // PAYLOAD_SIZE)
    out = bytearray()
    for block_no in range(num_blocks):
        chunk = bin_data[block_no * PAYLOAD_SIZE : (block_no + 1) * PAYLOAD_SIZE]
        padded = chunk + b"\x00" * (476 - len(chunk))
        header = struct.pack(
            "<IIIIIIII",
            UF2_MAGIC_START0,
            UF2_MAGIC_START1,
            UF2_FLAG_FAMILY_ID,
            base_addr + block_no * PAYLOAD_SIZE,
            len(chunk),
            block_no,
            num_blocks,
            family_id,
        )
        block = header + padded + struct.pack("<I", UF2_MAGIC_END)
        assert len(block) == BLOCK_SIZE
        out.extend(block)
    return bytes(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input_bin", type=pathlib.Path)
    ap.add_argument("output_uf2", type=pathlib.Path)
    ap.add_argument("--base", type=lambda s: int(s, 0), default=0x00026000)
    ap.add_argument("--family", type=lambda s: int(s, 0), default=NRF52840_FAMILY_ID)
    args = ap.parse_args()

    data = args.input_bin.read_bytes()
    uf2 = pack_uf2(data, args.base, args.family)
    args.output_uf2.parent.mkdir(parents=True, exist_ok=True)
    args.output_uf2.write_bytes(uf2)
    print(f"Wrote {args.output_uf2} ({len(uf2)} bytes, {len(uf2)//BLOCK_SIZE} blocks, base=0x{args.base:08x}, family=0x{args.family:08x})")


if __name__ == "__main__":
    main()
