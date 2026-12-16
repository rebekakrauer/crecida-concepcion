import requests,csv
pts={"caceres_alto_paraguay":(-16.07,-57.68),"corumba_pantanal":(-19.0,-57.65),"bahia_negra_chaco":(-20.23,-58.17),"concepcion_local":(-23.40,-57.43)}
rows={}
for n,(la,lo) in pts.items():
    r=requests.get("https://archive-api.open-meteo.com/v1/archive",params=dict(latitude=la,longitude=lo,start_date="1984-01-01",end_date="2026-12-13",daily="precipitation_sum",timezone="UTC"),timeout=180).json()
    d=r["daily"]; rows[n]=dict(zip(d["time"],d["precipitation_sum"])); print(n,len(d["time"]),sum(x or 0 for x in d["precipitation_sum"][-30:]))
dates=sorted(rows["concepcion_local"])
with open("datos/raw/lluvia_era5.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fecha"]+list(pts))
    for d in dates: w.writerow([d]+[rows[n].get(d) for n in pts])
