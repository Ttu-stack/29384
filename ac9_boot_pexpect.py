import pexpect, sys, time
B='/home/tutu/FirmAE/binaries'
R='/home/tutu/FirmAE/scratch/2'
args = [
 '-m','256','-M','virt',
 '-kernel', f'{B}/zImage.armel',
 '-drive', f'if=none,file={R}/image.raw,format=raw,id=rootfs',
 '-device','virtio-blk-device,drive=rootfs',
 '-append','root=/dev/vda1 console=ttyS0 rw init=/bin/sh firmadyne.syscall=1 FIRMAE_NET=true FIRMAE_NVRAM=true',
 '-serial','stdio','-monitor','none','-display','none',
 '-netdev','user,id=n0,hostfwd=tcp::8080-:80',
 '-device','virtio-net-device,netdev=n0',
]
c = pexpect.spawn('qemu-system-arm', args, encoding='utf-8', timeout=40, codec_errors='replace')
c.logfile = sys.stdout
c.expect('/ #')
print('SHELL READY')
cmds = [
 'mount -t proc proc /proc',
 'mount -t sysfs sys /sys',
 'mount -t ramfs none /var',
 'mkdir -p /var/etc /var/webroot /var/run',
 'cp -rf /etc_ro/* /etc/',
 'cp -rf /webroot_ro/* /webroot/',
 'ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up',
 'brctl addbr br0',
 'brctl addif br0 eth0',
 'ifconfig br0 192.168.0.1 netmask 255.255.255.0 up',
 'ifconfig eth0 0.0.0.0 up',
 '/bin/httpd &',
]
for cmd in cmds:
    c.sendline(cmd)
    time.sleep(0.8)
    c.sendline('echo CMD_DONE')
    try:
        c.expect('CMD_DONE', timeout=8)
    except Exception as e:
        print('STEP FAIL', cmd, e)
print('HTTPD STARTED')
while True:
    time.sleep(60)
