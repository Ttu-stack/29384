#!/bin/bash
R=/home/tutu/FirmAE/scratch/2
B=/home/tutu/FirmAE/binaries
pkill -f 'qemu-system-arm.*scratch/2' 2>/dev/null || true
pkill -f 'qemu-armel.*httpd' 2>/dev/null || true
sleep 1
rm -f /tmp/ac9sh.S1
nohup qemu-system-arm -m 256 -M virt \
  -kernel "$B/zImage.armel" \
  -drive if=none,file="$R/image.raw",format=raw,id=rootfs \
  -device virtio-blk-device,drive=rootfs \
  -append 'root=/dev/vda1 console=ttyS0 rw init=/bin/sh firmadyne.syscall=1 FIRMAE_NET=true FIRMAE_NVRAM=true' \
  -serial unix:/tmp/ac9sh.S1,server=on,wait=on \
  -monitor none -display none \
  -netdev user,id=n0,hostfwd=tcp::8080-:80 \
  -device virtio-net-device,netdev=n0 \
  > /tmp/ac9sh.qemu.log 2>&1 &
echo $! > /tmp/ac9sh.pid
sleep 1
cat /tmp/ac9sh.pid
