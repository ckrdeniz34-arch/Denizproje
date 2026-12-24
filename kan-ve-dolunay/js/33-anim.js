/* Canlandırma: bir bedenin üstünde klip oynatma, yumuşak geçiş, hıza göre yürüyüş karışımı, baş çevirme ve eğilme. */
(function (KD) {
  'use strict';
  const H = KD.Har, M = KD.M;
  const Iz = () => ({ k: null, t: 0, hiz: 1, bas: 0, son: 0, dongu: false, w: 1, gec: 0, dizi: null, faz: 0, kip: '' });
  // a.b: beden, a.kl: klip takımı. İzler üst üste durur, en üstteki tamamen açılınca alttakiler atılır
  H.Anim = function (beden, kl) { this.b = beden; this.kl = kl; this.iz = []; this.hvz = [Iz(), Iz(), Iz(), Iz(), Iz()]; this.gec = new H.Durus(beden.isk.m); this.ek = null; this.egX = 0; this.egZ = 0; this.basY = 0; this.basX = 0; this.don = null; };
  const P = H.Anim.prototype;
  P._yeni = function (gec) { let z = this.hvz.find(q => !this.iz.includes(q)); if (!z) z = this.iz.shift(); z.dizi = null; z.kip = ''; z.w = this.iz.length && gec > 0 ? 0 : 1; z.gec = gec; if (z.w >= 1) this.iz.length = 0; this.iz.push(z); return z; };
  // ad: klip; o: { hiz, bas (ms), son (ms), gec (sn), dongu, zorla }. Aynı döngü zaten oynuyorsa yalnız hızı değişir
  P.oyna = function (ad, o) { o = o || {}; const k = this.kl.klip[ad]; if (!k) { if (KD.HATA) KD.HATA('klip yok: ' + ad); return null; } const u = this.iz[this.iz.length - 1], dg = o.dongu === undefined ? k.dongu : o.dongu; if (u && !o.zorla && dg && u.k === k && !u.dizi) { u.hiz = o.hiz || 1; return u; } const z = this._yeni(o.gec === undefined ? 0.12 : o.gec); z.k = k; z.hiz = o.hiz || 1; z.bas = (o.bas || 0) / 1000; z.son = o.son ? o.son / 1000 : k.sure; z.t = z.bas; z.dongu = dg; z.ad = ad; return z; };
  // yürüyüş: dizi = [{ ad, v (doğal hız m/sn), k?, boy? }...] hıza göre komşu iki klip aynı adım fazında karışır
  P.yuru = function (kip, dizi, v, gec) { let u = this.iz[this.iz.length - 1]; if (!u || u.kip !== kip) { u = this._yeni(gec === undefined ? 0.16 : gec); u.kip = kip; u.dizi = dizi; for (const d of dizi) d.k = d.k || null; u.k = null; } u.v = v; return u; };
  // tutturulmuş poz: klibin tek karesi (ms) bekletilir
  P.dur = function (ad, ms, gec) { const z = this.oyna(ad, { bas: ms, son: ms + 1, hiz: 0, dongu: false, gec, zorla: true }); return z; };
  P.bitti = function () { const u = this.iz[this.iz.length - 1]; return !u || (!u.dongu && !u.dizi && u.t >= u.son - 1e-4); };
  P.ust = function () { return this.iz[this.iz.length - 1]; };
  P.adim = function (dt) {
    for (let i = 0; i < this.iz.length; i++) { const z = this.iz[i]; if (z.w < 1) z.w = z.gec > 0 ? Math.min(1, z.w + dt / z.gec) : 1;
      if (z.dizi) { const D = z.dizi, v = z.v; let a = 0; while (a < D.length - 2 && v > D[a + 1].v) a++; const b = Math.min(a + 1, D.length - 1), m = b === a ? 0 : M.clamp((v - D[a].v) / (D[b].v - D[a].v), 0, 1); z.a = a; z.b2 = b; z.m = m * m * (3 - 2 * m); const s = d => { const k = this.kl.klip[d.ad]; return d.v > 0.05 ? k.sure * d.v : k.sure; }; const ka = this.kl.klip[D[a].ad], kb = this.kl.klip[D[b].ad]; const oa = D[a].v > 0.05 ? Math.max(0.35, v) / (D[a].v * ka.sure) : 1 / ka.sure, ob = D[b].v > 0.05 ? Math.max(0.35, v) / (D[b].v * kb.sure) : 1 / kb.sure; z.faz = (z.faz + dt * (oa + (ob - oa) * z.m)) % 1; }
      else { z.t += dt * z.hiz; if (z.dongu) { const L = z.son - z.bas; if (z.t > z.son) z.t = z.bas + (z.t - z.bas) % L; } else if (z.t > z.son) z.t = z.son; } }
    for (let i = this.iz.length - 1; i > 0; i--) if (this.iz[i].w >= 1) { this.iz.splice(0, i); break; } };
  // ağız: kükreyiş, ısırık ve ağır vuruşlarda çene açılır (kliplerde çene yok)
  H.CENE = { bagir: .62, patla: .5, gogusac: .5, isir: .34, tirmala: .3, tirmala2: .3, pence1: .2, pence2: .2, firlat: .3, dusvur: .4, yervur: .42, vurul1: .22, savrul: .3, olum1: .25, olum2: .25, olum3: .25, olum4: .25, sevin: .3 }; H.CENEK = 1;
  const S = (kl, z, d, g) => { if (z.dizi) { const A = kl.klip[z.dizi[z.a || 0].ad], B = kl.klip[z.dizi[z.b2 || 0].ad]; H.ornekle(kl, A, z.faz * A.sure, d); if (z.m > 0.01 && A !== B) { H.ornekle(kl, B, z.faz * B.sure, g); H.karistir(d, g, z.m, null, kl.n); } } else H.ornekle(kl, z.k, z.t, d); };
  // duruşu hesapla ve küresel kemikleri kur
  P.kur = function () {
    const b = this.b, kl = this.kl; if (!this.iz.length) return; this.g2 = this.g2 || new H.Durus(b.isk.m); S(kl, this.iz[0], b.d, this.gec); for (let i = 1; i < this.iz.length; i++) { const z = this.iz[i]; S(kl, z, b.t, this.g2); const w = z.w * z.w * (3 - 2 * z.w); H.karistir(b.d, b.t, w, null, kl.n); }
    // baş ve gövde ekleri: yerel ek dönüşler
    const e = this.E || (this.E = {}), Y = b.isk.yer; for (const k in e) delete e[k]; const kur = (ad, x, y, z) => { const i = Y[ad]; if (i === undefined) return; const q = this['q_' + ad] || (this['q_' + ad] = new Float32Array(4)); q[0] = x / 2; q[1] = y / 2; q[2] = z / 2; q[3] = Math.sqrt(Math.max(0, 1 - q[0] * q[0] - q[1] * q[1] - q[2] * q[2])); e[i] = q; };
    { const u = this.iz[this.iz.length - 1], c = H.CENE[u && u.ad] || 0; this.cn = (this.cn || 0) + ((c > 0 && u.t < u.son - .15 ? c : 0) - (this.cn || 0)) * .22; if (this.cn > .02) kur('jaw', this.cn * H.CENEK, 0, 0); } if (Math.abs(this.basY) + Math.abs(this.basX) > 0.01) { kur('neck', this.basX * 0.4, this.basY * 0.45, 0); kur('head', this.basX * 0.6, this.basY * 0.55, 0); } if (this.ekle) for (const k in this.ekle) { const v = this.ekle[k]; kur(k, v[0], v[1], v[2]); }
    H.fk(b, e); };
})(window.KD);
