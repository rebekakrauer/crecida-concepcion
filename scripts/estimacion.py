"""Estimacion estadistica del nivel de Concepcion a 7 y 14 dias (regresion lineal, validada dejando un anio fuera)."""
import math
import numpy as np, pandas as pd

COLS = ["c", "dc3", "v", "dv3", "f", "df3"]

def estimar(desde=2005, horizontes=(7, 14)):
    up = pd.read_csv("datos/raw/dmh_aguas_arriba_largo.csv", index_col=0, parse_dates=True)
    con0 = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m
    ultimo = min(con0.dropna().index[-1], up.vallemi.dropna().index[-1], up.fuerte_olimpo.dropna().index[-1])
    con = con0.interpolate(limit=20)
    df = up.join(con.rename("concepcion"), how="outer").sort_index().asfreq("D").interpolate(limit=5)
    X = pd.DataFrame({"c": df.concepcion, "dc3": df.concepcion.diff(3), "v": df.vallemi, "dv3": df.vallemi.diff(3), "f": df.fuerte_olimpo, "df3": df.fuerte_olimpo.diff(3), "b": df.bahia_negra, "db3": df.bahia_negra.diff(3)})  # b/db3 no entran al modelo, pero acotan los dias usados (igual que el analisis original)
    cur = float(df.concepcion[ultimo])
    # umbrales a mostrar: los dos siguientes multiplos de 0,5 m sobre el nivel actual, mas el record (8,66 m) si aun no se supero
    cand = [x for x in (8.0, 8.5, 9.0, 9.5, 10.0, 10.5) if x > cur]
    thr = sorted(set(cand[:2] + ([8.66] if cur < 8.66 else cand[2:3])))
    out = dict(fecha=ultimo, nivel=cur, umbrales=thr, h={}, vallemi=float(df.vallemi[ultimo]))
    for k in horizontes:
        y = df.concepcion.shift(-k) - df.concepcion
        d = pd.concat([X, y.rename("y")], axis=1).dropna()
        d = d[d.index.year >= desde]; d = d[(d.c > 5.0) & (d.dc3 > 0.0)]
        A = np.c_[np.ones(len(d)), d[COLS].values]; beta = np.linalg.lstsq(A, d.y.values, rcond=None)[0]
        err = []
        for yr in sorted(set(d.index.year)):
            tr = d[d.index.year != yr]; te = d[d.index.year == yr]
            if len(te) == 0 or len(tr) < 30: continue
            b = np.linalg.lstsq(np.c_[np.ones(len(tr)), tr[COLS].values], tr.y.values, rcond=None)[0]
            err += list(te.y.values - np.c_[np.ones(len(te)), te[COLS].values] @ b)
        err = np.array(err)
        pred = cur + float(np.r_[1, X.loc[ultimo, COLS].values] @ beta)
        out["h"][k] = dict(nivel=pred, p10=pred + float(np.percentile(err, 10)), p90=pred + float(np.percentile(err, 90)),
                           prob={t: float((pred + err > t).mean() * 100) for t in thr},
                           rmse=float(np.sqrt(np.mean(err ** 2))), base=float(np.sqrt(np.mean(d.y.values ** 2))))
        out["h"][k].update(n_dias=len(d), anios=sorted(set(d.index.year)), v_max=float(d.v.max()))
    return out

if __name__ == "__main__":
    import pprint; pprint.pprint(estimar())
