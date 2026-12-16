import warnings;warnings.filterwarnings("ignore")
import pandas as pd,numpy as np,requests,re,html
df=pd.read_csv("datos/raw/dmh_estaciones.csv",index_col=0,parse_dates=True).interpolate(limit=4)
# t50: dia en que se alcanzo la mitad de la subida entre 15-nov y 15-dic
print("Dia en que cada estacion completo 50% de su subida 15-nov -> 15-dic (orden aguas arriba->abajo)")
for c in ["bahia_negra","fuerte_olimpo","isla_margarita","vallemi","concepcion","rosario","antequera","villeta","asuncion","ita_enramada","humaita","alberdi","pilar"]:
    s=df[c]["2026-11-15":].dropna(); a=s.iloc[:3].mean(); b=s.iloc[-1]; d=s[s>=a+(b-a)/2]
    # primer dia con subida >=0.4 m/dia
    inc=s.diff(); big=inc[inc>=0.4]
    print(f"{c:14s} nivel15nov {a:5.2f} hoy {b:5.2f} (+{b-a:4.2f}) t50={d.index[0].date()} primer salto>=0.4m/dia={big.index[0].date() if len(big) else '-'}")
# records DMH (tabla de la portada)
t=open("datos/raw/dmh_conv.html",encoding="utf8",errors="ignore").read()
print("\nNivel de hoy vs record historico (segun tabla DMH):")
for m in re.finditer(r"<tr><td><span>([^<]+)</span></td><td[^>]*><span>([\d-]+)</span></td><td[^>]*><span>([\d.]+) m</span></td>.*?<span>[^<]*?([\d.\-]+)m --&gt; ([\d-]+) </span></td><td[^>]*><span>([\d.\-]+)m --&gt; ([\d-]+)",t,flags=re.S):
    n,f,l,_,_,mx,fm=m.groups(); print(f"{html.unescape(n):22s} {f} nivel {l:>5s}  record {mx} ({fm})")
# lluvia puntos adicionales
pts={"bahia_negra":(-20.23,-58.17),"fuerte_olimpo":(-21.04,-57.87),"vallemi":(-22.10,-57.95),"rio_apa_bella_vista":(-22.1,-56.52),"rio_aquidaban":(-23.0,-56.6),"rio_ypane":(-23.9,-56.5),"rio_negro_chaco":(-22.6,-58.7),"concepcion":(-23.4,-57.43)}
R={}
for k,(la,lo) in pts.items():
    r=requests.get("https://archive-api.open-meteo.com/v1/archive",params=dict(latitude=la,longitude=lo,start_date="2026-10-15",end_date="2026-12-13",daily="precipitation_sum",timezone="UTC"),timeout=120).json()["daily"]
    R[k]=pd.Series(r["precipitation_sum"],index=pd.to_datetime(r["time"]))
R=pd.DataFrame(R); R.to_csv("datos/raw/lluvia_puntos_2026.csv")
print("\nLluvia diaria (mm) 14-nov a 13-dic, dias con >20 mm en algun punto:"); print(R["2026-11-14":][R["2026-11-14":].max(axis=1)>20].round(0).to_string())
print("\nAcumulado 15-nov a 13-dic:",R["2026-11-15":].sum().round(0).to_dict())
