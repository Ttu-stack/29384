#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
r2 -q -a arm -b 32 -e scr.color=0 -c 'aaa; axt @ 0xdd910' bin/httpd > /tmp/ac9_online_xref.txt 2>&1
tail -10 /tmp/ac9_online_xref.txt
