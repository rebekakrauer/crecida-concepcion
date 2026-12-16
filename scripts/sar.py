import sys,requests,numpy as np,rasterio,planetary_computer as pc
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from pystac_client import Client
bb=[-57.62,-23.58,-57.22,-23.22]
cat=Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
def vv(date):
    it=list(cat.search(collections=["sentinel-1-rtc"],bbox=bb,datetime=f"{date}/{date}").items())
    outs=[]
    for i in it:
        with rasterio.open(i.assets["vv"].href) as s:
            b=transform_bounds("EPSG:4326",s.crs,*bb)
            w=from_bounds(*b,s.transform)
            a=s.read(1,window=w,boundless=False).astype("float32")
            outs.append((a,s.window_transform(w),s.crs,i.id))
    return outs
for d in sys.argv[1:]:
    o=vv(d); print(d,[(x[0].shape,x[3][:40]) for x in o])
    np.save(f"datos/raw/sar_{d}.npy",o[0][0])
    import pickle; pickle.dump((o[0][1],str(o[0][2])),open(f"datos/raw/sar_{d}.meta","wb"))
