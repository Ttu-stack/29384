#!/usr/bin/env python3
import struct
src = "/home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs/bin/httpd"
dst = "/home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs/bin/httpd_nocfm"
data = bytearray(open(src, "rb").read())
# 0x2e4ac: bne 0x2e4c8 -> b 0x2e4c8
va = 0x2E4AC
off = va - 0x8000
data[off:off+4] = struct.pack("<I", 0xEA000005)
open(dst, "wb").write(data)
print("patched", hex(off), "size", len(data))
