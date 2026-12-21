HEAD = r'''<!DOCTYPE html>
<html lang="es" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="Ing. Rebeka Rojas, Ing. Victor Robles">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cpath d='M4 18q7.5-9 15 0t15 0t15 0t15 0' fill='none' stroke='%231f78d1' stroke-width='9' stroke-linecap='round'/%3E%3Cpath d='M4 34q7.5-9 15 0t15 0t15 0t15 0' fill='none' stroke='%231f78d1' stroke-width='9' stroke-linecap='round'/%3E%3Cpath d='M4 50q7.5-9 15 0t15 0t15 0t15 0' fill='none' stroke='%2373b3ee' stroke-width='9' stroke-linecap='round'/%3E%3C/svg%3E">
<title>Crecida del río Paraguay en Concepción — análisis al %%FECHA_CORTA%%</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:ital,wght@0,300;0,400;0,700;1,400&display=swap" rel="stylesheet">
<script>try{var t=localStorage.getItem("tema");if(t)document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>
<style>
:root{--cyan:#00b2e3;--cyan-d:#0090bd;--title:#0a4782;--th:#0a4782;--ink:#2b3440;--muted:#5d6b7a;--bg:#f3f7fb;--card:#fff;--line:#d3e1f0;--frame:#cfe0f3;--td:#fff;--tdc:#3d3d3d;--code:#e9f1f9;--pill:#9aa8bb;--warn:#fff4dc;--warn-line:#e8c470;--dots:rgba(10,71,130,.045);--shadow:rgba(10,71,130,.07)}
[data-theme=dark]{--title:#8ec9f5;--th:#0a4782;--ink:#dfe8f2;--muted:#9fb3c8;--bg:#0c1722;--card:#14263a;--line:#27435f;--frame:#1b3a5a;--td:#10202f;--tdc:#dfe8f2;--code:#10202f;--pill:#4f6783;--warn:#3a2f10;--warn-line:#8a6d1f;--dots:rgba(142,201,245,.05);--shadow:rgba(0,0,0,.35)}
*{box-sizing:border-box} html{scroll-behavior:smooth;scroll-padding-top:24px}
body{margin:0;color:var(--ink);font:17px/1.62 "Roboto Condensed","Arial Narrow",system-ui,sans-serif;background-color:var(--bg);background-image:radial-gradient(circle at 20px 20px,var(--dots) 2px,transparent 3px);background-size:44px 44px}
/* estructura */
.layout{max-width:1560px;margin:0 auto;padding:24px 20px 0;display:grid;grid-template-columns:250px minmax(0,1fr);gap:36px;align-items:start}
.side{position:sticky;top:24px}
.menu-btn{position:fixed;top:14px;left:16px;z-index:80;width:46px;height:46px;border-radius:50%;border:0;background:var(--cyan);cursor:pointer;display:grid;place-items:center;box-shadow:0 4px 14px rgba(0,60,100,.3)}
.menu-btn:hover{background:var(--cyan-d)}
.backdrop{display:none}
.theme-btn{position:fixed;top:14px;right:16px;z-index:80;width:46px;height:46px;border-radius:50%;border:0;background:var(--cyan);color:#fff;font-size:21px;line-height:1;cursor:pointer;display:grid;place-items:center;box-shadow:0 4px 14px rgba(0,60,100,.3)}
.theme-btn:hover{background:var(--cyan-d)}
.menu-title{color:#fff;text-align:center;text-transform:uppercase;letter-spacing:.14em;font-size:17px;padding:4px 36px 12px;margin-bottom:6px;border-bottom:1px solid rgba(255,255,255,.4)}
@media(min-width:941px){body.menu-closed .layout{grid-template-columns:minmax(0,1fr);padding-top:68px}body.menu-closed .side{display:none}body:not(.menu-closed) .menu-btn{display:none}}
body.menu-open .menu-btn{display:none}
.menu-close{position:absolute;top:10px;right:10px;width:34px;height:34px;border-radius:50%;border:0;background:rgba(255,255,255,.22);cursor:pointer;display:grid;place-items:center}
.menu-close:hover{background:rgba(255,255,255,.38)}
.side-panel{background:var(--cyan);border-radius:24px;padding:18px 14px 12px;color:#fff;max-height:calc(100vh - 96px);overflow:auto;scrollbar-width:none;position:relative}
.side-panel::-webkit-scrollbar,.side::-webkit-scrollbar{display:none}
.side-panel h2{all:unset;display:block;text-align:center;font-size:20px;letter-spacing:.12em;text-transform:uppercase;margin:4px 0 12px;font-weight:400}
.side-panel ul{list-style:none;margin:0;padding:0}
.side-panel a{display:block;color:#fff;text-decoration:none;padding:6px 12px;border-radius:12px;font-size:16px;line-height:1.25}
.side-panel a:hover{background:rgba(255,255,255,.2)} .side-panel a.on{background:#fff;color:var(--title);font-weight:700}
.side-btn{display:block;margin-top:12px;background:var(--cyan);color:#fff;text-align:center;text-decoration:none;font-size:20px;letter-spacing:.12em;padding:9px;border-radius:999px}
.side-btn:hover{background:var(--cyan-d)}
main{min-width:0;padding-bottom:70px}
/* títulos */
h1{font-size:clamp(26px,3.6vw,36px);line-height:1.15;margin:0 0 6px;color:var(--title);text-transform:uppercase;font-weight:400;letter-spacing:.02em}
.subtit{color:var(--title);text-transform:uppercase;font-size:14px;letter-spacing:.1em;margin:0 0 14px}
.autores{color:var(--muted);font-size:16px;margin:0 0 12px}.autores b{color:var(--title)}
.actualiz{color:var(--muted);font-size:14px;margin:0 0 14px;font-style:italic}
.lead{color:var(--muted);font-size:18px;max-width:none;margin:0 0 16px}
.pills{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 24px}
.pills a{background:var(--pill);color:#fff;text-decoration:none;text-transform:uppercase;letter-spacing:.22em;font-size:15px;padding:9px 22px;border-radius:999px}
.pills a:hover{background:var(--th)}
main h2{font-size:clamp(22px,3vw,28px);line-height:1.2;margin:62px 0 14px;color:var(--title);text-transform:uppercase;font-weight:400;letter-spacing:.03em;padding-left:14px;border-left:8px solid var(--cyan)}
main h3{font-size:19px;margin:30px 0 6px;color:var(--title);font-weight:700;letter-spacing:.01em}
p,li{max-width:none} li{margin:4px 0} li::marker{color:var(--cyan)}
a{color:var(--title);text-underline-offset:3px} a:hover{color:var(--cyan-d)}
/* tarjetas */
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:6px 0 24px}
.kpi div{background:var(--card);border:1px solid var(--line);border-top:5px solid var(--cyan);border-radius:18px;padding:14px 18px 16px}
.kpi b{display:block;font-size:36px;line-height:1.05;color:var(--title);font-weight:700;margin-bottom:4px}
.kpi span{font-size:15px;color:var(--muted);line-height:1.4;display:block}
.box{background:var(--card);border:1px solid var(--line);border-left:8px solid var(--cyan);border-radius:18px;padding:18px 24px;margin:18px 0}
.box>b{display:block;color:var(--title);text-transform:uppercase;letter-spacing:.12em;font-size:15px}
.box ul{margin:10px 0 0;padding-left:20px}
.warn{background:var(--warn);border:1px solid var(--warn-line);border-radius:14px;padding:12px 16px;font-size:16px;margin:16px 0}
figure{margin:20px 0;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px;box-shadow:0 4px 16px var(--shadow)}
[data-theme=light] .t-dark,[data-theme=dark] .t-light{display:none}
figure img{width:100%;height:auto;display:block;border-radius:10px}
figcaption{font-size:14px;color:var(--muted);margin:10px 6px 2px;line-height:1.5}
/* tablas estilo tablero */
table{width:100%;border-collapse:separate;border-spacing:4px;background:var(--frame);border-radius:16px;padding:6px;margin:16px 0;font-size:15.5px}
th{background:var(--th);color:#f3f3f3;text-transform:uppercase;font-size:13px;letter-spacing:.08em;font-weight:700;text-align:left;padding:9px 12px;border-radius:8px}
td{background:var(--td);padding:8px 12px;border-radius:6px;color:var(--tdc)}
td.n,th.n{text-align:right}
code{font-size:14px;background:var(--code);border:1px solid var(--line);padding:1px 6px;border-radius:6px}
/* mapa */
#mapa-est{position:relative;z-index:0;isolation:isolate;height:600px;border:6px solid var(--frame);border-radius:22px;overflow:hidden;margin:14px 0;background:var(--frame)}
.mapnote{color:var(--muted);font-size:16px;max-width:none} .srcnote{color:var(--muted);font-size:13.5px}
.mapfacts{font-size:16px} .tabla-tramos{max-width:620px}
.mbox{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:14px;padding:8px 11px;font:13px/1.45 "Roboto Condensed",system-ui,sans-serif;box-shadow:0 4px 14px rgba(10,71,130,.15)}
[data-theme=dark] .leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) saturate(.55) brightness(.92) contrast(.95)}
.leaflet-control-layers,.leaflet-bar a{background:var(--card)!important;color:var(--ink)!important;border-color:var(--line)!important}
.leaflet-popup-content-wrapper,.leaflet-popup-tip{background:var(--card);color:var(--ink)}
.leaflet-tooltip{background:var(--card);color:var(--ink);border-color:var(--line)}
.leaflet-control-attribution{background:var(--card)!important;color:var(--muted)!important}.leaflet-control-attribution a{color:var(--muted)!important}
.leaflet-container{font-family:"Roboto Condensed",system-ui,sans-serif}
/* pie */
footer{background:var(--cyan);color:#fff;margin-top:20px;padding:26px 20px}
footer .in{max-width:1560px;margin:0 auto;display:flex;gap:24px;justify-content:space-between;flex-wrap:wrap;font-size:14.5px;line-height:1.5}
footer b{text-transform:uppercase;letter-spacing:.12em;font-size:15px;display:block;margin-bottom:4px}
footer .copy{flex-basis:100%;border-top:1px solid rgba(255,255,255,.35);padding-top:14px;text-align:center;font-size:14px;letter-spacing:.02em}
@media(max-width:700px){table{display:block;overflow-x:auto}}
@media(max-width:940px){
 .layout{grid-template-columns:minmax(0,1fr)!important;padding-top:68px}
 .side{position:fixed;left:0;top:0;bottom:0;width:300px;max-width:86vw;transform:translateX(-105%);transition:transform .25s ease;z-index:70;padding:12px;background:var(--bg);box-shadow:4px 0 24px rgba(0,40,80,.3);overflow:auto;scrollbar-width:none}
 body.menu-open .side{transform:none}
 .backdrop{position:fixed;inset:0;background:rgba(10,30,60,.45);z-index:65}
 body.menu-open .backdrop{display:block}
 .side-panel{max-height:none}
}
</style></head><body>
<button id="menu-btn" class="menu-btn" type="button" aria-label="Mostrar u ocultar el menú" aria-controls="menu" aria-expanded="true"><svg width="22" height="22" viewBox="0 0 22 22" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M3 5h16M3 11h16M3 17h16"/></svg></button><button id="tema" class="theme-btn" type="button" aria-label="Cambiar entre modo claro y oscuro" title="Modo claro / oscuro">☾</button><div class="backdrop"></div>
<div class="layout">
<aside class="side"><div class="side-panel" id="menu"><button id="menu-x" class="menu-close" type="button" aria-label="Cerrar el menú"><svg width="16" height="16" viewBox="0 0 16 16" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M3 3l10 10M13 3L3 13"/></svg></button><div class="menu-title">Contenido</div><ul id="toc">
<li><a href="#resumen">Resumen</a></li><li><a href="#magnitud">1. Nivel histórico</a></li><li><a href="#subida">2. Cómo subió</a></li><li><a href="#origen">3. Origen del agua</a></li><li><a href="#mapa">3.5 Mapa</a></li><li><a href="#estimacion">4. Estimación</a></li><li><a href="#limites">5. Límites</a></li><li><a href="#fuentes">6. Fuentes</a></li>
</ul></div><a class="side-btn" href="#mapa">MAPA</a></aside>
<main>
<h1>Crecida del río Paraguay en Concepción</h1>
<p class="subtit">Análisis hidrológico al %%FECHA_LARGA%%</p>
<p class="autores">Autores: <b>Ing. Rebeka Rojas</b> · <b>Ing. Victor Robles</b></p>
<p class="lead">Qué pasó, de dónde viene el agua y hasta dónde puede subir, con datos públicos de la DMH, el MADES, NOAA y el satélite Sentinel-1. Cálculos propios: no es un informe oficial.</p>
<p class="actualiz">Cifras, gráficos y mapa se actualizan automáticamente (último dato: %%FECHA_CORTA%%).</p>

<div class="kpi">
<div><b>%%NIVEL%%</b><span>%%NIVEL_TXT%%</span></div>
<div><b>%%RANK%%</b><span>en el ranking de máximos anuales</span></div>
<div><b>%%SUBE%%</b><span>%%SUBE_TXT%%</span></div>
<div><b>%%LLUVIA%%</b><span>el promedio normal de lluvia en la cuenca media (%%LLUVIA_VENT%%)</span></div>
</div>
'''
TAIL = r'''
</main></div>
<footer><div class="in"><div><b>Crecida del río Paraguay en Concepción</b>Autores: Ing. Rebeka Rojas e Ing. Victor Robles. Elaboración propia con datos públicos · Cifras al %%FECHA_CORTA%% · No es un informe oficial.</div><div><b>Fuentes</b>DMH-DINAC · MADES/SIAGUAPY · NOAA CPC · ERA5 · SGB/ANA · Sentinel-1 · OpenStreetMap</div><div class="copy">© 2026 Rebeka Rojas · Victor Robles. Todos los derechos reservados.</div></div></footer>
<script>
(function(){var links=[].slice.call(document.querySelectorAll("#toc a"));var map={};links.forEach(function(a){map[a.getAttribute("href").slice(1)]=a});
var secs=[].slice.call(document.querySelectorAll("#resumen,main h2[id],#mapa"));
function act(){var y=window.scrollY+130,cur=secs[0];secs.forEach(function(s){if(s.getBoundingClientRect().top+window.scrollY<=y)cur=s});links.forEach(function(a){a.classList.remove("on")});if(cur&&map[cur.id])map[cur.id].classList.add("on")}
window.addEventListener("scroll",act,{passive:true});act();
var tb=document.getElementById("tema"),root=document.documentElement;function ic(){tb.textContent=root.getAttribute("data-theme")==="dark"?"☀":"☾"}
ic();tb.addEventListener("click",function(){var t=root.getAttribute("data-theme")==="dark"?"light":"dark";root.setAttribute("data-theme",t);try{localStorage.setItem("tema",t)}catch(e){}ic()});
var btn=document.getElementById("menu-btn"),body=document.body;
function mob(){return window.matchMedia("(max-width:940px)").matches}
function sync(){var o=mob()?body.classList.contains("menu-open"):!body.classList.contains("menu-closed");btn.setAttribute("aria-expanded",o?"true":"false");if(window.mapaEst)setTimeout(function(){window.mapaEst.invalidateSize()},60)}
btn.addEventListener("click",function(){if(mob())body.classList.toggle("menu-open");else{body.classList.toggle("menu-closed");try{localStorage.setItem("menu",body.classList.contains("menu-closed")?"0":"1")}catch(e){}}sync()});
document.getElementById("menu-x").addEventListener("click",function(){if(mob())body.classList.remove("menu-open");else{body.classList.add("menu-closed");try{localStorage.setItem("menu","0")}catch(e){}}sync()});
document.querySelector(".backdrop").addEventListener("click",function(){body.classList.remove("menu-open");sync()});
document.addEventListener("keydown",function(e){if(e.key==="Escape"){body.classList.remove("menu-open");sync()}});
links.forEach(function(a){a.addEventListener("click",function(){if(mob()){body.classList.remove("menu-open");sync()}})});
document.querySelector(".side-btn").addEventListener("click",function(){if(mob()){body.classList.remove("menu-open");sync()}});
try{if(localStorage.getItem("menu")==="0"&&!mob())body.classList.add("menu-closed")}catch(e){}
window.addEventListener("resize",function(){body.classList.remove("menu-open");sync()});sync();})();
</script>
</body></html>'''
