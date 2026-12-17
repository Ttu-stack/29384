import socket, sys, time
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/tmp/qemu.2.S1')
sock.settimeout(2)
cmd = sys.argv[1] if len(sys.argv) > 1 else '\n'
sock.sendall((cmd + '\n').encode())
end = time.time() + 4
data = b''
while time.time() < end:
    try:
        d = sock.recv(4096)
        if not d: break
        data += d
    except Exception:
        pass
print(data.decode('utf-8', 'replace')[-4000:])
