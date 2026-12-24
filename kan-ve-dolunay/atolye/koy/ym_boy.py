import gzip
V='/home/user/Denizproje/kan-ve-dolunay/veri/'; g=lambda L,U=('bin','json'): sum(len(gzip.compress(open(V+a+'.'+u,'rb').read(),9)) for a in L for u in U)
P={'Sisliköy':'ev1 ev2 ev3 saat_kulesi kuyu kalas isikli_cam camasir kedi','Değirmentepe':'degirmen kanat samanlik kuru_duvar korkuluk davul ot_yigini basak','Kervansaray':'kervansaray kervan_kapi kemer_isik vagon'}
for k,v in P.items(): b=g(v.split()); print(f'{k}: {b/1024:.0f} KiB = {b/1000:.0f} kB (json dahil) | '+' '.join(f'{a} {g([a])/1024:.0f}' for a in v.split()))
