"""Prepara UNA VEZ la capa de zona inundada de Concepcion (requiere los rasters locales; no corre en el proceso diario)."""
import json,base64,io,pickle,numpy as np
from scipy.ndimage import median_filter
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
from PIL import Image
D="datos/raw/"
# ---- capa de inundacion en lat/lon
tf,crs=pickle.load(open(D+"sar_2026-12-12.meta","rb"))
new=np.load(D+"new_flood.npy")
a0=np.load(D+"sar_2026-10-01.npy"); v0=np.isfinite(a0)&(a0>0); d0=median_filter(10*np.log10(np.where(v0,a0,1)),3); ref=(d0<-16)&v0
cls=np.zeros(new.shape,np.uint8); cls[ref]=1; cls[new]=2
H,W=cls.shape
from rasterio.warp import transform_bounds
l,b,r,t=transform_bounds(crs,"EPSG:4326",tf.c,tf.f+H*tf.e,tf.c+W*tf.a,tf.f)
res=0.0002; wd=int((r-l)/res); ht=int((t-b)/res); dst_tf=from_origin(l,t,res,res)
dst=np.zeros((ht,wd),np.uint8)
reproject(cls,dst,src_transform=tf,src_crs=crs,dst_transform=dst_tf,dst_crs="EPSG:4326",resampling=Resampling.nearest)
rgba=np.zeros((ht,wd,4),np.uint8); rgba[dst==1]=[30,90,230,170]; rgba[dst==2]=[230,30,30,200]
Image.fromarray(rgba).save("datos/capas/concepcion.png",format="PNG",optimize=True)
json.dump(dict(bounds=[b,l,t,r],km2_nueva=round(float((cls==2).sum()*1e-4),1)),open("datos/capas/concepcion.json","w"))
print("overlay",wd,ht,"bounds",round(b,3),round(l,3),round(t,3),round(r,3))
