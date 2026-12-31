#!/usr/bin/env python3
"""Descriptor-only add-on to Alan-Gomes/8bitdo-macos. Builds a file, never flashes."""
import argparse
import hashlib
import struct
import zlib
from pathlib import Path

EXPECTED = '18e2c710def1832177b17dbade1f81b9f2aa8c11bf7e5ce71567d0e6d05f34c1'
OUTPUT_SHA256 = 'ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c'
OLD = bytes.fromhex('05010905a1018501093009310933093426ffff950475108102050209c409c526ffff95027510810205010939250895017504814295017504810305091901291025019510750181020600ff0901750895048102050f092185030970750895089102c0')
NEW = (OLD.replace(bytes.fromhex('050209c409c526ffff'), bytes.fromhex('050209c509c426ff03'))
          .replace(bytes.fromhex('050109392508'), bytes.fromhex('0501093915012508'))
          .replace(bytes.fromhex('0509190129102501'), bytes.fromhex('05091901291015002501')))
OFFSET, SLOT, LENGTH, WRAPPER = 0x11414, 0x74, 0x11868, 0x1c

def build(data):
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise ValueError('Input SHA-256 differs from the supported Mac-patched firmware.')
    if data[OFFSET:OFFSET+SLOT] != OLD.ljust(SLOT, b'\0'):
        raise ValueError('Unexpected descriptor slot')
    if struct.unpack_from('<I', data, LENGTH)[0] != len(OLD) or len(NEW) > SLOT:
        raise ValueError('Unexpected descriptor length')
    if data[WRAPPER+8:WRAPPER+12] != b'KNLT':
        raise ValueError('Unexpected firmware format')
    size = struct.unpack_from('<I', data, WRAPPER+0x18)[0]
    if size > len(data)-WRAPPER or size < 0x20 or size & 15 != 4:
        raise ValueError('Invalid CRC region')
    crcpos = WRAPPER+size-4
    if struct.unpack_from('<I', data, crcpos)[0] != (~zlib.crc32(data[WRAPPER:crcpos]) & 0xffffffff):
        raise ValueError('Original CRC mismatch')
    out = bytearray(data)
    out[OFFSET:OFFSET+SLOT] = NEW.ljust(SLOT, b'\0')
    struct.pack_into('<I', out, LENGTH, len(NEW))
    struct.pack_into('<I', out, crcpos, ~zlib.crc32(out[WRAPPER:crcpos]) & 0xffffffff)
    if hashlib.sha256(out).hexdigest() != OUTPUT_SHA256:
        raise ValueError('Generated firmware differs from the hardware-tested image.')
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    try:
        out = build(a.input.read_bytes())
        with a.output.open('xb') as f:
            f.write(out)
    except (ValueError, OSError) as e:
        p.exit(1, f'Stopped: {e}\n')
    print('Experimental firmware created; NOT flashed.')
    print('SHA-256:', hashlib.sha256(out).hexdigest())

if __name__ == '__main__':
    main()
