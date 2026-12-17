#!/usr/bin/env python3
"""Persistent FirmAE emulation daemon for Tenda AC9.

Keeps qemu alive, logs serial output to /tmp/ac9serial.log, and reads
commands from /tmp/ac9cmd.txt (one command per send; file is consumed).
"""
import os, socket, subprocess, sys, time

B = '/home/tutu/FirmAE/binaries'
R = '/home/tutu/FirmAE/scratch/2'
SOCK = '/tmp/ac9x.S1'
LOG = '/tmp/ac9serial.log'
CMD = '/tmp/ac9cmd.txt'

subprocess.run(['pkill', '-f', '[q]emu-system-arm'])
time.sleep(1)
if os.path.exists(CMD):
    os.remove(CMD)

args = [
    'qemu-system-arm', '-m', '256', '-M', 'virt',
    '-kernel', f'{B}/zImage.armel',
    '-drive', f'if=none,file={R}/image.raw,format=raw,id=rootfs',
    '-device', 'virtio-blk-device,drive=rootfs',
    '-append', 'root=/dev/vda1 console=ttyS0 rw init=/bin/sh firmadyne.syscall=1 print-fatal-signals=1 FIRMAE_NET=true FIRMAE_NVRAM=true',
    '-serial', f'unix:{SOCK},server=on,wait=on',
    '-monitor', 'unix:/tmp/ac9mon.sock,server=on,wait=off',
    '-display', 'none',
    '-s',
    '-netdev', 'user,id=n0,hostfwd=tcp::8080-:80,hostfwd=tcp::1235-:1235',
    '-device', 'virtio-net-device,netdev=n0',
]
env = {k: v for k, v in os.environ.items() if k != 'LD_LIBRARY_PATH'}
env['LD_LIBRARY_PATH'] = '/usr/lib/x86_64-linux-gnu'
lf = open(LOG, 'wb', buffering=0)
p = subprocess.Popen(args, stdout=lf, stderr=lf, env=env, start_new_session=True)
print('qemu pid', p.pid, flush=True)

s = None
for _ in range(30):
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.connect(SOCK)
        break
    except OSError:
        time.sleep(0.5)
if s is None:
    print('SOCKET FAILED', flush=True); sys.exit(1)
s.settimeout(0.5)

buf = b''

def pump(timeout=0.4):
    """Read pending serial output into the log file; return decoded tail."""
    global buf
    end = time.time() + timeout
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d:
                break
            buf += d
        except socket.timeout:
            continue
        except OSError:
            break
    if buf:
        # emit up to last newline boundary; keep remainder
        tail = buf.rfind(b'\n')
        if tail >= 0:
            lf.write(buf[:tail + 1])
            out = buf[:tail + 1]
            buf = buf[tail + 1:]
            return out.decode('utf-8', 'replace')
    return ''

def send(cmd, wait=1.0):
    s.sendall((cmd + '\n').encode())
    time.sleep(wait)
    return pump(0.6)

# wait for guest shell prompt
for _ in range(60):
    d = pump(0.5)
    if '/ #' in d or '~ #' in d:
        break
    try:
        s.sendall(b'\n')
    except Exception:
        pass
print('shell ready', flush=True)

for c in [
    'mount -t proc proc /proc',
    'mount -t sysfs sys /sys',
    'mount -t ramfs none /var',
    'mkdir -p /var/etc /var/webroot /var/run',
    'cp -rf /etc_ro/* /etc/',
    'cp -rf /webroot_ro/* /webroot/',
    'ifconfig eth0 0.0.0.0 up',
    'brctl addbr br0',
    'brctl addif br0 eth0',
    'ifconfig br0 10.0.2.15 netmask 255.255.255.0 up',
    'echo 0 > /proc/sys/kernel/randomize_va_space',
    'sleep 2',
]:
    out = send(c, 1.0)
    print('>', c, '=>', out.strip()[-120:], flush=True)

import requests as _rq
for attempt in range(5):
    out = send('/bin/httpd &', 2.0)
    print(f'[httpd try {attempt}]', out.strip()[-200:], flush=True)
    ok = False
    for _ in range(12):
        try:
            _rq.get('http://127.0.0.1:8080/', timeout=3)
            ok = True
            break
        except Exception:
            pump(0.5)
    if ok:
        print('HTTPD RUNNING', flush=True)
        break

print('DAEMON READY', flush=True)
while True:
    pump(0.5)
    try:
        if os.path.exists(CMD):
            with open(CMD) as f:
                c = f.read().strip()
            os.remove(CMD)
            if c:
                print('CMD>', c, flush=True)
                out = send(c, 1.5)
                print(out[-1200:], flush=True)
    except Exception as e:
        print('loop err', e, flush=True)
    time.sleep(0.3)
