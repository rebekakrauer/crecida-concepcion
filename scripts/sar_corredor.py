"""Zona inundada con Sentinel-1 (RTC, VV) para tramos del rio Paraguay.
Uso: python sar_corredor.py nombre lat lon   (o sin argumentos: todos los tramos)
Salida: datos/sar/<nombre>.json (limites, estadisticas, escenas) y .png (capa RGBA)."""
import sys, json, io, base64, pathlib, numpy as np, rasterio, planetary_computer as pc
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds, reproject, Resampling
from rasterio.transform import from_origin
from scipy.ndimage import median_filter, label
from pystac_client import Client
from PIL import Image

OUT = pathlib.Path("datos/sar"); OUT.mkdir(parents=True, exist_ok=True)
RES = 0.0003                      # ~33 m
DLAT, DLON = 0.20, 0.22           # semitamano del tramo (grados)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=pc.sign_inplace)

TRAMOS = {  # nombre: (lat, lon) siguiendo el cauce
    "bahia_negra": (-20.23, -58.15), "norte_olimpo": (-20.65, -57.95), "fuerte_olimpo": (-21.04, -57.88),
    "isla_margarita": (-21.60, -57.97), "vallemi": (-22.12, -57.97), "sur_vallemi": (-22.60, -57.90),
    "norte_concepcion": (-23.05, -57.60), "rosario": (-24.15, -57.17), "antequera": (-24.55, -57.20),
    "asuncion_norte": (-24.95, -57.45), "asuncion": (-25.30, -57.55), "villeta": (-25.62, -57.58),
    "alberdi": (-26.17, -58.15),
}

def items_for(bb, a, b):
    return list(cat.search(collections=["sentinel-1-rtc"], bbox=bb, datetime=f"{a}/{b}").items())

def read_item(it, bb, dst_shape, dst_tf):
    """Lee VV (multilook x2) de un item y lo remuestrea a la malla lat/lon comun (dB, NaN fuera)."""
    with rasterio.open(it.assets["vv"].href) as s:
        b = transform_bounds("EPSG:4326", s.crs, *bb)
        w = from_bounds(*b, s.transform).round_offsets().round_lengths()
        w = w.intersection(rasterio.windows.Window(0, 0, s.width, s.height))
        if w.width < 50 or w.height < 50: return None
        a = s.read(1, window=w, out_shape=(max(1, int(w.height) // 2), max(1, int(w.width) // 2)), resampling=Resampling.average).astype("float32")
        tf = s.window_transform(w) * rasterio.Affine.scale(w.width / a.shape[1], w.height / a.shape[0])
        a[~np.isfinite(a) | (a <= 0)] = np.nan
        out = np.full(dst_shape, np.nan, np.float32)
        reproject(a, out, src_transform=tf, src_crs=s.crs, dst_transform=dst_tf, dst_crs="EPSG:4326", src_nodata=np.nan, dst_nodata=np.nan, resampling=Resampling.nearest)
        return out

def mosaic(items, bb, shape, tf):
    tot = np.full(shape, np.nan, np.float32)
    for it in items:
        arr = read_item(it, bb, shape, tf)
        if arr is None: continue
        m = np.isnan(tot); tot[m] = arr[m]
    return tot

def run(nombre, lat, lon):
    bb = [lon - DLON, lat - DLAT, lon + DLON, lat + DLAT]
    W = int((bb[2] - bb[0]) / RES); H = int((bb[3] - bb[1]) / RES)
    tf = from_origin(bb[0], bb[3], RES, RES)
    fl = items_for(bb, "2026-12-06", "2026-12-14")
    if not fl: print(nombre, "sin escena de inundacion"); return None
    dates = sorted({i.datetime.date().isoformat() for i in fl})
    fdate = dates[-1]; fl = [i for i in fl if i.datetime.date().isoformat() == fdate]
    orb = {i.properties.get("sat:relative_orbit") for i in fl}
    ref_all = [i for i in items_for(bb, "2026-09-18", "2026-10-22") if i.properties.get("sat:relative_orbit") in orb]
    if not ref_all: print(nombre, "sin referencia"); return None
    rdates = sorted({i.datetime.date().isoformat() for i in ref_all}, key=lambda d: abs((np.datetime64(d) - np.datetime64("2026-10-01")).astype(int)))
    rdate = rdates[0]; ref = [i for i in ref_all if i.datetime.date().isoformat() == rdate]
    f = mosaic(fl, bb, (H, W), tf); r = mosaic(ref, bb, (H, W), tf)
    v = np.isfinite(f) & np.isfinite(r)
    fdb = 10 * np.log10(np.where(np.isfinite(f), f, 1)); rdb = 10 * np.log10(np.where(np.isfinite(r), r, 1))
    fdb = median_filter(fdb, 3); rdb = median_filter(rdb, 3)
    wat = (fdb < -16) & v; refw = (rdb < -16) & v
    new = (wat & ~refw) | (((fdb - rdb) < -3) & (fdb < -12) & ~refw & v)
    lab, n = label(new); sz = np.bincount(lab.ravel()); k = sz >= 75; k[0] = False; new = k[lab]
    px = (RES * 111.32) ** 2 * np.cos(np.radians(lat))
    cls = np.zeros((H, W), np.uint8); cls[refw] = 1; cls[new] = 2
    rgba = np.zeros((H, W, 4), np.uint8); rgba[cls == 1] = [30, 90, 230, 170]; rgba[cls == 2] = [230, 30, 30, 200]
    buf = io.BytesIO(); Image.fromarray(rgba).save(buf, format="PNG", optimize=True)
    (OUT / f"{nombre}.png").write_bytes(buf.getvalue())
    st = dict(nombre=nombre, lat=lat, lon=lon, bounds=[bb[1], bb[0], bb[3], bb[2]], fecha_inundacion=fdate, fecha_referencia=rdate,
              km2_nueva=round(float(new.sum() * px), 1), km2_ref=round(float(refw.sum() * px), 1), km2_valido=round(float(v.sum() * px)),
              pct_valido=round(float(v.mean() * 100)), escenas_inundacion=len(fl), escenas_ref=len(ref))
    (OUT / f"{nombre}.json").write_text(json.dumps(st, ensure_ascii=False))
    print(st, flush=True); return st

if __name__ == "__main__":
    if len(sys.argv) == 4: run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    else:
        for n, (la, lo) in TRAMOS.items():
            try: run(n, la, lo)
            except Exception as e: print(n, "ERROR", type(e).__name__, str(e)[:150], flush=True)
