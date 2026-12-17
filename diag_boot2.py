#!/usr/bin/env python3
"""Boot guest with cfmd + background httpd, keep interactive cmd channel alive."""
import os, socket, subprocess, time, signal

SOCK = '/tmp/ac9x.S1'
LOG = '/tmp/ac9serial.log'

MYPID = os.getpid()
# kill stale daemons (other diag_boot2.py instances) and any qemu
for d in os.listdir('/proc'):
    if not d.isdigit() or int(d) == MYPID:
        continue
    try:
        cl = open(f'/proc/{d}/cmdline', 'rb').read().decode('utf-8', 'replace').replace('\x00', ' ')
    except OSError:
        continue
    if cl.startswith('python3') and 'diag_boot2.py' in cl:
        try:
            os.kill(int(d), signal.SIGKILL)
            print('killed stale daemon', d, flush=True)
        except OSError:
            pass
    elif cl.startswith('qemu-system-arm'):
        try:
            os.kill(int(d), signal.SIGKILL)
            print('killed stale qemu', d, flush=True)
        except OSError:
            pass
time.sleep(1)

args = [
    'qemu-system-arm', '-m', '256', '-M', 'virt',
    '-kernel', '/home/tutu/FirmAE/binaries/zImage.armel',
    '-drive', 'if=none,file=/home/tutu/FirmAE/scratch/2/image.raw,format=raw,id=rootfs',
    '-device', 'virtio-blk-device,drive=rootfs',
    '-append', 'root=/dev/vda1 console=ttyS0 rw init=/bin/sh firmadyne.syscall=1 print-fatal-signals=1 FIRMAE_NET=true FIRMAE_NVRAM=true',
    '-serial', f'unix:{SOCK},server=on,wait=on',
    '-monitor', 'unix:/tmp/ac9mon.sock,server=on,wait=off',
    '-display', 'none', '-s',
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
s.settimeout(0.4)

buf = b''

def pump(t=0.4):
    global buf
    end = time.time() + t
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
        i = buf.rfind(b'\n')
        if i >= 0:
            out = buf[:i + 1]
            buf = buf[i + 1:]
            try:
                lf.write(out)
            except Exception:
                pass
            return out.decode('utf-8', 'replace')
    return ''

def send(cmd, wait=1.5):
    s.sendall((cmd + '\n').encode())
    time.sleep(wait)
    return pump(0.8)

for _ in range(40):
    d = pump(0.5)
    if '/ #' in d or '~ #' in d:
        break
    s.sendall(b'\n')
print('shell ready', flush=True)

for c in [
    'mount -t proc proc /proc',
    'mount -t ramfs none /var',
    'mkdir -p /var/etc /var/webroot /var/run /var/lock /cfg',
    'cp -rf /etc_ro/* /etc/',
    'cp -rf /webroot_ro/* /webroot/',
    'ifconfig eth0 0.0.0.0 up',
    'brctl addbr br0',
    'brctl addif br0 eth0',
    'ifconfig br0 10.0.2.15 netmask 255.255.255.0 up',
    'echo 0 > /proc/sys/kernel/randomize_va_space',
    'cd /',
]:
    out = send(c, 1.2)
    print('>', c, '=>', out.strip()[-120:], flush=True)

# start cfmd (config manager daemon); stdout to /dev/null (ramfs OOM otherwise)
out = send('/bin/cfmd > /dev/null 2>&1 &', 3.0)
print('> cfmd start =>', out.strip()[-200:], flush=True)
out = send('ls -la /var/cfm_socket', 1.5)
print('> cfm_socket =>', out.strip()[-200:], flush=True)
out = send('cat /proc/meminfo | grep -i unevic', 1.5)
print('> meminfo =>', out.strip()[-200:], flush=True)

# seed wan1.* config via cfm CLI (cfmd does not load default.cfg)
for kv in [('wan1.connecttype', '0'), ('wan1.dynamicMTU', '1480'),
           ('wan1.mac.clone.type', '2'), ('wan1.macaddr', '1122334455667788'),
           ('wan1.param', 'auto')]:
    out = send(f'/bin/cfm set {kv[0]} {kv[1]}', 1.0)
print('> config seeded', flush=True)

# start httpd in background (stdout to /dev/null to avoid ramfs fill)
out = send('/bin/httpd > /dev/null 2>&1 &', 3.0)
print('> httpd start =>', out.strip()[-300:], flush=True)
# default route to slirp gateway (for RCE callback wget)
out = send('route add default gw 10.0.2.2', 2.0)
out = send('route -n | grep 0.0.0.0', 1.5)
print('> route =>', out.strip()[-200:], flush=True)
out = send('cat /proc/meminfo | grep -i unevic', 1.5)
print('> meminfo2 =>', out.strip()[-200:], flush=True)

import requests
ok = False
for _ in range(12):
    try:
        r = requests.get('http://127.0.0.1:8080/', timeout=3)
        print('HTTP OK', r.status_code, flush=True)
        ok = True
        break
    except Exception:
        pump(0.6)
print('RESULT', 'HTTPD_UP' if ok else 'HTTPD_DOWN', flush=True)
open('/tmp/diag_result.txt', 'w').write('HTTPD_UP' if ok else 'HTTPD_DOWN')

print('DAEMON-LOOP (cmd file mode) READY', flush=True)
CMD = '/tmp/ac9cmd.txt'
while True:
    pump(0.5)
    try:
        if os.path.exists(CMD):
            with open(CMD) as f:
                c = f.read().strip()
            os.remove(CMD)
            if c:
                print('CMD>', c, flush=True)
                out = send(c, 2.0)
                print(out[-1500:], flush=True)
    except Exception as e:
        print('loop err', e, flush=True)
    time.sleep(0.3)
