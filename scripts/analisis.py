import pandas as pd,numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from scipy import stats
D="datos/raw/"
n=pd.read_csv(D+"concepcion_nivel_dmh.csv"); n["fecha"]=pd.to_datetime(n.fecha,format="%d-%m-%Y"); n=n.drop_duplicates("fecha").set_index("fecha").nivel_m.sort_index()
print("DMH",n.index.min().date(),n.index.max().date(),len(n))
n=n.asfreq("D")
print("huecos",n.isna().sum())
ann=n.groupby(n.index.year).agg(["max","idxmax","count"]); ann=ann[ann["count"]>300]
print(ann.sort_values("max",ascending=False).head(10))
# ajuste Gumbel/GEV a maximos anuales
am=ann["max"].values; c,loc,sc=stats.genextreme.fit(am)
for lv in (7.87,8.0,8.3,8.66):
    p=stats.genextreme.sf(lv,c,loc,sc); print(f"nivel {lv}: prob anual {p:.3f}  T={1/p:.0f} anios")
# comparacion hidrogramas
fig,ax=plt.subplots(figsize=(11,5))
for y,col in [(1992,"#999"),(1983,"#bbb"),(2014,"#8ab"),(2019,"#e69"),(2026,"#c00")]:
    s=n[f"{y-1}-11-01":f"{y}-08-31"] if y!=2026 else n["2026-01-01":]
    if y==2026: x=(s.index-pd.Timestamp("2026-01-01")).days; ax.plot(x,s.values,col,lw=2.5,label="2026")
    else:
        x=(s.index-pd.Timestamp(f"{y}-01-01")).days; ax.plot(x,s.values,col,lw=1.2,label=str(y))
ax.set_xlabel("dias desde 1 ene"); ax.set_ylabel("nivel Concepcion (m)"); ax.legend(); ax.grid(alpha=.3); fig.savefig("out/hidrogramas.png",dpi=110)
n.to_csv("datos/concepcion_diario.csv")
