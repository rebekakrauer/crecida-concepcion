"""Actualiza los datos de lluvia hasta el ultimo dia disponible.
 - NOAA CPC (pluviometros, malla 0,5 grados): acumulado desde el 15-nov hasta el ultimo dia que publica CPC, comparado con 1991-2025.
 - ERA5 / Open-Meteo: lluvia diaria de los 8 puntos hasta ayer (alimenta el grafico de lluvia vs. nivel).
Salidas: datos/raw/cpc_acum.csv, datos/raw/cpc_ventana.json, datos/raw/cpc_diaria_2026.csv, datos/raw/lluvia_puntos_2026.csv
El historico diario 1991-2025 (15-nov a 31-dic) se guarda una sola vez en datos/raw/cpc_hist_nov_dic.csv."""
import warnings; warnings.filterwarnings("ignore")
import io, json, pathlib, datetime as dt, concurrent.futures as cf
import requests, pandas as pd

D = pathlib.Path("datos/raw")
PTS = {"bahia_negra": (-20.23, -58.17), "fuerte_olimpo": (-21.04, -57.87), "vallemi": (-22.10, -57.95), "rio_apa_bella_vista": (-22.1, -56.52),
       "rio_aquidaban": (-23.0, -56.6), "rio_ypane": (-23.9, -56.5), "rio_negro_chaco": (-22.6, -58.7), "concepcion": (-23.4, -57.43)}
ANIO = dt.date.today().year
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

def cpc(k, y, ini, fin):
    """Serie diaria de CPC (mm) de un punto entre dos fechas ISO. Reintenta 3 veces; si no hay datos devuelve None."""
    la, lo = PTS[k]
    u = f"https://psl.noaa.gov/thredds/ncss/grid/Datasets/cpc_global_precip/precip.{y}.nc"
    for _ in range(3):
        try:
            r = requests.get(u, params=dict(var="precip", latitude=la, longitude=lo % 360, time_start=f"{ini}T00:00:00Z", time_end=f"{fin}T00:00:00Z", accept="csv"), timeout=90)
            if r.status_code == 200:
                d = pd.read_csv(io.StringIO(r.text))
                s = pd.Series(d['precip[unit="mm"]'].astype(float).values, index=pd.to_datetime(d.time).dt.tz_localize(None).dt.normalize())
                return s.dropna()
        except Exception:
            pass
    return None

# ---------- 1) historico diario 1991-(ANIO-1), 15-nov a 31-dic (se baja una sola vez)
HIST = D / "cpc_hist_nov_dic.csv"
if not HIST.exists():
    print("Bajando el historico de CPC 1991-%d (solo la primera vez)..." % (ANIO - 1), flush=True)
    jobs = [(k, y) for k in PTS for y in range(1991, ANIO)]
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda a: (a[0], a[1], cpc(a[0], a[1], f"{a[1]}-11-15", f"{a[1]}-12-31")), jobs))
    faltan = [(k, y) for k, y, s in res if s is None or len(s) < 40]
    if faltan: raise SystemExit(f"CPC no respondio para {len(faltan)} series del historico: {faltan[:3]}")
    pd.concat([pd.DataFrame({"punto": k, "fecha": s.index, "mm": s.values}) for k, y, s in res]).to_csv(HIST, index=False)
H = pd.read_csv(HIST, parse_dates=["fecha"])

# ---------- 2) 2026 diario y ventana comun de acumulado
d26 = {}
for k in PTS:
    s = cpc(k, ANIO, f"{ANIO}-10-15", f"{ANIO}-12-31")
    if s is None or s.empty: raise SystemExit(f"CPC no respondio para {k} en {ANIO}")
    d26[k] = s
D26 = pd.DataFrame(d26)
D26.to_csv(D / "cpc_diaria_2026.csv")
fin = D26["%d-11-15" % ANIO:].dropna(how="any").index.max()          # ultimo dia con dato en los 8 puntos
print("ultimo dia CPC:", fin.date(), flush=True)

rows = []
for k in PTS:
    s = D26[k]["%d-11-15" % ANIO:fin].dropna()
    rows.append((k, ANIO, float(s.sum()), len(s)))
    h = H[H.punto == k]
    for y in range(1991, ANIO):
        x = h[(h.fecha >= f"{y}-11-15") & (h.fecha <= f"{y}-{fin.month:02d}-{fin.day:02d}")]
        rows.append((k, y, float(x.mm.sum()) if len(x) else None, len(x)))
pd.DataFrame(rows, columns=["punto", "anio", "mm", "ndias"]).to_csv(D / "cpc_acum.csv", index=False)
json.dump(dict(fin=str(fin.date()), texto=f"15-nov al {fin.day}-{MES[fin.month-1]}", fin_corto=f"{fin.day}-{MES[fin.month-1]}"),
          open(D / "cpc_ventana.json", "w", encoding="utf8"), ensure_ascii=False)

# ---------- 3) ERA5 / Open-Meteo diario hasta ayer (los dos o tres ultimos dias son preliminares)
ayer = (dt.datetime.utcnow() - dt.timedelta(days=1)).date().isoformat()
R = {}
for k, (la, lo) in PTS.items():
    for _ in range(3):
        try:
            r = requests.get("https://archive-api.open-meteo.com/v1/archive", params=dict(latitude=la, longitude=lo, start_date=f"{ANIO}-10-15", end_date=ayer, daily="precipitation_sum", timezone="UTC"), timeout=120).json()["daily"]
            R[k] = pd.Series(r["precipitation_sum"], index=pd.to_datetime(r["time"])); break
        except Exception:
            pass
    else:
        raise SystemExit(f"Open-Meteo no respondio para {k}")
R = pd.DataFrame(R).dropna(how="all"); R.to_csv(D / "lluvia_puntos_2026.csv")
print("ERA5/Open-Meteo hasta:", R.index.max().date(), flush=True)
