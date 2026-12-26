import re,sys,urllib.request,urllib.parse
from pyproj import Transformer
def liste(p):
    o=[];tok=''
    while True:
        u=f'https://prd-tnm.s3.amazonaws.com/?list-type=2&prefix=StagedProducts/Elevation/1m/Projects/{p}/TIFF/'+(f'&continuation-token={urllib.parse.quote(tok)}' if tok else '')
        s=urllib.request.urlopen(u,timeout=60).read().decode(); o+=re.findall(r'<Key>([^<]*\.tif)</Key><LastModified>[^<]*</LastModified><ETag>[^<]*</ETag>(?:<Checksum\w+>[^<]*</Checksum\w+>)*<Size>(\d+)</Size>',s)
        m=re.search(r'<NextContinuationToken>([^<]*)<',s)
        if not m: return o
        tok=m.group(1)
for p in sys.argv[1:]:
    L=liste(p); print(p,len(L)); print(' '.join(k.split('/')[-1][:40] for k,_ in L)[:2600])
for ad,lat,lon in (('Iceberg',48.815,-113.742),('Grinnell',48.757,-113.727),('Swiftcurrent',48.79,-113.66),('GTeton',43.741,-110.802),('Solitude',43.792,-110.845)):
    print(ad,[round(v) for v in Transformer.from_crs(4326,32612,always_xy=True).transform(lon,lat)])
