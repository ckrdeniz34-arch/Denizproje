"""Karlı haritanın gerçek dağlarını indirir (USGS 3DEP 1 m, kamu malı). Kullanım: <rasterio'lu python> -I kaynak_karli.py karli [parça ...]
haritalar/<ad>.json 'parcalar': { ad: { proje: [önce bakılan, boşluğu dolduran ...], dilim, pencere: [x0, y0, x1, y1] (UTM m), adim } }   Çıktı: CALISMA/ham/<ad>_<parça>.npy (satır 0 kuzey kenarı, metre)
Uzak dağların karoları: kaynak.py AD uzak"""
import json, os, sys, time
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR'); os.environ.setdefault('CURL_CA_BUNDLE', '/root/.ccr/ca-bundle.crt')
import numpy as np, rasterio
from rasterio.enums import Resampling
B = os.path.dirname(os.path.abspath(__file__)); C = os.environ.get('ARAZI_CALISMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/arazi')
def indir(ad, p, k):
    S = k['adim']; X0, Y0, X1, Y1 = k['pencere']; A = np.full(((Y1 - Y0) // S, (X1 - X0) // S), np.nan, 'f4'); t = time.time()
    for pr in k['proje']:
        for x in range(X0 // 10000, -(-X1 // 10000)):
            for y in range(Y0 // 10000 + 1, -(-Y1 // 10000) + 1):
                a0, a1, b0, b1 = max(X0, x * 10000), min(X1, (x + 1) * 10000), max(Y0, (y - 1) * 10000), min(Y1, y * 10000); i, j = (Y1 - b1) // S, (a0 - X0) // S
                if a0 >= a1 or b0 >= b1 or not np.isnan(A[i:i + (b1 - b0) // S, j:j + (a1 - a0) // S]).any(): continue
                try:
                    with rasterio.open(f"/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/{pr}/TIFF/USGS_1M_{k['dilim']}_x{x}y{y}_{pr}.tif") as d:
                        a = d.read(1, window=rasterio.windows.from_bounds(a0, b0, a1, b1, d.transform), out_shape=((b1 - b0) // S, (a1 - a0) // S), resampling=Resampling.average, boundless=True, fill_value=-9999).astype('f4'); a[a < -1000] = np.nan; q = A[i:i + a.shape[0], j:j + a.shape[1]]; m = np.isnan(q); q[m] = a[m]
                except rasterio.errors.RasterioIOError as e: print('  karo yok:', pr, x, y, str(e)[:60])
    os.makedirs(C + '/ham', exist_ok=True); np.save(f'{C}/ham/{ad}_{p}.npy', A); print(p, A.shape, float(np.nanmin(A)), float(np.nanmax(A)), 'boş', round(float(np.isnan(A).mean()), 4), round(time.time() - t, 1), 's', flush=True)
if __name__ == '__main__':
    ad = sys.argv[1]; P = json.load(open(f'{B}/haritalar/{ad}.json'))['parcalar']
    for p in sys.argv[2:] or P: indir(ad, p, P[p])
