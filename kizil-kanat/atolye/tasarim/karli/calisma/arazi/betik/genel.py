# kaba genel bakış: bir UTM penceresini 'adim' metrede indirir (karoların küçük kopyalarından). genel.py ad x0 y0 x1 y1 adim proje[,proje...]
import os,sys,time,math
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR'); os.environ.setdefault('CURL_CA_BUNDLE','/root/.ccr/ca-bundle.crt')
import numpy as np, rasterio
from rasterio.enums import Resampling
from concurrent.futures import ThreadPoolExecutor
ad=sys.argv[1]; X0,Y0,X1,Y1,S=map(int,sys.argv[2:7]); PR=sys.argv[7].split(',')
A=np.full(((Y1-Y0)//S,(X1-X0)//S),np.nan,'f4'); t=time.time()
def oku(q):
    x,y,p=q; a0,a1,b0,b1=max(X0,x*10000),min(X1,(x+1)*10000),max(Y0,(y-1)*10000),min(Y1,y*10000)
    if a0>=a1 or b0>=b1: return None
    try:
        with rasterio.open(f"/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/{p}/TIFF/USGS_1M_12_x{x}y{y}_{p}.tif") as d:
            w=rasterio.windows.from_bounds(a0,b0,a1,b1,d.transform); a=d.read(1,window=w,out_shape=((b1-b0)//S,(a1-a0)//S),resampling=Resampling.average if S<9 else Resampling.nearest,boundless=True,fill_value=-9999).astype('f4'); a[a<-1000]=np.nan; print(p,x,y,d.overviews(1),round(time.time()-t),'s',flush=True); return (Y1-b1)//S,(a0-X0)//S,a
    except rasterio.errors.RasterioIOError as e: print('yok',p,x,y,str(e)[:50],flush=True); return None
L=[(x,y,p) for p in PR for x in range(X0//10000,-(-X1//10000)) for y in range(Y0//10000+1,-(-Y1//10000)+1)]
with ThreadPoolExecutor(6) as e:
    for r in e.map(oku,L):
        if r is None: continue
        i,j,a=r; h,w=min(a.shape[0],A.shape[0]-i),min(a.shape[1],A.shape[1]-j); b=A[i:i+h,j:j+w]; m=np.isnan(b); b[m]=a[:h,:w][m]
np.save(f'genel/{ad}.npy',A); print(A.shape,np.nanmin(A),np.nanmax(A),'boş',float(np.isnan(A).mean()),round(time.time()-t))
