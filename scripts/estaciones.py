import warnings;warnings.filterwarnings("ignore")
import pandas as pd,numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
df=pd.read_csv("datos/raw/dmh_estaciones.csv",index_col=0,parse_dates=True)
print(df.notna().sum().to_dict()); print(df.index.min().date(),df.index.max().date())
w=df["2026-10-15":]
print(w.iloc[::5].round(2).T.to_string())
# inicio de la subida: primer dia desde 1-nov con subida acumulada >=0.5 m sobre el minimo de oct-nov
print("\nInicio de subida (primer dia con +0.5 m sobre minimo 1-oct..10-nov) y subida total a hoy:")
rows=[]
for c in df.columns:
    s=df[c].dropna(); s=s["2026-10-01":]
    if len(s)<20: continue
    base=s["2026-10-01":"2026-11-10"].min(); after=s["2026-11-10":]
    d=after[after>=base+0.5]; rows.append((c,round(base,2),d.index[0].date() if len(d) else None,round(s.iloc[-1],2),round(s.iloc[-1]-base,2),s.index[-1].date()))
print(pd.DataFrame(rows,columns=["estacion","base","inicio+0.5m","hoy","subida_m","ult_dato"]).sort_values("inicio+0.5m").to_string())
fig,ax=plt.subplots(1,2,figsize=(14,5))
for c in [c for c in df.columns if "parana" not in c]: (w[c]-w[c].loc["2026-11-01":"2026-11-10"].mean()).plot(ax=ax[0],label=c)
ax[0].legend(fontsize=7);ax[0].set_title("Rio Paraguay: cambio de nivel respecto a 1-10 nov (m)");ax[0].grid(alpha=.3)
for c in [c for c in df.columns if "parana" in c]: (w[c]-w[c].loc["2026-11-01":"2026-11-10"].mean()).plot(ax=ax[1],label=c)
ax[1].legend();ax[1].set_title("Rio Parana: cambio de nivel (m)");ax[1].grid(alpha=.3); fig.savefig("out/estaciones.png",dpi=100,bbox_inches="tight")
