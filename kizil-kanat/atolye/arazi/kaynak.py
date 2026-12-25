"""Gerçek yükseklik verisini indirir (USGS 3DEP 1 m ve uzak dağlar için AWS Terrain Tiles; ABD içinde ikisi de kamu malı). Kullanım: <rasterio'lu python> -I kaynak.py gol [yakin|uzak]
Çıktı: CALISMA/ham/<ad>_kaynak.npy (haritalar/<ad>.json 'kaynak' bölümüne göre; satır 0 kuzey kenarı) ve <ad>_uzakham.npz (yükseklik mozaiği ve web mercator köşesi)"""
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
def uzak(ad, R=14500, z=12):
    """harita merkezinin çevresindeki terrarium karoları -> mozaik (metre), web mercator piksel düzeninde"""
    import math, io, urllib.request
    from pyproj import Transformer
    from PIL import Image
    m = json.load(open(f'{B}/haritalar/{ad}.json')); y = m['yerlestir']; d = m['kaynak']['dilim']; r = R / y['yatay']; cx, cy = y['capa_dunya']; kx, kz = y['capa_harita']; T = Transformer.from_crs(32600 + d, 3857, always_xy=True); o = 20037508.342789244; n = 2 ** z; X, Y = T.transform([cx - r * 1.45, cx + r * 1.45] * 2, [cy - r * 1.45] * 2 + [cy + r * 1.45] * 2); f = lambda v: (v + o) / (2 * o) * n
    x0, x1 = int(f(min(X))), int(f(max(X))); y0, y1 = int(n - f(max(Y))), int(n - f(min(Y))); A = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), 'f4'); k = 0
    for i in range(y0, y1 + 1):
        for j in range(x0, x1 + 1):
            for dene in range(3):
                try: b = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{j}/{i}.png', timeout=40).read(); break
                except Exception as e: print('yeniden', i, j, e); time.sleep(1)
            q = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype('f4')
            A[(i - y0) * 256:(i - y0 + 1) * 256, (j - x0) * 256:(j - x0 + 1) * 256] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768; k += 1
    # oyun düzleminde ±R ızgarasına oku (20 m): x sağa, z güneye
    from scipy.ndimage import map_coordinates
    n2 = int(2 * R / 20); c = (np.arange(n2) + .5) * 20 - R; GX, GZ = np.meshgrid(c, c); t = math.radians(y['yon']); ff = (math.sin(t), math.cos(t)); rr = (math.cos(t), -math.sin(t)); q = y['yatay']; E = cx + ((GX - kx) * rr[0] - (GZ - kz) * ff[0]) / q; N = cy + ((GX - kx) * rr[1] - (GZ - kz) * ff[1]) / q; MX, MY = T.transform(E, N); px = (MX + o) / (2 * o) * n * 256 - x0 * 256; py = (o - MY) / (2 * o) * n * 256 - y0 * 256; H = map_coordinates(A, [py - .5, px - .5], order=1, mode='nearest'); np.savez(f'{C}/ham/{ad}_uzakham.npz', H=((H - y['su']) * y['dikey']).astype('f4'), R=R); print('uzak', k, 'karo', H.shape, H.min(), H.max())
if __name__ == '__main__':
    ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'
    if ne in ('yakin', 'hepsi'): indir(sys.argv[1])
    if ne in ('uzak', 'hepsi'): uzak(sys.argv[1])
