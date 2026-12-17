#!/usr/bin/env python3
"""Send commands to the guest via serial socket and print output."""
import socket, sys, time

SOCK = '/tmp/ac9x.S1'
cmds = sys.argv[1:] or ['ps | grep httpd']
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(SOCK)
s.settimeout(0.5)

def drain():
    data = b''
    while True:
        try:
            d = s.recv(65536)
            if not d:
                break
            data += d
        except Exception:
            break
    return data.decode('utf-8', 'replace')

drain()  # stale output
for c in cmds:
    s.sendall((c + '\n').encode())
    time.sleep(1.2)
    print('$', c)
    out = drain()
    print(out[-1500:] if len(out) > 1500 else out)
