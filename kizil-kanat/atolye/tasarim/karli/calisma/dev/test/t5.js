await dunya({ efekt: 1 }); const A = KK.AkDev; const F = 'ön'; const smooth = KK.M.smooth;
KK.C.foto = 3; const hr = KK.Arazi.harita.yer.dev; A.koy(120, -690, 20 * Math.PI / 180); const d = Dv(), h = d.h; d.goz = d.gozH = 1; d.kar = d.karH = .22; d.uyku = 0; h.sifirla();
const bak = (ac, uz, yk) => [h.x + Math.sin(h.yon + ac * Math.PI / 180) * uz, h.y + yk, h.z - Math.cos(h.yon + ac * Math.PI / 180) * uz];
const cek1 = async (ad, ac, uz, yk, by, f) => { const p = bak(ac, uz, yk); for (let i = 0; i < 150; i++) h.adim(1 / 60, ...p); d.ilkA = true; d.adim(0); kam(ac, uz, yk, by, f); KK.Ana.ciz(1, 1 / 60); await kare(ad, 852); };
d.lev[0].erime = .55; d.lev[0].islak = .8; d.lev[0].isi = .5; d.lev[1].erime = 1.1; d.lev[1].isi = 1.1; d.lev[1].islak = .4; d.kor = .35;
await cek1('45 m, yarı erimiş ve açık levha', 10, 42, 30, 25, 50); await cek1('yüz', -14, 20, 33, 29.5, 46); await cek1('85 m sağ ön', 40, 85, 30, 18, 42); d.lev[0].erime = 0; d.lev[0].isi = 0; d.lev[1].erime = 0; d.lev[1].isi = 0; d.lev[0].islak = d.lev[1].islak = 0; d.kor = 0; await cek1('sırt', 165, 48, 34, 24, 50);
await kagit('a', 2); return KK.hatalar ? KK.hatalar.join('\n').slice(0, 1500) : 'ok';
