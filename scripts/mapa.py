import numpy as np,pickle,requests,json,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from scipy.ndimage import median_filter,label
from rasterio.warp import transform
D="datos/raw/"
L={}
for d in ["2026-12-12","2026-10-01"]:
    a=np.load(f"{D}sar_{d}.npy"); tf,_=pickle.load(open(f"{D}sar_{d}.meta","rb"))
    v=np.isfinite(a)&(a>0); L[d]=(median_filter(10*np.log10(np.where(v,a,1)),3),v)
(d1,v1),(d0,v0)=L["2026-12-12"],L["2026-10-01"]; v=v1&v0
new=(((d1<-16)&~(d0<-16))|(((d1-d0)<-3)&(d1<-12)&~(d0<-16)))&v
lab,n=label(new); sz=np.bincount(lab.ravel()); k=sz>=300;k[0]=False; new=k[lab]; ref=(d0<-16)&v
print("nueva km2",round(new.sum()*1e-4,1))
H,W=new.shape
# bbox lon/lat de la ventana
xs=[tf.c,tf.c+W*tf.a]; ys=[tf.f,tf.f+H*tf.e]
lo,la=transform("EPSG:32721","EPSG:4326",xs,ys); print("bbox",min(lo),min(la),max(lo),max(la))
S,Wd,N,E=min(la),min(lo),max(la),max(lo)
b=json.load(open(D+'osm_buildings.json'))['elements']; print('edificios OSM',len(b))
cx=np.array([e["center"]["lon"] for e in b]); cy=np.array([e["center"]["lat"] for e in b])
X,Y=transform("EPSG:4326","EPSG:32721",list(cx),list(cy))
col=((np.array(X)-tf.c)/tf.a).astype(int); row=((np.array(Y)-tf.f)/tf.e).astype(int)
ok=(col>=0)&(col<W)&(row>=0)&(row<H)
# buffer: edificio "afectado" si hay agua nueva a <=50 m (5 px) o encima
from scipy.ndimage import binary_dilation
nd=binary_dilation(new,iterations=5)
hit=ok.copy(); hit[ok]=new[row[ok],col[ok]]; near=ok.copy(); near[ok]=nd[row[ok],col[ok]]
print("edificios en la escena",ok.sum(),"sobre agua nueva",hit.sum(),"a <=50 m del agua nueva",near.sum())
np.save(D+"new_flood.npy",new)
fig,ax=plt.subplots(figsize=(9,9)); s=4
img=np.where(v1,d1,np.nan)[::s,::s]; ax.imshow(img,cmap="gray",vmin=-25,vmax=0)
ov=np.zeros(new.shape+(4,)); ov[ref]=[0,.3,1,.8]; ov[new]=[1,.1,.1,.85]; ax.imshow(ov[::s,::s])
ax.scatter(col[ok&~near]/s,row[ok&~near]/s,s=1,c="yellow",alpha=.35); ax.scatter(col[near]/s,row[near]/s,s=6,c="orange")
ax.set_title("Concepción · Sentinel-1 12-dic-2026 (nivel 7,42 m)\nazul: agua en ref. 1-oct · rojo: agua nueva · naranja: edificios OSM ≤50 m",fontsize=10); ax.axis("off")
fig.text(0.02,0.07,"Fuente: Sentinel-1 (ESA/Copernicus, vía Microsoft Planetary Computer, escenas del 12-dic y 1-oct de 2026); edificios: OpenStreetMap. Elaboración propia.",fontsize=7,color="#555")
fig.savefig("out/mapa_inundacion.png",dpi=130,bbox_inches="tight")
