"""Mide cuanto influye el Parana (Paso de Patria, en la confluencia) sobre los niveles del rio Paraguay.
Usa 5 anios de niveles diarios de SIAGUAPY (MADES) y deja el resultado en datos/raw/parana_influencia.json:
 - correlacion de los cambios diarios de cada estacion con los de Paso de Patria (ultimos 40 dias)
 - para cada estacion, cuanto mejora el ajuste del nivel al agregar el Parana (modelo ajustado con datos hasta el 14-nov-2026,
   antes de la crecida) y cuanto aporta el Parana al cambio observado desde el 15-nov
 - si el Parana agrega informacion sobre Concepcion (ademas de Vallemi, su vecina aguas arriba)
Es una estimacion gruesa (regresion lineal sobre cambios semanales); no prueba causalidad."""
import json, pathlib
import numpy as np, pandas as pd, requests

H = {"User-Agent": "Mozilla/5.0"}
IDS = {8: "concepcion", 11: "villeta", 12: "asuncion", 16: "pilar", 14: "humaita", 15: "alberdi", 22: "paso_patria"}
EV0 = pd.Timestamp("2026-11-15")          # inicio de la crecida actual
CORTE = "2026-11-14"                      # los modelos se ajustan solo con datos anteriores
W = 7                                     # ventana de los cambios (dias)

def serie(i):
    for _ in range(3):
        try:
            s = requests.get(f"https://siaguapy.mades.gov.py/historico-datos/{i}/data", headers=H, timeout=60).json()["series_data"]
            return pd.Series([x[1] for x in s], index=pd.to_datetime([x[0] for x in s], unit="ms").normalize()).groupby(level=0).last().astype(float)
        except Exception:
            pass
    raise SystemExit(f"SIAGUAPY no respondio para la estacion {i}")

def sin_picos(s, umbral=1.0):
    """Descarta datos erroneos aislados: un dia que se aleja mas de 1 m de la mediana de los 3 dias vecinos a cada lado."""
    vec = pd.concat([s.shift(k) for k in (-3, -2, -1, 1, 2, 3)], axis=1).median(axis=1)
    return s.where(~((s - vec).abs() > umbral))

D = pd.DataFrame({n: sin_picos(serie(i)) for i, n in IDS.items()}).sort_index().interpolate(limit=5)
V = pd.read_csv("datos/raw/dmh_aguas_arriba_largo.csv", index_col=0, parse_dates=True).vallemi
D["vallemi"] = V.reindex(D.index).interpolate(limit=5)
fin = D.dropna(subset=["paso_patria", "concepcion", "humaita", "pilar", "alberdi"]).index.max()
d = D.diff(W)

def ols(X, y):
    A = np.c_[np.ones(len(X)), X]; b = np.linalg.lstsq(A, y, rcond=None)[0]; return b, A
def r2(y, p): return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())

out = dict(fecha=str(fin.date()), paso_patria=float(D.paso_patria[fin]), pp_cambio=float(D.paso_patria[fin] - D.paso_patria[EV0]))
# correlacion de cambios diarios (ultimos 40 dias)
dd = D.diff().loc[fin - pd.Timedelta(days=40):fin]
out["corr"] = {k: float(dd[k].corr(dd.paso_patria)) for k in ("humaita", "pilar", "alberdi", "villeta", "asuncion", "concepcion")}
# A) Concepcion: el Parana agrega algo a Vallemi?
L = max(range(0, 15), key=lambda L: d.concepcion.corr(d.vallemi.shift(L)))
X = pd.DataFrame({"y": d.concepcion, "v": d.vallemi.shift(L), "p": d.paso_patria}).dropna()[:CORTE]
b0, A0 = ols(X[["v"]].values, X.y.values); b1, A1 = ols(X[["v", "p"]].values, X.y.values)
out["concepcion"] = dict(r2_sin=r2(X.y.values, A0 @ b0), r2_con=r2(X.y.values, A1 @ b1), coef_pp=float(b1[2]), retardo=int(L))
# B) estaciones bajas
UP = {"asuncion": "concepcion", "villeta": "concepcion", "pilar": "villeta", "humaita": "villeta", "alberdi": "villeta"}
for k, u in UP.items():
    Lk = max(range(0, 15), key=lambda L: d[k].corr(d[u].shift(L)))
    X = pd.DataFrame({"y": d[k], "u": d[u].shift(Lk), "p": d.paso_patria}).dropna()[:CORTE]
    b0, A0 = ols(X[["u"]].values, X.y.values); b1, A1 = ols(X[["u", "p"]].values, X.y.values)
    out[k] = dict(r2_sin=r2(X.y.values, A0 @ b0), r2_con=r2(X.y.values, A1 @ b1), coef_pp=float(b1[2]), retardo=int(Lk),
                  aporte_pp=float(b1[2] * (D.paso_patria[fin] - D.paso_patria[EV0])), observado=float(D[k][fin] - D[k][EV0]))
pathlib.Path("datos/raw/parana_influencia.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
print("Parana: influencia calculada al", fin.date(), "| corr:", {k: round(v, 2) for k, v in out["corr"].items()})
print("aportes (m):", {k: round(out[k]["aporte_pp"], 2) for k in UP})
