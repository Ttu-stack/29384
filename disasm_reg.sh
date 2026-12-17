#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
r2 -q -a arm -b 32 -e scr.color=0 -c 's 0x42478; pd 80' bin/httpd > /tmp/ac9_reg.txt 2>&1
sed -n '1,100p' /tmp/ac9_reg.txt
