#!/bin/bash
pkill -f '/home/tutu/tools/qemu-user-extracted/usr/bin/qemu-armel' 2>/dev/null || true
sleep 1
echo 0 | sudo -S ip link add br0 type dummy 2>/dev/null || true
echo 0 | sudo -S ip addr add 192.168.0.1/24 dev br0 2>/dev/null || true
echo 0 | sudo -S ip link set br0 up 2>/dev/null || true
cd /home/tutu/CVE-2025-29384-FirmAE/firmware/rootfs
nohup /home/tutu/tools/qemu-user-extracted/usr/bin/qemu-armel -g 1234 -L . ./bin/httpd_nocfm \
  > /tmp/ac9_httpd_gdb.log 2>&1 &
echo $! > /tmp/ac9_httpd_gdb.pid
sleep 1
cat /tmp/ac9_httpd_gdb.pid
