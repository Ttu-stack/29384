#!/bin/bash
mount | grep -E 'loop|scratch/2'
echo 0 | sudo -S losetup -a | head
