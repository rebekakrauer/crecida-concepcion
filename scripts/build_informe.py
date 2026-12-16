import base64, pathlib
exec(open("scripts/_nuevo_head.py",encoding="utf8").read())
import sys; sys.path.insert(0,"scripts")
from kpis import kpis
_k = kpis()
sys.path.insert(0,'scripts')
from dinamico import calc
D = calc()
for _a,_v in (("%%FECHA_CORTA%%",D["fecha_corta"]),("%%FECHA_LARGA%%",D["fecha_larga"]),("%%NIVEL_TXT%%",_k["nivel_txt"]),("%%NIVEL%%",_k["nivel"]),("%%RANK%%",_k["rank"]),("%%SUBE_TXT%%",_k["sube_txt"]),("%%SUBE%%",_k["sube"]),("%%LLUVIA%%",_k["lluvia"])):
    HEAD = HEAD.replace(_a,_v); TAIL = TAIL.replace(_a,_v)
O = pathlib.Path("out")
def img(name, cap):
    ims = ""
    for t in ("dark", "light"):
        b = base64.b64encode((O / "fig" / t / name).read_bytes()).decode()
        ims += f'<img class="t-{t}" src="data:image/png;base64,{b}" alt="{cap}">'
    return f'<figure>{ims}{"<figcaption>"+cap+"</figcaption>" if cap else ""}</figure>'

MAP = pathlib.Path("out/mapa_block.html").read_text(encoding="utf-8")
html = HEAD + f"""<div class="box" id="resumen"><b>Datos</b><ul>
<li>{D['umbrales_cruzados']}</li>
<li>{D['datos_b2']}</li>
<li>El río estaba en ~1,7 m el 15 de noviembre. La subida arrancó el 22-nov, justo después de un temporal (21–25 nov) sobre las cuencas del Apa, Aquidabán, Ypané y el Chaco.</li>
<li>Con datos basados en pluviómetros (NOAA CPC) la lluvia del 15-nov al 13-dic fue <b>récord de 36 años en 7 de 8 puntos</b>.</li>
<li>No viene de una onda del Pantanal alto. El agua se suma a lo largo del tramo medio. El tramo bajo del Pantanal (Porto Murtinho) está sobre lo normal, pero Ladário sube poco.</li>
<li>El Paraná no está influyendo en esta subida. Un Paraná muy alto actúa como un "tapón": frena la salida del río Paraguay y hace subir su nivel hacia atrás, sobre todo en el sur. Hasta ahora ocurre lo contrario: en la confluencia el Paraná está 0,75 m por debajo de su máximo de octubre (7,85 m a 7,10 m), así que no hay efecto tapón relevante sobre la zona sur del río Paraguay. Conviene vigilarlo, porque en los últimos dos días empezó a subir.</li>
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
<p>Durante la primera mitad de noviembre el río estuvo en aguas bajas, estable alrededor de 1,7 m. La subida empezó a notarse el 20-nov y se aceleró el 22-nov (2,40 m), justo después del temporal sobre la cuenca media. Entre el 22-nov y el 1-dic el nivel pasó de 2,40 a 6,14 m, a razón de entre 0,25 y 0,7 m por día, y ese 1-dic cruzó el umbral de Alerta (6 m). Después el ritmo se moderó (de 0,03 a 0,23 m por día): 6,78 m el 5-dic y 7,04 m el 9-dic, el día en que pasó el umbral Crítico (7 m). Con las lluvias de la semana siguiente volvió a tomar ritmo, de 0,1 a 0,2 m por día, hasta llegar a 7,42 m el 12-dic, 7,69 m el 14-dic, 7,87 m el 15-dic y 8,10 m el 16-dic, cuando pasó el umbral de Desastre (8 m).</p>
<p>Es una subida excepcional. En los 30 días hasta el 16-dic el nivel aumentó 6,4 m, mientras que el mayor aumento en 30 días registrado antes era de 4,7 m (enero de 1971). En 14 días llegó a subir 4,9 m (el 3-dic), por encima del récord anterior de 4,6 m, de marzo de 2019. Aquel 2019 también tuvo un salto igual de brusco (unos 4,3 m en 10 días), pero el río se detuvo en 7,2 m; esta vez siguió subiendo semanas más. Además es una crecida fuera de temporada: para un 16 de diciembre, el valor más alto de toda la serie era 6,77 m (2015), y hoy hay 1,3 m más.</p>

<h2 id="origen">3. ¿De dónde viene el agua?</h2>
<h3>3.1 Lluvia récord en la cuenca media</h3>
{img("lluvia_cpc.png","")}
<p>En Vallemí cayeron 853 mm (el máximo previo era 436 mm), en el Chaco 651 mm y en Concepción 541 mm; lo normal para esas 4 semanas es 145–184 mm. Solo Bahía Negra, el punto más al norte, no marcó récord (187 mm).</p>
<p><b>Observación:</b> CPC interpola pocas estaciones en esta región y los datos de 2026 son de tiempo casi real, por lo que cuando CPC los revise, las cifras podrían variar. Faltan pluviómetros de la DMH para fijar la cifra.</p>
{img("lluvia_vs_nivel.png","")}
<p>Las barras muestran la lluvia diaria promedio de seis puntos de la cuenca media (eje izquierdo) y las líneas, el nivel del río en cuatro estaciones (eje derecho). El río reacciona al temporal del 21 al 25 de noviembre y sigue subiendo con los episodios de lluvia de diciembre. En Vallemí faltan los datos del 22 al 25 de noviembre: ni la DMH ni SIAGUAPY los publicaron.</p>
<h3>3.2 Dónde se suma el agua</h3>
<p>Desde el 15-nov el nivel subió +1,7 m en Bahía Negra, +3,6 m en Fuerte Olimpo, +5,0 m en Vallemí y +6,5 m en Concepción. Si el agua viniera del Pantanal, la onda de crecida sería más alta en las estaciones cercanas a él (Bahía Negra) y se iría atenuando río abajo. Aquí ocurre lo contrario: la subida crece hacia el sur, lo que indica que el agua se suma a lo largo del tramo medio, por afluentes y escorrentía local. La mitad de la subida se completó el 25–28 nov en Vallemí/Concepción y el 3-dic en Asunción y Villeta, unos 6 días después. Según la DMH, Itá Enramada y Puerto Antequera alcanzaron su máximo registrado (series cortas).</p>
{img("estaciones.png","")}
<p>El gráfico muestra cuánto cambió el nivel de cada estación respecto al promedio del 1 al 10 de noviembre: a la izquierda, el río Paraguay (Concepción destacada) y a la derecha, el río Paraná, para mostrar que no influye. Todas las estaciones del Paraguay suben desde fines de noviembre. El Paraná, en cambio, no muestra una subida parecida, por lo que no está influyendo en esta crecida. Un Paraná muy alto actuaría como un "tapón": frenaría la salida del río Paraguay y haría subir su nivel hacia atrás, sobre todo en el sur. Hasta ahora ocurre lo contrario, porque en la confluencia (Paso de Patria) el Paraná está 0,75 m por debajo de su máximo de octubre. Aguas arriba, Ayolas repunta al final y ya está casi en su máximo de octubre (12 cm por debajo).</p>
<h3>3.3 Pantanal (Brasil)</h3>
<p>Según el boletín del SGB de Brasil del 9-dic, el Pantanal alto está normal: Barra do Bugres y Cáceres están dentro de su rango normal y Ladário marca 136 cm, cuando lo normal va de 46 a 234 cm. Más al sur el panorama cambia: Porto Murtinho está <b>sobre lo normal, con una subida de 140 cm en 14 días</b>, y los afluentes Miranda y Aquidauana también. Esto coincide con una lluvia de mayo a noviembre 47 % superior al promedio en esa cuenca. La tabla de la DMH muestra la misma diferencia: Ladário marcaba 1,52 m el 14-dic (apenas +16 cm desde el 9-dic) y Porto Murtinho 6,45 m.</p>
<p><b>Conclusión:</b> el Pantanal alto no está enviando una gran onda de crecida. Lo que sube es el tramo bajo y sus afluentes, es decir, un efecto de la lluvia en la región y no del Pantanal alto.</p>
<h3>3.4 El Paraná no está influyendo en esta subida</h3>
<p>Un río grande como el Paraná puede actuar como un "tapón" para el Paraguay (en hidráulica se llama remanso): si el Paraná está muy alto en la confluencia (cerca de Paso de Patria), el Paraguay desagua más lento y su nivel sube hacia atrás, sobre todo en el tramo sur. Hasta ahora no es el caso: en la confluencia el Paraná está <b>0,75 m por debajo</b> de su máximo de octubre (7,85 m el 23-oct a 7,10 m el 16-dic) y durante la crecida (15-nov a 16-dic) subió solo 0,3 m. Por eso no está agregando un efecto tapón relevante a la zona sur del río Paraguay. Humaitá, la estación del Paraguay más cercana a la unión, subió solo 0,8 m desde el 15-nov, mientras Concepción, a unos 800 km aguas arriba, subió 6,5 m. Pilar y Alberdi sí subieron (1,5 y 2,7 m), en coincidencia con la onda que baja por el propio Paraguay.</p>
<p>Para vigilar: en los últimos dos días el Paraná empezó a subir. Paso de Patria subió 0,6 m (0,4 m el 15-dic y 0,2 m el 16-dic) y, aguas arriba, Ayolas subió 0,4 m solo el 16-dic y ya está a 12 cm de su máximo de octubre. Si esa subida continúa, el Paraná sí podría frenar el desagüe del tramo bajo del Paraguay. El modelo de la DMH proyecta unos 31.000 m³/s en Ayolas a inicios de febrero de 2027 (corrida del 30-nov, que ya falló en el tramo medio).</p>

{MAP}
<h2 id="estimacion">4. ¿Hasta dónde podría subir en los próximos días? (estimación estadística)</h2>
<p>La estimación se hizo con datos del propio historial de la DMH: el nivel diario de Concepción y de dos estaciones aguas arriba (Vallemí y Fuerte Olimpo) entre 2005 y 2026. Tomando de ese historial los {D['est_datos']}, en que Concepción estaba sobre 5 m y subiendo, y mirando cuánto cambió el nivel 7 y 14 días después. Con eso se puede ajustar una fórmula simple (regresión lineal) que usa el nivel y la subida de los últimos 3 días en las tres estaciones y aplicarla al {D['est_aplicar']}.</p>
<p><b>Cómo interpretar la tabla.</b> {D['interp_hoy']} La tabla dice cuál es la probabilidad de que el nivel <i>de ese día futuro</i> (no el pico) esté por encima de cada valor. El rango p10–p90 deja afuera el 10 % más bajo y el 10 % más alto de los errores que el método cometió en el pasado.</p>
{D['tabla_est']}
<p><b>Observación:</b> (1) el resultado cambia según los años que se usen; (2) solo hay {D['n_anios_est']} años de crecidas comparables y {D['obs_vallemi']}; (3) no sabe si seguirá lloviendo, ni incluye la onda de Ladário/Porto Murtinho ni el Paraná; (4) {D['dmh_prono_obs']}. Sirve como orden de magnitud: es probable que el río siga subiendo unos días, pero no hay base para fijar un pico.</p>

<h2 id="limites">5. Límites del análisis</h2>
<ul>
<li>Es un análisis propio con datos públicos de la DMH, el MADES, NOAA y el satélite Sentinel-1, no un informe oficial.</li>
<li>El origen del agua (lluvia en la cuenca media) se dedujo comparando estaciones y lluvia. No hay datos de caudal de los afluentes (Apa, Aquidabán, Ypané) para confirmarlo.</li>
<li>La lluvia sale de un análisis con pocos pluviómetros en esta región. Faltan los pluviómetros de la DMH para fijar las cifras exactas.</li>
<li>La estimación a 7 y 14 días es un orden de magnitud: depende de los años elegidos, usa pocos años comparables y no incluye lluvia futura.</li>
<li>La zona inundada sale de una sola imagen del 12-dic. Detecta agua abierta, tiene cobertura parcial en algunos tramos y el río siguió subiendo después.</li>
<li>{D['dmh_prono_lim']} Además, faltan los datos de Vallemí del 22 al 25-nov.</li>
<li>La prensa cita 7,88 m como máximo de 2019, pero la DMH registra 7,20 m (27-mar-2019). Se usó la serie de la DMH.</li>
</ul>

<h2 id="fuentes">6. Fuentes</h2>
<ul>
<li>MADES, <a href="https://siaguapy.mades.gov.py/historico-datos/8/concepcion">SIAGUAPY, histórico de nivel en Concepción</a> (umbrales de alerta; su serie 2021–2026 es idéntica a la de la DMH en los 1.827 días comparados, porque ambas vienen de la misma fuente: Armada/ANNP/DMH-DINAC)</li>
<li>DMH, nivel de río: <a href="https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php">estaciones convencionales</a> · <a href="https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086134">serie de Concepción</a> · <a href="https://www.meteorologia.gov.py/pronostico-de-caudales/">pronóstico de caudales (corrida del 30-nov)</a></li>
<li>SGB Brasil: <a href="https://sace.sgb.gov.br/boletins.php?idbacia=2">boletines del río Paraguay (Pantanal)</a> · ANA: telemetría de Ladário (código 66070004)</li>
<li>NOAA CPC: análisis global de precipitación basado en pluviómetros · ERA5 vía Open-Meteo · <a href="https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt">índice ONI</a></li>
<li>Sentinel-1 (ESA/Copernicus) vía Microsoft Planetary Computer · edificios de OpenStreetMap</li></ul>
""" + TAIL
pathlib.Path("out/informe_crecida_concepcion.html").write_text(html, encoding="utf-8")
print(len(html) // 1024, "KB")
