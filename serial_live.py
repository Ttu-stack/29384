#!/usr/bin/env python3
"""串口中继: qemu 串口 socket -> 日志 + stdout, 支持 /tmp/ac9cmd.txt 命令注入"""
import socket, sys, time, os

SOCK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ac9sh.S1'
LOG = sys.argv[2] if len(sys.argv) > 2 else '/tmp/serial_dbg.log'
CMD = '/tmp/ac9cmd.txt'

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
for _ in range(60):
    try:
        s.connect(SOCK); break
    except (FileNotFoundError, ConnectionRefusedError):
        time.sleep(1)
else:
    sys.exit('no serial socket')
s.setblocking(False)
open(LOG, 'a').close()
print('--- serial relay ready ---', flush=True)
buf = b''
while True:
    try:
        d = s.recv(65536)
        if d:
            buf += d
            sys.stdout.buffer.write(d); sys.stdout.flush()
            open(LOG, 'ab').write(d)
    except BlockingIOError:
        pass
    except Exception as e:
        open(LOG, 'ab').write(f'\n[relay err {e}]\n'.encode())
    try:
        if os.path.exists(CMD):
            c = open(CMD, 'rb').read()
            os.remove(CMD)
            s.sendall(c + b'\n')
            open(LOG, 'ab').write(b'\n[CMD SENT] ' + c + b'\n')
    except Exception:
        pass
    time.sleep(0.05)
