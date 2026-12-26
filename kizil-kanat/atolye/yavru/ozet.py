"""toplu.sh günlüğünü özetler: bulgu türü başına kare sayısı, kaç uçuşta, en kötü örnekler. Kullanım: python3 atolye/yavru/ozet.py çıktı.log"""
import re, sys, collections
S = collections.OrderedDict(); ucus = 0; tur = None; ad = ''; kare = 0
for s in open(sys.argv[1]):
    m = re.match(r'([\d.]+) dk, tohum (\d+), (\w+):.*?([\d.]+) sn işlemci', s)
    if m: ucus += 1; ad = m[2] + ' ' + m[3]; kare += float(m[1]) * 3600; continue
    m = re.match(r' !! (.+?) (\d+)\s*$', s)
    if m: tur = m[1]; a = S.setdefault(tur, [0, set(), []]); a[0] += int(m[2]); a[1].add(ad); continue
    if tur and re.match(r'\s+[\d.]+sn', s): S[tur][2].append((ad, s.strip()[:150]))
print(ucus, 'uçuş,', round(kare / 60), 'sn uçuş; yavru başına', round(kare), 'adım')
for a, (n, u, o) in sorted(S.items(), key=lambda q: -q[1][0]):
    print(f'{a}: {n} kare, {len(u)} uçuşta'); [print('     ', q, '|', e) for q, e in o[:int(sys.argv[2]) if len(sys.argv) > 2 else 4]]
