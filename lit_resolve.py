#!/usr/bin/env python3
"""Resolve PIC string references (r4-base + pc-relative literal) in Tenda httpd."""
import sys

data = open('/home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs/bin/httpd', 'rb').read()
R4 = 0xFD3DC  # GOT-ish base used by all these functions


def s(v):
    if not (0x8000 <= v < len(data) + 0x8000):
        return None
    o = v - 0x8000
    if o >= len(data):
        return None
    try:
        e = data.index(b'\0', o)
    except ValueError:
        return None
    t = data[o:e]
    if not t or any(b > 0x7e or b < 0x20 for b in t):
        return None
    return t.decode('latin1')


def resolve(lit):
    """lit = value loaded from literal pool; string addr = R4 + lit (signed)."""
    signed = lit - 0x100000000 if lit >= 0x80000000 else lit
    return R4 + signed


if __name__ == '__main__':
    for a in sys.argv[1:]:
        lit = int(a, 16) if not a.startswith('0x') else int(a, 16)
        v = resolve(lit)
        print(f'lit={lit:#x} -> {v:#x} = {s(v)!r}')
