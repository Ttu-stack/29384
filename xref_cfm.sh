#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
r2 -q -a arm -b 32 -e scr.color=0 -c 'aaa; axt @ 0xdab70' bin/httpd > /tmp/ac9_cfm_xref.txt 2>&1
cat /tmp/ac9_cfm_xref.txt
