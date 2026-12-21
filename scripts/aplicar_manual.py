"""Rellena con datos del boletin de la Prefectura Naval (datos/manual_prefectura.csv) solo los dias
que la DMH todavia no publico. Si la DMH ya tiene el dia, se conserva el valor de la DMH."""
import pandas as pd
m = pd.read_csv("datos/manual_prefectura.csv", parse_dates=["fecha"])
est = pd.read_csv("datos/raw/dmh_estaciones.csv", index_col=0, parse_dates=True)
lar = pd.read_csv("datos/raw/dmh_aguas_arriba_largo.csv", index_col=0, parse_dates=True)
con = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m
n = 0; llenados = set()
for _, r in m.iterrows():
    f, k, v = r.fecha, r.estacion, float(r.nivel_m)
    if k in est.columns and (f not in est.index or pd.isna(est.at[f, k])):
        est = est.reindex(est.index.union([f])); est.at[f, k] = v; n += 1
    if k in lar.columns and (f not in lar.index or pd.isna(lar.at[f, k])):
        lar = lar.reindex(lar.index.union([f])); lar.at[f, k] = v
    if k == "concepcion" and (f not in con.index or pd.isna(con.get(f))):
        con = con.reindex(con.index.union([f])); con.loc[f] = v; llenados.add(f)
est.sort_index().to_csv("datos/raw/dmh_estaciones.csv"); lar.sort_index().to_csv("datos/raw/dmh_aguas_arriba_largo.csv")
con.rename("nivel_m").to_csv("datos/concepcion_diario.csv")
print("Datos manuales aplicados:", n, "| Concepcion:", con.dropna().index[-1].date(), con.dropna().iloc[-1])
# fuente del ultimo dato de Concepcion (para el rotulo del informe): Prefectura si el valor coincide con el manual
import json, os
ult = con.dropna().index[-1]
mc = m[(m.estacion == "concepcion") & (m.fecha == ult)]
try: dmh_ult = pd.Timestamp(open("datos/raw/dmh_ultima_fecha.txt").read().strip())
except Exception: dmh_ult = pd.Timestamp("1900-01-01")
if len(mc) and ult > dmh_ult and abs(float(con[ult]) - float(mc.nivel_m.iloc[0])) < 1e-9:
    json.dump({"concepcion": "Prefectura Naval", "fecha": str(ult.date())}, open("datos/fuente_ultimo.json", "w"))
elif os.path.exists("datos/fuente_ultimo.json"): os.remove("datos/fuente_ultimo.json")
