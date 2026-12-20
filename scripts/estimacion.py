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


# ---------------------------------------------------------------------------------------------------
# Modelo largo: solo el nivel de Concepcion (serie diaria desde 1909). Estima el nivel a 7 dias y el pico (maximo de los
# proximos 21 dias). Los rangos salen de los errores de validacion (dejando cada anio fuera) en situaciones parecidas a hoy.
# ---------------------------------------------------------------------------------------------------
COLS_L = ["c", "dc3", "dc7", "dc14"]

def _ridge(A, y, lam=10.0):
    mu = A.mean(0); sd = A.std(0) + 1e-9
    Z = np.c_[np.ones(len(A)), (A - mu) / sd]; P = np.eye(Z.shape[1]) * lam; P[0, 0] = 0
    b = np.linalg.solve(Z.T @ Z + P, Z.T @ y)
    return lambda B: np.c_[np.ones(len(B)), (B - mu) / sd] @ b

def _loyo(D, cols):
    out = []
    for yr in sorted(set(D.index.year)):
        tr, te = D[D.index.year != yr], D[D.index.year == yr]
        if len(te) == 0 or len(tr) < 30: continue
        f = _ridge(tr[cols].values, tr.y.values)
        out.append(pd.Series(te.y.values - f(te[cols].values), index=te.index))
    return pd.concat(out)

def estimar_largo(ventana=21, sit_nivel=6.5, sit_subida=0.5):
    con0 = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m
    ultimo = con0.dropna().index[-1]
    c = con0.asfreq("D").interpolate(limit=10)
    X = pd.DataFrame({"c": c, "dc3": c.diff(3), "dc7": c.diff(7), "dc14": c.diff(14)})
    M = pd.concat([c.shift(-i) for i in range(0, ventana + 1)], axis=1)
    completo = M.notna().all(axis=1)
    objetivos = {"h7": c.shift(-7) - c, "h14": c.shift(-14) - c, "pico": (M.max(axis=1) - c).where(completo)}
    dias_pico = pd.Series(np.nanargmax(np.where(M.isna(), -99, M.values), axis=1), index=c.index).where(completo)
    cur = float(c[ultimo]); xhoy = X.loc[[ultimo], COLS_L].values
    cand = [x for x in (8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0) if x > cur]
    thr = sorted(set(cand[:2] + ([8.66] if cur < 8.66 else cand[2:3])))
    out = dict(fecha=ultimo, nivel=cur, umbrales=thr, h={})
    for nm, y in objetivos.items():
        D = pd.concat([X, y.rename("y")], axis=1).dropna(); D = D[(D.c > 5.0) & (D.dc3 > 0.0)]
        D = D[D.index <= ultimo]
        sit = ((D.c > sit_nivel) & (D.dc7 > sit_subida))
        e = _loyo(D, COLS_L); es = e[sit.reindex(e.index).fillna(False)]
        f = _ridge(D[COLS_L].values, D.y.values)
        pred = cur + float(f(xhoy)[0]); lo, hi = np.percentile(es, [10, 90])
        h = dict(nivel=pred, p10=pred + float(lo), p90=pred + float(hi),
                 prob={t: float((pred + es > t).mean() * 100) for t in thr},
                 rmse=float(np.sqrt((e ** 2).mean())), base=float(np.sqrt((D.y ** 2).mean())),
                 rmse_sit=float(np.sqrt((es ** 2).mean())), base_sit=float(np.sqrt((D.y[sit] ** 2).mean())),
                 n_dias=len(D), n_sit=int(sit.sum()), anios_sit=sorted(set(D[sit].index.year)),
                 c_max=float(D.c.max()), anios=sorted(set(D.index.year)))
        if nm == "pico":                      # el pico nunca es menor que el nivel de hoy
            h["p10"] = max(h["p10"], cur); h["nivel"] = max(h["nivel"], cur)
            dd = dias_pico[D[sit].index].dropna()
            h["dias"] = dict(q25=float(dd.quantile(.25)), med=float(dd.median()), q75=float(dd.quantile(.75)))
        out["h"][nm] = h
    # retropronostico: que tanto se habria equivocado el metodo, entrenado sin el anio en curso, en los ultimos dias
    D = pd.concat([X, objetivos["h7"].rename("y")], axis=1).dropna(); D = D[(D.c > 5.0) & (D.dc3 > 0.0) & (D.index.year < ultimo.year)]
    f = _ridge(D[COLS_L].values, D.y.values)
    dif = []
    for d in pd.date_range(ultimo - pd.Timedelta(days=13), ultimo - pd.Timedelta(days=7)):
        if d + pd.Timedelta(days=7) <= ultimo and X.loc[d, COLS_L].notna().all():
            dif.append(float(c[d + pd.Timedelta(days=7)] - (c[d] + f(X.loc[[d], COLS_L].values)[0])))
    out["sesgo7"] = dict(media=float(np.mean(dif)) if dif else None, n=len(dif))
    return out

if __name__ == "__main__":
    import pprint; pprint.pprint(estimar_largo())
