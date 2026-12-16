import re,csv,time,concurrent.futures as cf,requests
U="https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php"
R=re.compile(r"<td[^>]*><span>(\d\d-\d\d-\d{4})</span></td><td[^>]*><span>([\d.\-]+)\s*m?</span>")
S={"isla_margarita":"2000086009","fuerte_olimpo":"2000086010","bahia_negra":"2000086033","vallemi":"2000086088","concepcion":"2000086134","rosario":"2000086183","antequera":"2000086184","villeta":"2000086211","asuncion":"2000086218","ita_enramada":"2000086219","humaita":"2000086252","alberdi":"2000086254","pilar":"2000086255","paso_de_patria_parana":"2000086258","ayolas_parana":"2000086261","encarnacion_parana":"2000086297","ciudad_del_este_parana":"2000086248"}
NP=45; s=requests.Session()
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
df.to_csv("datos/raw/dmh_estaciones.csv"); print(df.notna().sum().to_dict()); print(df.tail(3).T)
