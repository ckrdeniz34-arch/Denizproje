const W = await KN.kur({ harita: null, su: null, n: 1, yer: [0, 100, 0, 0] }); KK.C.foto = 1; const k = W.liste[0], f = [], S = (fn, n) => { for (let i = 0; i < n; i++) f.push(() => fn(i)); }; const yan = () => KN.bak(0, [-15, 1.5, .5], [0, .2, .3], 42), on = () => KN.bak(0, [4, 3, -16], [0, 0, 0], 42);
KN.poz(0, { yer: [0, 100, 0], yon: 0, m: { itki: .95 } }, 3); while (!(k.h.faz < .04 && k.h.kalan > 0)) KN.poz(0, { m: { itki: .95 } }, 1 / 60);
S(i => { if (i) KN.poz(0, { m: { itki: .95 } }, 1 / 24); yan(); }, 12); S(i => { KN.poz(0, { m: { itki: .95 } }, 1 / 24); on(); }, 12); S(i => { KN.poz(0, { m: { itki: .1 } }, .09); on(); }, 6);
S(i => { KN.poz(0, { hiz: 24 - i * 4.6, yun: 6, m: { itki: .6, fren: 1, pence: i > 2 ? 1 : 0, kon: i > 4 ? 1 : 0 } }, .16); yan(); }, 6);
await KN.sayfa('a', f, 6, 312, 144);
