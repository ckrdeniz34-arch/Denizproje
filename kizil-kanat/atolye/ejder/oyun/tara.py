"""Gölgelendirici metinlerinde telefonda tanımsız olan hesaplar: ters kenarlı smoothstep, eksi olabilecek pow tabanı. python tara.py js/*.js"""
import re, sys
def ayir(t,i):
    k=0; b=i+1; L=[]
    for j in range(i,min(len(t),i+600)):
        c=t[j]
        if c in '([': k+=1
        elif c in ')]':
            k-=1
            if k==0: L.append(t[b:j]); return L,j
        elif c==',' and k==1: L.append(t[b:j]); b=j+1
    return L,i
def say(e):
    try: return float(eval(e.strip(),{}))
    except Exception: return None
for p in sys.argv[1:]:
    s=open(p,encoding='utf8').read(); ad=p.split('/')[-1]
    for m in re.finditer(r'(?<![\w.])smoothstep\(',s):
        L,j=ayir(s,m.end()-1)
        if len(L)==3:
            a,b=say(L[0]),say(L[1])
            if a is not None and b is not None and a>=b: print(f'{ad}:{s[:m.start()].count(chr(10))+1} TERS {s[m.start():j+1][:110]}')
    for m in re.finditer(r'(?<![\w.])pow\(',s):
        L,j=ayir(s,m.end()-1)
        if len(L)!=2: continue
        t=L[0].strip(); us=L[1].strip()
        if re.match(r'^(1\. - clamp\(|(max|clamp|abs|vec3\(max|smoothstep|length|sat|fract)\b)',t): continue
        if re.fullmatch(r'[\d.]+',t): continue
        if ' - ' in t or t.startswith('-') or 'dot(' in t: print(f'{ad}:{s[:m.start()].count(chr(10))+1} POW  taban = {t[:80]}   üs = {us[:20]}')
