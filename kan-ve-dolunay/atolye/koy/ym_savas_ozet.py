import re,sys,glob,collections
for b in ('sislikoy','kervansaray','degirmentepe'):
    for t in (1,2):
        try: s=open(f'/tmp/claude-0/s/783266936784/scratchpad/kd/ym_savas_{sys.argv[1]}_{b}_{t}.log').read()
        except OSError: continue
        R=[l for l in s.split('\n') if re.match(rf'{b} t{t} #',l)]; al=[l for l in R if 'ALINDI' in l]; sn=[int(re.search(r'ALINDI (\d+)',l)[1]) for l in al]; isi=[int(re.search(r'ışınlanan (\d+)',l)[1]) for l in R]; hs=[int(re.search(r'hedefsiz (\d+) sn',l)[1]) for l in R]; du=[int(re.search(r'düşme (\d+)',l)[1]) for l in R]; do=[int(re.search(r'dolandı (\d+)',l)[1]) for l in R]; y=collections.Counter()
        for l in R:
            for k,v in re.findall(r'(-?\d+,-?\d+):(\d+)s',l): y[k]+=int(v)
        print(f'{b:13s} taraf {t}: {len(al)}/{len(R)} alındı, süre {min(sn) if sn else 0}-{max(sn) if sn else 0} sn, ışınlanan toplam {sum(isi)}, hedefsiz toplam {sum(hs)} sn (en çok {max(hs) if hs else 0}), düşme {sum(du)}, kahraman dolanma {sum(do)} | hedefsiz yerler {y.most_common(5)}')
        for l in s.split('\n'):
            if 'HATA' in l or 'konsol' in l or 'BİTMEDİ' in l: print('    ',l[:420])
