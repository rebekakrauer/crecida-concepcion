import warnings;warnings.filterwarnings("ignore")
import requests,io,pandas as pd,concurrent.futures as cf
pts={"bahia_negra":(-20.23,-58.17),"fuerte_olimpo":(-21.04,-57.87),"vallemi":(-22.10,-57.95),"rio_apa_bella_vista":(-22.1,-56.52),"rio_aquidaban":(-23.0,-56.6),"rio_ypane":(-23.9,-56.5),"rio_negro_chaco":(-22.6,-58.7),"concepcion":(-23.4,-57.43)}
def q(a):
    k,y=a; la,lo=pts[k]
    u=f"https://psl.noaa.gov/thredds/ncss/grid/Datasets/cpc_global_precip/precip.{y}.nc"
    for t in range(3):
        try:
            r=requests.get(u,params=dict(var="precip",latitude=la,longitude=lo%360,time_start=f"{y}-11-15T00:00:00Z",time_end=f"{y}-12-13T00:00:00Z",accept="csv"),timeout=90)
            if r.status_code==200:
                d=pd.read_csv(io.StringIO(r.text)); return k,y,d["precip[unit=\"mm\"]"].astype(float).values,pd.to_datetime(d.time).values
        except Exception: pass
    return k,y,None,None
jobs=[(k,y) for k in pts for y in range(1991,2027)]
res={}
with cf.ThreadPoolExecutor(4) as ex:
    for k,y,v,t in ex.map(q,jobs): res[(k,y)]=v
rows=[]
for k in pts:
    for y in range(1991,2027):
        v=res[(k,y)]
        rows.append((k,y,None if v is None else float(pd.Series(v).sum()),0 if v is None else len(v)))
df=pd.DataFrame(rows,columns=["punto","anio","mm_15nov_13dic","ndias"]); df.to_csv("datos/raw/cpc_acum_15nov_13dic.csv",index=False)
print(df[df.ndias>0].groupby("punto").apply(lambda g: pd.Series({"2026":g[g.anio==2026].mm_15nov_13dic.iloc[0],"mediana":g[g.anio<2026].mm_15nov_13dic.median(),"max_prev":g[g.anio<2026].mm_15nov_13dic.max(),"anio_max":g.loc[g[g.anio<2026].mm_15nov_13dic.idxmax(),"anio"],"pctil":(g[g.anio<2026].mm_15nov_13dic<g[g.anio==2026].mm_15nov_13dic.iloc[0]).mean()*100,"n":(g.ndias>0).sum()})).round(0).to_string())
# diaria 2026
d={}
for k in pts:
    la,lo=pts[k]; r=requests.get("https://psl.noaa.gov/thredds/ncss/grid/Datasets/cpc_global_precip/precip.2026.nc",params=dict(var="precip",latitude=la,longitude=lo%360,time_start="2026-10-15T00:00:00Z",time_end="2026-12-15T00:00:00Z",accept="csv"),timeout=90)
    x=pd.read_csv(io.StringIO(r.text)); d[k]=pd.Series(x["precip[unit=\"mm\"]"].values,index=pd.to_datetime(x.time).dt.tz_localize(None).dt.normalize())
D=pd.DataFrame(d); D.to_csv("datos/raw/cpc_diaria_2026.csv"); print("ultimo dia CPC:",D.index.max().date()); print(D.tail(4).round(0).to_string())
