"""Textos y tablas del informe que dependen de los datos (se recalculan en cada actualizacion)."""
import json, re, datetime as dt
import numpy as np, pandas as pd
from estimacion import estimar_largo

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

def lluvia_textos():
    """Textos de lluvia (CPC) calculados con el acumulado desde el 15-nov hasta el ultimo dia disponible."""
    c = pd.read_csv("datos/raw/cpc_acum.csv"); c = c[c.ndias > 0]
    v = json.load(open("datos/raw/cpc_ventana.json", encoding="utf8"))
    ult = c.anio.max()
    act = c[c.anio == ult].set_index("punto").mm.sort_values(ascending=False)
    prev = c[c.anio < ult].groupby("punto").mm
    pmax, pmed = prev.max(), prev.median()
    nom = {"vallemi": "Vallemí", "rio_negro_chaco": "el Chaco", "concepcion": "Concepción", "rio_aquidaban": "el Aquidabán", "rio_ypane": "el Ypané",
           "fuerte_olimpo": "Fuerte Olimpo", "rio_apa_bella_vista": "el Apa", "bahia_negra": "Bahía Negra"}
    rec = [k for k in act.index if act[k] > pmax[k]]; no_rec = [k for k in act.index if k not in rec]
    t = list(act.index[:3]); n_anios = c.anio.nunique()
    f1 = f"En {nom[t[0]]} cayeron {round(act[t[0]])} mm" + (f" (el máximo previo era {round(pmax[t[0]])} mm)" if t[0] in rec else "")
    f1 += f", en {nom[t[1]]} {round(act[t[1]])} mm y en {nom[t[2]]} {round(act[t[2]])} mm; lo normal para ese período es {round(pmed.min())}–{round(pmed.max())} mm."
    if not no_rec: f2_ = " En todos los puntos fue récord."
    elif len(no_rec) == 1:
        k = no_rec[0]; f2_ = f" Solo {nom[k]}{', el punto más al norte,' if k == 'bahia_negra' else ''} no marcó récord ({round(act[k])} mm)."
    else: f2_ = " No marcaron récord " + lista([nom[k] for k in no_rec]) + "."
    return dict(lluvia_vent=v["texto"], lluvia_fin=v["fin_corto"], lluvia_n=str(len(rec)), lluvia_anios=str(n_anios),
                lluvia_bullet=f"Con datos basados en pluviómetros (NOAA CPC) la lluvia del {v['texto']} fue <b>récord de {n_anios} años en {len(rec)} de {len(act)} puntos</b>.",
                lluvia_31=f1 + f2_)

def _cmp(x, ref, f_ref):
    """Frase para comparar el nivel x con su maximo de octubre ref."""
    d = ref - x
    if d > 0.005:
        return f"{f2(d)} m por debajo de su máximo de octubre ({f2(ref)} m el {f_ref})" if d >= 0.1 else f"{round(d*100)} cm por debajo de su máximo de octubre ({f2(ref)} m el {f_ref})"
    return f"{f2(-d)} m por encima de su máximo de octubre ({f2(ref)} m el {f_ref})" if -d >= 0.1 else f"{round(-d*100)} cm por encima de su máximo de octubre ({f2(ref)} m el {f_ref})"

def sar_limite():
    """Frase de la seccion 5 sobre la(s) imagen(es) de radar usadas en la zona inundada."""
    import glob
    fechas = sorted({json.load(open(f, encoding="utf8"))["fecha_inundacion"] for f in glob.glob("datos/sar/*.json")})
    if not fechas: return "La zona inundada sale de imágenes de radar Sentinel-1."
    n = pd.read_csv("datos/concepcion_diario.csv", index_col=0, parse_dates=True).nivel_m.dropna()
    sube = float(n.iloc[-1]) > float(n[pd.Timestamp(fechas[0])]) + 0.05          # el rio subio desde la imagen mas antigua en uso
    cola = ", tiene cobertura parcial en algunos tramos y el río siguió subiendo después." if sube else " y tiene cobertura parcial en algunos tramos."
    if len(fechas) == 1:
        return f"La zona inundada sale de una sola imagen del {fcorta(fechas[0])}. Detecta agua abierta{cola}"
    return (f"La zona inundada sale de imágenes de radar del {lista([fcorta(f) for f in fechas])} (cada tramo usa la más reciente que lo cubre). Detecta agua abierta{cola.replace('el río siguió subiendo después', 'en los tramos con imagen más antigua el río siguió subiendo después')}")

def pronostico_lluvia_textos():
    """Bloque de la seccion 4 con el pronostico de lluvia (modelos numericos). Vacio si no hay datos."""
    try: J = json.load(open("datos/raw/pronostico_lluvia.json", encoding="utf8"))
    except Exception: return dict(prono_bloque="", prono_obs3="no sabe si seguirá lloviendo", prono_limite="no incluye lluvia futura")
    ini, fin_ = pd.Timestamp(J["ventana"][0]), pd.Timestamp(J["ventana"][1]); t7 = J["total7"]; nor = J["normal7"]
    mod = t7["por_modelo"]; lst = [f"{k} {round(v)} mm" for k, v in sorted(mod.items(), key=lambda kv: -(kv[1] or 0)) if v is not None]
    rel = "menos que" if t7["medio"] < 0.75 * nor["media"] else ("más que" if t7["medio"] > 1.25 * nor["media"] else "parecido a")
    rango = f"entre {round(t7['minimo'])} y {round(t7['maximo'])} mm"
    p1 = (f"Hay un dato que el modelo estadístico de arriba no tiene: la lluvia que viene. Los modelos numéricos ECMWF, GFS e ICON (vía Open-Meteo; no son pronósticos oficiales de la DMH) "
          f"prevén para los próximos 7 días (del {fcorta(ini)} al {fcorta(fin_)}) {rango} de lluvia en promedio sobre los 6 puntos de la cuenca media ({lista(lst)}). "
          f"Es {rel} lo normal para esas fechas ({round(nor['media'])} mm, promedio 1991–2025)"
          + (f" y mucho menos que en los 7 días anteriores ({round(J['previos7'])} mm, con un máximo de unos {round(J['dia_max_obs']['mm'])} mm el {fcorta(J['dia_max_obs']['fecha'])})." if J.get("previos7") and J["previos7"] > 1.5 * t7["medio"] else "."))
    secos = [pd.Timestamp(d["fecha"]) for d in J["dias"] if d["max"] is not None and d["max"] <= 1.0 and ini <= pd.Timestamp(d["fecha"]) <= fin_]
    tramo = []
    for d in sorted(secos):
        if tramo and (d - tramo[-1]).days == 1: tramo.append(d)
        else:
            if len(tramo) >= 3: break
            tramo = [d]
    p2 = ""
    if len(tramo) >= 3:
        p2 = (f"Los tres modelos coinciden en que del {fcorta(tramo[0])} al {fcorta(tramo[-1])} casi no llueve; en cambio difieren mucho en los primeros días y en el total de la semana. ")
    p2 += "El pronóstico a 7–10 días es incierto y estos son promedios de 6 puntos: una tormenta local puede dar mucho más."
    try: lag = json.load(open("datos/raw/parana_influencia.json", encoding="utf8"))["concepcion"]["retardo"]; lagt = f"(de Vallemí a Concepción, unos {lag} días, y más desde los puntos del norte)"
    except Exception: lagt = "(varios días según el punto)"
    p3 = (f"La lluvia que cae en la cuenca tarda en reflejarse en Concepción {lagt}, así que el nivel puede seguir subiendo unos días aunque la lluvia pare. "
          "Este pronóstico no está incorporado a la tabla de arriba, que solo usa niveles pasados; sirve para juzgar si la subida tiende a frenarse o a reanudarse.")
    bloque = ('<h3>4.1 Pronóstico de lluvia en la cuenca media</h3>\n{IMG}\n' f'<p>{p1}</p>\n<p>{p2}</p>\n<p>{p3}</p>')
    return dict(prono_bloque=bloque, prono_obs3="no incorpora la lluvia pronosticada (ver 4.1)", prono_limite="no incluye la lluvia pronosticada (ver 4.1)")

def influencia_parana():
    """Texto sobre cuanto influye el Parana en el Paraguay (datos/raw/parana_influencia.json, de actualizar_parana.py).
    Devuelve None si no hay datos; 'activo' indica que el resultado respalda la frase 'no explica Concepcion, pero influye en el tramo bajo'."""
    try: J = json.load(open("datos/raw/parana_influencia.json", encoding="utf8"))
    except Exception: return None
    c = J["corr"]; hum, pil = J["humaita"]["aporte_pp"], J["pilar"]["aporte_pp"]
    otros = max(J[k]["aporte_pp"] for k in ("alberdi", "asuncion", "villeta"))
    mejora_conc = J["concepcion"]["r2_con"] - J["concepcion"]["r2_sin"]
    activo = c["humaita"] >= 0.5 and hum >= 0.3 and mejora_conc < 0.02
    texto = (f"En el historial de 2021 a 2026 el Paraná influye sobre todo en las estaciones cercanas a la unión: en Humaitá, la correlación de sus cambios diarios con Paso de Patria es de {f2(c['humaita'])}; "
             f"en Asunción y Villeta, de {f2(c['asuncion'])} y {f2(c['villeta'])}; y en Concepción, de apenas {f2(c['concepcion'])} (agregar el Paraná no mejora la relación de Concepción con Vallemí). "
             f"Una estimación gruesa le atribuye a la subida actual unos +{f2(hum, 1)} m en Humaitá, +{f2(pil, 1)} m en Pilar y no más de +{f2(otros, 1)} m en Alberdi, Asunción y Villeta. "
             f"Son órdenes de magnitud: una misma tormenta puede subir ambos ríos a la vez, así que parte de la coincidencia puede no ser influencia directa.")
    return dict(activo=activo, texto=texto)

def parana_textos(fp, revisado):
    """Textos sobre el Parana (resumen, 3.2, 3.4) con cifras de dmh_estaciones.csv."""
    w = pd.read_csv("datos/raw/dmh_estaciones.csv", index_col=0, parse_dates=True)
    f0 = pd.Timestamp("2026-11-15")
    def ser(c): return w[c].dropna()
    pp, ay = ser("paso_de_patria_parana"), ser("ayolas_parana")
    ppu, ayu = float(pp.iloc[-1]), float(ay.iloc[-1])
    oct_pp = pp["2026-10-01":"2026-10-31"]; oct_ay = ay["2026-10-01":"2026-10-31"]
    ppo, ayo = float(oct_pp.max()), float(oct_ay.max())
    ppo_f, ayo_f = fcorta(oct_pp.idxmax()), fcorta(oct_ay.idxmax())
    mn = pp[f0:].min(); mn_f = fcorta(pp[f0:].idxmin())
    d3pp = ppu - float(pp.iloc[-4]); d3ay = ayu - float(ay.iloc[-4])
    sube_min = ppu - float(mn)
    gap = ppo - ppu
    ay_sobre = ayu > ayo
    alerta = ay_sobre or (gap <= 0.5 and d3pp >= 0.3)
    ay_txt = (f"ya superó su máximo de octubre ({f2(ayu)} m contra {f2(ayo)} m el {ayo_f})" if ay_sobre
              else f"está a {round((ayo-ayu)*100)} cm de su máximo de octubre ({f2(ayo)} m el {ayo_f})")
    pp_txt = _cmp(ppu, ppo, ppo_f)
    # contexto: maximo de toda la serie disponible. Se descartan datos erroneos aislados (picos de un solo dia
    # que se alejan mas de 1 m de la mediana de los 3 dias vecinos a cada lado; p. ej. 3,83 -> 9,83 -> 3,88).
    vec = pd.concat([pp.shift(k) for k in (-3, -2, -1, 1, 2, 3)], axis=1).median(axis=1)
    pp_ok = pp[(pp - vec).abs().fillna(0) <= 1.0]
    ppm, ppm_d = float(pp_ok.max()), pp_ok.idxmax()
    _d0 = f"{fcorta(pp_ok.index[0])}-{pp_ok.index[0].year}"
    if ppu >= ppm - 1e-9:
        ctx_pp = f"Hoy es el nivel más alto de toda la serie de esta estación (desde {_d0}). "
    elif ppu < ppm - 0.5:
        ctx_pp = (f"Como referencia, en la serie de esta estación (desde {_d0}) llegó a {f2(ppm)} m el {fcorta(ppm_d)}-{ppm_d.year}, "
                  f"así que hoy no está excepcionalmente alto: lo que cuenta es la rapidez con que sube mientras el Paraguay ya está alto. ")
    else:
        ctx_pp = ""
    def alza(c):
        s_ = ser(c); return float(s_.iloc[-1]) - float(s_[:f0].iloc[-1])
    hum, con, pil, alb = alza("humaita"), alza("concepcion"), alza("pilar"), alza("alberdi")
    bn, fo, va = alza("bahia_negra"), alza("fuerte_olimpo"), alza("vallemi")
    tapon = ('un Paraná muy alto actúa como un "tapón": frena la salida del río Paraguay y hace subir su nivel hacia atrás, sobre todo en el sur')
    O = {"par_nivel32": f"Desde el 15-nov el nivel subió +{f2(bn, 1)} m en Bahía Negra, +{f2(fo, 1)} m en Fuerte Olimpo, +{f2(va, 1)} m en Vallemí y +{f2(con, 1)} m en Concepción."}
    if alerta:
        J = influencia_parana(); nuevo = bool(J and J["activo"])
        O["par_titulo"] = ("3.4 El Paraná: no explica la subida de Concepción, pero ya influye en el tramo bajo" if nuevo else "3.4 El Paraná: todavía no explica la subida, pero ya es un factor a vigilar")
        O["par_resumen"] = (("El Paraná no explica la subida de Concepción, pero ya influye en el tramo bajo del Paraguay (Humaitá y Pilar). " if nuevo else "El Paraná todavía no explica esta subida, pero ya es un factor a vigilar. ") + f"{tapon[0].upper() + tapon[1:]}. "
                            f"En la confluencia (Paso de Patria) está en {f2(ppu)} m, {pp_txt}, y subió {f2(d3pp)} m en los últimos 3 días; Ayolas, aguas arriba, {ay_txt}. {ctx_pp.strip()}".strip())
        O["par_32"] = (f"El Paraná, en cambio, bajó hasta fines de noviembre y solo repuntó en diciembre. Hoy, en la confluencia (Paso de Patria) está {pp_txt}, y Ayolas, aguas arriba, {ay_txt}. "
                       f"Si siguiera subiendo, actuaría como un \"tapón\": frenaría la salida del río Paraguay y haría subir su nivel hacia atrás, sobre todo en el sur.")
        O["par_34a"] = (f"Un río grande como el Paraná puede actuar como un \"tapón\" para el Paraguay (en hidráulica se llama remanso): si el Paraná está muy alto en la confluencia (cerca de Paso de Patria), el Paraguay desagua más lento y su nivel sube hacia atrás, sobre todo en el tramo sur. "
                        f"La crecida de Concepción, que está a unos 800 km aguas arriba, empezó el 22-nov, cuando el Paraná estaba bajando: en la confluencia pasó de {f2(ppo)} m el {ppo_f} a {f2(float(mn))} m el {mn_f}. Por eso no explica esta subida. "
                        f"Pero desde entonces repuntó {f2(sube_min)} m y hoy está en {f2(ppu)} m, {pp_txt}. {ctx_pp}"
                        f"Humaitá, la estación del Paraguay más cercana a la unión, subió {f2(hum, 1)} m desde el 15-nov, mientras Concepción subió {f2(con, 1)} m. Pilar y Alberdi subieron {f2(pil, 1)} y {f2(alb, 1)} m. "
                        + ("Esas subidas coinciden con la onda que baja por el propio Paraguay y, en los últimos días, con el repunte del Paraná. " + J["texto"] if nuevo else
                           "Esas subidas coinciden con la onda que baja por el propio Paraguay y, en los últimos días, con el repunte del Paraná; con estos datos no se puede separar cuánto aporta cada uno."))
        O["par_34b_ini"] = (f"Para vigilar: en los últimos 3 días Paso de Patria subió {f2(d3pp)} m y Ayolas {f2(d3ay)} m. "
                            f"Si esa subida continúa, el Paraná sí podría frenar el desagüe del tramo bajo del Paraguay.")
    else:
        O["par_titulo"] = "3.4 El Paraná no está influyendo en esta subida"
        O["par_resumen"] = (f"El Paraná no está influyendo en esta subida. {tapon[0].upper() + tapon[1:]}. "
                            f"En la confluencia (Paso de Patria) está en {f2(ppu)} m, {pp_txt}, así que no hay efecto tapón relevante sobre la zona sur del río Paraguay.")
        O["par_32"] = (f"El Paraná, en cambio, no muestra una subida parecida, por lo que no está influyendo en esta crecida. Hoy, en la confluencia (Paso de Patria) está {pp_txt}, y Ayolas, aguas arriba, {ay_txt}. "
                       f"Un Paraná muy alto actuaría como un \"tapón\": frenaría la salida del río Paraguay y haría subir su nivel hacia atrás, sobre todo en el sur.")
        O["par_34a"] = (f"Un río grande como el Paraná puede actuar como un \"tapón\" para el Paraguay (en hidráulica se llama remanso): si el Paraná está muy alto en la confluencia (cerca de Paso de Patria), el Paraguay desagua más lento y su nivel sube hacia atrás, sobre todo en el tramo sur. "
                        f"Hasta ahora no es el caso: en la confluencia el Paraná está en {f2(ppu)} m, {pp_txt}. Por eso no está agregando un efecto tapón relevante a la zona sur del río Paraguay. "
                        f"Humaitá, la estación del Paraguay más cercana a la unión, subió {f2(hum, 1)} m desde el 15-nov, mientras Concepción, a unos 800 km aguas arriba, subió {f2(con, 1)} m. Pilar y Alberdi subieron {f2(pil, 1)} y {f2(alb, 1)} m, en coincidencia con la onda que baja por el propio Paraguay.")
        O["par_34b_ini"] = "Para vigilar: por ahora el Paraná no muestra un repunte relevante en la confluencia."
    if revisado:
        O["par_34b_fin"] = ("Pronóstico oficial: el boletín de caudales de la DMH del 16-dic (próxima actualización, el 23-dic) tiene un archivo para el río Paraguay y otro para el Paraná. "
                            "Para Concepción y Vallemí proyecta un caudal casi plano de unos 1.500 a 1.850 m³/s hasta mayo: no refleja la crecida que está ocurriendo. "
                            "Para Ayolas, en el Paraná, proyecta unos 23.000 a 24.500 m³/s en la semana del 16-dic, una baja hasta unos 12.000 m³/s a fines de enero y un nuevo máximo de unos 30.500 m³/s hacia mediados de marzo de 2027. "
                            "Es el mismo modelo que no reprodujo la crecida del Paraguay, así que sus cifras para el Paraná conviene tomarlas con cautela.")
    else:
        O["par_34b_fin"] = (f"Pronóstico oficial: el último boletín de caudales de la DMH es del {fp or '30 de noviembre de 2026'}.")
    return O

def subida_textos(n, cruces):
    """Parrafos de la seccion 2 que dependen del ultimo dato (ritmo reciente, records de subida, comparacion con la misma fecha)."""
    last = n.index[-1]; cur = float(n.iloc[-1])
    ini = pd.Timestamp("2026-11-15")           # inicio de la crecida actual: lo anterior es "historia previa"
    # --- ritmo reciente (parrafo 1)
    rec = n["2026-12-12":]
    dif = rec.diff().dropna()
    ult = n[last - pd.Timedelta(days=2):]  # ultimos 3 dias
    items = [f"{f2(v)} m el {fcorta(d)}" for d, v in ult.items()]
    cola = "" if last <= pd.Timestamp("2026-12-12") else f", y en los últimos días {lista(items)}"
    rit = f", de {f2(dif.min())} a {f2(dif.max())} m por día" if len(dif) else ""
    des = [d for t, nom, d in cruces if t == 8]
    cola_des = f" El {fcorta(des[0])} pasó el umbral de Desastre (8 m)." if des else ""
    O = {"sub_p1_fin": f"Con las lluvias de la semana siguiente volvió a tomar ritmo{rit}, hasta llegar a 7,42 m el 12-dic{cola}.{cola_des}"}
    # --- records de subida (parrafo 2)
    r30 = (n - n.shift(30, freq="D").reindex(n.index)).dropna()
    r14 = (n - n.shift(14, freq="D").reindex(n.index)).dropna()
    def previo(r):
        x = r[:ini]; return float(x.max()), x.idxmax()
    v30, d30 = previo(r30); v14, d14 = previo(r14)
    a30 = float(r30.iloc[-1])
    a14 = r14[ini:]; m14, dm14 = float(a14.max()), a14.idxmax()
    frase30 = f"En los 30 días hasta el {fcorta(last)} el nivel aumentó {f2(a30, 1)} m, " + (f"mientras que el mayor aumento en 30 días registrado antes era de {f2(v30, 1)} m ({MESES[d30.month-1]} de {d30.year})." if a30 > v30 else f"frente a un máximo previo de {f2(v30, 1)} m ({MESES[d30.month-1]} de {d30.year}).")
    frase14 = (f" En 14 días llegó a subir {f2(m14, 1)} m (el {fcorta(dm14)}), " + (f"por encima del récord anterior de {f2(v14, 1)} m, de {MESES[d14.month-1]} de {d14.year}." if m14 > v14 else f"frente al récord anterior de {f2(v14, 1)} m, de {MESES[d14.month-1]} de {d14.year}."))
    mismo = n[(n.index.month == last.month) & (n.index.day == last.day) & (n.index.year < last.year)]
    mv, my = float(mismo.max()), mismo.idxmax().year
    dd = cur - mv
    fecha_txt = f"{last.day} de {MESES[last.month-1]}"
    if last.month in (11, 12, 1):
        frase_t = (f" Además es una crecida fuera de temporada: para un {fecha_txt}, el valor más alto de toda la serie era {f2(mv)} m ({my}), y hoy hay {f2(abs(dd), 1)} m {'más' if dd >= 0 else 'menos'}.")
    else:
        frase_t = f" Para un {fecha_txt}, el valor más alto de toda la serie antes de este año era {f2(mv)} m ({my}), y hoy hay {f2(abs(dd), 1)} m {'más' if dd >= 0 else 'menos'}."
    O["sub_p2_a"] = frase30 + frase14
    O["sub_p2_b"] = frase_t
    return O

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
    rec_v = float(completos.max()); rec_y = int(completos.idxmax()); rec_f = f"{fcorta(n[str(rec_y)].idxmax())}-{rec_y}"
    historico = cur > rec_v      # el nivel actual supera el maximo de toda la serie anterior
    D["rank_txt"] = "1.er" if rank == 1 else f"{rank}.º"; D["anio"] = str(y)
    D["pico_txt"] = "todavía no llegó a su pico" if d3 > 0.02 else ("puede que ya haya pasado su pico" if d3 < -0.02 else "su pico podría estar cerca")
    _rk = (f"el <b>máximo histórico</b> de la serie: supera el récord de {f2(rec_v)} m del {rec_f}" if historico else f"el {rank}.º máximo anual en {n_anios} años")
    D["datos_b2"] = f"El nivel ({f2(cur)} m) es {_rk} y {tend}. Además es <b>fuera de temporada</b>: ningún máximo anual de noviembre a enero había pasado de 7,0 m."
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
        orden = ["Desastre", "Crítico", "Alerta", "Normal"]; g = {o: [e["n"] for e in est if e.get("so", e["st"]) == o] for o in orden}
        estado = "; ".join(f"{lista(g[o])} en <b>{o}</b>" if o in ("Desastre", "Crítico") else f"{lista(g[o])} en {o}" for o in orden if g[o])
    except Exception:
        estado = ""
    D["parrafo_umbrales"] = (f"El sistema SIAGUAPY del Ministerio del Ambiente (MADES) define para esta estación tres umbrales: <b>Alerta 6 m, Crítico 7 m y Desastre 8 m</b>. "
        f"En {y} el río pasó {D['cruces_cortos']}. Antes de {y}, {a6} años habían llegado a 6 m, {a7} a 7 m y solo {a8} ({lista(anios8)}) a 8 m. "
        f"Estado oficial al {D['fecha_corta']}: {estado}.")
    if k == 0:
        D["parrafo_rara"] = (f"En {n_anios} años completos ningún año había llegado a los {f2(cur)} m de hoy: el nivel actual supera el récord anterior de {f2(rec_v)} m ({rec_f}). "
                             f"Con un solo evento de este tamaño en la serie no se puede calcular cada cuántos años ocurre: es una crecida sin precedente en {n_anios} años de registro.")
    else:
        cada = int(round(n_anios / k / 5.0) * 5) or 5
        D["parrafo_rara"] = (f"En {n_anios} años completos, solo {k} {'vez' if k == 1 else 'veces'} el río superó los {f2(cur)} m de hoy ({lista(list(sup.index))}). Eso equivale a algo así como una vez cada {cada} años, "
                             f"o una probabilidad de ~{round(100 * k / n_anios)} % cada año. Es un orden de magnitud: no quiere decir que se repita justo cada {cada} años; puede haber dos seguidas o ninguna en {cada * 2} años.")
    # estimacion (modelo largo: solo Concepcion, serie desde 1909)
    E = estimar_largo(); h7, h14, hp = E["h"]["h7"], E["h"]["h14"], E["h"]["pico"]; thr = E["umbrales"]; fe0 = E["fecha"]
    def tf(t): return f2(t, 2 if abs(t * 10 - round(t * 10)) > 1e-9 else 1)
    cab = "".join(f'<th class="n">{"Prob. de superar " if i == 0 else "superar "}{tf(t)} m{" (récord)" if abs(t - 8.66) < 1e-9 else ""}</th>' for i, t in enumerate(thr))
    dmed = int(round(hp["dias"]["med"])); dq1 = int(round(hp["dias"]["q25"])); dq3 = int(round(hp["dias"]["q75"]))
    def fila(txt, hh):
        return f'<tr><td>{txt}</td><td class="n">~{f2(hh["nivel"], 1)} m</td><td class="n">{f2(hh["p10"], 1)}–{f2(hh["p90"], 1)}</td>' + "".join(f'<td class="n">{round(hh["prob"][t])} %</td>' for t in thr) + "</tr>"
    D["tabla_est"] = (f'<table><tr><th>Escenario</th><th class="n">Estimación</th><th class="n">Rango p10–p90</th>{cab}</tr>\n'
                      f'{fila("Nivel dentro de 7 días (" + fcorta(fe0 + pd.Timedelta(days=7)) + ")", h7)}\n'
                      f'{fila("Pico: máximo de los próximos 21 días", hp)}\n</table>')
    _ref = f"{tf(thr[0])} m"
    D["datos_est"] = (f"Estimación estadística: dentro de 7 días el nivel estaría cerca de {f2(h7['nivel'], 1)} m (rango {f2(h7['p10'], 1)}–{f2(h7['p90'], 1)}) y el pico de los próximos 21 días, "
                      f"cerca de {f2(hp['nivel'], 1)} m (rango {f2(hp['p10'], 1)}–{f2(hp['p90'], 1)}). El momento del pico es muy incierto: en situaciones parecidas llegó entre {dq1} y {dq3} días después (típico: ~{dmed}). "
                      f"Hay ~{round(hp['prob'][thr[0]])} % de probabilidad de que el pico supere {_ref}. Es una estimación con error grande, no una predicción.")
    D["est_datos"] = (f"{h7['n_dias']:,} días de {len(h7['anios'])} años distintos".replace(",", "."))
    D["pico_dias_q1"] = str(dq1); D["pico_dias_q3"] = str(dq3)
    D["est_sit"] = f"{hp['n_sit']} días de {len(hp['anios_sit'])} años distintos ({lista(rangos(hp['anios_sit']))})"
    D["est_valid"] = (f"en pruebas con años pasados (dejando cada año fuera de la fórmula), el error típico en situaciones parecidas a hoy fue de {f2(h7['rmse_sit'], 2)} m a 7 días "
                      f"y de {f2(hp['rmse_sit'], 2)} m para el pico, contra {f2(h7['base_sit'], 2)} m y {f2(hp['base_sit'], 2)} m al suponer que el nivel no cambia. "
                      f"A 14 días el error fue de {f2(h14['rmse_sit'], 2)} m contra {f2(h14['base_sit'], 2)} m, casi sin mejora, por eso no se da una cifra a 14 días")
    D["est_aplicar"] = D["fecha_corta"] if E["fecha"] == last else f"{fcorta(E['fecha'])}-{E['fecha'].year}"
    estado_cur = ("ya por encima del umbral de Desastre (8 m)" if cur >= 8 else "por encima del umbral Crítico (7 m)" if cur >= 7 else "por encima del umbral de Alerta (6 m)" if cur >= 6 else "por debajo del umbral de Alerta (6 m)")
    D["interp_hoy"] = f"Hoy el río está en {f2(cur)} m, {estado_cur}." + (" Es además el nivel más alto de toda la serie." if historico else "")
    sg = E["sesgo7"]
    if sg["media"] is not None and sg["n"] >= 3 and abs(sg["media"]) >= 0.2:
        _sg = f" En esta crecida, el mismo método (sin usar 2026 para ajustarlo) habría quedado en promedio {f2(abs(sg['media']), 1)} m {'por debajo' if sg['media'] > 0 else 'por encima'} de lo que ocurrió 7 días después, en las {sg['n']} comparaciones posibles de los últimos días."
    else: _sg = ""
    cm = h7["c_max"]
    _ext = (f"el río ({f2(cur)} m) supera el máximo del historial usado ({f2(cm)} m), así que el método extrapola" if cur > cm else f"el río ({f2(cur)} m) está dentro del rango del historial usado (máximo {f2(cm)} m)")
    D["est_obs_li"] = f"<li>{D['est_valid'][0].upper() + D['est_valid'][1:]}.</li>\n<li>Hoy {_ext}.</li>" + (f"\n<li>{_sg.strip()}</li>" if _sg else "")
    D.update(lluvia_textos()); D.update(pronostico_lluvia_textos()); D["sar_limite"] = sar_limite()
    fp = fecha_pronostico_dmh()
    REV = "16 de diciembre de 2026"  # boletin cuyas graficas se revisaron a mano (caudal casi plano, sin la crecida)
    if fp is None or fp.startswith("30 de noviembre"):
        D["dmh_prono"] = "El pronóstico oficial de la DMH sigue siendo el del 30-nov y no incluye esta subida."
        D["dmh_prono_obs"] = "el boletín de la DMH sigue siendo el del 30-nov (proyectaba caudal casi plano)"
        D["dmh_prono_lim"] = "El último pronóstico oficial de la DMH es del 30-nov y no incluye esta subida."
        D["dmh_corrida"] = "30-nov"
    elif fp == REV:
        D["dmh_prono"] = "El último pronóstico oficial de la DMH (16-dic) no refleja la crecida: proyecta un caudal casi plano en Concepción y Vallemí."
        D["dmh_prono_obs"] = "el último boletín de la DMH es del 16 de diciembre de 2026 y no refleja la crecida (caudal casi plano)"
        D["dmh_prono_lim"] = "El último pronóstico oficial de la DMH es del 16 de diciembre de 2026 y no refleja la crecida."
        D["dmh_corrida"] = "16-dic"
    else:
        D["dmh_prono"] = f"El último pronóstico oficial de la DMH es del {fp}."
        D["dmh_prono_obs"] = f"el último boletín de la DMH es del {fp}"
        D["dmh_prono_lim"] = f"El último pronóstico oficial de la DMH es del {fp}."
        m_ = re.match(r"(\d{1,2}) de (\w+) de \d{4}", fp)
        D["dmh_corrida"] = f"{int(m_.group(1))}-{AB[MESES.index(m_.group(2))]}" if m_ and m_.group(2) in MESES else fp
    D.update(subida_textos(n, cruces))
    # ---- Parana: cifras y textos que cambian con los datos ----
    D.update(parana_textos(fp, fp == REV))
    return D

if __name__ == "__main__":
    for k, v in calc().items(): print(k, "->", str(v)[:230].replace("\n", " "))
