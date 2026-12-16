import warnings;warnings.filterwarnings("ignore")
import pandas as pd,numpy as np
D="datos/raw/"
n=pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m.interpolate(limit=20)
# 1) estacionalidad
dec=n[(n.index.month==12)&(n.index.day==15)]; print("15-dic: maximo previo",dec.drop(dec.index[-1]).max(),dec.drop(dec.index[-1]).idxmax().year,"| 2026:",dec.iloc[-1])
mx=pd.Series(pd.DatetimeIndex(n.groupby(n.index.year).idxmax().dropna().values)); mon=pd.Series([d.month for d in mx if d.year<2026]); print("mes del maximo anual:",mon.value_counts().sort_index().to_dict())
print("maximos anuales que ocurrieron nov-ene:",[ (d.year,round(n[d],2)) for d in mx if d.month in (11,12,1) and d.year<2026])
# 2) analogos ampliados
r5=n.diff(5)/5; rows=[]
for y in sorted(set(n.index.year)-{2026}):
    s=n[str(y)]; m=s[(s>=7.2)&(s<=8.3)&(r5.reindex(s.index)>=0.06)]
    if len(m):
        d=m.index[0]; fut=n[d:d+pd.Timedelta(days=120)]; rows.append((y,d.date(),round(n[d],2),round(r5[d],3),round(fut.max()-n[d],2),(fut.idxmax()-d).days,round(fut.max(),2)))
print(pd.DataFrame(rows,columns=["anio","fecha","nivel","m_dia","subida_extra","dias_pico","pico"]).to_string())
print("tasa 5d hoy",round(r5.iloc[-1],3),"| ult 7 dias:",n.iloc[-8:].round(2).tolist())
# 3) curva nivel-caudal GloFAS vs DMH
G=pd.read_csv(D+"glofas_concepcion_hist.csv",index_col=0,parse_dates=True).caudal_m3s
j=pd.concat([G,n],axis=1,keys=["q","h"]).dropna(); j=j[j.index.year>=1990]
print("corr q-h",round(j.corr().iloc[0,1],3),"n",len(j))
for lag in (-5,0,3,5,7,10):
    jj=pd.concat([G.shift(lag),n],axis=1,keys=["q","h"]).dropna(); print("lag",lag,round(jj.corr().iloc[0,1],3))
z=np.polyfit(j.q,j.h,2); res=j.h-np.polyval(z,j.q); print("rmse m",round(res.std(),2),"nivel@q hoy",round(np.polyval(z,G.iloc[-1]),2),"real",n.iloc[-1])
P=pd.read_csv(D+"glofas_concepcion_prono.csv",index_col=0,parse_dates=True)
P["h_est"]=np.polyval(z,P.q); P["hmax_est"]=np.polyval(z,P.qmax)
print(P[P.index>="2026-12-14"].iloc[::6].round(2).to_string())
pk=P[P.index>="2026-12-15"].q.idxmax(); print("pico GloFAS q",pk.date(),round(P.q[pk]),"-> h_est",round(P.h_est[pk],2))
print("q max historico GloFAS",round(G.max()),G.idxmax().date(),"| q1992:",round(G["1992-05"].max()))
