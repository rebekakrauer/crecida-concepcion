import re,json,requests,html
H={"User-Agent":"Mozilla/5.0"}
t=requests.get("https://siaguapy.mades.gov.py/monitoreo-cuencas-y-acuiferos?tipo=convencional",headers=H,timeout=(10,30)).text
rows=re.findall(r'<tr[^>]*>(.*?)</tr>',t,flags=re.S)
links=re.findall(r'href="(https://siaguapy\.mades\.gov\.py/historico-datos/(\d+)/([^"]+))"',t)
print(len(links),links[:3])
out=[]
for url,i,slug in links:
    try:
        p=requests.get(url,headers=H,timeout=(10,20)).text
        g=re.search(r'"latitude":\s*(-?[\d.]+),\s*"longitude":\s*(-?[\d.]+)',p)
        nm=html.unescape(re.search(r"<title>([^<|]+)",p).group(1)).replace("Nivel del agua en","").strip()
        d=requests.get(f"https://siaguapy.mades.gov.py/historico-datos/{i}/data",headers=H,timeout=(10,20)).json()
        sd=d["series_data"]; last=sd[-1] if sd else None
        out.append(dict(id=i,nombre=nm,lat=float(g.group(1)) if g else None,lon=float(g.group(2)) if g else None,alerta=d.get("alert"),critico=d.get("critical"),desastre=d.get("disaster"),ultimo=last[1] if last else None,fecha=last[0] if last else None))
    except Exception as e: print("fallo",slug,e)
if len(out)<25: raise SystemExit(f"SIAGUAPY: solo {len(out)} estaciones; se conserva el archivo anterior")
json.dump(out,open("datos/raw/siaguapy_estaciones.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print(len(out),'estaciones')
