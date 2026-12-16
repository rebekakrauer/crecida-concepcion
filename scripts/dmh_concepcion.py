import re,csv,time,sys,concurrent.futures as cf,requests
U="https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php"
R=re.compile(r"<td[^>]*><span>(\d\d-\d\d-\d{4})</span></td><td[^>]*><span>([\d.\-]+)\s*m?</span>")
s=requests.Session()
def get(p):
    for k in range(4):
        try:
            r=s.get(U,params={"code":"2000086134","page":p},timeout=40)
            rows=R.findall(r.text)
            if rows: time.sleep(0.4); return p,rows
        except Exception: pass
        time.sleep(2*(k+1))
    return p,None
N=int(sys.argv[1]) if len(sys.argv)>1 else 2853
out={}
with cf.ThreadPoolExecutor(3) as ex:
    for p,rows in ex.map(get,range(1,N+1)):
        out[p]=rows
        if p%200==0: print(p,flush=True)
bad=[p for p,r in out.items() if r is None]
with open("datos/raw/concepcion_nivel_dmh.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fecha","nivel_m"])
    for p in sorted(out):
        for d,v in (out[p] or []): w.writerow([d,v])
print("paginas fallidas:",bad)
