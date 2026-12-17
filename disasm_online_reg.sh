#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
r2 -q -a arm -b 32 -e scr.color=0 -c 's 0x42dd0; pd 40' bin/httpd > /tmp/ac9_online_reg.txt 2>&1
cat /tmp/ac9_online_reg.txt
