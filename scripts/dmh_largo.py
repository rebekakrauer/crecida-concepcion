import re,csv,time,concurrent.futures as cf,requests
U="https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php"
R=re.compile(r"<td[^>]*><span>(\d\d-\d\d-\d{4})</span></td><td[^>]*><span>([\d.\-]+)\s*m?</span>")
S={"vallemi":"2000086088","fuerte_olimpo":"2000086010","bahia_negra":"2000086033"}
NP=520; s=requests.Session()
def get(a):
    n,c,p=a
    for k in range(4):
        try:
            r=s.get(U,params={"code":c,"page":p},timeout=40); rows=R.findall(r.text)
            if rows: time.sleep(0.3); return n,rows
        except Exception: pass
        time.sleep(2*(k+1))
    return n,[]
jobs=[(n,c,p) for n,c in S.items() for p in range(1,NP+1)]
out={n:{} for n in S}
with cf.ThreadPoolExecutor(3) as ex:
    for n,rows in ex.map(get,jobs):
        for d,v in rows: out[n][d]=v
import pandas as pd
df=pd.DataFrame({n:pd.Series({pd.to_datetime(d,format="%d-%m-%Y"):float(v) for d,v in o.items()}) for n,o in out.items()}).sort_index()
df.to_csv("datos/raw/dmh_aguas_arriba_largo.csv"); print(df.notna().sum().to_dict()); print(df.tail(3).T)
