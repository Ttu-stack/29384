#!/bin/bash
f=/home/tutu/FirmAE/scratch/2/qemu.final.serial.log
ls -l "$f"
tail -40 "$f"
echo ---
grep -a -E 'Kernel panic|not syncing|preInit|httpd|login|firmadyne' "$f" | tail -30
