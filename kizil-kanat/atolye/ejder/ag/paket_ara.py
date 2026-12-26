"""Daha sık yerleşim arar (arka planda uzun iş): bulduğu en iyisini hemen S/ejder/ag/yerlesim.npz'ye yazar. python paket_ara.py [başlangıç px/m] [saniye]"""
import sys, time, os, numpy as np; from ortak import *; import paket, topla
D = float(sys.argv[1]); sure = float(sys.argv[2]); t = time.time(); d, p, C, A, *_ = topla.kur(); imza = float(sum(np.abs(x).sum() for x, _ in A)); W = [(.35, .12), (.15, .15), (.6, .05), (.05, .05), (.3, .3), (.2, .02), (.45, .25)]; toh = 1; adim = 1.025; son = None
while time.time() - t < sure:
    L = paket.hazir(A, D, 4, 8, None); y = None
    for k in range(9):
        y = paket.yerlestir(A, D, 2048, 4, 8, toh, *W[toh % 7], L); toh += 1
        if y or time.time() - t > sure: break
    print(f'{time.time() - t:5.0f} s  {D:.1f} px/m', 'sığdı' if y else 'sığmadı', 'tohum', toh - 1, flush=True)
    if y: son = D; np.savez(IS + 'yerlesim_yeni.gecici.npz', D=D, yer=np.array(y, float), imza=imza); os.replace(IS + 'yerlesim_yeni.gecici.npz', IS + 'yerlesim_yeni.npz'); D *= adim
    elif adim > 1.006 and son: adim = 1 + (adim - 1) / 2; D = son * adim
    elif son: toh += 1
    else: D *= .985
