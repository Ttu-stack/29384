#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
r2 -q -a arm -b 32 -e scr.color=0 -c 'aaa; axt @ 0xc9e7' bin/httpd > /tmp/ac9_xref3.txt 2>&1
tail -20 /tmp/ac9_xref3.txt
