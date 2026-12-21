"""Mezcla los datos nuevos de la DMH (ultimas paginas) con las series guardadas."""
import re, time, requests, pandas as pd
U = "https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php"
R = re.compile(r"<td[^>]*><span>(\d\d-\d\d-\d{4})</span></td><td[^>]*><span>([\d.\-]+)\s*m?</span>")
H = {"User-Agent": "Mozilla/5.0"}
def recientes(code, paginas=3):
    print('  descargando', code, flush=True)
    d = {}
    for p in range(1, paginas + 1):
        for k in range(2):
            try:
                t = requests.get(U, params={"code": code, "page": p}, headers=H, timeout=(10, 20)).text
                for f, v in R.findall(t): d[pd.to_datetime(f, format="%d-%m-%Y")] = float(v)
                break
            except Exception: time.sleep(2)
        time.sleep(0.3)
    return pd.Series(d).sort_index()
# Concepcion
con = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m
nuevo = recientes("2000086134")
if len(nuevo) < 10: raise SystemExit("DMH no respondió: se conservan los datos anteriores")
open("datos/raw/dmh_ultima_fecha.txt", "w").write(str(nuevo.index.max().date()))
antes = con.index[-1]; con = con.reindex(con.index.union(nuevo.index)); con.loc[nuevo.index] = nuevo
con.rename("nivel_m").to_csv("datos/concepcion_diario.csv"); print("Concepcion:", antes.date(), "->", con.dropna().index[-1].date(), con.dropna().iloc[-3:].to_dict())
# estaciones
S = {"isla_margarita":"2000086009","fuerte_olimpo":"2000086010","bahia_negra":"2000086033","vallemi":"2000086088","concepcion":"2000086134","rosario":"2000086183","antequera":"2000086184","villeta":"2000086211","asuncion":"2000086218","ita_enramada":"2000086219","humaita":"2000086252","alberdi":"2000086254","pilar":"2000086255","paso_de_patria_parana":"2000086258","ayolas_parana":"2000086261","encarnacion_parana":"2000086297","ciudad_del_este_parana":"2000086248"}
est = pd.read_csv("datos/raw/dmh_estaciones.csv", index_col=0, parse_dates=True)
for k, c in S.items():
    nv = recientes(c, 2)
    if len(nv): est = est.reindex(est.index.union(nv.index)); est.loc[nv.index, k] = nv
est.to_csv("datos/raw/dmh_estaciones.csv")
print("Ultimo dato por estacion:", {k: str(est[k].dropna().index[-1].date()) for k in est.columns})
# aguas arriba (serie larga)
lar = pd.read_csv("datos/raw/dmh_aguas_arriba_largo.csv", index_col=0, parse_dates=True)
for k in ["vallemi", "fuerte_olimpo", "bahia_negra"]:
    nv = recientes(S[k], 2)
    lar = lar.reindex(lar.index.union(nv.index)); lar.loc[nv.index, k] = nv
lar.to_csv("datos/raw/dmh_aguas_arriba_largo.csv")
print("Aguas arriba ultimo dato:", {k: str(lar[k].dropna().index[-1].date()) for k in lar.columns})
