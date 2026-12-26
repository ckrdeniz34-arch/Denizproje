import re
s=open('/home/user/Denizproje/kizil-kanat/atolye/kanatli/akil.cjs').read()
s=s.replace("let sal = 0;","let sal = 0; if (W.say.sert > (say.srt || 0)) { say.srt = W.say.sert; let e = null; for (const k of W.liste) if (k.durum <= 7 && (!e || k.yerden < e.yerden)) e = k; console.log('SERT', (n / 60).toFixed(1), W.ADLAR[e.durum], 't', e.t.toFixed(2), 'hiz', e.hiz.toFixed(0), 'yun', e.yun.toFixed(2), 'gy', e.gy.toFixed(2), 'om', e.om.toFixed(2), 'yer', e.yerden.toFixed(1), 'kacA', e.kacA.toFixed(2), 'poz', e.p.x.toFixed(0), e.p.y.toFixed(0), e.p.z.toFixed(0), 'O', O.p.x.toFixed(0), O.p.y.toFixed(0), O.p.z.toFixed(0)); }")
s=s.replace("require('../ucus/yukle.cjs')","require('/home/user/Denizproje/kizil-kanat/atolye/ucus/yukle.cjs')").replace("path.resolve(__dirname, '../..')","'/home/user/Denizproje/kizil-kanat'")
open('/tmp/claude-0/s/783266936784/scratchpad/ej/karli/kanatli/iz.cjs','w').write(s)
