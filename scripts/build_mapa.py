import json,base64,pandas as pd,pathlib,glob
D="datos/raw/"
# ---- capa de inundacion de Concepcion (preparada una vez con preparar_capa_concepcion.py)
_c=json.load(open("datos/capas/concepcion.json")); b,l,t,r=_c["bounds"]
png=base64.b64encode(open("datos/capas/concepcion.png","rb").read()).decode()
# ---- estaciones
est=json.load(open(D+"siaguapy_estaciones.json",encoding="utf8"))
dm=pd.read_csv(D+"dmh_estaciones.csv",index_col=0,parse_dates=True)
alias={"Rosario":"rosario","Pto. Antequera":"antequera","Villeta":"villeta","Asunción":"asuncion","Alberdi":"alberdi","Pilar":"pilar","Paso de Patria":"paso_de_patria_parana",
       "Isla Margarita":"isla_margarita","Fuerte Olimpo":"fuerte_olimpo","Bahía Negra":"bahia_negra","Vallemí":"vallemi","Concepción":"concepcion","Itá Enramada":"ita_enramada","Humaitá":"humaita","Ayolas":"ayolas_parana"}
MESES=["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]
def fdt(ts):
    ts=pd.Timestamp(ts); return f"{ts.day}-{MESES[ts.month-1]}-{ts.year}"
import unicodedata
def _k(x): return "".join(c for c in unicodedata.normalize("NFD",x) if unicodedata.category(c)!="Mn").lower()
_up=pd.read_csv(D+"dmh_aguas_arriba_largo.csv",index_col=0,parse_dates=True)
LARGAS={"concepcion":pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m.dropna(),
        "vallemi":_up.vallemi.dropna(),"fuerte olimpo":_up.fuerte_olimpo.dropna(),"bahia negra":_up.bahia_negra.dropna()}
rows=[]
for e in est:
    if e["lat"] is None: continue
    FIX={"Vallem":"Vallemí","Concepci":"Concepción","Asunci":"Asunción","Humait":"Humaitá","Salto del Guair":"Salto del Guairá","San Cosme":"San Cosme y San Damián","Encarnaci":"Encarnación","Ita Cor":"Itá Corá","Ita Piru":"Itá Pirú","Ita Enramada":"Itá Enramada","Bahia Negra":"Bahía Negra","Panchito":"Panchito López","Puerto Antequera":"Pto. Antequera"}
    nm=next((v for k_,v in FIX.items() if e["nombre"].startswith(k_)),e["nombre"])
    lv=e["ultimo"]; fecha=fdt(pd.to_datetime(e["fecha"],unit="ms"))
    k=alias.get(nm)
    if k and k in dm:   # si la DMH tiene un dato mas reciente que SIAGUAPY (o SIAGUAPY no responde), se usa el de la DMH
        s=dm[k].dropna()
        if len(s) and (lv is None or s.index[-1]>pd.to_datetime(e["fecha"],unit="ms").normalize()): lv=float(s.iloc[-1]); fecha=fdt(s.index[-1])
    if lv is None or e["lat"]>-19.5 and "Ladario" in nm: continue
    st="Sin umbral oficial"; col="#8a8a8a"; hist=""
    if e["desastre"] is not None:
        if lv>=e["desastre"]: st,col="Desastre","#ee6a5f"
        elif lv>=e["critico"]: st,col="Crítico","#e06000"
        elif lv>=e["alerta"]: st,col="Alerta","#d4b000"
        else: st,col="Normal","#2e9d4f"
    so=st      # estado oficial (umbrales SIAGUAPY), aparte del estado del mapa
    sl=LARGAS.get(_k(nm))
    if sl is not None and len(sl)>0 and sl.index[0].year<=2010 and lv>=float(sl.max())-1e-9:   # nivel actual = el mas alto de toda su serie
        st,col="Máx. histórico","#c00000"; hist=f"Es el nivel más alto de su serie (desde {sl.index[0].year})."
    rows.append(dict(n=nm,lat=e["lat"],lon=e["lon"],lv=lv,f=fecha,st=st,so=so,c=col,h=hist,u=[e["alerta"],e["critico"],e["desastre"]],par=("Paraguay" if int(e["id"])<=16 else "Paraná")))
json.dump(rows,open("datos/estado_estaciones.json","w",encoding="utf8"),ensure_ascii=False)
print([ (r["n"],r["lv"],r["st"]) for r in rows])
TR=[]
NOM={"bahia_negra":"Bahía Negra","norte_olimpo":"Norte de Fuerte Olimpo","fuerte_olimpo":"Fuerte Olimpo","isla_margarita":"Isla Margarita","vallemi":"Vallemí","sur_vallemi":"Sur de Vallemí","norte_concepcion":"Norte de Concepción","rosario":"Rosario","antequera":"Pto. Antequera","asuncion_norte":"Norte de Asunción","asuncion":"Asunción","villeta":"Villeta","alberdi":"Alberdi","concepcion":"Concepción"}
for f in glob.glob(D.replace("raw/","sar/")+"*.json"):
    d=json.load(open(f,encoding="utf8")); d["p"]=base64.b64encode(open(f.replace(".json",".png"),"rb").read()).decode(); TR.append(d)
_nuevo_conc=any(d["nombre"]=="concepcion" and d["fecha_inundacion"]>"2026-12-12" for d in TR)
TR=[d for d in TR if d["nombre"]!="concepcion" or _nuevo_conc]      # si no hay imagen mas reciente, sigue la capa de alta resolucion del 12-dic
TR.sort(key=lambda d:-d["bounds"][0])
NTR=len(TR)+(0 if _nuevo_conc else 1)      # la capa de alta resolucion de Concepcion cuenta como un tramo mas
tjs=json.dumps([dict(b=d["bounds"],p=d["p"]) for d in TR])
_multi=len({d["fecha_inundacion"] for d in TR})>1
def _fc(x): x=pd.Timestamp(x); return f"{x.day}-{MES0[x.month-1]}"
MES0=["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]
filas="".join(f"<tr><td>{NOM[d['nombre']]}</td>"+(f"<td class='n'>{_fc(d['fecha_inundacion'])}</td>" if _multi else "")+f"<td class='n'>{d['km2_nueva']:.0f}</td><td class='n'>{d['pct_valido']} %</td></tr>" for d in TR)
MES=["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]
def fd(x):
    x=pd.Timestamp(x); return f"{x.day}-{MES[x.month-1]}-{x.year}"
F_NIV=fd(dm.dropna(how="all").index.max())
_conc=pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m.dropna()
FECHAS=sorted({d["fecha_inundacion"] for d in TR}); REFS=sorted({d["fecha_referencia"] for d in TR})
def _niv(f): return f"{_conc[pd.Timestamp(f)]:.2f}".replace(".",",")
def _y(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" y "+xs[-1]
F_SAR=_y([fd(f) for f in FECHAS]); F_REF=_y([fd(f) for f in REFS]); F_SAR_C=_y([_fc(f) for f in FECHAS])
_ult_sar=FECHAS[-1]
js=json.dumps(rows,ensure_ascii=False)
_par=[NOM[d['nombre']] for d in TR if d['pct_valido']<80]
if _multi:
    BUL1=("<b>Zona inundada</b> en "+str(NTR)+" tramos del río Paraguay, de Bahía Negra a Alberdi, calculada con radar Sentinel-1. Cada tramo usa la imagen más reciente que lo cubre: "
          +_y([f"{_fc(f)} (río en {_niv(f)} m en Concepción)" for f in FECHAS])+". Se compara con una imagen de referencia de la misma órbita ("+F_REF+"): \"agua nueva\" es lo que era agua en la imagen y no en la referencia. No es un producto oficial ni está validado en terreno.")
else:
    BUL1=(f"<b>Zona inundada del {_fc(FECHAS[0])}</b> (río en {_niv(FECHAS[0])} m en Concepción) en {NTR} tramos del río Paraguay, de Bahía Negra a Alberdi. Se calculó con radar Sentinel-1 comparando con el {_fc(REFS[0])}: \"agua nueva\" es lo que era agua el {_fc(FECHAS[0])} y no el {_fc(REFS[0])}. No es un producto oficial ni está validado en terreno.")
_c=next((d for d in TR if d["nombre"]=="concepcion" and "edif_sobre_agua" in d),None)
BUL3=(f"En el tramo de Concepción (imagen del {_fc(_c['fecha_inundacion'])}), {_c['edif_sobre_agua']} construcciones dibujadas en OpenStreetMap (el mapa colaborativo abierto) quedaron sobre agua nueva y {_c['edif_cerca_agua']} a menos de unos 70 m. La cifra real puede ser mayor, porque no todas las construcciones están dibujadas en ese mapa."
      if _c else "En el tramo de Concepción, 4 construcciones dibujadas en OpenStreetMap (el mapa colaborativo abierto) quedaron sobre agua nueva y 172 a menos de 50 m. La cifra real puede ser mayor, porque no todas las construcciones están dibujadas en ese mapa.")
BUL4=("Los tramos de "+_y(_par)+" tienen cobertura parcial (la escena no cubre todo el cuadro)." if _par else "Todos los tramos tienen cobertura casi completa.")
block=f'''<h3 id="mapa">3.5 Mapa de estaciones y zona inundada</h3>
<p class="mapnote">Haz clic en cada estación para ver su último nivel y sus umbrales. Con el control de capas (arriba a la derecha) puedes ocultar o mostrar la zona inundada. Imágenes Sentinel-1, {NTR} tramos del río. Los puntos grises son estaciones sin umbral oficial publicado; las coordenadas vienen de SIAGUAPY y pueden ser aproximadas. «Máx. histórico» (rojo intenso) marca las estaciones cuyo nivel actual es el más alto de toda su serie, y solo se aplica a las que tienen más de 15 años de datos (Concepción desde 1909; Vallemí, Fuerte Olimpo y Bahía Negra desde 2005): en las demás solo hay 5 años y no se puede afirmar un máximo histórico.</p>
<div id="mapa-est"></div>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
(function(){{
var E={js};
var map=L.map("mapa-est",{{maxBoundsViscosity:1}});window.mapaEst=map;
var tramo=E.filter(function(e){{return e.par=="Paraguay"&&e.lat>-25.6;}}).map(function(e){{return [e.lat,e.lon];}});
var PY=L.latLngBounds([-27.7,-62.7],[-19.2,-54.2]);   // todo el territorio de Paraguay: es el maximo alejamiento permitido
function encuadrar(){{
  map.setMinZoom(0);map.setMaxBounds(null);
  map.fitBounds(tramo,{{padding:[30,30],animate:false}});       // vista inicial: las estaciones del rio Paraguay
  map.setMinZoom(map.getBoundsZoom(PY,false));map.setMaxBounds(PY.pad(0.1));
}}
encuadrar();
var _rz;window.addEventListener("resize",function(){{clearTimeout(_rz);_rz=setTimeout(encuadrar,250);}});
L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",{{maxZoom:18,attribution:"© OpenStreetMap"}}).addTo(map);
var over=L.layerGroup().addTo(map);
L.imageOverlay("data:image/png;base64,{png}",[[{b},{l}],[{t},{r}]],{{opacity:.9}}).addTo(over);
var T={tjs};
T.forEach(function(t){{L.imageOverlay("data:image/png;base64,"+t.p,[[t.b[0],t.b[1]],[t.b[2],t.b[3]]],{{opacity:.9}}).addTo(over);}});
var g=L.layerGroup().addTo(map);
E.forEach(function(e){{
  var m=L.circleMarker([e.lat,e.lon],{{radius:e.n.indexOf("Concepci")==0?11:8,color:"#ffffff",weight:1.5,fillColor:e.c,fillOpacity:.95}}).addTo(g);
  var u=e.u[0]!==null?("<br>Umbrales: alerta "+e.u[0]+" m · crítico "+e.u[1]+" m · desastre "+e.u[2]+" m"):"";
  m.bindPopup("<b>"+e.n+"</b> ("+e.par+")<br>Nivel: "+e.lv.toFixed(2)+" m ("+e.f+")<br>Estado: <b>"+e.st+"</b>"+(e.h?"<br>"+e.h:"")+u);
  m.bindTooltip(e.n+" "+e.lv.toFixed(2)+" m");
}});
L.control.layers(null,{{"Estaciones DMH (color = estado)":g,"Zona inundada (Sentinel-1, {F_SAR_C})":over}},{{collapsed:false}}).addTo(map);
var lg=L.control({{position:"bottomleft"}});
lg.onAdd=function(){{var d=L.DomUtil.create("div");d.className="mbox";d.style.maxWidth="270px";
 d.innerHTML="<b>Estado oficial de la estación (SIAGUAPY)</b><br><span style='color:#2e9d4f'>●</span> Normal <span style='color:#d4b000'>●</span> Alerta <span style='color:#e06000'>●</span> Crítico <span style='color:#ee6a5f'>●</span> Desastre <span style='color:#c00000'>●</span> <b>Máx. histórico</b> <span style='color:#8a8a8a'>●</span> Sin umbral<hr style='margin:6px 0;border:0;border-top:1px solid rgba(128,128,128,.4)'><b>Manchas del satélite (Sentinel-1)</b><br><span style='display:inline-block;width:12px;height:12px;background:rgb(230,30,30);vertical-align:middle'></span> <b>Roja:</b> agua nueva. Había tierra o vegetación en la imagen de referencia ({F_REF}) y había agua en la imagen del {F_SAR}: zona que se inundó.<br><span style='display:inline-block;width:12px;height:12px;background:rgb(30,90,230);vertical-align:middle'></span> <b>Azul:</b> agua que ya estaba en la imagen de referencia ({F_REF}): cauce normal del río, lagunas y esteros permanentes.";return d;}};
lg.addTo(map);
var up=L.control({{position:'bottomright'}});
up.onAdd=function(){{var d=L.DomUtil.create('div');d.className='mbox';d.style.maxWidth='230px';d.innerHTML='<b>Última actualización</b><br>Niveles de estaciones: {F_NIV}<br>Zona inundada: {'imágenes del' if _multi else 'imagen del'} {F_SAR}';return d;}};
up.addTo(map);
}})();
</script>
<ul class="mapfacts">
<li>{BUL1}</li>
<li>Si hay vegetación o zonas urbanas inundadas, el satélite podría no detectarlas; lo que seguramente detecta es el agua abierta.</li>
<li>{BUL3}</li>
<li>{BUL4}</li></ul>
<p class="mapnote">Cada tramo es un cuadro de unos 44 × 44 km analizado por separado. La primera columna es el tramo, la segunda los km² de agua nueva (mancha roja) y la tercera qué porcentaje del cuadro tenía imagen de satélite.</p>
<table class="tabla-tramos"><tr><th>Tramo (norte a sur)</th>{'<th class="n">Imagen</th>' if _multi else ''}<th class="n">Agua nueva (km²)</th><th class="n">% del cuadro con imagen</th></tr>{filas}{'' if _nuevo_conc else '<tr><td>Concepción (tramo analizado antes, con mayor resolución)</td>'+('<td class="n">12-dic</td>' if _multi else '')+'<td class="n">67</td><td class="n">76 %</td></tr>'}</table>
<p class="srcnote">Fuentes: estaciones y umbrales, MADES/SIAGUAPY; niveles, DMH-DINAC (cada estación muestra la fecha de su último dato); zona inundada, Sentinel-1 (ESA/Copernicus, vía Microsoft Planetary Computer); mapa base, OpenStreetMap. Elaboración propia.</p>
'''
pathlib.Path("out/mapa_block.html").write_text(block,encoding="utf-8")
bs=pathlib.Path("scripts/build_informe.py").read_text(encoding="utf8")
if "{MAP}" not in bs:
    bs=bs.replace('html = f"""<!DOCTYPE html>','MAP = pathlib.Path("out/mapa_block.html").read_text(encoding="utf-8")\nhtml = f"""<!DOCTYPE html>',1)
    assert "<h2>5. ¿Hasta dónde" in bs
    bs=bs.replace("<h2>5. ¿Hasta dónde","{MAP}\n<h2>5. ¿Hasta dónde",1)
    pathlib.Path("scripts/build_informe.py").write_text(bs,encoding="utf8")
print("bloque ok",len(block)//1024,"KB")
