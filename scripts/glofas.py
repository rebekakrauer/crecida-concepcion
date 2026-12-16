import requests,json,itertools
# buscar la celda GloFAS del cauce principal cerca de Concepcion (-23.40,-57.43)
best=None
for dlat,dlon in itertools.product([-.15,-.1,-.05,0,.05,.1,.15],repeat=2):
    la,lo=-23.40+dlat,-57.43+dlon
    r=requests.get("https://flood-api.open-meteo.com/v1/flood",params=dict(latitude=la,longitude=lo,daily="river_discharge",past_days=3,forecast_days=1),timeout=30).json()
    v=[x for x in r["daily"]["river_discharge"] if x is not None]
    if v and (best is None or max(v)>best[0]): best=(max(v),r["latitude"],r["longitude"])
print("mejor celda",best)
la,lo=best[1],best[2]
r=requests.get("https://flood-api.open-meteo.com/v1/flood",params=dict(latitude=la,longitude=lo,daily="river_discharge,river_discharge_mean,river_discharge_max",start_date="1984-01-01",end_date="2026-12-15",timeout=120),timeout=120).json()
import csv
d=r["daily"]
with open("datos/raw/glofas_concepcion_hist.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fecha","caudal_m3s"]); w.writerows(zip(d["time"],d["river_discharge"]))
print(len(d["time"]),d["time"][-1],d["river_discharge"][-5:])
f=requests.get("https://flood-api.open-meteo.com/v1/flood",params=dict(latitude=la,longitude=lo,daily="river_discharge,river_discharge_max",forecast_days=92,past_days=30),timeout=60).json()["daily"]
with open("datos/raw/glofas_concepcion_prono.csv","w",newline="") as g:
    w=csv.writer(g); w.writerow(["fecha","q","qmax"]); w.writerows(zip(f["time"],f["river_discharge"],f["river_discharge_max"]))
print(f["time"][-1],f["river_discharge"][::10])
