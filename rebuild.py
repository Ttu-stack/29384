#!/usr/bin/env python3
"""One-shot guest rebuild: connect serial, boot env, start httpd, keepalive+cmdfile."""
import os, socket, subprocess, sys, time

SOCK = '/tmp/ac9x.S1'
CMD = '/tmp/ac9cmd.txt'
LOG = '/tmp/ac9serial.log'
MON = '/tmp/ac9mon.sock'

# kill any old daemon holding the serial socket
subprocess.run(['pkill', '-f', '[e]xp_boot.py'])
subprocess.run(['pkill', '-f', '[a]ttach_daemon.py'])
time.sleep(1)
if os.path.exists(CMD):
    os.remove(CMD)

# reset the guest via monitor if available
try:
    m = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    m.connect(MON)
    m.settimeout(1)
    try:
        m.recv(4096)
    except Exception:
        pass
    m.sendall(b'system_reset\n')
    time.sleep(0.3)
    m.sendall(b'cont\n')
    m.close()
    print('guest reset', flush=True)
    time.sleep(10)
except Exception as e:
    print('no monitor reset:', e, flush=True)

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(SOCK)
s.settimeout(0.5)
print('serial attached', flush=True)

buf = b''

def pump(timeout=0.5):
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
        t = buf.rfind(b'\n')
        if t >= 0:
            out = buf[:t + 1]
            buf = buf[t + 1:]
            try:
                with open(LOG, 'ab') as lf:
                    lf.write(out)
            except Exception:
                pass
            return out.decode('utf-8', 'replace')
    return ''

def send(cmd, wait=1.2):
    s.sendall((cmd + '\n').encode())
    time.sleep(wait)
    return pump(0.8)

# wait for shell prompt
for _ in range(40):
    d = pump(0.5)
    if '/ #' in d or '~ #' in d:
        break
    s.sendall(b'\n')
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
    'cd /',
    '/bin/httpd &',
    'sleep 1',
]:
    out = send(c, 1.5)
    print('>', c, '=>', out.strip()[-100:], flush=True)

ok = False
for _ in range(15):
    try:
        import requests
        r = requests.get('http://127.0.0.1:8080/', timeout=3)
        print('HTTP OK', r.status_code, flush=True)
        ok = True
        break
    except Exception:
        pump(0.6)
if not ok:
    print('HTTPD FAILED', flush=True)

print('READY', flush=True)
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
