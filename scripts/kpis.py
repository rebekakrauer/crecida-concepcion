"""Cifras clave del informe, calculadas desde los datos (se actualizan al reconstruir)."""
import datetime as dt
import pandas as pd, numpy as np

def fmt(x, d=2): return f"{x:.{d}f}".replace(".", ",")
ORD = {1: "1er", 2: "2do", 3: "3er", 4: "4to", 5: "5to", 6: "6to", 7: "7mo", 8: "8vo", 9: "9no", 10: "10mo"}
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

def kpis():
    n = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m.dropna()
    last = n.index[-1]; hoy = n.iloc[-1]; ayer = n.iloc[-2]
    delta = round((hoy - ayer) * 100)
    es_hoy = last.date() == dt.date.today()
    import json, os
    FUENTE = "DMH"
    try:
        if os.path.exists("datos/fuente_ultimo.json"): FUENTE = json.load(open("datos/fuente_ultimo.json"))["concepcion"]
    except Exception: pass
    etiqueta_nivel = ("nivel hoy" if es_hoy else f"nivel al {last.day}-{MES[last.month-1]}") + f" en Concepción ({FUENTE}), {'+' if delta>=0 else '−'}{abs(delta)} cm en el día"
    # ranking del maximo anual (anio en curso vs. anios anteriores)
    mx = n.groupby(n.index.year).max(); y = last.year
    rank = int((mx.drop(y) > mx[y]).sum()) + 1
    # subida en 30 dias vs record previo
    d30 = n.diff(30); cur = float(d30.iloc[-1]); prev = float(d30[d30.index.year < y].max())
    rapida = cur > prev
    # lluvia acumulada desde el 15-nov hasta el ultimo dia de CPC, frente al promedio 1991-2025 (8 puntos)
    c = pd.read_csv("datos/raw/cpc_acum.csv"); c = c[c.ndias > 0]
    act = c[c.anio == c.anio.max()].set_index("punto").mm
    prom = c[c.anio < c.anio.max()].groupby("punto").mm.mean()
    ratio = float(act.sum() / prom.reindex(act.index).sum())
    return dict(nivel=fmt(hoy) + " m", nivel_txt=etiqueta_nivel, rank=f"{ORD.get(rank, str(rank)+'.º')} lugar",
                sube=("+" if cur >= 0 else "−") + fmt(abs(cur), 1) + " m", sube_txt="en 30 días: la subida más rápida del registro" if rapida else f"en 30 días (el récord previo fue {fmt(prev,1)} m)",
                lluvia=fmt(ratio, 1) + " veces", ratio=ratio)

if __name__ == "__main__":
    print(kpis())
