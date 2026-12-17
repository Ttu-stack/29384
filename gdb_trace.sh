#!/bin/bash
# Trace fromAdvSetMacMtuWan flow in the emulated AC9 via qemu gdbstub
cd /home/tutu/CVE-2025-29384-FirmAE
LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu /usr/bin/gdb-multiarch -q -batch \
  -ex 'set pagination off' \
  -ex 'set architecture arm' \
  -ex 'target remote :1234' \
  -ex 'b *0x74430' \
  -ex 'b *0x7345c' \
  -ex 'continue' \
  -ex 'printf "=== HIT handler entry ===\n"' \
  -ex 'info registers pc sp fp r0 r1 r2' \
  -ex 'continue' \
  -ex 'printf "=== second stop (or SIGSEGV) ===\n"' \
  -ex 'info registers' \
  -ex 'x/8i $pc-16' \
  -ex 'continue' \
  -ex 'printf "=== third stop ===\n"' \
  -ex 'info registers' \
  -ex 'bt' \
  2>&1
