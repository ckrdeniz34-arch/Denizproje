"""Gerçek yükseklik verisini indirir (USGS 3DEP 1 m, kamu malı). Kullanım: <rasterio'lu python> -I kaynak.py gol
Çıktı: CALISMA/ham/<ad>_kaynak.npy (haritalar/<ad>.json 'kaynak' bölümüne göre; satır 0 kuzey kenarı)"""
import json, os, sys, time
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR'); os.environ.setdefault('CURL_CA_BUNDLE', '/root/.ccr/ca-bundle.crt')
import numpy as np, rasterio
from rasterio.enums import Resampling
B = os.path.dirname(os.path.abspath(__file__)); C = os.environ.get('ARAZI_CALISMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/arazi')
def indir(ad):
    k = json.load(open(f'{B}/haritalar/{ad}.json'))['kaynak']; S = k['adim']; X0, Y0, X1, Y1 = k['pencere']; A = np.full(((Y1 - Y0) // S, (X1 - X0) // S), np.nan, 'f4'); t = time.time()
    for x, y in k['kare']:
        a0, a1 = max(X0, x * 10000), min(X1, (x + 1) * 10000); b0, b1 = max(Y0, (y - 1) * 10000), min(Y1, y * 10000)
        if a0 >= a1 or b0 >= b1: continue
        with rasterio.open(f"/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/{k['proje']}/TIFF/USGS_1M_{k['dilim']}_x{x}y{y}_{k['proje']}.tif") as d:
            w = rasterio.windows.from_bounds(a0, b0, a1, b1, d.transform); a = d.read(1, window=w, out_shape=((b1 - b0) // S, (a1 - a0) // S), resampling=Resampling.average).astype('f4'); a[a < -1000] = np.nan; i, j = (Y1 - b1) // S, (a0 - X0) // S; A[i:i + a.shape[0], j:j + a.shape[1]] = a
        print(x, y, a.shape, round(time.time() - t), 's', flush=True)
    os.makedirs(C + '/ham', exist_ok=True); np.save(f'{C}/ham/{ad}_kaynak.npy', A); print(A.shape, np.nanmin(A), np.nanmax(A), 'boş', float(np.isnan(A).mean()))
if __name__ == '__main__': indir(sys.argv[1])
