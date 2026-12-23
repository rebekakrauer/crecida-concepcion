"""Figuras del informe en dos temas (oscuro y claro).  Uso: python figuras.py  -> out/fig/{dark,light}/*.png"""
import warnings; warnings.filterwarnings("ignore")
import io, json, pathlib
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from PIL import Image

PAL = {
    "dark": dict(bg="#14263a", fg="#dfe8f2", mut="#9fb3c8", grid="#27435f", bar="#5a7ea6", acc="#ff7a55",
                 y92="#5aa9ff", y83="#4fd1f5", y14="#9aa7b6", y19="#5fd39a",
                 alerta="#e0b100", critico="#f08a3c", desastre="#ff5560", med="#47617f", mx="#9ab4d1", lluvia="#3f6e9a",
                 bn="#9aa7b6", va="#f0b24a", asu="#5aa9ff", par=["#5aa9ff", "#f0b24a", "#5fd39a"]),
    "light": dict(bg="#ffffff", fg="#2b3440", mut="#5d6b7a", grid="#dfe8f1", bar="#8fb0d4", acc="#e4572e",
                  y92="#0a4782", y83="#00a6d6", y14="#8a97a6", y19="#2e9d4f",
                  alerta="#b58900", critico="#d06000", desastre="#b00020", med="#a9c4e0", mx="#0a4782", lluvia="#7fb8dd",
                  bn="#777777", va="#e08a00", asu="#0a4782", par=["#0a4782", "#e08a00", "#2e9d4f"]),
}
n = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m.dropna()
ULT = f"{n.index[-1].day}-" + ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"][n.index[-1].month - 1]
YL = "Nivel del río Paraguay en Concepción (m, regla DMH)"
F_DMH = "Fuente: DMH-DINAC Paraguay, nivel diario, estación Concepción; umbrales de alerta: MADES/SIAGUAPY. Elaboración propia."


def style(P):
    plt.rcParams.update({
        "figure.facecolor": P["bg"], "axes.facecolor": P["bg"], "savefig.facecolor": P["bg"], "text.color": P["fg"],
        "axes.labelcolor": P["fg"], "xtick.color": P["mut"], "ytick.color": P["mut"], "axes.edgecolor": P["grid"],
        "grid.color": P["grid"], "legend.facecolor": P["bg"], "legend.edgecolor": P["grid"], "legend.labelcolor": P["fg"],
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold"})


def save(fig, theme, name):
    d = pathlib.Path("out/fig") / theme; d.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=110, bbox_inches="tight"); plt.close(fig)
    im = Image.open(buf).convert("RGB").quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(d / name, optimize=True)


SUPERADO = float(n.iloc[-1]) > float(n[n.index.year < n.index[-1].year].max())   # el nivel actual ya supero el maximo anterior

def make(theme):
    P = PAL[theme]; style(P)
    def src(fig, txt, y=-0.01):
        """Fuente centrada respecto al ancho real del grafico (caja ajustada), con saltos de linea para que no lo ensanche."""
        import textwrap
        fig.canvas.draw(); bb = fig.get_tightbbox(fig.canvas.get_renderer())
        cx = (bb.x0 + bb.x1) / 2 / fig.get_figwidth(); ancho = max(30, int(bb.width * 15))
        lineas = []
        for p in txt.split("\n"): lineas += textwrap.wrap(p, ancho) or [""]
        fig.text(cx, y, "\n".join(lineas), fontsize=8, color=P["mut"], ha="center", va="top", multialignment="center")
    umbrales = [(6, "Alerta (6 m)", P["alerta"]), (7, "Crítico (7 m)", P["critico"]), (8, "Desastre (8 m)", P["desastre"])]

    # 1) Hidrogramas
    fig, ax = plt.subplots(figsize=(11, 5.2))
    estilo = {1992: (P["y92"], 2.0), 1983: (P["y83"], 2.0), 2014: (P["y14"], 1.4), 2019: (P["y19"], 1.8), 2026: (P["acc"], 3.2)}
    for y, (c, lw) in estilo.items():
        s = n[str(y)]; s = s[~((s.index.month == 2) & (s.index.day == 29))]
        x = pd.to_datetime("2001-" + s.index.strftime("%m-%d"))
        ax.plot(x, s.values, color=c, lw=lw, label=f"{y}" + (f" (hasta el {ULT})" if y == 2026 else ""))
    for v_, nm_, c_ in umbrales:
        ax.axhline(v_, color=c_, ls=":", lw=1.3); ax.text(pd.Timestamp("2001-08-15"), v_ + .06, nm_, color=c_, fontsize=8, ha="left")
    ax.axhline(8.66, color=P["fg"], ls="--", lw=.8); ax.text(pd.Timestamp("2001-01-05"), 8.72, ("récord anterior" if SUPERADO else "récord histórico") + " 8,66 m (20-may-1992)", fontsize=9)
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlabel("Mes del año"); ax.set_ylabel(YL); ax.grid(alpha=.5); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=5, frameon=False)
    ax.set_title("Nivel diario del río Paraguay en Concepción: 2026 frente a años de crecida crítica")
    src(fig, F_DMH + "\nCada línea cubre de enero a diciembre; 2026 termina el " + ULT + " porque es el año en curso.", y=-0.07)
    save(fig, theme, "hidrogramas.png")

    # 2) Máximos anuales
    a = n.groupby(n.index.year).max()
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.bar(a.index, a.values, color=[P["acc"] if y == 2026 else P["bar"] for y in a.index]); ax.set_xlim(1899, 2032)
    for v_, nm_, c_ in umbrales:
        ax.axhline(v_, color=c_, ls=":", lw=1.3); ax.text(1900.5, v_ + .05, nm_, color=c_, fontsize=8, bbox=dict(fc=P["bg"], ec="none", pad=1))
    ax.axhline(8.66, ls="--", c=P["fg"], lw=.8); ax.text(1960, 8.74, ("récord anterior" if SUPERADO else "récord") + ": 8,66 m (1992)", fontsize=9)
    ax.set_ylim(0, max(10, int(np.ceil(a.max() + .3)))); ax.set_yticks(range(0, int(ax.get_ylim()[1]) + 1))   # escala hasta 10 m (o más si el río lo supera)
    ax.set_xlabel("Año"); ax.set_ylabel("Nivel más alto del año del río Paraguay\nen Concepción (m, regla DMH)"); ax.grid(alpha=.5, axis="y")
    ax.set_title("Nivel más alto alcanzado cada año por el río Paraguay en Concepción, 1909–2026")
    src(fig, F_DMH + " 2026 (en color) es el año en curso: el nivel aún sube.")
    save(fig, theme, "maximos_anuales.png")

    # 3) Lluvia CPC
    d = pd.read_csv("datos/raw/cpc_acum.csv"); d = d[d.ndias > 0]
    VENT = json.load(open("datos/raw/cpc_ventana.json", encoding="utf8"))["texto"]     # p. ej. "15-nov al 17-dic"
    names = {"vallemi": "Vallemí", "rio_negro_chaco": "Chaco (río Negro)", "concepcion": "Concepción", "rio_aquidaban": "Aquidabán", "rio_ypane": "Ypané", "fuerte_olimpo": "Fuerte Olimpo", "rio_apa_bella_vista": "Apa", "bahia_negra": "Bahía Negra"}
    order = list(names); x = np.arange(len(order))
    med = [d[(d.punto == k) & (d.anio < 2026)].mm.median() for k in order]
    mx = [d[(d.punto == k) & (d.anio < 2026)].mm.max() for k in order]
    v26 = [d[(d.punto == k) & (d.anio == 2026)].mm.iloc[0] for k in order]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar(x - .27, med, .27, label="Lluvia normal (año típico, 1991-2025)", color=P["med"]); ax.bar(x, mx, .27, label="Récord anterior en esas fechas (1991-2025)", color=P["mx"]); ax.bar(x + .27, v26, .27, label="Lluvia actual (2026)", color=P["acc"])
    ax.set_xticks(x); ax.set_xticklabels([names[k] for k in order], rotation=25, ha="right")
    ax.set_xlabel("Punto de la cuenca media del río Paraguay"); ax.set_ylabel(f"Lluvia acumulada del {VENT} (mm)")
    ax.legend(); ax.grid(alpha=.5, axis="y"); ax.set_title(f"Comparativa de lluvia media, máxima y actual acumulada {VENT.replace(' al ', ' a ')}\nen 8 puntos del Río Paraguay")
    src(fig, "Fuente: NOAA CPC, precipitación global basada en pluviómetros (malla 0,5°, datos de 2026 en tiempo casi real). Elaboración propia.", y=-0.12)
    save(fig, theme, "lluvia_cpc.png")

    # 4) Lluvia (ERA5) vs nivel
    R = pd.read_csv("datos/raw/lluvia_puntos_2026.csv", index_col=0, parse_dates=True)["2026-11-15":]
    D = pd.read_csv("datos/raw/dmh_estaciones.csv", index_col=0, parse_dates=True)["2026-11-15":]
    m = R[["rio_apa_bella_vista", "rio_aquidaban", "rio_ypane", "rio_negro_chaco", "vallemi", "concepcion"]].mean(axis=1)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(m.index, m.values, color=P["lluvia"], label="Lluvia diaria promedio de 6 puntos (mm, izquierda)")
    # lluvia pronosticada: solo los dias posteriores al ultimo dato observado
    pr_ = None; pj_ = pathlib.Path("datos/raw/pronostico_lluvia.json")
    if pj_.exists():
        pr_ = pd.DataFrame(json.load(open(pj_, encoding="utf8"))["dias"]); pr_["fecha"] = pd.to_datetime(pr_.fecha)
        pr_ = pr_.dropna(subset=["ens"]); pr_ = pr_[pr_.fecha > m.dropna().index.max()]
        if pr_.empty: pr_ = None
    if pr_ is not None:
        ax.bar(pr_.fecha, pr_.ens, color=P["lluvia"], alpha=.35, hatch="//", edgecolor=P["fg"], lw=.6, label="Lluvia pronosticada, promedio de 6 puntos y 3 modelos (mm, izquierda)")
        ax.axvline(pr_.fecha.min() - pd.Timedelta(hours=12), color=P["mut"], lw=1, ls=":")
    ax.set_ylabel("Lluvia diaria (mm)"); ax.set_xlabel("Fecha (2026)" if pr_ is None or pr_.fecha.max().year == 2026 else "Fecha (2026-2027)")
    a2 = ax.twinx()
    for c, col, nm in [("bahia_negra", P["bn"], "Bahía Negra"), ("vallemi", P["va"], "Vallemí"), ("concepcion", P["acc"], "Concepción"), ("asuncion", P["asu"], "Asunción")]:
        a2.plot(D.index, D[c], color=col, lw=2, label=f"Nivel del río en {nm} (m, derecha)")
        s_ = D[c]
        if s_.isna().any():  # une con linea punteada los dias sin dato (solo dentro del rango observado)
            gap = s_.interpolate(limit_area="inside"); keep = s_.isna() | s_.shift(1).isna() | s_.shift(-1).isna(); gap[~keep] = np.nan
            a2.plot(gap.index, gap.values, color=col, lw=2, ls=(0, (3, 3)))
    a2.set_ylabel("Nivel del río Paraguay (m, regla DMH)"); a2.tick_params(colors=P["mut"])
    from matplotlib.lines import Line2D
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    h2.append(Line2D([0], [0], color=P["mut"], lw=2, ls=(0, (3, 3)))); l2.append("Días sin dato (línea punteada que une los extremos)")
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    fin = max(D.index.max(), R.index.max())  # el eje X sigue al ultimo dato disponible (nivel o lluvia)
    fin_eje = max(fin, pd.Timestamp("2026-12-20"))   # el eje llega siempre al 20-dic (marcado) o al ultimo dato si es posterior
    if pr_ is not None: fin_eje = max(fin_eje, pr_.fecha.max())
    tk = pd.date_range("2026-11-15", fin_eje, freq="5D"); ax.set_xticks(tk); ax.set_xticklabels([t.strftime("%d-%b") for t in tk]); ax.set_xlim(pd.Timestamp("2026-11-14"), fin_eje + pd.Timedelta(days=1.5)); ax.grid(alpha=.5)
    ax.set_title("Variación del nivel del río en 4 estaciones en relación a la lluvia media diaria")
    ult_ll = R.dropna(how="all").index[-1]; ult_ll = f"{ult_ll.day}-" + ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"][ult_ll.month - 1]
    src(fig, f"Fuentes: lluvia, ERA5 (Copernicus/ECMWF, vía Open-Meteo; hasta {ult_ll}, los últimos días son preliminares); pronóstico, modelos ECMWF, GFS e ICON vía Open-Meteo (no es un pronóstico oficial de la DMH); niveles, DMH-DINAC Paraguay. Elaboración propia.")
    save(fig, theme, "lluvia_vs_nivel.png")

    # 4b) Pronostico de lluvia (modelos numericos) junto con la lluvia reciente
    pj = pathlib.Path("datos/raw/pronostico_lluvia.json")
    if pj.exists():
        J = json.load(open(pj, encoding="utf8")); hoy_ = pd.Timestamp(J["fecha"])
        obs = R[["rio_apa_bella_vista", "rio_aquidaban", "rio_ypane", "rio_negro_chaco", "vallemi", "concepcion"]].mean(axis=1).dropna()
        obs = obs[hoy_ - pd.Timedelta(days=11):hoy_ - pd.Timedelta(days=1)]
        pr = pd.DataFrame(J["dias"]); pr["fecha"] = pd.to_datetime(pr.fecha); pr = pr.dropna(subset=["ens"])
        fig, ax = plt.subplots(figsize=(11, 4.6))
        ax.bar(obs.index, obs.values, color=P["lluvia"], width=.8, label="Lluvia observada (ERA5, promedio de 6 puntos)")
        ax.bar(pr.fecha, pr.ens, color=P["acc"], width=.8, alpha=.55, hatch="//", edgecolor=P["acc"], label="Pronóstico (promedio de los modelos)")
        ax.errorbar(pr.fecha, pr.ens, yerr=[pr.ens - pr["min"], pr["max"] - pr.ens], fmt="none", ecolor=P["fg"], elinewidth=1.2, capsize=3, label="Rango entre modelos (mín.–máx.)")
        ax.axhline(J["normal7"]["media"] / 7, color=P["mut"], ls="--", lw=1.2, label=f"Lo normal en estas fechas (promedio diario {J['normal7']['anios'] and '1991–2025'})")
        ax.axvline(hoy_ - pd.Timedelta(hours=12), color=P["mut"], lw=1, ls=":")
        ax.text(hoy_ - pd.Timedelta(hours=10), ax.get_ylim()[1] * .96, "hoy", color=P["mut"], fontsize=8, va="top")
        ax.set_ylabel("Lluvia diaria promedio de 6 puntos (mm)"); ax.set_xlabel("Fecha")
        tk = pd.date_range(obs.index.min(), pr.fecha.max(), freq="2D"); ax.set_xticks(tk); ax.set_xticklabels([t.strftime("%d-%b") for t in tk]); ax.grid(alpha=.5, axis="y")
        ax.legend(fontsize=8, loc="upper right"); ax.set_title("Lluvia en la cuenca media: últimos días y pronóstico de los próximos 10 días")
        src(fig, "Fuentes: observado, ERA5 (Copernicus/ECMWF, vía Open-Meteo; los últimos días son preliminares); pronóstico, modelos ECMWF IFS, GFS e ICON vía Open-Meteo (no es un pronóstico oficial de la DMH). Elaboración propia.", y=-0.08)
        save(fig, theme, "pronostico_lluvia.png")

    # 5) Estaciones
    w = pd.read_csv("datos/raw/dmh_estaciones.csv", index_col=0, parse_dates=True)["2026-10-15":]
    nm = {"isla_margarita": "Isla Margarita", "fuerte_olimpo": "Fuerte Olimpo", "bahia_negra": "Bahía Negra", "vallemi": "Vallemí", "concepcion": "Concepción", "rosario": "Rosario", "antequera": "Pto. Antequera", "villeta": "Villeta", "asuncion": "Asunción", "ita_enramada": "Itá Enramada", "humaita": "Humaitá", "alberdi": "Alberdi", "pilar": "Pilar",
          "paso_de_patria_parana": "Paso de Patria", "ayolas_parana": "Ayolas", "encarnacion_parana": "Encarnación"}
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.6)); cmap = plt.get_cmap("turbo")
    pg = [c for c in w.columns if "parana" not in c]
    for k, c in enumerate(pg):
        s = w[c] - w[c]["2026-11-01":"2026-11-10"].mean()
        ax[0].plot(s.index, s.values, label=nm[c], lw=3 if c == "concepcion" else 1.3, color=P["acc"] if c == "concepcion" else cmap(0.05 + 0.9 * k / 12))
    for k, c in enumerate([c for c in w.columns if "parana" in c and "ciudad" not in c]):
        s = w[c] - w[c]["2026-11-01":"2026-11-10"].mean(); ax[1].plot(s.index, s.values, label=nm[c], lw=2, color=P["par"][k])
    ax[0].set_title("Río Paraguay (Concepción destacada)"); ax[1].set_title("Río Paraná")
    for x_ in ax:
        x_.set_xlabel(f"Fecha (15-oct a {ULT} de 2026)"); x_.set_ylabel("Cambio de nivel respecto al promedio del 1 al 10 de nov (m)")
        x_.grid(alpha=.5); x_.legend(fontsize=7, ncol=2 if x_ is ax[0] else 1); x_.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0, interval=2)); x_.xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
    fig.suptitle("Cuánto subió o bajó cada estación desde principios de noviembre", y=1.0)
    src(fig, "Fuente: DMH-DINAC Paraguay, niveles diarios de estaciones convencionales. Elaboración propia. Los cortes en las líneas son días sin dato. Se omite Ciudad del Este (nivel regulado por embalse).", y=0.0)
    save(fig, theme, "estaciones.png")


for t in ("dark", "light"):
    make(t)
print("figuras ok")
