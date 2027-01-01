#!/usr/bin/env python3
"""Build experimental v0.2 from known v0.1; never flashes hardware."""
import argparse
import hashlib
import struct
import zlib
from pathlib import Path

INPUT = "ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c"
OUTPUT = "72953798fd2c1e1fdcc515f4b0b55297ef3223d6281124fd1a82596e5f803683"

def build(data):
    if hashlib.sha256(data).hexdigest() != INPUT:
        raise ValueError("Expected exact dual v0.1 image, not stock or upstream firmware")
    offset = 0x11414
    length = struct.unpack_from("<I", data, 0x11868)[0]
    if length != 102:
        raise ValueError("Unexpected HID descriptor size")
    old = bytes.fromhex("0930093109330934")
    new = bytes.fromhex("0930093109320935")
    desc = data[offset:offset + length]
    if desc.count(old) != 1:
        raise ValueError("Unexpected stick usages")
    out = bytearray(data)
    out[offset:offset + length] = desc.replace(old, new, 1)
    crcpos = 0x1c + struct.unpack_from("<I", data, 0x34)[0] - 4
    if struct.unpack_from("<I", data, crcpos)[0] != (~zlib.crc32(data[0x1c:crcpos]) & 0xffffffff):
        raise ValueError("Input CRC mismatch")
    struct.pack_into("<I", out, crcpos, ~zlib.crc32(out[0x1c:crcpos]) & 0xffffffff)
    if hashlib.sha256(out).hexdigest() != OUTPUT:
        raise ValueError("Unexpected output hash")
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    try:
        output = build(args.input.read_bytes())
        with args.output.open("xb") as f:
            f.write(output)
    except (ValueError, OSError) as exc:
        p.exit(1, f"Stopped: {exc}\n")
    print("Created candidate; NOT flashed.")
    print("SHA-256:", hashlib.sha256(output).hexdigest())

if __name__ == "__main__":
    main()
