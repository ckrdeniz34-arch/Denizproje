/* Deneme botu: görevi baştan sona KK.Girdi.bot üzerinden, insan gibi oynar. Yalnız ekranda görüleni bilir (hedef işareti, nişan halkası, tehdit yayı, önündeki dağ);
   gördüğüne tepki süresi kadar geç karşılık verir, çubuğu titrer, arada dalar. Oyuna girmez; node'da (atolye/savas/denge.js) ve sayfada (fetch + eval) çalışır.
   KK.Bot.kur({ usta: 'acemi' | 'orta' | 'usta', tohum })     KK.Bot.adim(dt)  oyunun her adımından önce
   KK.Bot.oyna({ sn, usta, tohum, ciz: kaç adımda bir çizilsin (0 hiç), dur: aşama adı }) -> { bitti, sure, dusme, asamalar: [{ ad, sn, dusme }], hasar: { tür: can }, sonuc, hatalar, izler }
   k = KK.Bot.kayit(aynı seçenekler); while (k.bir()) await ...; k.son()   resim çekerek oynatmak için */
(function (KK) {
  'use strict';
  const M = KK.M, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);
  // tepki sn; titre: çubuk gürültüsü; ayak: çubuğun hızı (1/sn); takla: tehdide yuvarlanma olasılığı; dal: dalgınlık [ortalama ara, süre]; hiz: yolda HIZ kullanma payı; topAra: iki top arası düşünme; alevUzak: aleve bastığı uzaklık;
  // kor: önündeki dağı görmez; dur, sap: [ortalama ara, süre] havada durma, amaca sırt dönme; unut: pençe çıkınca basana kadar geçen süre (sn); yuk: gereksiz yükseklik; kay: yön yanılması (radyan, ağır ağır değişir); bak: yeni amaçta çevresine bakınma (sn); ac: hedefi geçince ne kadar açılır (m); bos: kapalı kepenge ateş etme olasılığı; kac: vurulunca kaçma (sn)
  const USTA = {
    // sakar: duvara dağa bakmaz, pençeyi geç hatırlar, hiç yuvarlanmaz, havada durur, amaca sırtını döner, alevi boşa harcar
    sakar: { tepki: .6, titre: .34, ayak: 3.6, takla: 0, dal: [7, 2.2], hiz: .45, topAra: 3.6, alevUzak: 150, yuk: 6, aci: .3, bekle: 1.6, kay: .5, bak: 9, ac: 110, bos: .9, kac: 0, kor: 1, dur: [22, 4], sap: [30, 6], unut: 9 },
    acemi: { tepki: .45, titre: .2, ayak: 4.5, takla: .08, dal: [10, 1.7], hiz: .1, topAra: 2.8, alevUzak: 104, yuk: 14, aci: .2, bekle: 1, kay: .25, bak: 7, ac: 80, bos: .8, kac: 0 },
    orta: { tepki: .29, titre: .09, ayak: 8, takla: .5, dal: [26, .9], hiz: .6, topAra: 1.2, alevUzak: 80, yuk: 7, aci: .13, bekle: .4, kay: .1, bak: 3, ac: 30, bos: .25, kac: 1.6 },
    usta: { tepki: .23, titre: .035, ayak: 12, takla: .85, dal: [120, .4], hiz: .9, topAra: .4, alevUzak: 74, yuk: 2, aci: .09, bekle: .1, kay: .03, bak: .7, ac: 0, bos: .03, kac: 0 },
  };
  const B = KK.Bot = { USTA }; let U, R, t, gor, kuyruk, cub, kip, kipT, dalT, dalS, ou, topT, taklaK, taraf, kacT, tikan, kayF, asK, asT, bosK, canK, durT, sapT, penT; const N = 64, AD = 4096 / N; let kot = null, yolD = null, yolH = null;
  const G = () => KK.Gorev, S = () => KK.Savas, O = () => KK.Oyuncu;

  /* ---------- yol: vadiyi gören göz ---------- kaba kareler üzerinde hedefe uzaklık alanı; yüksek kareler pahalı */
  const kotAl = () => { kot = new Float32Array(N * N); for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { let m = -99; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) m = Math.max(m, KK.Arazi.yuk((j + (a + .5) / 3) * AD - 2048, (i + (b + .5) / 3) * AD - 2048)); kot[i * N + j] = Math.max(0, m); } };
  const kare = v => M.clamp(Math.floor((v + 2048) / AD), 0, N - 1);
  const alan = (x, z, y) => { // Dijkstra (küçük ızgara; sıralı kova)
    if (!kot) kotAl(); const h = kare(z) * N + kare(x); if (yolH === h && yolD) return; yolH = h; const D = yolD = new Float32Array(N * N).fill(1e9), K = [[h]]; D[h] = 0; for (let k = 0; k < K.length; k++) for (const p of K[k] || []) { if (Math.floor(D[p]) !== k) continue; const i = Math.floor(p / N), j = p % N; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { if (!a && !b) continue; const q = i + a, r = j + b; if (q < 0 || r < 0 || q >= N || r >= N) continue; const o = q * N + r, e = kot[o], c = (a && b ? 1.41 : 1) * (1 + (e > 45 ? (e - 45) / 22 : 0)) + (Math.abs(q * AD - 2016) > 1700 || Math.abs(r * AD - 2016) > 1700 ? 4 : 0), d = D[p] + c; if (d < D[o] - 1e-3) { D[o] = d; const u = Math.floor(d); (K[u] = K[u] || []).push(o); } } } };
  const acikMi = (x0, y0, z0, x1, y1, z1, pay) => { const L = uz3(x1 - x0, 0, z1 - z0), n = Math.ceil(L / 36); for (let i = 1; i < n; i++) { const k = i / n; if (KK.Arazi.yuk(M.lerp(x0, x1, k), M.lerp(z0, z1, k)) > M.lerp(y0, y1, k) - pay) return false; } return true; };
  const ara = { x: 0, y: 0, z: 0, son: false };
  // hedefe doğrudan görüş yoksa vadinin kıvrımını izler: alanda aşağı yürür, görebildiği en uzak kareye gider
  const yolNokta = (p, h) => { ara.x = h.x; ara.y = h.y; ara.z = h.z; ara.son = true; if (acikMi(p.x, p.y, p.z, h.x, Math.max(h.y, 8), h.z, 5)) return ara; alan(h.x, h.z); let c = kare(p.z) * N + kare(p.x), e = c; for (let k = 0; k < 22; k++) { let b = c, bd = yolD[c]; const i = Math.floor(c / N), j = c % N; for (let a = -1; a < 2; a++) for (let q = -1; q < 2; q++) { const u = i + a, v = j + q; if (u < 0 || v < 0 || u >= N || v >= N) continue; const o = u * N + v; if (yolD[o] < bd) { bd = yolD[o]; b = o; } } if (b === c) break; c = b; const x = (c % N + .5) * AD - 2048, z = (Math.floor(c / N) + .5) * AD - 2048; if (k > 1 && !acikMi(p.x, p.y, p.z, x, Math.max(p.y, kot[c] + 14), z, 4)) break; e = c; } ara.x = (e % N + .5) * AD - 2048; ara.z = (Math.floor(e / N) + .5) * AD - 2048; ara.y = Math.max(22, kot[e] + 18); ara.son = false; return ara; };

  /* ---------- görme: tepki süresi kadar geriden ---------- */
  const bosGor = () => ({ t: 0, hv: false, hx: 0, hy: 0, hz: 0, et: '', nv: false, nx: 0, ny: 0, nz: 0, nu: 0, nt: '', ng: '', alevde: false, topta: false, tk: 0, ts: 9, tt: '', px: 0, py: 0, pz: 0, yon: 0, yunus: 0, hiz: 0, kor: 1, top: 3, can: 1, pence: '', baglan: false, asama: '', acik: true });
  const bakGor = g => { const o = O(), s = S(), d = G().durum, n = s.nisan, q = s.tehditler[0], b = KK.Patron.b; g.t = t; g.hv = !!d.hedef; if (d.hedef) { g.hx = d.hedef.x; g.hy = d.hedef.y; g.hz = d.hedef.z; } g.et = d.etiket; g.asama = d.asama || ''; g.nv = n.var; g.nx = n.x; g.ny = n.y; g.nz = n.z; g.nu = n.uz; g.nt = n.tur; g.ng = n.grup || ''; g.alevde = n.alevde; g.topta = n.topta; g.tk = q ? q.k : 0; g.ts = q ? q.sure : 9; g.tt = q ? q.tur : ''; g.px = o.p.x; g.py = o.p.y; g.pz = o.p.z; g.yon = o.yon; g.yunus = o.yunus; g.hiz = o.hiz; g.kor = o.kor; g.top = o.top; g.can = o.can / o.azami; g.pence = o.pence ? o.pence.ad : ''; g.baglan = !!o.baglan; g.acik = !b || b.durum > 1 && b.durum < 6; };

  B.kur = o => { o = o || {}; U = Object.assign({}, USTA[o.usta || 'orta'], o.ek); B.ad = o.usta || 'orta'; R = M.RNG((o.tohum || 1) * 7919 + 13); t = 0; kuyruk = []; for (let i = 0; i < 64; i++) kuyruk.push(bosGor()); gor = 0; cub = { x: 0, y: 0 }; kip = 'git'; kipT = 0; dalT = U.dal[0] * (.5 + R()); dalS = 0; ou = [0, 0]; topT = 0; taklaK = null; taraf = R() < .5 ? 1 : -1; kacT = 0; kayF = [R() * 6.28, R() * 6.28]; asK = ''; asT = 0; bosK = false; canK = 1; durT = [U.dur ? U.dur[0] * (.5 + R()) : 1e9, 0]; sapT = [U.sap ? U.sap[0] * (.5 + R()) : 1e9, 0]; penT = 0; tikan = { x: 0, y: 0, z: 0, t: 0, n: 0 }; yolH = null; const b = B.g = { x: 0, y: 0, alev: false, hiz: false, fren: false, top: false, takla: false, pence: false, kukre: false }; KK.Girdi.bot = b; return B; };
  const TAS = { kule: 1, sur: 1, kapi: 1, yapi: 1 }, basla = (k, sn) => { kip = k; kipT = sn || 0; };

  /* ---------- karar ve parmaklar ---------- */
  B.adim = dt => {
    t += dt; const b = B.g; if (KK.Girdi.bot !== b) KK.Girdi.bot = b; bakGor(kuyruk[gor % 64]); const ge = Math.min(gor, Math.round(U.tepki / dt), 60), g = kuyruk[(gor - ge) % 64]; gor++; const n1 = kuyruk[(gor - 1) % 64];
    b.alev = false; b.hiz = false; b.fren = false; if (O().olu || G().film && 0) { cub.x = cub.y = 0; b.x = b.y = 0; basla('git'); return; }
    kipT -= dt; topT -= dt; dalT -= dt; if (dalT <= 0) { dalS = U.dal[1] * (.6 + R() * .8); dalT = U.dal[0] * (.5 + R()); } if (dalS > 0) dalS -= dt; for (let i = 0; i < 2; i++) ou[i] += (-ou[i] * 1.6 + (R() + R() + R() - 1.5) * 2.6 * U.titre / Math.sqrt(dt * 60)) * dt * 6;
    let wx = 0, wy = 26, hizli = false, fren = false, hx = g.hx, hy = g.hy, hz = g.hz; const as = g.asama, tas = TAS[g.nt], dx = hx - g.px, dz = hz - g.pz, yat = uz3(dx, 0, dz), f = M.angDiff(g.yon, Math.atan2(dx, -dz)); let yonH = g.yon, alev = false, yakinAtes = false, hedefY = null;
    if (g.hv) {
      const as_ = as === 'yumurta', hd = { x: hx, y: hy, z: hz }, p = { x: g.px, y: g.py, z: g.pz };
      if (as === 'siyir') { yonH = Math.atan2(dx, -dz); hedefY = 1.6; }
      else if (as_) { // yavaşla, üstünde asılı kal, pençele
        const q = yolNokta(p, hd); yonH = Math.atan2(q.x - g.px, -(q.z - g.pz)); if (yat < 75 && q.son) { fren = yat < 34 + g.hiz * .5; hedefY = hy + 4.5; if (yat > 9 && g.hiz < 5) fren = false; if (yat > 40) fren = false; } else hedefY = Math.max(q.son ? hy + 16 : q.y, 20); if (g.pence === 'yumurta') penT += dt; if (g.pence === 'yumurta' && dalS <= 0 && penT > (U.unut || 0)) b.pence = true; }
      else if (as === 'yuva') { const q = yolNokta(p, hd); yonH = Math.atan2(q.x - g.px, -(q.z - g.pz)); hedefY = q.son ? hy + 6 : q.y; hizli = yat > 260 && R() < 2 && U.hiz > .2; }
      else {
        // saldırı: hedefe dal, geçince açıl, dön
        const tasHedef = as === 'kule' || as === 'kapi', patron = as === 'patron', yer = as === 'kale' && g.et === 'KALEYE' || as === 'kamp' && g.et === 'KAMPA', acil = tasHedef ? 74 : patron ? 82 : 26, geriD = (tasHedef || patron ? 185 : 150) + U.ac;
        if (kip === 'git') { if (!yer && (yat < acil || Math.abs(f) > 1.45 && yat < geriD * .8)) { basla('acil', 1.2 + U.bekle); taraf = Math.abs(f) > .3 ? -Math.sign(f) : R() < .5 ? 1 : -1; } }
        else if (kip === 'acil' && (yat > geriD || kipT < -9)) basla('git');
        if (kip === 'git') { const q = yolNokta(p, hd); if (patron && !g.acik && !bosK._t) { bosK = { _t: 1, v: R() < U.bos }; } if (g.acik) bosK = false; yonH = Math.atan2(q.x - g.px, -(q.z - g.pz)); hedefY = q.son ? hy + (tasHedef ? 10 : patron ? 14 : 9) + U.yuk * .6 + Math.min(30, yat * .05) : q.y + U.yuk; hizli = yat > 330 && U.hiz > R() * 0 + .4 || yat > 520 && U.hiz > .2; if (tasHedef && g.top < 1 && yat < 240) { yonH += taraf * 1.35; hedefY += 12; } if (patron && !g.acik && yat < 170) yonH += taraf * 1.1; }
        else { yonH = Math.atan2(-dx, dz) + taraf * .5 * M.clamp(1 - yat / 120, 0, 1); hedefY = Math.max(24, hy + 12 + U.yuk); const q = yolNokta(p, { x: g.px - dx / (yat || 1) * 150, y: hedefY, z: g.pz - dz / (yat || 1) * 150 }); if (!q.son) yonH = Math.atan2(q.x - g.px, -(q.z - g.pz)); hizli = U.hiz > .5; }
        // ateş: halka hedefteyse. Alev yakında, top uzakta ve taşta. Amaç satırı kule ya da kapı diyorsa topunu ona saklar
        if (g.nv && dalS <= 0) { const nx = g.nx - g.px, nz = g.nz - g.pz, na = Math.abs(M.angDiff(g.yon, Math.atan2(nx, -nz))), kapali = g.nt === 'makine' && false; if (g.nu < U.alevUzak && na < .75 && g.kor > (n1.kor > .3 || b._a ? .02 : .3) && !(tas && g.top > 0) && (!patron || g.acik)) alev = true;
          const degerli = tasHedef ? g.ng === as : g.ng === as || tas || g.nt === 'balista' || g.nt === 'mancinik' || g.nt === 'kayik' || g.nt === 'ejderkiran'; if (g.topta && g.top > 0 && topT <= 0 && degerli && na < .5 && g.nu < (tas || patron ? 250 : 210) && g.nu > (tas ? 30 : 48) && (!patron || g.acik || bosK && bosK.v) && !(as === 'kayik' && g.top < 2 && g.nu < 90)) { b.top = true; topT = U.topAra * (.7 + R() * .9); } }
      }
    }
    // yeni amaç: önce çevresine bakınır; ağır vurulunca bir süre uzaklaşır
    if (as !== asK) { asK = as; asT = U.bak * (.6 + R() * .8); } if (asT > 0) { asT -= dt; if (as !== 'siyir' && as !== 'yumurta') { yonH = g.yon + Math.sin(t * .9) * .5; alev = false; b.top = false; if (hedefY !== null) hedefY = Math.max(hedefY, 30); } } if (canK - g.can > .1 && U.kac && as !== 'yumurta' && as !== 'yuva') { basla('acil', U.kac * .5); taraf = R() < .5 ? 1 : -1; } canK = g.can;
    // tehdit: tepki süresi sonunda kararı verir; yuvarlanır ya da sert döner
    if (g.tk > .8 && g.ts < .95 && g.tt !== 'fici') { if (taklaK === null) { taklaK = R(); if (taklaK < U.takla) b.takla = true; else if (taklaK < U.takla + .3) { kacT = .7; taraf = R() < .5 ? 1 : -1; } } } else if (g.tk < .5) taklaK = null; if (g.baglan) hizli = true; if (g.tt === 'fici' && g.tk > .6 && kacT <= 0 && R() < U.takla * .05) { kacT = .8; taraf = R() < .5 ? 1 : -1; }
    if (g.can < .35 && kip === 'git' && U.hiz > .4 && as !== 'yumurta' && as !== 'yuva' && R() < .01) basla('acil', 3); if (kacT > 0) { kacT -= dt; yonH = g.yon + taraf * 1.4; }
    if (U.dur && (durT[0] -= dt) <= 0) { if (durT[1] <= 0) durT[1] = U.dur[1] * (.6 + R() * .8); durT[1] -= dt; fren = true; if (durT[1] <= 0) durT[0] = U.dur[0] * (.5 + R()); } if (U.sap && (sapT[0] -= dt) <= 0) { if (sapT[1] <= 0) { sapT[1] = U.sap[1] * (.6 + R() * .8); sapT[2] = g.yon + (R() < .5 ? 2.4 : -2.4); } sapT[1] -= dt; yonH = sapT[2]; hedefY = 30 + 40 * Math.sin(t); if (sapT[1] <= 0) sapT[0] = U.sap[0] * (.5 + R()); }
    // çubuk: yön ve yükseklik hatasından; önündeki dağ görülürse kalk
    const yer0 = Math.max(KK.Arazi.yuk(g.px, g.pz), 0), s = Math.sin(g.yon), c = -Math.cos(g.yon); let engel = 0; if (!U.kor) for (let u = 40; u < 40 + g.hiz * 3; u += 30) engel = Math.max(engel, KK.Arazi.yuk(g.px + s * u, g.pz + c * u) + 14 - (as === 'siyir' ? 14 : 0)); let Y = hedefY === null ? 28 : hedefY; Y = Math.max(Y, engel, as === 'siyir' ? 0 : yer0 + (U.kor ? 1 : 7)); yonH += U.kay * (Math.sin(t * .31 + kayF[0]) + .6 * Math.sin(t * .83 + kayF[1])); const e = M.angDiff(g.yon, yonH), dy = Y - g.py, eg = Math.atan2(dy, Math.max(45, g.hiz * 1.6));
    wx = M.clamp(e * 1.7, -1, 1); if (Math.abs(e) < U.aci * .5) wx *= .5; wy = fren ? M.clamp(dy * .22, -1, 1) : M.clamp((eg - g.yunus * .35) * (eg > 0 ? 1.5 : 1.2), -1, 1); if (dalS > 0) { wx = cub.x * .97; wy = cub.y * .9; } wx = M.clamp(wx + ou[0], -1, 1); wy = M.clamp(wy + ou[1] * .7, -1, 1); const k = U.ayak * dt; cub.x = M.yaklas(cub.x, wx, k); cub.y = M.yaklas(cub.y, wy, k); if (Math.abs(cub.x) < .02) cub.x = 0;
    b.x = cub.x; b.y = cub.y; b.alev = alev; b._a = alev; b.hiz = hizli && Math.abs(e) < .7 && !fren && dalS <= 0; b.fren = fren;
    // takıldı mı: altı saniyede on metre gitmediyse yazılır (hata sayılır)
    tikan.t += dt; if (tikan.t > 6) { const o = O().p; if (uz3(o.x - tikan.x, o.y - tikan.y, o.z - tikan.z) < 10 && as !== 'yumurta' && !G().durum.film) tikan.n++; tikan.x = o.x; tikan.y = o.y; tikan.z = o.z; tikan.t = 0; }
  };

  /* ---------- baştan sona oyna ---------- */
  // kayit(o): dinlemeye başlar -> { bir(): bir adım oynar, false dönerse bitti; son(): rapor }
  B.kayit = o => {
    o = o || {}; const A = KK.Ana, L = [], hs = {}, iz = [], coz = [], n = Math.round((o.sn || 1200) * 60); A.elle = true; B.kur(o); let bitti = null, onceki = G().durum.asama, bas = G().sure, dus = 0, enUzun = 0, i = 0, neden = ''; const yaz = m => { iz.push(`${G().sure.toFixed(0).padStart(4)} sn  ${m}`); if (o.yaz) o.yaz(m); }, yer = () => `(${O().p.x.toFixed(0)},${O().p.y.toFixed(0)},${O().p.z.toFixed(0)})`;
    coz.push(KK.on('hasar', h => { hs[h.tur] = (hs[h.tur] || 0) + h.miktar; }), KK.on('oldu', q => { dus++; yaz(`DÜŞTÜ: ${q.neden}, ${G().durum.asama} ${yer()}`); }), KK.on('asama', a => { if (onceki) L.push({ ad: onceki, sn: Math.round(G().sure - bas), dusme: dus }); onceki = a.ad; bas = G().sure; dus = 0; yaz(`aşama ${a.ad}, can ${O().can.toFixed(0)} ${yer()}`); }), KK.on('madalya', m => yaz('madalya ' + m.ad)), KK.on('bitti', q => { L.push({ ad: onceki, sn: Math.round(G().sure - bas), dusme: dus }); bitti = q; }), KK.on('patronEvre', q => yaz('patron evre ' + q.evre)), KK.on('zincirTakildi', () => yaz('zincir taktı')), KK.on('zincirKoptu', q => yaz('zincir koptu: ' + q.nasil)));
    return {
      bir() { if (i >= n || bitti || neden) return false; B.adim(1 / 60); A.dur = false; const t0 = performance.now(); A.adim(1 / 60); if (o.ciz && i % o.ciz === 0) A.ciz(1, o.ciz / 60); enUzun = Math.max(enUzun, performance.now() - t0); i++; const p = O().p; if (!(p.x === p.x && p.y === p.y && p.z === p.z)) neden = 'NaN yer'; else if (p.y < Math.min(KK.Arazi.yuk(p.x, p.z), 0) - 3 || Math.abs(p.x) > 2200 || Math.abs(p.z) > 2200 || p.y > 760) neden = 'dünyadan düştü ' + yer(); else if (o.dur && G().durum.asama === o.dur) neden = 'durdu'; else if (o.her && o.her(i) === false) neden = 'kesildi'; if (neden) yaz(neden); return true; },
      son() { for (const f of coz) f(); KK.Girdi.bot = null; for (const a in hs) hs[a] = Math.round(hs[a]); return { usta: B.ad, bitti: !!bitti, sure: Math.round(G().sure), dusme: G().dusme, asamalar: L, hasar: hs, sonuc: bitti, takilma: tikan.n, asama: G().durum.asama, neden, hatalar: (KK.hatalar || []).slice(), izler: iz, adim: i, enUzun: +enUzun.toFixed(1) }; } };
  };
  B.oyna = o => { const k = B.kayit(o); while (k.bir()); return k.son(); };
  // yazıya dök: tek satır özet
  B.ozet = r => `${r.usta} ${r.bitti ? 'bitti' : 'BİTMEDİ (' + r.asama + (r.neden ? ', ' + r.neden : '') + ')'} ${(r.sure / 60).toFixed(1)} dk, düşme ${r.dusme} | ` + r.asamalar.map(q => `${q.ad} ${q.sn}${q.dusme ? '/' + q.dusme : ''}`).join(' ') + ` | hasar ${JSON.stringify(r.hasar)}` + (r.sonuc ? ` | yıldız ${r.sonuc.yildiz} kor ${r.sonuc.kor} [${Object.keys(r.sonuc.madalya)}]` : '') + (r.takilma ? ` TAKILMA ${r.takilma}` : '') + (r.hatalar.length ? ' HATA ' + r.hatalar.slice(0, 2).join(' // ') : '');
})(window.KK);
