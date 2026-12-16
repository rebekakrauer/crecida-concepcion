import requests,re,csv,collections,sys
def get(cod,a,b):
    r=requests.get("http://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos",params=dict(codEstacao=cod,dataInicio=a,dataFim=b),timeout=120)
    return re.findall(r"<DataHora>([\d-]+) [\d:]+\s*</DataHora>\s*<Vazao>([^<]*)</Vazao>\s*<Nivel>([^<]*)</Nivel>",r.text)
for cod,nm in [("66070004","ladario"),("66260001","porto_murtinho"),("66120000","cuiaba_ref")]:
    d=collections.defaultdict(list)
    for y in range(2018,2027):
        for a,b in ((f"01/01/{y}",f"30/06/{y}"),(f"01/07/{y}",f"31/12/{y}")):
            try:
                for dt,q,n in get(cod,a,b):
                    if n.strip(): d[dt].append(float(n))
            except Exception as e: print(cod,y,e)
    print(nm,len(d),min(d) if d else None,max(d) if d else None)
    with open(f"datos/raw/ana_{nm}.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["fecha","nivel_cm"])
        for k in sorted(d): w.writerow([k,round(sum(d[k])/len(d[k]),1)])
