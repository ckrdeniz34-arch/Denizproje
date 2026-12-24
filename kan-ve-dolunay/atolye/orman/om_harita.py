import json, numpy as np; from PIL import Image, ImageDraw
o = json.load(open('om_out/harita.json')); im = Image.open('dunya/arazi.png').convert('RGB').resize((1280, 1280)); d = ImageDraw.Draw(im); R = dict(dev_cam=(20, 60, 40), cam=(40, 120, 70), cam2=(60, 150, 90), cinar=(230, 170, 40), selvi=(160, 60, 200), sogut=(80, 220, 230), fidan=(120, 220, 120), kaya1=(240, 240, 240), kaya2=(255, 255, 255), kaya3=(220, 220, 230), kayalik1=(255, 90, 90), kayalik2=(255, 60, 60), devrik=(200, 90, 20), saz=(200, 255, 100), dag=(30, 80, 60), ulu_agac=(255, 0, 255)); B = dict(dev_cam=3.6, cam=2.4, cam2=2.2, cinar=3.4, selvi=1.6, sogut=3, kaya1=1, kaya2=1, kaya3=1, kayalik1=3, kayalik2=3, devrik=2.5, saz=.8, dag=1.6, fidan=.9, ulu_agac=11)
for a, l in o.items():
    if a not in R: continue
    for x, z, k, y in l: r = B[a] * k; d.ellipse([x + 640 - r, z + 640 - r, x + 640 + r, z + 640 + r], fill=R[a])
import sys
if len(sys.argv) > 1: x0, z0, x1, z1 = map(float, sys.argv[1].split(',')); im = im.crop((x0 + 640, z0 + 640, x1 + 640, z1 + 640)).resize((int((x1 - x0) * 4), int((z1 - z0) * 4)), Image.LANCZOS)
im.save('om_out/harita.png')
