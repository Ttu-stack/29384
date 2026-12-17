#!/usr/bin/env python3
"""Attach to the running qemu serial socket: keepalive + command channel."""
import os, socket, sys, time

SOCK = '/tmp/ac9x.S1'
LOG = '/tmp/ac9serial.log'
CMD = '/tmp/ac9cmd.txt'

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(SOCK)
s.settimeout(0.5)
print('attached', flush=True)

buf = b''

def pump(timeout=0.4):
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
            print('socket err', flush=True)
            return ''
    if buf:
        tail = buf.rfind(b'\n')
        if tail >= 0:
            out = buf[:tail + 1]
            buf = buf[tail + 1:]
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

# consume stale output
pump(1.0)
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
