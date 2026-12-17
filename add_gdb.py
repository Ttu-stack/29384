p = "/home/tutu/CVE-2025-29384-FirmAE/ac9_boot2.py"
s = open(p).read()
s = s.replace("'-display','none',", "'-display','none','-s',")
open(p, "w").write(s)
print([l for l in s.splitlines() if '-display' in l])
