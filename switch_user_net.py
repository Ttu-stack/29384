p = "/home/tutu/CVE-2025-29384-FirmAE/ac9_boot2.py"
s = open(p).read()
s = s.replace("'-netdev','tap,id=n0,ifname=tap2_0,script=no',",
              "'-netdev','user,id=n0,hostfwd=tcp::8080-:80',")
s = s.replace("'ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up',",
              "'ifconfig eth0 0.0.0.0 up',")
s = s.replace("'ifconfig br0 192.168.0.1 netmask 255.255.255.0 up',",
              "'ifconfig br0 10.0.2.15 netmask 255.255.255.0 up',")
open(p, "w").write(s)
print([l for l in s.splitlines() if 'netdev' in l or 'ifconfig' in l])
