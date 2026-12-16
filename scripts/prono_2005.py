import warnings;warnings.filterwarnings("ignore")
import pandas as pd,numpy as np
up=pd.read_csv("datos/raw/dmh_aguas_arriba_largo.csv",index_col=0,parse_dates=True)
con=pd.read_csv("datos/concepcion_diario.csv",index_col=0,parse_dates=True).nivel_m
df=up.join(con.rename("concepcion"),how="outer").sort_index().asfreq("D").interpolate(limit=5)
print(df.index.min().date(),df.index.max().date(),df.notna().sum().to_dict())
LAST=df.concepcion.dropna().index[-1].strftime('%Y-%m-%d'); CUR=float(df.concepcion[LAST]); print('LAST',LAST,CUR)
X=pd.DataFrame({"c":df.concepcion,"dc3":df.concepcion.diff(3),"v":df.vallemi,"dv3":df.vallemi.diff(3),"f":df.fuerte_olimpo,"df3":df.fuerte_olimpo.diff(3),"b":df.bahia_negra,"db3":df.bahia_negra.diff(3)})
out={}
for k in (7,14,21):
    y=df.concepcion.shift(-k)-df.concepcion; d=pd.concat([X,y.rename("y")],axis=1).dropna()
    d=d[d.index.year>=2005]
    d=d[(d.c>5.0)&(d.dc3>0.0)]   # solo situaciones de crecida
    out[k]=d
    print(f"\n== horizonte {k} dias: {len(d)} dias de entrenamiento (crecida, c>5 m y subiendo), {d.index.year.nunique()} anios")
    cols=["c","dc3","v","dv3","f","df3"]
    A=np.c_[np.ones(len(d)),d[cols].values]; beta=np.linalg.lstsq(A,d.y.values,rcond=None)[0]
    # validacion dejando un anio fuera
    err=[]
    for yr in sorted(set(d.index.year)):
        tr=d[d.index.year!=yr]; te=d[d.index.year==yr]
        if len(te)==0 or len(tr)<30: continue
        b=np.linalg.lstsq(np.c_[np.ones(len(tr)),tr[cols].values],tr.y.values,rcond=None)[0]
        err+=list(te.y.values-np.c_[np.ones(len(te)),te[cols].values]@b)
    err=np.array(err); base=np.sqrt(np.mean(d.y.values**2))
    print("RMSE validacion (m):",round(np.sqrt(np.mean(err**2)),2)," vs suponer que no cambia:",round(base,2),"| p10/p90 error:",np.round(np.percentile(err,[10,90]),2))
    now=X.loc[LAST,cols].values; pred=float(np.r_[1,now]@beta)
    print("hoy:",dict(zip(cols,np.round(now,2))));print(f"cambio previsto {pred:+.2f} m -> nivel {CUR+pred:.2f} m; rango p10-p90 ~ {CUR+pred+np.percentile(err,10):.2f} a {CUR+pred+np.percentile(err,90):.2f}")
    print("coef:",dict(zip(["const"]+cols,np.round(beta,2))))
print("\nrango de entrenamiento: dc3 max",out[7].dc3.max().round(2),"| hoy dc3",round(X.dc3['2026-12-15'],2),"; v max",out[7].v.max(),"hoy v",df.vallemi['2026-12-15'])

print("\n=== probabilidades empiricas (error de validacion) ===")
for k in (7,14):
    d=out[k]; cols=["c","dc3","v","dv3","f","df3"]; err=[]
    for yr in sorted(set(d.index.year)):
        tr=d[d.index.year!=yr]; te=d[d.index.year==yr]
        if len(te)==0 or len(tr)<30: continue
        b=np.linalg.lstsq(np.c_[np.ones(len(tr)),tr[cols].values],tr.y.values,rcond=None)[0]; err+=list(te.y.values-np.c_[np.ones(len(te)),te[cols].values]@b)
    err=np.array(err); A=np.c_[np.ones(len(d)),d[cols].values]; beta=np.linalg.lstsq(A,d.y.values,rcond=None)[0]
    pred=CUR+float(np.r_[1,X.loc[LAST,cols].values]@beta)
    for lv in (8.4,8.66,9.0): print(f"{k} dias: P(nivel>{lv}) ~ {(pred+err>lv).mean()*100:.0f}%")
