import base64, pathlib
exec(open("scripts/_nuevo_head.py",encoding="utf8").read())
import sys; sys.path.insert(0,"scripts")
from kpis import kpis
_k = kpis()
sys.path.insert(0,'scripts')
from dinamico import calc
D = calc()
for _a,_v in (("%%FECHA_CORTA%%",D["fecha_corta"]),("%%FECHA_LARGA%%",D["fecha_larga"]),("%%NIVEL_TXT%%",_k["nivel_txt"]),("%%NIVEL%%",_k["nivel"]),("%%RANK%%",_k["rank"]),("%%SUBE_TXT%%",_k["sube_txt"]),("%%SUBE%%",_k["sube"]),("%%LLUVIA%%",_k["lluvia"]),("%%LLUVIA_VENT%%",D["lluvia_vent"])):
    HEAD = HEAD.replace(_a,_v); TAIL = TAIL.replace(_a,_v)
O = pathlib.Path("out")
def img(name, cap):
    ims = ""
    for t in ("dark", "light"):
        b = base64.b64encode((O / "fig" / t / name).read_bytes()).decode()
        ims += f'<img class="t-{t}" src="data:image/png;base64,{b}" alt="{cap}">'
    return f'<figure>{ims}{"<figcaption>"+cap+"</figcaption>" if cap else ""}</figure>'

_pf = pathlib.Path("out/fig/light/pronostico_lluvia.png")
PRONO = D["prono_bloque"].replace("{IMG}", img("pronostico_lluvia.png", "") if _pf.exists() else "") if D["prono_bloque"] and _pf.exists() else ""

MAP = pathlib.Path("out/mapa_block.html").read_text(encoding="utf-8")
html = HEAD + f"""<div class="box" id="resumen"><b>Datos</b><ul>
<li>{D['umbrales_cruzados']}</li>
<li>{D['datos_b2']}</li>
<li>El río estaba en ~1,7 m el 15 de noviembre. La subida arrancó el 22-nov, justo después de un temporal (21–25 nov) sobre las cuencas del Apa, Aquidabán, Ypané y el Chaco.</li>
<li>{D['lluvia_bullet']}</li>
<li>No viene de una onda del Pantanal alto. El agua se suma a lo largo del tramo medio. El tramo bajo del Pantanal (Porto Murtinho) está sobre lo normal, pero Ladário sube poco.</li>
<li>{D['par_resumen']}</li>
<li>{D['dmh_prono']}</li>
<li>{D['datos_est']}</li>
</ul></div>

<h2 id="magnitud">1. Nivel histórico del río Paraguay</h2>
<p>Hablamos del <b>nivel del río Paraguay en la estación Concepción</b>, medido en metros sobre la regla hidrométrica de la DMH (no es altura sobre el mar ni caudal). La serie diaria va del 4-oct-1909 al {D['fecha_corta']} ({D['n_registros']} registros, {D['n_faltantes']} días faltantes). Tomando el nivel más alto que alcanzó el río cada año, {D['anio']} ocupa hoy el {D['rank_txt']} lugar, y {D['pico_txt']}.</p>
<h3>Ranking de mayores niveles históricos del río Paraguay</h3>
{D['tabla_ranking']}
{img("maximos_anuales.png","")}
<h3>Umbrales oficiales de alerta</h3>
<p>{D['parrafo_umbrales']}</p>
<h3>¿Qué tan rara es esta crecida?</h3>
<p>{D['parrafo_rara']}</p>

<h2 id="subida">2. Cómo y cuándo subió</h2>
{img("hidrogramas.png","")}
<p>Durante la primera mitad de noviembre el río estuvo en aguas bajas, estable alrededor de 1,7 m. La subida empezó a notarse el 20-nov y se aceleró el 22-nov (2,40 m), justo después del temporal sobre la cuenca media. Entre el 22-nov y el 1-dic el nivel pasó de 2,40 a 6,14 m, a razón de entre 0,25 y 0,7 m por día, y ese 1-dic cruzó el umbral de Alerta (6 m). Después el ritmo se moderó (de 0,03 a 0,23 m por día): 6,78 m el 5-dic y 7,04 m el 9-dic, el día en que pasó el umbral Crítico (7 m). {D['sub_p1_fin']}</p>
<p>Es una subida excepcional. {D['sub_p2_a']} Aquel 2019 también tuvo un salto igual de brusco (unos 4,3 m en 10 días), pero el río se detuvo en 7,2 m; esta vez siguió subiendo semanas más.{D['sub_p2_b']}</p>

<h2 id="origen">3. ¿De dónde viene el agua?</h2>
<h3>3.1 Lluvia récord en la cuenca media</h3>
{img("lluvia_cpc.png","")}
<p>{D['lluvia_31']}</p>
<p><b>Observación:</b> CPC interpola pocas estaciones en esta región y los datos de 2026 son de tiempo casi real, por lo que cuando CPC los revise, las cifras podrían variar. Este análisis no incluye pluviómetros de la DMH, que permitirían fijar la cifra.</p>
{img("lluvia_vs_nivel.png","")}
<p>Las barras muestran la lluvia diaria promedio de seis puntos de la cuenca media (eje izquierdo) y las líneas, el nivel del río en cuatro estaciones (eje derecho). El río reacciona al temporal del 21 al 25 de noviembre y sigue subiendo con los episodios de lluvia de diciembre. En Vallemí faltan los datos del 22 al 25 de noviembre: ni la DMH ni SIAGUAPY los publicaron.</p>
<h3>3.2 Dónde se suma el agua</h3>
<p>{D['par_nivel32']} Si el agua viniera del Pantanal, la onda de crecida sería más alta en las estaciones cercanas a él (Bahía Negra) y se iría atenuando río abajo. Aquí ocurre lo contrario: la subida crece hacia el sur, lo que indica que el agua se suma a lo largo del tramo medio, por afluentes y escorrentía local. Midiendo la subida entre el 15-nov y el 15-dic, la mitad se completó el 25–28 nov en Vallemí/Concepción y el 3-dic en Asunción y Villeta, unos 6 días después. Según la DMH, Itá Enramada y Puerto Antequera alcanzaron su máximo registrado (series cortas).</p>
{img("estaciones.png","")}
<p>El gráfico muestra cuánto cambió el nivel de cada estación respecto al promedio del 1 al 10 de noviembre: a la izquierda, el río Paraguay (Concepción destacada) y a la derecha, el río Paraná, para compararlos. Todas las estaciones del Paraguay suben desde fines de noviembre. {D['par_32']}</p>
<h3>3.3 Pantanal (Brasil)</h3>
<p>Según el boletín del SGB de Brasil del 16-dic, el Pantanal alto está normal: Barra do Bugres y Cáceres están dentro de su rango normal (y bajo la mediana histórica de la fecha) y Ladário marca 155 cm, cuando lo normal va de 47 a 235 cm. Más al sur el panorama cambia: Porto Murtinho está <b>sobre lo normal, con una subida de 106 cm en 14 días</b>, y el afluente Miranda también. Esto coincide con una lluvia de mayo a noviembre 47 % superior al promedio en esa cuenca. La tabla de la DMH del 17-dic muestra la misma diferencia: Ladário marcaba 1,54 m y Porto Murtinho 6,93 m.</p>
<p><b>Conclusión:</b> el Pantanal alto no está enviando una gran onda de crecida. Lo que sube es el tramo bajo y sus afluentes, es decir, un efecto de la lluvia en la región y no del Pantanal alto.</p>
<h3>{D['par_titulo']}</h3>
<p>{D['par_34a']}</p>
<p>{D['par_34b_ini']} {D['par_34b_fin']}</p>

{MAP}
<h2 id="estimacion">4. ¿Hasta dónde podría subir en los próximos días? (estimación estadística)</h2>
<p>La estimación usa solo el <b>nivel diario de Concepción desde 1909</b> ({D['est_datos']} en que el río estaba sobre 5 m y subiendo). De cada uno se miró cuánto cambió el nivel 7 días después y cuánto más subió hasta su máximo de los 21 días siguientes. Con eso se ajustó una fórmula simple (regresión) que usa el nivel actual y cuánto subió en los últimos 3, 7 y 14 días, y se aplicó al {D['est_aplicar']}. Los rangos salen de los errores que el método cometió en {D['est_sit']}: situaciones parecidas a hoy (río sobre 6,5 m y subiendo más de 0,5 m en 7 días).</p>
<p><b>Cómo interpretar la tabla.</b> {D['interp_hoy']} La primera fila es el nivel de ese día futuro; la segunda es el máximo que alcanzaría en los próximos 21 días (nunca menor que el de hoy). El rango p10–p90 deja afuera el 10 % más bajo y el 10 % más alto de los errores del método. El momento del pico es lo más incierto: en situaciones parecidas pasó entre los {D['pico_dias_q1']} y los {D['pico_dias_q3']} días siguientes.</p>
{D['tabla_est']}
<p><b>Observación:</b></p>
<ul>
{D['est_obs_li']}
<li>El método {D['prono_obs3']}, ni incluye la onda de Ladário/Porto Murtinho, el nivel de Bahía Negra ni el Paraná.</li>
<li>Además, {D['dmh_prono_obs']}.</li>
</ul>
<p>Sirve como orden de magnitud: es probable que el río siga subiendo unos días, pero no hay base para fijar el pico.</p>
{PRONO}

<h2 id="limites">5. Límites del análisis</h2>
<ul>
<li>Es un análisis propio con datos públicos de la DMH, el MADES, NOAA y el satélite Sentinel-1, no un informe oficial.</li>
<li>El origen del agua (lluvia en la cuenca media) se dedujo comparando estaciones y lluvia. No hay datos de caudal de los afluentes (Apa, Aquidabán, Ypané) para confirmarlo.</li>
<li>La lluvia sale de un análisis con pocos pluviómetros en esta región. No se usaron pluviómetros de la DMH, que permitirían fijar las cifras exactas.</li>
<li>La estimación del nivel a 7 días y del pico es un orden de magnitud: usa solo el historial de Concepción, hay pocas crecidas parecidas a la actual y {D['prono_limite']}.</li>
<li>{D['sar_limite']}</li>
<li>{D['dmh_prono_lim']} Además, faltan los datos de Vallemí del 22 al 25-nov.</li>
</ul>

<h2 id="fuentes">6. Fuentes</h2>
<ul>
<li>MADES, <a href="https://siaguapy.mades.gov.py/historico-datos/8/concepcion">SIAGUAPY, histórico de nivel en Concepción</a> (umbrales de alerta; su serie 2021–2026 es idéntica a la de la DMH en los 1.827 días comparados, porque ambas vienen de la misma fuente: Armada/ANNP/DMH-DINAC)</li>
<li>DMH, nivel de río: <a href="https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php">estaciones convencionales</a> · <a href="https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086134">serie de Concepción</a> · <a href="https://www.meteorologia.gov.py/pronostico-de-caudales/">pronóstico de caudales (corrida del {D['dmh_corrida']})</a></li>
<li>SGB Brasil: <a href="https://sace.sgb.gov.br/boletins.php?idbacia=2">boletines del río Paraguay (Pantanal)</a> · ANA: telemetría de Ladário (código 66070004)</li>
<li>NOAA CPC: análisis global de precipitación basado en pluviómetros · ERA5 vía Open-Meteo · <a href="https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt">índice ONI</a></li>
<li>Sentinel-1 (ESA/Copernicus) vía Microsoft Planetary Computer · edificios de OpenStreetMap</li></ul>
""" + TAIL
pathlib.Path("out/informe_crecida_concepcion.html").write_text(html, encoding="utf-8")
print(len(html) // 1024, "KB")
