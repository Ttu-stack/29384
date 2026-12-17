import socket, sys, time
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect('/tmp/ac9sh.S1')
s.settimeout(1)
time.sleep(1)
cmd = sys.argv[1] if len(sys.argv) > 1 else 'id'
s.sendall((cmd + '\r').encode())
end = time.time() + 3
data = b''
while time.time() < end:
    try:
        d = s.recv(4096)
        if not d: break
        data += d
    except Exception:
        pass
print(data.decode('utf-8', 'replace')[-3000:])
