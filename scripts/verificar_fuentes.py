import re, json, requests, pandas as pd, datetime as dt
H={"User-Agent":"Mozilla/5.0"}
R=re.compile(r"<td[^>]*><span>(\d\d-\d\d-\d{4})</span></td><td[^>]*><span>([\d.\-]+)\s*m?</span>")
n=pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m.dropna()
print("== DMH Concepcion: ultimo dato en el informe:",n.index[-1].date(),n.iloc[-1])
t=requests.get("https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php",params={"code":"2000086134","page":1},headers=H,timeout=40).text
rows=R.findall(t)[:6]; print("   DMH ahora (ultimos):",rows)
# estaciones
st=pd.read_csv("datos/raw/dmh_estaciones.csv",index_col=0,parse_dates=True)
t2=requests.get("https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php",headers=H,timeout=40).text
print("== DMH tabla de estaciones (primeras filas):")
for m in re.finditer(r"<tr><td><span>([^<]+)</span></td><td[^>]*><span>([\d-]+)</span></td><td[^>]*><span>([\d.]+) m</span>",t2): print("  ",m.group(1),m.group(2),m.group(3))
# SIAGUAPY
j=requests.get("https://siaguapy.mades.gov.py/historico-datos/8/data",headers=H,timeout=40).json()["series_data"]
print("== SIAGUAPY Concepcion ultimo:",pd.to_datetime(j[-1][0],unit="ms").date(),j[-1][1])
# ANA Ladario
a=requests.get("http://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos",params=dict(codEstacao="66070004",dataInicio="14/12/2026",dataFim="16/12/2026"),timeout=60).text
x=re.findall(r"<DataHora>([\d-]+ [\d:]+)\s*</DataHora>\s*<Vazao>([^<]*)</Vazao>\s*<Nivel>([^<]*)</Nivel>",a); print("== ANA Ladario ultimo:",x[:1])
# CPC lluvia
c=requests.get("https://psl.noaa.gov/thredds/ncss/grid/Datasets/cpc_global_precip/precip.2026.nc",params=dict(var="precip",latitude=-23.4,longitude=302.57,time_start="2026-12-10T00:00:00Z",time_end="2026-12-17T00:00:00Z",accept="csv"),timeout=60).text
print("== CPC ultimo dia:",[l.split(",")[0]+" "+l.split(",")[-1] for l in c.strip().splitlines()[-3:]])
# Sentinel-1 nuevas
bb=[-57.60,-23.55,-57.25,-23.25]
s=requests.post("https://planetarycomputer.microsoft.com/api/stac/v1/search",json=dict(collections=["sentinel-1-rtc"],bbox=bb,datetime="2026-12-12/2026-12-17",limit=20),timeout=60).json()
print("== Sentinel-1 RTC sobre Concepcion desde 12-dic:",sorted({f['properties']['datetime'][:10] for f in s.get('features',[])}))
# SGB boletines
b=requests.get("https://sace.sgb.gov.br/boletins.php?idbacia=2",headers=H,timeout=40).text
print("== SGB boletines (ultimos):",re.findall(r"Boletim \d\d/\d\d/\d{4} \(\d+h\)",b)[:3])
# DMH pronostico de caudales
p=requests.get("https://www.meteorologia.gov.py/wp-content/uploads/2025/12/MGB_Paraguay-1.pdf",headers=H,timeout=90).content
from io import BytesIO
from pypdf import PdfReader
tx=PdfReader(BytesIO(p)).pages[0].extract_text(); print("== DMH pronostico de caudales:",re.findall(r"\d+ de \w+ de 2026",tx))
