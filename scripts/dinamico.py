"""Textos y tablas del informe que dependen de los datos (se recalculan en cada actualizacion)."""
import json, re, datetime as dt
import numpy as np, pandas as pd
from estimacion import estimar

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
AB = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
def f2(x, d=2): return f"{x:.{d}f}".replace(".", ",")
def fcorta(ts): ts = pd.Timestamp(ts); return f"{ts.day}-{AB[ts.month-1]}"
def flarga(ts): ts = pd.Timestamp(ts); return f"{ts.day} de {MESES[ts.month-1]} de {ts.year}"
def lista(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]
def rangos(anios):
    out, i = [], 0
    while i < len(anios):
        j = i
        while j + 1 < len(anios) and anios[j + 1] == anios[j] + 1: j += 1
        out.append(str(anios[i]) if j == i else (f"{anios[i]}, {anios[j]}" if j == i + 1 else f"{anios[i]}–{anios[j]}")); i = j + 1
    return out

def fecha_pronostico_dmh():
    """Fecha del boletin de caudales de la DMH (None si no se puede leer)."""
    try:
        import requests
        from io import BytesIO
        from pypdf import PdfReader
        p = requests.get("https://www.meteorologia.gov.py/wp-content/uploads/2025/12/MGB_Paraguay-1.pdf", headers={"User-Agent": "Mozilla/5.0"}, timeout=90).content
        m = re.search(r"\d{1,2} de \w+ de 20\d\d", PdfReader(BytesIO(p)).pages[0].extract_text())
        return m.group(0) if m else None
    except Exception:
        return None

def calc():
    n = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m.dropna()
    last = n.index[-1]; cur = float(n.iloc[-1]); y = last.year
    mx = n.groupby(n.index.year).max(); cnt = n.groupby(n.index.year).count()
    completos = mx[(cnt >= 300) & (mx.index < y)]
    n_anios = len(completos)
    D = dict(fecha_corta=f"{last.day}-{AB[last.month-1]}-{last.year}", fecha_larga=flarga(last), nivel=f2(cur))
    # umbrales cruzados en la crecida actual (ultimos 60 dias)
    rec = n[last - pd.Timedelta(days=60):]; cruces = []
    for t, nom in ((6, "Alerta"), (7, "Crítico"), (8, "Desastre")):
        x = rec[rec >= t]
        if len(x): cruces.append((t, nom, x.index[0]))
    if cruces:
        partes = [f"{'el umbral ' if i == 0 else 'el '}{nom if i == 0 else 'de ' + nom if nom == 'Desastre' else nom} ({t} m) el {fcorta(d)}" for i, (t, nom, d) in enumerate(cruces)]
        D["umbrales_cruzados"] = "El río pasó " + lista(partes).replace("el el", "el") + ", según el sistema oficial SIAGUAPY."
        D["cruces_cortos"] = lista([f"el de {nom} el {fcorta(d)}" if i == 0 else f"el {nom if nom != 'Desastre' else 'de Desastre'} el {fcorta(d)}" for i, (t, nom, d) in enumerate(cruces)])
    else:
        D["umbrales_cruzados"] = "El río todavía no pasó el umbral de Alerta (6 m), según el sistema oficial SIAGUAPY."; D["cruces_cortos"] = "ninguno todavía"
    # ranking del maximo anual
    rank = int((completos > cur).sum()) + 1
    d3 = float(n.iloc[-1] - n.iloc[-4]); tend = "todavía sube" if d3 > 0.02 else ("ya empezó a bajar" if d3 < -0.02 else "se mantiene")
    D["rank_txt"] = f"{rank}.º"; D["anio"] = str(y)
    D["pico_txt"] = "todavía no llegó a su pico" if d3 > 0.02 else ("puede que ya haya pasado su pico" if d3 < -0.02 else "su pico podría estar cerca")
    D["datos_b2"] = f"El nivel ({f2(cur)} m) ya es el {rank}.º máximo anual en {n_anios} años y {tend}. Además es <b>fuera de temporada</b>: ningún máximo anual de noviembre a enero había pasado de 7,0 m."
    # tabla de ranking
    top = pd.concat([completos, pd.Series({y: float(n[str(y)].max())})]).sort_values(ascending=False)
    fecha_max = {a: n[str(a)].idxmax() for a in top.index}
    filas = []
    for i, (a, v) in enumerate(top.head(6).items(), 1):
        en = a == y; b0, b1 = ("<b>", "</b>") if en else ("", "")
        filas.append(f"<tr><td>{b0}{i}{b1}</td><td>{b0}{a}{' (en curso)' if en else ''}{b1}</td><td class=\"n\">{b0}{f2(v)}{b1}</td><td>{b0}{fcorta(fecha_max[a])}{b1}</td></tr>")
    if y not in top.head(6).index:
        pos = list(top.index).index(y) + 1
        filas.append("<tr><td>…</td><td>…</td><td class=\"n\">…</td><td>…</td></tr>")
        filas.append(f"<tr><td><b>{pos}</b></td><td><b>{y} (en curso)</b></td><td class=\"n\"><b>{f2(cur)}</b></td><td><b>{fcorta(fecha_max[y])}</b></td></tr>")
    elif 2019 not in top.head(6).index:
        filas.append(f"<tr><td>…</td><td>2019</td><td class=\"n\">{f2(mx[2019])}</td><td>{fcorta(n['2019'].idxmax())}</td></tr>")
    D["tabla_ranking"] = '<table><tr><th>Puesto</th><th>Año</th><th class="n">Nivel más alto del año (m)</th><th>Fecha</th></tr>\n' + "\n".join(filas) + "</table>"
    # registros
    D["n_registros"] = f"{int(n.notna().sum()):,}".replace(",", "."); D["n_faltantes"] = str(int(n.index.size and (pd.date_range(n.index[0], n.index[-1]).size - len(n))))
    # umbrales: cuantos anios llegaron
    a6, a7, a8 = [int((completos >= t).sum()) for t in (6, 7, 8)]
    anios8 = sorted(completos[completos >= 8].index)
    sup = completos[completos > cur].sort_values(ascending=False); k = len(sup)
    # estado de las estaciones con umbral
    try:
        est = json.load(open("datos/estado_estaciones.json", encoding="utf8"))
        orden = ["Desastre", "Crítico", "Alerta", "Normal"]; g = {o: [e["n"] for e in est if e["st"] == o] for o in orden}
        estado = "; ".join(f"{lista(g[o])} en <b>{o}</b>" if o in ("Desastre", "Crítico") else f"{lista(g[o])} en {o}" for o in orden if g[o])
    except Exception:
        estado = ""
    D["parrafo_umbrales"] = (f"El sistema SIAGUAPY del Ministerio del Ambiente (MADES) define para esta estación tres umbrales: <b>Alerta 6 m, Crítico 7 m y Desastre 8 m</b>. "
        f"En {y} el río pasó {D['cruces_cortos']}. Antes de {y}, {a6} años habían llegado a 6 m, {a7} a 7 m y solo {a8} ({lista(anios8)}) a 8 m. "
        f"Estado oficial al {D['fecha_corta']}: {estado}.")
    if k == 0:
        D["parrafo_rara"] = f"En {n_anios} años completos ningún año superó los {f2(cur)} m de hoy: sería un récord."
    else:
        cada = int(round(n_anios / k / 5.0) * 5) or 5
        D["parrafo_rara"] = (f"En {n_anios} años completos, solo {k} {'vez' if k == 1 else 'veces'} el río superó los {f2(cur)} m de hoy ({lista(list(sup.index))}). Eso equivale a algo así como una vez cada {cada} años, "
                             f"o una probabilidad de ~{round(100 * k / n_anios)} % cada año. Es un orden de magnitud: no quiere decir que se repita justo cada {cada} años; puede haber dos seguidas o ninguna en {cada * 2} años.")
    # estimacion
    E = estimar(); h7, h14 = E["h"][7], E["h"][14]; thr = E["umbrales"]
    def tf(t): return f2(t, 2 if abs(t * 10 - round(t * 10)) > 1e-9 else 1)
    cab = "".join(f'<th class="n">{"Prob. de estar sobre " if i == 0 else "sobre "}{tf(t)} m{" (récord)" if abs(t - 8.66) < 1e-9 else ""}</th>' for i, t in enumerate(thr))
    def fila(k, hh):
        fe = E["fecha"] + pd.Timedelta(days=k)
        return f'<tr><td>{k} días ({fcorta(fe)})</td><td class="n">~{f2(hh["nivel"], 1)} m</td><td class="n">{f2(hh["p10"], 1)}–{f2(hh["p90"], 1)}</td>' + "".join(f'<td class="n">{round(hh["prob"][t])} %</td>' for t in thr) + "</tr>"
    D["tabla_est"] = f'<table><tr><th>Dentro de…</th><th class="n">Nivel estimado</th><th class="n">Rango p10–p90</th>{cab}</tr>\n{fila(7, h7)}\n{fila(14, h14)}\n</table>'
    rec_ = 8.66
    pr7, pr14 = round(h7["prob"].get(rec_, 0)), round(h14["prob"].get(rec_, 0))
    D["datos_est"] = (f"Estimación estadística: dentro de 7 días el nivel estaría cerca de {f2(h7['nivel'], 1)} m (rango {f2(h7['p10'], 1)}–{f2(h7['p90'], 1)}). "
                      f"Hay ~{pr7} % de probabilidad de que ese día supere el récord de 8,66 m, y ~{pr14} % dentro de 14 días. El resultado cambia según los años que se usen, así que no es una predicción.")
    an = [a for a in h7["anios"] if a != y]; con_actual = y in h7["anios"]
    D["est_datos"] = (f"{h7['n_dias']} días, de {len(h7['anios'])} años distintos ({lista(rangos(an))}{', además de ' + str(y) if con_actual else ''})")
    D["est_aplicar"] = D["fecha_corta"] if E["fecha"] == last else f"{fcorta(E['fecha'])}-{E['fecha'].year}"
    estado_cur = ("ya por encima del umbral de Desastre (8 m)" if cur >= 8 else "por encima del umbral Crítico (7 m)" if cur >= 7 else "por encima del umbral de Alerta (6 m)" if cur >= 6 else "por debajo del umbral de Alerta (6 m)")
    D["interp_hoy"] = f"Hoy el río está en {f2(cur)} m, {estado_cur}."
    D["n_anios_est"] = str(len(h7["anios"]))
    v = E["vallemi"]; vm = h7["v_max"]
    D["obs_vallemi"] = (f"Vallemí hoy ({f2(v)} m) supera el máximo de esos años ({f2(vm, 1)} m), así que el método extrapola" if v > vm else f"Vallemí hoy ({f2(v)} m) está dentro del rango de esos años (máximo {f2(vm, 1)} m)")
    fp = fecha_pronostico_dmh()
    if fp is None or fp.startswith("30 de noviembre"):
        D["dmh_prono"] = "El pronóstico oficial de la DMH sigue siendo el del 30-nov y no incluye esta subida."
        D["dmh_prono_obs"] = "el boletín de la DMH sigue siendo el del 30-nov (proyectaba caudal casi plano)"
        D["dmh_prono_lim"] = "El último pronóstico oficial de la DMH es del 30-nov y no incluye esta subida."
    else:
        D["dmh_prono"] = f"El último pronóstico oficial de la DMH es del {fp}; conviene revisar si incluye esta subida."
        D["dmh_prono_obs"] = f"el último boletín de la DMH es del {fp}"
        D["dmh_prono_lim"] = f"El último pronóstico oficial de la DMH es del {fp}."
    return D

if __name__ == "__main__":
    for k, v in calc().items(): print(k, "->", str(v)[:230].replace("\n", " "))
