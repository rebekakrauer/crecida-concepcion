"""Pronostico de lluvia para la cuenca media del rio Paraguay (proximos 10 dias).
Fuente: modelos numericos ECMWF IFS, GFS e ICON, via Open-Meteo (no es un pronostico oficial de la DMH).
Compara el acumulado de los proximos 7 dias (promedio de 6 puntos de la cuenca media) con lo normal para esas fechas (ERA5, 1991-2025).
Salidas: datos/raw/pronostico_lluvia.json  y el historico (una sola vez) datos/raw/lluvia_era5_hist_6pts.csv"""
import datetime as dt, json, pathlib
import numpy as np, pandas as pd, requests

D = pathlib.Path("datos/raw")
PTS = {"rio_apa_bella_vista": (-22.1, -56.52), "rio_aquidaban": (-23.0, -56.6), "rio_ypane": (-23.9, -56.5),
       "rio_negro_chaco": (-22.6, -58.7), "vallemi": (-22.10, -57.95), "concepcion": (-23.4, -57.43)}   # los 6 puntos de la cuenca media
MODELOS = {"ecmwf_ifs025": "ECMWF", "gfs_seamless": "GFS", "icon_seamless": "ICON"}
HOY = dt.date.today()

def get(url, params):
    for _ in range(3):
        try:
            r = requests.get(url, params=params, timeout=120).json()
            if "daily" in r: return r["daily"]
        except Exception:
            pass
    raise SystemExit(f"Open-Meteo no respondio ({url})")

# ---- historico ERA5 1991-2025 de los 6 puntos (se baja una sola vez)
HIST = D / "lluvia_era5_hist_6pts.csv"
if not HIST.exists():
    cols = {}
    for k, (la, lo) in PTS.items():
        d = get("https://archive-api.open-meteo.com/v1/archive", dict(latitude=la, longitude=lo, start_date="1991-01-01", end_date="2025-12-31", daily="precipitation_sum", timezone="UTC"))
        cols[k] = pd.Series(d["precipitation_sum"], index=pd.to_datetime(d["time"]))
    pd.DataFrame(cols).to_csv(HIST)
H = pd.read_csv(HIST, index_col=0, parse_dates=True).mean(axis=1)           # promedio diario de los 6 puntos

# ---- pronostico: 3 modelos x 6 puntos, 10 dias desde hoy
dias = None; por_modelo = {}; por_punto = {}
for k, (la, lo) in PTS.items():
    d = get("https://api.open-meteo.com/v1/forecast", dict(latitude=la, longitude=lo, daily="precipitation_sum", models=",".join(MODELOS), forecast_days=10, timezone="America/Asuncion"))
    idx = pd.to_datetime(d["time"]); dias = idx
    for m in MODELOS:
        por_punto.setdefault(m, {})[k] = pd.Series(d[f"precipitation_sum_{m}"], index=idx, dtype=float)
M = {m: pd.DataFrame(v).mean(axis=1, skipna=False) for m, v in por_punto.items()}      # promedio de los 6 puntos, por modelo (NaN si el modelo no llega)
M = pd.DataFrame(M)
ens = M.mean(axis=1); lo_, hi_ = M.min(axis=1), M.max(axis=1)

# ---- acumulado de 7 dias (de hoy a hoy+6) frente a lo normal
f7 = [i for i in M.index if HOY <= i.date() <= HOY + dt.timedelta(days=6)]
tot_modelo = {MODELOS[m]: (float(M.loc[f7, m].sum()) if M.loc[f7, m].notna().all() else None) for m in MODELOS}
vals = [v for v in tot_modelo.values() if v is not None]
sumas = []
for y in range(1991, 2026):
    ini = pd.Timestamp(HOY.replace(year=y)); sumas.append(float(H[ini:ini + pd.Timedelta(days=6)].sum()))
sumas = np.array(sumas)
R = pd.read_csv(D / "lluvia_puntos_2026.csv", index_col=0, parse_dates=True)[list(PTS)].mean(axis=1).dropna()
prev7 = float(R.iloc[-7:].sum()) if len(R) >= 7 else None
mx = R.idxmax()
out = dict(
    fecha=str(HOY), ventana=[str((HOY).isoformat()), str((HOY + dt.timedelta(days=6)).isoformat())],
    dias=[{"fecha": str(i.date()), "ens": None if np.isnan(ens[i]) else float(ens[i]), "min": None if np.isnan(lo_[i]) else float(lo_[i]), "max": None if np.isnan(hi_[i]) else float(hi_[i]),
           "modelos": {MODELOS[m]: (None if np.isnan(M.loc[i, m]) else float(M.loc[i, m])) for m in MODELOS}} for i in M.index],
    total7=dict(por_modelo=tot_modelo, minimo=min(vals), maximo=max(vals), medio=float(np.mean(vals))),
    normal7=dict(media=float(sumas.mean()), p90=float(np.percentile(sumas, 90)), maximo=float(sumas.max()), anios=len(sumas)),
    previos7=prev7, dia_max_obs=dict(fecha=str(mx.date()), mm=float(R.max())), ultimo_obs=str(R.index.max().date()))
pathlib.Path(D / "pronostico_lluvia.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
print("Pronostico de lluvia: 7 dias", {k: (None if v is None else round(v, 1)) for k, v in tot_modelo.items()}, "| normal", round(sumas.mean(), 1), "| 7 dias previos", None if prev7 is None else round(prev7, 1))
