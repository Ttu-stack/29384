#!/bin/bash
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
file bin/httpd
readelf -h bin/httpd | grep -E 'Class|Machine|Type|Entry'
readelf -l bin/httpd | grep -E 'LOAD|GNU_STACK' | head -10
