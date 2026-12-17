#!/bin/bash
grep -n -e armel -e QEMU /home/tutu/FirmAE/firmae.config | head -40
grep -R -n -e get_qemu_machine -e get_qemu_disk /home/tutu/FirmAE/scripts /home/tutu/FirmAE/util 2>/dev/null | head -30
