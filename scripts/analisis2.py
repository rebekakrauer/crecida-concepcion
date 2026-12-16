import pandas as pd,numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from scipy import stats
D="datos/raw/"
n=pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m.interpolate(limit=20)
ann=n.groupby(n.index.year).max(); ann=ann[(n.groupby(n.index.year).count()>300)]
hist=ann.drop(2026,errors="ignore")
c,l,s=stats.genextreme.fit(hist.values)
print("GEV sin 2026: ",{lv:round(1/stats.genextreme.sf(lv,c,l,s)) for lv in (7.87,8.2,8.66)})
print("rank 7.87 entre",len(hist),"anios: superados por",(hist>7.87).sum(),"| 2019 pico:",n["2018-10":"2019-12"].idxmax().date(),n["2018-10":"2019-12"].max())
# Ladario -> Concepcion
L=pd.read_csv(D+"ana_ladario.csv",index_col=0,parse_dates=True).nivel_cm/100
j=pd.concat([L,n],axis=1,keys=["lad","con"]).dropna()
print("corr niveles",round(j.corr().iloc[0,1],2))
dl=L.diff(7); dc=n.diff(7)
for lag in (0,10,20,30,40,60,80):
    x=pd.concat([dl.shift(lag),dc],axis=1).dropna(); print("lag",lag,"corr cambios7d",round(x.corr().iloc[0,1],2))
# ratio Ladario/Concepcion hist
print("Ladario hoy",L.iloc[-1],"; anios con Concepcion>=7.0 y Ladario en ese momento:")
print(j[j.con>=7.0].groupby(j[j.con>=7.0].index.year).agg(lad=("lad","max"),con=("con","max")))
# analogos: fechas pasadas con nivel 7.5-8.2 y subiendo >=0.1 m/dia(prom 5d) -> pico posterior en 60 dias
r5=n.diff(5)/5; res=[]
for y in sorted(set(n.index.year)-{2026}):
    s=n[str(y)]; m=s[(s>=7.5)&(s<=8.2)&(r5.reindex(s.index)>=0.08)]
    if len(m): d=m.index[0]; fut=n[d:d+pd.Timedelta(days=90)]; res.append((y,d.date(),n[d],round(fut.max()-n[d],2),fut.idxmax().date(),(fut.idxmax()-d).days))
an=pd.DataFrame(res,columns=["anio","fecha","nivel","subida_extra_m","fecha_pico","dias_a_pico"]); print(an.to_string())
print("subida extra mediana/min/max",an.subida_extra_m.median(),an.subida_extra_m.min(),an.subida_extra_m.max(),"dias a pico mediana",an.dias_a_pico.median())
# lluvia
R=pd.read_csv(D+"lluvia_era5.csv",index_col=0,parse_dates=True)
r30=R.rolling(30).sum()
for c_ in R.columns:
    s=r30[c_]; d=s["2026-12-13"]; ref=s[s.index.month==12].dropna(); print(c_,"30d",round(d),"mm  pct historico",round((ref<d).mean()*100))
# ONI vs maximo anual
t=[l.split() for l in open(D+"oni.txt").read().splitlines()[1:]]
oni=pd.DataFrame(t,columns=["seas","yr","tot","anom"]); oni["yr"]=oni.yr.astype(int); oni["anom"]=oni.anom.astype(float)
son=oni[oni.seas=="SON"].set_index("yr").anom
x=pd.concat([son,hist],axis=1,keys=["oni","max"]).dropna(); x=x[x.index>=1950]
# max del anio siguiente al evento (pico ene-jul del anio+1)
nxt=hist.shift(-1); x2=pd.concat([son,nxt],axis=1,keys=["oni","max_sig"]).dropna()
print("corr ONI(SON) vs max anual siguiente",round(x2.corr().iloc[0,1],2),"n",len(x2)); 
print(x2[x2.oni>1.5])
