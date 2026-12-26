const W = await KN.kur({ harita: null, su: null, n: 1, yer: [0, 100, 0, 0] }); KK.Arazi.yuk = KK.Arazi.yuk || (() => -500); KK.C.foto = 1; const k = W.liste[0], f = [], S = (fn, n) => { for (let i = 0; i < n; i++) f.push(() => fn(i)); };
const yan = () => KN.bak(0, [-19, 1.5, 0], [0, .2, .6], 44), on = () => KN.bak(0, [3, 1.5, -20], [0, 0, 0], 44);
KN.poz(0, { yer: [0, 100, 0], yon: 0, m: { itki: .7 } }, 2.5); let c = k.h.faz; while (k.h.faz > .05) KN.poz(0, { m: { itki: .7 } }, 1 / 60);
S(i => { if (i) KN.poz(0, { m: { itki: .7 } }, .05); yan(); }, 12); S(i => { KN.poz(0, { m: { itki: .7 } }, .05); on(); }, 12);
S(i => { KN.poz(0, { hiz: 28 + i * 6, yun: -i * 7, m: { itki: 0, dalis: 1, mizrak: 1, agiz: i < 3 ? 1 : 0 } }, .11); yan(); }, 6); S(i => { KN.poz(0, { hiz: 60 - i * 5, yun: -30 + i * 9, m: { itki: .5, pence: i < 3 ? 1 : 0, mizrak: 1 } }, .11); yan(); }, 6);
S(i => { KN.poz(0, { hiz: 28, yat: Math.min(i * 16, 64), om: i * .3, m: { itki: .2 } }, .13); KN.bak(0, [4, 5, 19], [0, 0, 0], 46); }, 6); S(i => { KN.poz(0, { hiz: 24 - i * 4.6, yun: 6, m: { itki: .6, fren: 1, pence: i > 2 ? 1 : 0, kon: i > 4 ? 1 : 0 } }, .16); yan(); }, 6);
await KN.sayfa('a', f, 6, 312, 144);
