/* Savaş çekirdeği: nişan, alev, ateş topu, kükreme, pençe, mermiler, oyuncunun canı, zincir, kor.
   Başka modüllerin okuduğu yerler (nesneler her adımda yeniden kullanılır: saklamayın, sayıları kopyalayın):
     KK.Savas.hedef      null | { p:{x,y,z}, r, can, azami, tur, ad, uz }   nişan halkasının hedefi
     KK.Savas.nisan      { var, x,y,z, r, can 0-1, uz, alevde, topta, kapali, tur, ad, grup }   aynı bilginin düzü (alevde / topta: menzilde mi; kapali: şu an işlemez, patronun kepengi)
     KK.Savas.tehditler  [{ p:{x,y,z}, x,y,z, k = siddet 0-1, sure sn, tur }]   en acil olan başta
     KK.Savas.zincir     { n, carpan, kalan 0-4 }     KK.Savas.kor: bu uçuşta toplanan
     KK.Oyuncu           can, azami, kor 0-1, top, topDolum 0-1, kukreDolum 0-1, kukreVar, pence null | { ad, yazi }, tut null | tür, olu, olum 0-1
   İşlevler
     hedefEkle(h) hedefSil(h)    h = { ad, tur, madde, grup, onem, p, r, can, azami, yapi?, v?, canli(), vur(miktar,x,y,z,tür), nokta?(p), kapali?(), nisansiz? (patlama işler ama nişan alınmaz), ev? (içinde durduğu yapı: nişana engel sayılmaz) }
     oyuncuVur(tür, x,y,z, dx,dy,dz, çarpan) -> vurdu mu       mermi(tür, x,y,z, vx,vy,vz) -> mermi | null
     patlat(x,y,z, r, güç, kim, yapi)    tehdit(x,y,z, k, süre, tür)    oldurdu(tür, x,y,z, grup)    esyaKoy(tür, x,y,z) -> eşya | null
     basla({ kukre }) dogur(x,y,z,yön) temizle() sustur()       nefesKes() alevi o anda keser (film)       gorur(ax,ay,az, bx,by,bz, yapi) -> arada engel yok mu
   Olaylar: hasar {miktar,x,y,z,dx,dy,dz,tur,can}  oldu {neden}  dogdu  toplandi {tur:'kor'|'can', miktar, carpan, toplam}  oldurdu {tur,x,y,z,grup,n}
     kukredi {x,y,z,r}  patladi {x,y,z,r,kim}  siyirdi {tur,tam}  topAt  topYok  tuttu (eşya)  firlatti (eşya) */
(function (KK) {
  'use strict';
  const M = KK.M, O = KK.Oyuncu, DER = Math.PI / 180, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);

  /* ==================== SAYILAR ==================== */
  const A = {
    nefes: { sure: 6, dolum: 5, bekle: .6, esik: .16, saniye: 12, hiz: 85, r0: .8, r1: 4.5, omur: .75, menzil: 75, don: 14 },
    top: { hak: 3, dolum: 6, cek: .13, ara: .3, hiz: 150, menzil: 280, omur: 2.7, don: 1.5, r: 14 },
    kukre: { r: 90, dolum: 20, sure: 1.5, vur: .4, kork: 4 },
    pence: { r: 14, hiz: 34, uzan: .34, yem: 25, yeme: .9, at: 62 },
    can: { azami: 100, bekle: 5, okBekle: 4, dolum: 4 }, // bekle: ağır vuruştan, okBekle: oktan sonra iyileşmenin başlaması (sn)
    nisan: { yan: 22 * DER, dik: 27 * DER, menzil: 285, tut: .4, yakin: [40, 95, .8] }, // yakin: alev basılıyken bu uzaklıkların arasında koni bu kadar genişler (yanından geçilen hedefe baş döner)
    zincir: { sure: 4, enCok: 3 },
    olum: { sure: 2.5 }, dogum: { korunma: 3 },
    // saniyedeki alev hasarı ve bir ateş topunun hasarı, vurulan maddeye göre
    madde: { ahsap: [16, 100], tas: [4, 100], makine: [40, 100], insan: [999, 999], demir: [0, 0] },
  };
  // Oyuncuya gelen her vuruş: can, itme (m/sn), sarsıntı, ses, kıvılcım
  const VUR = {
    ok: [1.2, 0, .06, 'ok_saplan', 2], civata: [13, 9, .5, 'civata_saplan', 12], kucuk: [8, 5, .32, 'civata_saplan', 8], yelpaze: [16, 9, .5, 'civata_saplan', 12],
    dev: [25, 16, .95, 'civata_saplan', 24], fici: [10, 8, .5, null, 0], buyu: [12, 8, .5, null, 10], carpma: [6, 0, .5, 'carpma', 16],
  };
  // Oyuncunun her kazancı: kor, zincire katkısı, ses, sarsıntı
  const OLUS = {
    insan: [1, .1, 'ciglik', 0], hayvan: [0, 0, 'koyun', 0], fici: [2, .1, null, 0], araba: [4, .2, null, 0], balista: [10, .3, 'ahsap_kir', .15], mancinik: [14, .35, 'ahsap_kir', .2],
    kayik: [14, .35, 'ahsap_kir', .2], gemi: [60, .6, 'ahsap_kir', .4], kule: [18, .4, 'kule', .5], sur: [12, .3, 'tas_yikil', .45], kapi: [26, .5, 'tas_yikil', .6],
    ev: [6, .15, 'ahsap_kir', .15], cadir: [2, .1, null, 0], yapi: [5, .1, 'tas_yikil', .2], patron: [120, 1, 'kule', 1], ejder: [150, 1, 'kukreme', 1],
  };
  // Mermiler: düşme, temas yarıçapı, ömür, vuruş adı, KK.Arac'taki görünüş, kanada da çarpar mı, saplı kalma süresi, iz kalınlığı, patlama yarıçapı
  const MER = {
    ok: { g: 9.81, r: .3, omur: 6, vur: 'ok', cizim: 'ok', kanat: true, sap: 6 },
    civata: { gec: 'civata_gec', g: 2.4, r: .75, omur: 4.4, vur: 'civata', cizim: 'civata', sap: 14, iz: .22 },
    kucuk: { gec: 'civata_gec', g: 3, r: .6, omur: 3.6, vur: 'kucuk', cizim: 'kucuk', sap: 10, iz: .14 },
    yelpaze: { gec: 'civata_gec', g: 2.4, r: .8, omur: 4.4, vur: 'yelpaze', cizim: 'devcivata', sap: 14, iz: .25 },
    dev: { gec: 'civata_gec', g: 1.6, r: 1.1, omur: 4.4, vur: 'dev', cizim: 'devcivata', sap: 20, iz: .4, zincir: true },
    fici: { gec: 'fici_gec', g: 9.81, r: 0, omur: 9, vur: 'fici', cizim: 'fici', patlar: 15 },
    buyu: { g: 0, r: 1, omur: 7, vur: 'buyu', cizim: null, patlar: 9 },
  };
  const S = KK.Savas = {
    AYAR: A, VUR, OLUS, MER, hedefler: [], hedef: null, tehditler: [], zincir: { n: 0, carpan: 1, kalan: 0 }, kor: 0, acik: false, onemGrup: null, sabirK: 1, sayma: true, dokunulmaz: 0, kolay: 1, t: 0, adimNo: 0,
    nisan: { var: false, x: 0, y: 0, z: 0, r: 1, can: 1, uz: 0, alevde: false, topta: false, kapali: false, tur: '', ad: '', grup: null },
    eks: { f: [0, 0, -1], s: [1, 0, 0], u: [0, 1, 0] }, agiz: { x: 0, y: 0, z: 0 }, pencede: { x: 0, y: 0, z: 0 },
    say: { alev: 0, top: 0, isabet: 0, hasar: 0, dusme: 0, siyirma: 0, oldurme: 0 },
  };
  let t = 0, adimNo = 0; const F = S.eks.f, SA = S.eks.s, U = S.eks.u, AG = S.agiz, PN = S.pencede;

  /* ==================== yardımcılar ==================== */
  const rast = S.rast = M.RNG(20261);
  const sp = { x: 0, y: 0, z: 0, guc: 1, perde: 1 };
  const ses = S.ses = (ad, x, y, z, guc, perde) => { if (!ad) return; sp.x = x; sp.y = y; sp.z = z; sp.guc = guc === undefined ? 1 : guc; sp.perde = perde || 1; KK.Ses.cal(ad, sp); };
  const dongu = S.dongu = (ad, x, y, z, guc) => { sp.x = x; sp.y = y; sp.z = z; sp.guc = guc === undefined ? 1 : guc; sp.perde = 1; const id = KK.Ses.dongu(ad, sp); return id === undefined || id === null ? -1 : id; };
  const salla = (g, x, y, z) => { if (KK.Kamera.salla) KK.Kamera.salla(g, x, y, z); };
  const guc = ad => KK.guc ? KK.guc(ad) || 1 : 1; // Yuva'da alınan geliştirmenin çarpanı
  const isik = (x, y, z, r, k, g) => { if (KK.Isik) KK.Isik.ekle(x, y, z, r, k, g); };
  const suYuk = (x, z, y) => y > 9 ? 0 : KK.Su.yuk(x, z) /* dalga toplamı pahalı: dalganın erişemeyeceği yükseklikte sorma */, yerYuk = (x, z) => KK.Arazi.yuk(x, z);
  const gir = () => O.e && O.e.d || null; // ejderhanın hareket girdisi
  // ejderhanın eksenleri (f ileri, s sağ, u yukarı), ağzının ve pençesinin yeri
  const eksen = S.eksen = () => {
    const a = O.yon, b = O.yunus, c = O.yatis, sa = Math.sin(a), ca = Math.cos(a), sb = Math.sin(b), cb = Math.cos(b), sc = Math.sin(c), cc = Math.cos(c), ux = -sa * sb, uz = ca * sb, p = O.p;
    F[0] = sa * cb; F[1] = sb; F[2] = -ca * cb; SA[0] = ca * cc - ux * sc; SA[1] = -cb * sc; SA[2] = sa * cc - uz * sc; U[0] = ux * cc + ca * sc; U[1] = cb * cc; U[2] = uz * cc + sa * sc;
    const g = O.e && O.e.agiz && O.e.agiz.p;
    if (g && Math.abs(g.x - p.x) + Math.abs(g.y - p.y) + Math.abs(g.z - p.z) < 24) { AG.x = g.x; AG.y = g.y; AG.z = g.z; } else { AG.x = p.x + F[0] * 7.7 + U[0] * 1.6; AG.y = p.y + F[1] * 7.7 + U[1] * 1.6; AG.z = p.z + F[2] * 7.7 + U[2] * 1.6; }
    const q = O.e && O.e.tutma; if (q && Math.abs(q.x - p.x) + Math.abs(q.y - p.y) + Math.abs(q.z - p.z) < 14) { PN.x = q.x; PN.y = q.y; PN.z = q.z; } else { PN.x = p.x - U[0] * 3.4 - F[0] * .3; PN.y = p.y - U[1] * 3.4 - F[1] * .3; PN.z = p.z - U[2] * 3.4 - F[2] * .3; }
  };
  // a noktası b'yi görüyor mu (dağlar ve yapılar). yapi, yapi2: engel sayılmayan yapılar
  S.gorur = (ax, ay, az, bx, by, bz, yapi, yapi2) => {
    let dx = bx - ax, dy = by - ay, dz = bz - az; const L = uz3(dx, dy, dz); if (L < 2) return true; dx /= L; dy /= L; dz /= L;
    const a = KK.Arazi.isin(ax, ay, az, dx, dy, dz, L - 1.5); if (a >= 0 && a < L - 1.5) return false;
    const y = KK.Yapi.isin(ax, ay, az, dx, dy, dz, L - 1); return !y || y.uz > L - 3 || yapi >= 0 && y.id === yapi || yapi2 >= 0 && y.id === yapi2;
  };
  // ejderhanın sn sonra olacağı yer: o anki dönüşünü sürdürürse. Kilitten sonra yönünü değiştiren ya da yuvarlanan kurtulur
  S.onGor = (sn, o) => { const v = O.v, h = M.clamp((O.donus || 0) * sn * .42, -.7, .7), c = Math.cos(h) * (1 - h * h / 6), s = Math.sin(h) * (1 - h * h / 6); o.x = O.p.x + (v.x * c - v.z * s) * sn; o.y = O.p.y + v.y * sn; o.z = O.p.z + (v.z * c + v.x * s) * sn; return o; };
  const guvende = S.guvende = () => S.dokunulmaz > 0 || O.olu || !!O.takla || O.guvenli > 0;

  /* ==================== hedef listesi ve nişan ==================== */
  const N = { h: null, uz: 0, degis: -9, bak: 0, kor: 0 }, B = S.bakis = { gx: 0, gy: 0, gz: 0, bx: 0, by: 0, bz: -1, sx: 1, sy: 0, sz: 0, ux: 0, uy: 1, uz: 0 }; let sonKare = -1, bayat = 99;
  S.hedefEkle = h => { if (!h.p) h.p = { x: 0, y: 0, z: 0 }; h._kor = 0; if (!S.hedefler.includes(h)) S.hedefler.push(h); return h; };
  S.hedefSil = h => { const i = S.hedefler.indexOf(h); if (i >= 0) { S.hedefler[i] = S.hedefler[S.hedefler.length - 1]; S.hedefler.pop(); } if (N.h === h) { N.h = null; S.hedef = null; S.nisan.var = false; } };
  // ekranın ortası nereye bakıyor: kamera canlıysa onunki, değilse (hızlı deneme) takip kamerasının duracağı yer
  const bakis = () => {
    const k = KK.C && KK.C.kam, no = KK.Ana ? KK.Ana.kareNo : 0; if (no !== sonKare) { sonKare = no; bayat = 0; } else bayat++;
    if (k && bayat < 15 && no > 0 && KK.Kamera.kip === 'takip') { const e = k.matrixWorld.elements; B.gx = e[12]; B.gy = e[13]; B.gz = e[14]; B.bx = -e[8]; B.by = -e[9]; B.bz = -e[10]; B.sx = e[0]; B.sy = e[1]; B.sz = e[2]; B.ux = e[4]; B.uy = e[5]; B.uz = e[6]; return; }
    const sa = Math.sin(O.yon), ca = Math.cos(O.yon), eg = O.yunus * .8, ce = Math.cos(eg), se = Math.sin(eg), dy = se * 39 - 4.2, L = uz3(ce * 39, dy, 0);
    B.gx = O.p.x - sa * ce * 17; B.gy = O.p.y - se * 17 + 4.2; B.gz = O.p.z + ca * ce * 17; B.bx = sa * ce * 39 / L; B.by = dy / L; B.bz = -ca * ce * 39 / L; B.sx = ca; B.sy = 0; B.sz = sa; B.ux = -B.by * sa; B.uy = ce * 39 / L; B.uz = B.by * ca;
  };
  // hedefin puanı; 0: aday değil. Ortaya ve ejderhaya yakın olan, görevin istediği ve elde tutulan öne geçer
  const puan = h => {
    if (h.nisansiz) return 0; const p = h.p; if (h.nokta) h.nokta(p);
    const dx = p.x - B.gx, dy = p.y - B.gy, dz = p.z - B.gz, il = dx * B.bx + dy * B.by + dz * B.bz, ex = p.x - O.p.x, ey = p.y - O.p.y, ez = p.z - O.p.z, uz = h._uz = uz3(ex, ey, ez);
    if (il < 4 || uz > A.nisan.menzil + h.r || ex * F[0] + ey * F[1] + ez * F[2] < -6 - h.r * .5) return 0;
    const r = h.r * .6, a = Math.atan2(Math.max(0, Math.abs(dx * B.sx + dy * B.sy + dz * B.sz) - r), il) / A.nisan.yan, b = Math.atan2(Math.max(0, Math.abs(dx * B.ux + dy * B.uy + dz * B.uz) - r), il) / A.nisan.dik, gn = KK.Girdi.alev && uz < A.nisan.yakin[1] ? 1 + A.nisan.yakin[2] * M.smooth(A.nisan.yakin[1], A.nisan.yakin[0], uz) : 1, gd = .5 + .5 * gn /* aşağısı gövdenin ardında: orada daha az genişler */, q = a * a / (gn * gn) + b * b / (gd * gd);
    if (q > (h === N.h ? 1.7 : 1)) return 0; let s = (h.onem || 1) * (1.25 - Math.min(q, 1)) / (1 + uz / 130);
    if (h.grup && h.grup === S.onemGrup) s *= h.tur === 'ejderkiran' ? 2.4 : 1.7; /* patron dövüşünde halka kulelere kaymasın */ if (h === N.h) s *= 1.4; if (h._kor > t) s *= .12;
    if (KK.Girdi.alev && (uz > menzil() * 1.25 + h.r || h.madde === 'tas')) s *= .35; // alev tutarken taşa ve alevin yetişmediğine değil, yakındaki yanana bak
    return s;
  };
  const nisanAl = w => {
    bakis(); const L = S.hedefler; let en = null, es = 0; for (let i = 0; i < L.length; i++) { const h = L[i]; if (!h.canli()) continue; const s = puan(h); if (s > es) { es = s; en = h; } }
    if (N.h && !N.h.canli()) N.h = null;
    if (en !== N.h && (!N.h || t - N.degis > A.nisan.tut || !puan(N.h))) { N.h = en; N.degis = t; N.bak = 0; N.kor = 0; }
    const h = N.h, q = S.nisan, p = h && h.p; S.hedef = h; q.var = !!h; if (!h) return;
    N.bak -= w; if (N.bak <= 0) { N.bak = .22; if (S.gorur(AG.x, AG.y, AG.z, p.x, p.y, p.z, h.yapi === undefined ? -1 : h.yapi, h.ev)) N.kor = 0; else if (++N.kor > 1) { h._kor = t + 1; N.kor = 0; } } // duvarın ardındaki bir süre geriye düşer
    N.uz = h.uz = h._uz; q.x = p.x; q.y = p.y; q.z = p.z; q.r = h.r; q.can = h.azami ? M.clamp(h.can / h.azami, 0, 1) : 1; q.uz = N.uz; q.kapali = !!(h.kapali && h.kapali()); q.alevde = !q.kapali && N.uz < menzil() + h.r; q.topta = !q.kapali && N.uz < A.top.menzil + h.r; q.tur = h.tur; q.ad = h.ad || ''; q.grup = h.grup || null;
  };

  /* ==================== alev ==================== */
  const nf = S.nefes = { acik: false, guc: 0, bekle: 0, bitti: false, say: 0, x: 0, y: 0, z: -1, ses: -1 }, PK = S.paketler = [];
  for (let i = 0; i < 16; i++) PK.push({ t: -1, no: i, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 0, v0: null, v1: null, v2: null, v3: null });
  const boyK = () => Math.sqrt(guc('alev')), menzil = () => A.nefes.menzil * boyK(), maddeK = (m, i) => (A.madde[m] || A.madde.ahsap)[i], sabir = h => h && h.grup && h.grup === S.onemGrup && h.tur !== 'ejderkiran' ? S.sabirK : 1; // aşama uzadıkça görevin hedefi zayıflar: kimse takılıp kalmaz (patronun sabrı kendindedir)
  // ağızdan çıkış yönü: menzildeki hedefe, yoksa ekranın ortasına. Baş ileri yönden en çok 75 derece ayrılır
  const nefesYon = w => {
    const h = N.h; let x, y, z; if (h && N.uz < menzil() * 1.35 + h.r) { /* alev ejderhanın hızını da taşır: yandan geçerken ıskalamasın diye hedefin ejderhaya göre hareketi kadar öne nişan alınır */ const v = h.v, rx = h.p.x - AG.x, ry = h.p.y - AG.y, rz = h.p.z - AG.z, hx = (v ? v.x : 0) - O.v.x, hy = (v ? v.y : 0) - O.v.y, hz = (v ? v.z : 0) - O.v.z; let s = Math.min(N.uz, 90) / 105; for (let i = 0; i < 3; i++) s = Math.min(uz3(rx + hx * s, ry + hy * s, rz + hz * s), 95) / A.nefes.hiz; x = rx + hx * s; y = ry + hy * s; z = rz + hz * s; } else { x = B.gx + B.bx * 80 - AG.x; y = B.gy + B.by * 80 - AG.y; z = B.gz + B.bz * 80 - AG.z; }
    let L = uz3(x, y, z) || 1; x /= L; y /= L; z /= L; const c = x * F[0] + y * F[1] + z * F[2], en = .26;
    if (c < en) { const px = x - F[0] * c, py = y - F[1] * c, pz = z - F[2] * c, k = uz3(px, py, pz) || 1, sn = Math.sqrt(1 - en * en); x = F[0] * en + px / k * sn; y = F[1] * en + py / k * sn; z = F[2] * en + pz / k * sn; }
    const k = 1 - Math.exp(-A.nefes.don * w); nf.x += (x - nf.x) * k; nf.y += (y - nf.y) * k; nf.z += (z - nf.z) * k; L = uz3(nf.x, nf.y, nf.z); if (L < .05) { nf.x = x; nf.y = y; nf.z = z; } else { nf.x /= L; nf.y /= L; nf.z /= L; }
  };
  const paketAt = () => { let q = null; for (let i = 0; i < PK.length; i++) if (PK[i].t < 0) { q = PK[i]; break; } if (!q) return; const h = A.nefes.hiz; q.t = 0; q.x = AG.x; q.y = AG.y; q.z = AG.z; q.vx = nf.x * h + O.v.x; q.vy = nf.y * h + O.v.y; q.vz = nf.z * h + O.v.z; q.v0 = q.v1 = q.v2 = q.v3 = null; };
  const vurdu = (q, h) => q.v0 === h || q.v1 === h || q.v2 === h || q.v3 === h, yaz = (q, h) => { if (!q.v0) q.v0 = h; else if (!q.v1) q.v1 = h; else if (!q.v2) q.v2 = h; else q.v3 = h; };
  const paketAdim = (q, w) => {
    const om = A.nefes.omur * boyK(), pay = guc('alev') / A.nefes.saniye; q.t += w; if (q.t > om) { q.t = -1; return; }
    const ox = q.x, oy = q.y, oz = q.z, r = q.r = M.lerp(A.nefes.r0, A.nefes.r1, q.t / om); q.x += q.vx * w; q.y += q.vy * w; q.z += q.vz * w;
    // yapılar: iki adımda bir, iki adımlık yola bak
    if ((q.no + adimNo & 1) === 0) { const v = uz3(q.vx, q.vy, q.vz) || 1, dx = q.vx / v, dy = q.vy / v, dz = q.vz / v, y = KK.Yapi.isin(ox, oy, oz, dx, dy, dz, v * w * 2 + r * .25);
      if (y) { const x1 = y.x, y1 = y.y, z1 = y.z; yapiVur(y.id, 0, pay, x1, y1, z1, dx, dy, dz); KK.Yangin.tutustur(x1, z1, r * .6, .35); KK.Dusman.yak(x1, y1, z1, r + .8); esyaYak(x1, y1, z1, r);
        const L = S.hedefler; for (let i = 0; i < L.length; i++) { const h = L[i]; if (h.yapi !== undefined || h.madde === 'insan' || !h.canli() || vurdu(q, h)) continue; const p = h.p, ax = p.x - x1, ay = p.y - y1, az = p.z - z1, k = h.r + r * .7 + 1.6; if (ax * ax + ay * ay + az * az < k * k) { yaz(q, h); S.say.isabet++; h.vur(maddeK(h.madde, 0) * pay * sabir(h), x1, y1, z1, 'nefes'); } } /* mazgala çarpan alev ardındaki balistayı da sarar */
        q.t = -1; return; } }
    KK.Dusman.yak(q.x, q.y, q.z, r + .7); esyaYak(q.x, q.y, q.z, r);
    const L = S.hedefler; for (let i = 0; i < L.length; i++) { const h = L[i]; if (h.yapi !== undefined || !h.canli() || vurdu(q, h)) continue; const p = h.p, dx = p.x - q.x, dy = p.y - q.y, dz = p.z - q.z, k = h.r + r * .7; if (dx * dx + dy * dy + dz * dz < k * k) { yaz(q, h); S.say.isabet++; h.vur(maddeK(h.madde, 0) * pay * sabir(h), q.x, q.y, q.z, 'nefes'); } }
    const ye = yerYuk(q.x, q.z), su = suYuk(q.x, q.z, q.y); if (q.y - r * .35 >= Math.max(ye, su)) { if (q.y - ye < 20 && (q.no + adimNo & 3) === 0 && KK.Bitki.yogun(q.x, q.z) > .2) KK.Yangin.tutustur(q.x, q.z, r, .25); return; } // ağaçların tepesini yalayan alev de ormanı tutuşturur
    if (ye >= su - .05) KK.Yangin.tutustur(q.x, q.z, Math.max(1.5, r), .6);
    if (q.t < om - .1) q.t = om - .1; q.vx *= .2; q.vz *= .2; q.vy = 0;
  };
  const nefesAdim = w => {
    const n = A.nefes, bas = !!KK.Girdi.alev, ist = S.acik && !O.olu && bas; if (O.kor <= 0) nf.bitti = true; if (nf.bitti && (O.kor > n.esik * 1.5 || !bas && O.kor > n.esik * .4)) nf.bitti = false;
    const ac = ist && !nf.bitti && O.kor > 0; nefesYon(w); sp.x = AG.x; sp.y = AG.y; sp.z = AG.z; sp.guc = .3 + .7 * nf.guc; sp.perde = .92 + .16 * O.kor;
    if (ac) { if (!nf.acik) { nf.say = .5; nf.guc = Math.max(nf.guc, .25); S.say.alev++; nf.ses = dongu('alev', AG.x, AG.y, AG.z, .4); ses('alev_bas', AG.x, AG.y, AG.z, 1); } else if (nf.ses !== -1) KK.Ses.donguAyar(nf.ses, sp);
      O.kor = Math.max(0, O.kor - w / (n.sure * guc('kor'))); nf.bekle = n.bekle; nf.say += w * n.saniye; while (nf.say >= 1) { nf.say--; paketAt(); } }
    else { nf.bekle -= w; if (nf.bekle <= 0) O.kor = Math.min(1, O.kor + w / n.dolum); if (nf.ses !== -1) { KK.Ses.donguSil(nf.ses, .25); nf.ses = -1; ses('alev_bit', AG.x, AG.y, AG.z, .8); } }
    nf.acik = ac; nf.guc = M.yaklas(nf.guc, ac ? 1 : 0, w / (ac ? .16 : .28)); KK.Efekt.nefes(ac, AG.x, AG.y, AG.z, nf.x, nf.y, nf.z, O.v.x, O.v.y, O.v.z, nf.guc * Math.min(1.5, boyK())); // geliştirilmiş alev daha gür görünür
    for (let i = 0; i < PK.length; i++) if (PK[i].t >= 0) paketAdim(PK[i], w);
  };

  /* ==================== yapıya hasar ==================== */
  const AHSAP = /^(ev|kulube|ahir|cadir|iskele|cit|kapi|degirmen|samanlik|palanga|ambar|cati|agac)/, maddesi = d => d && d.madde || (AHSAP.test(d && d.tur || '') ? 'ahsap' : 'tas');
  // kip 0: alev payı, 1: patlama. çarpan: 1 = tam vuruş
  const yapiVur = S.yapiVur = (id, kip, carpan, x, y, z, dx, dy, dz) => {
    if (!(id >= 0)) return; const h = KK.Dusman.yapiHedef(id); if (h && !h.canli()) return; const d = h ? null : KK.Yapi.durum(id); if (d && d.yikik) return;
    const k = maddeK(h ? h.madde : maddesi(d), kip) * carpan * (kip && carpan >= 1 ? guc('top') : 1) * sabir(h); if (k <= 0) { if (kip) S.sektir(x, y, z); return; }
    S.say.isabet++; if (h) h.vur(k, x, y, z, kip ? 'top' : 'nefes', dx, dy, dz); else KK.Yapi.hasar(id, k, x, y, z, dx || 0, dy || 0, dz || 0, kip ? 'top' : 'ates');
  };
  S.sektir = (x, y, z) => { KK.Efekt.kivilcim(x, y, z, 10, 14); ses('demir_sek', x, y, z, .8); };

  /* ==================== ateş topu ve patlama ==================== */
  // yavruların hediyeleri: karli dördüncü top, liman suyu sıyırırken iyileşme, firtina kükremede yıldırım, kul uçuş başına bir yeniden doğuş (gol'ünki KK.guc('kor') içinde)
  const yavru = id => !!(KK.yavru && KK.yavru(id)), hakSay = () => A.top.hak + (yavru('karli') ? 1 : 0); let koz = false;
  const TP = S.toplar = [], tk = { cek: 0, ara: 0, dol: 0 }, atY = { x: 0, y: 0, z: 0 }, TOPR = [16, 6, 1.4], PT = { x: 0, y: 0, z: 0, r: 0, kim: '' };
  for (let i = 0; i < 6; i++) TP.push({ canli: false, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0, h: null, ses: -1 });
  // ekranın ortasındaki yer: dağ, yapı, su ya da 320 m ötesi
  const ortaNokta = o => { let u = 320; const a = KK.Arazi.isin(B.gx, B.gy, B.gz, B.bx, B.by, B.bz, u); if (a > 25) u = Math.min(u, a); const y = KK.Yapi.isin(B.gx, B.gy, B.gz, B.bx, B.by, B.bz, u); if (y && y.uz > 25) u = Math.min(u, y.uz); if (B.by < -.01) { const s = -B.gy / B.by; if (s > 25 && s < u) u = s; } o.x = B.gx + B.bx * u; o.y = B.gy + B.by * u; o.z = B.gz + B.bz * u; return o; };
  const topAt = () => {
    let q = null; for (let i = 0; i < TP.length; i++) if (!TP[i].canli) { q = TP[i]; break; } if (!q) return; const h = N.h && N.uz < A.top.menzil + N.h.r ? N.h : null, s = A.top.hiz;
    if (h) { const k = N.uz / s, v = h.v; atY.x = h.p.x + (v ? v.x * k : 0); atY.y = h.p.y + (v ? v.y * k : 0); atY.z = h.p.z + (v ? v.z * k : 0); } else ortaNokta(atY);
    let dx = atY.x - AG.x, dy = atY.y - AG.y, dz = atY.z - AG.z; const L = uz3(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L; if (dx * F[0] + dy * F[1] + dz * F[2] < -.2) { dx = F[0]; dy = F[1]; dz = F[2]; }
    q.canli = true; q.t = 0; q.h = h; q.x = AG.x; q.y = AG.y; q.z = AG.z; q.vx = dx * s; q.vy = dy * s; q.vz = dz * s; S.say.top++; const d = gir(); if (d) d.at = true; q.ses = dongu('top_uc', q.x, q.y, q.z, 1);
    ses('top_at', AG.x, AG.y, AG.z, 1, .95 + rast() * .1); salla(.22, AG.x, AG.y, AG.z); KK.Efekt.kivilcim(AG.x, AG.y, AG.z, 8, 16); KK.yay('topAt');
  };
  const topSus = q => { q.canli = false; if (q.ses !== -1) { KK.Ses.donguSil(q.ses, .06); q.ses = -1; } };
  const topAdim = (q, w) => {
    q.t += w; const h = q.h, vh = A.top.hiz;
    if (h && h.canli()) { // hafif güdüm
      if (h.nokta) h.nokta(h.p); const p = h.p, v = h.v, k = uz3(p.x - q.x, p.y - q.y, p.z - q.z) / vh, dx = p.x + (v ? v.x * k : 0) - q.x, dy = p.y + (v ? v.y * k : 0) - q.y, dz = p.z + (v ? v.z * k : 0) - q.z, L = uz3(dx, dy, dz) || 1, aci = Math.acos(M.clamp((dx * q.vx + dy * q.vy + dz * q.vz) / (L * vh), -1, 1));
      if (aci > 1e-4) { const f = Math.min(1, A.top.don * (h.tur === 'kanatli' ? 2 : 1) * w / aci); q.vx += (dx / L * vh - q.vx) * f; q.vy += (dy / L * vh - q.vy) * f; q.vz += (dz / L * vh - q.vz) * f; const n = vh / (uz3(q.vx, q.vy, q.vz) || 1); q.vx *= n; q.vy *= n; q.vz *= n; } }
    const ox = q.x, oy = q.y, oz = q.z, L = vh * w, dx = q.vx / vh, dy = q.vy / vh, dz = q.vz / vh, y = KK.Yapi.isin(ox, oy, oz, dx, dy, dz, L + .8); let vur = -1, yid = -1, hh = null, su = false;
    if (y) { vur = Math.max(0, y.uz - .3); yid = y.id; }
    const HL = S.hedefler; for (let i = 0; i < HL.length; i++) { const c = HL[i]; if (c.yapi !== undefined || c.madde === 'insan' || !c.canli()) continue; const p = c.p, a = M.clamp((p.x - ox) * dx + (p.y - oy) * dy + (p.z - oz) * dz, 0, L), ex = ox + dx * a - p.x, ey = oy + dy * a - p.y, ez = oz + dz * a - p.z, k = c.r * .85 + .9; if (ex * ex + ey * ey + ez * ez < k * k && (vur < 0 || a < vur)) { vur = a; hh = c; yid = -1; } }
    q.x += q.vx * w; q.y += q.vy * w; q.z += q.vz * w;
    if (vur < 0) { const ye = yerYuk(q.x, q.z), s = suYuk(q.x, q.z, q.y); if (q.y < Math.max(ye, s) + .4) { vur = Math.max(0, L - 1.4); su = s > ye; } else if (KK.Dusman.yakinVar(q.x, q.y, q.z, 2.4)) vur = L; }
    if (vur >= 0) { topSus(q); S.patlat(ox + dx * vur, oy + dy * vur, oz + dz * vur, A.top.r * Math.sqrt(guc('top')), 1, 'oyuncu', yid, su, dx, dy, dz, hh); return; }
    KK.Efekt.topIz(q.x, q.y, q.z); isik(q.x, q.y, q.z, 38, TOPR, .9); if (q.ses !== -1) { sp.x = q.x; sp.y = q.y; sp.z = q.z; sp.guc = 1; sp.perde = 1; KK.Ses.donguAyar(q.ses, sp); } if (q.t > A.top.omur) { topSus(q); KK.Efekt.kivilcim(q.x, q.y, q.z, 10, 8); }
  };
  // patlama: yapı, makine, insan, eşya. kim: 'oyuncu' | 'fici' | 'dusman'. yapi: doğrudan vurulan yapı; dog: doğrudan vurulan hedef
  S.patlat = (x, y, z, r, g, kim, yapi, suda, dx, dy, dz, dog) => {
    KK.Efekt.patla(x, y, z, r / 14 * (kim === 'dusman' ? .8 : 1), suda ? 'su' : kim === 'fici' ? 'barut' : 'ates'); if (!suda) KK.Efekt.sok(x, y, z, r * 1.3); ses(kim === 'oyuncu' ? 'patlama' : 'fici', x, y, z, g, .92 + rast() * .16); salla(.55 * g, x, y, z);
    PT.x = x; PT.y = y; PT.z = z; PT.r = r; PT.kim = kim; if (kim === 'dusman') { KK.yay('patladi', PT); return; }
    if (!suda) KK.Yangin.tutustur(x, z, r * .55, 1);
    if (yapi >= 0) yapiVur(yapi, 1, g, x, y, z, dx || 0, dy || 0, dz || 0); const L = S.hedefler;
    for (let i = L.length - 1; i >= 0; i--) { const h = L[i]; if (!h.canli() || h.madde === 'insan' || h.yapi !== undefined && h.yapi === yapi) continue; if (h !== dog && h.nokta) h.nokta(h.p); const p = h.p, d = Math.max(0, uz3(p.x - x, p.y - y, p.z - z) - h.r * .8); if (h !== dog && d > r) continue; const k = h === dog ? guc('top') : (1 - d / r) * .75 + .1; h.vur(maddeK(h.madde, 1) * g * k * sabir(h), x, y, z, 'top', p.x - x, p.y - y, p.z - z); S.say.isabet++; }
    KK.Dusman.savur(x, y, z, r * .85, 15 * g); esyaPatla(x, y, z, r * .7); KK.yay('patladi', PT);
  };
  const topGiris = w => {
    const hak = hakSay(), d = gir(); tk.ara -= w; if (O.top < hak) { tk.dol += w / A.top.dolum; if (tk.dol >= 1) { tk.dol -= 1; O.top++; ses('top_hazir', AG.x, AG.y, AG.z, .5); } } else tk.dol = 0; O.topDolum = O.top >= hak ? 1 : tk.dol;
    if (O.olu) tk.cek = 0; if (tk.cek > 0) { tk.cek -= w; if (d) d.nefes = M.clamp(1 - tk.cek / A.top.cek, 0, 1); if (tk.cek <= 0) { topAt(); if (d) d.nefes = 0; } }
    if (!S.acik || O.olu || tk.ara > 0 || tk.cek > 0) return; const elde = pn.tut && pn.tut.tur !== 'yumurta' && !pn.ye; if (!elde && O.top < 1 && tk.dol > 1 - .2 / A.top.dolum) return; // dolmak üzere: basış bekler
    if (!KK.Girdi.vur('top')) return; if (elde) { firlat(); return; } if (O.top < 1) { tk.ara = .25; ses('top_yok', AG.x, AG.y, AG.z, .6); KK.yay('topYok'); return; } O.top--; tk.cek = A.top.cek; tk.ara = A.top.ara;
  };

  /* ==================== kükreme ==================== */
  const kk = { t: -1, dolum: 1, poz: -1 }, KE = { x: 0, y: 0, z: 0, r: 0 };
  // Şimşek yavrunun hediyesi: kükremenin yarıçapındaki en yakın altı düşmana yıldırım
  const yildirim = () => { let n = 0; const L = S.hedefler; for (let i = 0; i < L.length && n < 6; i++) { const h = L[i]; if (!h.canli() || h.yapi !== undefined) continue; const p = h.p; if (uz3(p.x - KE.x, p.y - KE.y, p.z - KE.z) > KE.r) continue; n++; KK.Efekt.kivilcim(p.x, p.y, p.z, 24, 22); isik(p.x, p.y + 6, p.z, 60, YIL, 3); if (h.madde === 'insan') KK.Dusman.savur(p.x, p.y, p.z, 7, 11); else h.vur(70, p.x, p.y, p.z, 'top'); } if (n) ses('gok_gur', KE.x, KE.y + 20, KE.z, 1); }, YIL = [9, 11, 16];
  const kukreAdim = w => {
    const k = A.kukre, d = gir(); if (kk.dolum < 1) kk.dolum = Math.min(1, kk.dolum + w / k.dolum); O.kukreDolum = kk.dolum; if (S.acik && !O.olu && O.kukreVar && kk.dolum >= 1 && kk.t < 0 && KK.Girdi.vur('kukre')) { kk.t = 0; kk.dolum = 0; ses('kukreme', AG.x, AG.y, AG.z, 1.2); }
    if (kk.t < 0) { if (kk.poz >= 0) { kk.poz += w; const s = k.sure; if (nf.acik || O.olu || kk.poz >= s) kk.poz = -1; if (d) d.kukre = kk.poz < 0 ? 0 : kk.poz / s; } return; } kk.poz = -1; const once = kk.t; kk.t += w; if (d) d.kukre = kk.t < k.sure ? kk.t / k.sure : 0;
    if (once < k.vur && kk.t >= k.vur) { KE.x = O.p.x; KE.y = O.p.y; KE.z = O.p.z; KE.r = k.r * guc('kukre'); KK.Efekt.sok(KE.x, KE.y, KE.z, KE.r); salla(.8, KE.x, KE.y, KE.z); const R2 = KE.r * KE.r;
      for (let i = 0; i < MR.length; i++) { const m = MR[i]; if (!m.canli || m.sapli || m.tur !== 'ok') continue; const dx = m.x - KE.x, dy = m.y - KE.y, dz = m.z - KE.z; if (dx * dx + dy * dy + dz * dz < R2) { m.vx *= .12; m.vz *= .12; m.vy = Math.min(m.vy, 0); m.bos = true; } } // havadaki oklar düşer
      KK.Dusman.kork(KE.x, KE.y, KE.z, KE.r, k.kork); if (yavru('firtina')) yildirim(); KK.yay('kukredi', KE); }
    if (kk.t >= k.sure) kk.t = -1;
  };
  // ejderha kendiliğinden kükreyince (yeni çatışma, patronun ölümü: js/40-ses.js 'kendiKukredi') yalnız duruşu oynar: kimseyi sindirmez, dolumu harcamaz
  KK.on('kendiKukredi', () => { if (kk.t < 0 && kk.poz < 0 && !O.olu && !nf.acik && O.durum === 'ucus') kk.poz = 0; });

  /* ==================== eşya (fıçı, kaya, barut arabası, yumurta) ==================== */
  // yer 0 yok, 1 duruyor, 2 pençede, 3 uçuyor. Birimler (koyun, asker) aynı arayüzü verir: { tur, ad, x,y,z, tutuldu(), birakildi(vx,vy,vz,atildi), tasindi(), yendi() }
  const ES = S.esyalar = [], EAD = { fici: 'Fıçı', kaya: 'Kaya', yumurta: 'Yumurta', araba: 'Araba' }, EP = { x: 0, y: 0, z: 0, yon: 0, yatis: 0 };
  const esyaCiz = e => { if (e.id < 0) return; EP.x = e.x; EP.y = e.y; EP.z = e.z; EP.yon = e.yon; EP.yatis = e.don; KK.Arac.ayar(e.id, EP); };
  const esyaBirak = e => { if (e.id >= 0) KK.Arac.sil(e.id); e.id = -1; e.yer = 0; if (pn.tut === e) { pn.tut = null; O.tut = null; } if (pn.hedef === e) pn.hedef = null; };
  for (let i = 0; i < 64; i++) { const e = { arac: true, yer: 0, no: i, id: -1, tur: 'fici', ad: 'Fıçı', x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, yon: 0, don: 0, fitil: 0, grup: null, atildi: false, alinmaz: false }; e.tutuldu = () => { e.yer = 2; }; e.tasindi = () => esyaCiz(e); e.birakildi = (vx, vy, vz, at) => { e.yer = 3; e.vx = vx; e.vy = vy; e.vz = vz; e.atildi = !!at; }; ES.push(e); }
  S.esyaKoy = (tur, x, y, z, o) => { let e = null; for (let i = 0; i < ES.length; i++) if (!ES[i].yer) { e = ES[i]; break; } if (!e) return null; e.yer = 1; e.tur = tur; e.ad = EAD[tur] || tur; e.x = x; e.y = y; e.z = z; e.vx = e.vy = e.vz = 0; e.fitil = 0; e.yon = o && o.yon !== undefined ? o.yon : rast() * 6.28; e.don = 0; e.grup = o && o.grup || null; e.atildi = false; e.alinmaz = tur === 'araba' || !!(o && o.alinmaz); const id = KK.Arac.koy(tur, x, y, z, e.yon, o || BOS); e.id = id >= 0 ? id : -1; return e; }; const BOS = {};
  S.esyaSil = e => { if (e && e.yer) esyaBirak(e); };
  const yanici = e => e.tur === 'fici' || e.tur === 'araba';
  const ficiPatla = e => { if (!e.yer) return; const x = e.x, y = e.y, z = e.z, b = e.tur === 'araba'; e.yer = 0; if (pn.tut === e) { pn.tut = null; O.tut = null; } if (e.id >= 0) { KK.Arac.kir(e.id, x, y, z, 1); if (!b) KK.Arac.sil(e.id); e.id = -1; } S.oldurdu(e.tur, x, y, z, e.grup); S.patlat(x, y + .5, z, b ? 17 : 12, b ? 1.25 : 1.05, 'fici', -1); };
  const esyaYak = (x, y, z, r) => { for (let i = 0; i < ES.length; i++) { const e = ES[i]; if (e.yer !== 1 || !yanici(e) || e.fitil) continue; const dx = e.x - x, dy = e.y + .6 - y, dz = e.z - z, k = r + (e.tur === 'araba' ? 2 : .9); if (dx * dx + dy * dy + dz * dz < k * k) e.fitil = .12 + rast() * .4; } };
  const esyaPatla = (x, y, z, r) => { for (let i = 0; i < ES.length; i++) { const e = ES[i]; if (e.yer !== 1 || !yanici(e) || e.fitil) continue; const dx = e.x - x, dy = e.y + .6 - y, dz = e.z - z; if (dx * dx + dy * dy + dz * dz < r * r) e.fitil = .06 + rast() * .3; } };
  const esyaAdim = w => {
    for (let i = 0; i < ES.length; i++) { const e = ES[i]; if (!e.yer) continue; if (e.fitil > 0) { e.fitil -= w; if (e.fitil <= 0) { ficiPatla(e); continue; } } if (e.yer !== 3) continue;
      e.vy -= 9.81 * w; const ox = e.x, oy = e.y, oz = e.z, L = uz3(e.vx, e.vy, e.vz) || 1; e.x += e.vx * w; e.y += e.vy * w; e.z += e.vz * w; e.don += w * 4; esyaCiz(e);
      const y = KK.Yapi.isin(ox, oy, oz, e.vx / L, e.vy / L, e.vz / L, L * w + .8), yid = y ? y.id : -1, ye = yerYuk(e.x, e.z), su = suYuk(e.x, e.z, e.y); let v = null; if (e.atildi) { const HL = S.hedefler; for (let j = 0; j < HL.length; j++) { const h = HL[j]; if (h.yapi !== undefined || h.madde === 'insan' || !h.canli()) continue; const dx = h.p.x - e.x, dy = h.p.y - e.y, dz = h.p.z - e.z, k = h.r + 1.4; if (dx * dx + dy * dy + dz * dz < k * k) { v = h; break; } } }
      if (!y && !v && e.y > Math.max(ye, su) + .3) continue;
      if (e.tur === 'yumurta') { e.vx = e.vy = e.vz = 0; e.yer = 1; e.don = 0; e.y = Math.max(ye, su) + .1; esyaCiz(e); continue; } // yumurta kırılmaz
      if (e.tur === 'fici' && (e.atildi || L > 11)) { const px = e.x, py = e.y, pz = e.z; ficiPatla(e); if (v && v.canli()) v.vur(maddeK(v.madde, 1), px, py, pz, 'top'); continue; }
      if (e.atildi) { if (yid >= 0) yapiVur(yid, 1, 1.2, e.x, e.y, e.z, e.vx / L, e.vy / L, e.vz / L); if (v) v.vur(maddeK(v.madde, 1) * 1.2, e.x, e.y, e.z, 'top', e.vx, e.vy, e.vz); KK.Dusman.savur(e.x, e.y, e.z, 5, 9); KK.Efekt.toz(e.x, e.y, e.z, 4); ses('tas_vur', e.x, e.y, e.z, 1); salla(.35, e.x, e.y, e.z); esyaBirak(e); continue; }
      if (su > ye + .3) { KK.Efekt.sicrat(e.x, e.z, 1.6, 0, 0); esyaBirak(e); continue; } e.yer = 1; e.y = ye; e.don = 0; e.vx = e.vy = e.vz = 0; esyaCiz(e); }
  };

  /* ==================== pençe ==================== */
  const pn = S.pence = { hedef: null, tut: null, gel: null, t: 0, uzan: 0, ye: 0, ara: 0, oto: 0, bx: 0, by: 0, bz: 0 }, PA = { ad: '', yazi: '' };
  const penceAra = () => {
    const R = A.pence.r, hz = uz3(O.v.x, O.v.y, O.v.z); let en = null, es = R * R; if (KK.Kanatli && hz < 60) { const k = KK.Kanatli.tutulur(PN.x, PN.y, PN.z, R * 1.15, O.v); if (k) return k; } if (hz > A.pence.hiz) { if (hz < 60) for (let i = 0; i < ES.length; i++) { const e = ES[i]; if (e.yer === 1 && e.tur === 'yumurta' && uz3(e.x - PN.x, e.y - PN.y, e.z - PN.z) < R * 1.6) return e; } return null; } // yumurta hızlı geçerken de alınır
    for (let i = 0; i < ES.length; i++) { const e = ES[i]; if (e.yer !== 1 || e.fitil || e.alinmaz) continue; const dx = e.x - PN.x, dy = e.y - PN.y, dz = e.z - PN.z; let d = dx * dx + dy * dy + dz * dz; if (e.tur === 'yumurta') d *= .25; if (d < es) { es = d; en = e; } }
    if (en && en.tur === 'yumurta') return en; return KK.Dusman.tutulur(PN.x, PN.y, PN.z, Math.sqrt(es)) || en;
  };
  const penceAdim = w => {
    const acik = S.acik && !O.olu; pn.ara -= w; if (pn.ara <= 0) { pn.ara = .1; pn.hedef = acik && !pn.tut && !pn.gel ? penceAra() : null; } if (pn.hedef && pn.hedef.gitti) pn.hedef = null;
    const elde = pn.tut && pn.tut.tur !== 'yumurta' && !pn.ye; if (pn.hedef) { PA.ad = pn.hedef.tur; PA.yazi = pn.hedef.ad; O.pence = PA; } else if (elde) { PA.ad = 'birak'; PA.yazi = 'Bırak'; O.pence = PA; } else O.pence = null; if (KK.Girdi.goster) KK.Girdi.goster('pence', !!O.pence);
    if (pn.hedef && pn.hedef.tur === 'yumurta') { pn.oto += w; const e = pn.hedef; if (pn.oto > 1.4 || uz3(e.x - PN.x, e.y - PN.y, e.z - PN.z) < 7.5) { KK.Girdi.bas('pence'); pn.oto = 0; } } else if (!pn.hedef) pn.oto = Math.max(0, pn.oto - w * .5); // yumurtanın üstündeyken basmayı unutan da alır
    if (acik && O.pence && KK.Girdi.vur('pence')) { if (elde) { pn.tut.birakildi(O.v.x * .8, O.v.y - 2, O.v.z * .8, false); pn.tut = null; O.tut = null; } else { const e = pn.gel = pn.hedef; pn.hedef = null; pn.t = 0; pn.bx = e.x; pn.by = e.y; pn.bz = e.z; } }
    const g = pn.gel; if (g) { pn.t += w; const k = M.clamp(pn.t / A.pence.uzan, 0, 1), q = k * k * (3 - 2 * k); if (g.yer === 0 && g.gitti === undefined || g.gitti || g.olu) pn.gel = null; else { g.x = M.lerp(pn.bx, PN.x, q); g.y = M.lerp(pn.by, PN.y - .6, q); g.z = M.lerp(pn.bz, PN.z, q); g.tasindi();
      if (k >= 1) { pn.gel = null; pn.tut = g; g.tutuldu(); O.tut = g.tur; pn.ye = g.yendi && g.hayvan ? A.pence.yeme : 0; ses(g.tur === 'yumurta' ? 'yumurta_al' : 'pence', PN.x, PN.y, PN.z, 1); salla(.18, PN.x, PN.y, PN.z); KK.yay('tuttu', g); } } }
    const e = pn.tut; KK.Arac.tasinan = e && e.arac ? e.id : -1; if (e) { e.x = PN.x; e.y = PN.y - .7; e.z = PN.z; e.yon = O.yon; e.tasindi(); if (pn.ye > 0) { pn.ye -= w; if (pn.ye <= 0) { pn.ye = 0; pn.tut = null; O.tut = null; const b = Math.min(A.pence.yem, O.azami - O.can); O.can += b; e.yendi(); ses('ye', AG.x, AG.y, AG.z, 1); KK.Efekt.kivilcim(PN.x, PN.y, PN.z, 4, 4); topla('can', Math.round(b), 1); } } }
    pn.uzan = M.yaklas(pn.uzan, pn.gel ? 1 : pn.hedef ? .35 : 0, w / .22);
  };
  // pençedekini fırlat: hedefe doğru yay çizer
  const firlat = () => {
    const e = pn.tut, h = N.h; pn.tut = null; O.tut = null; tk.ara = A.top.ara; if (h && N.uz < 220) { atY.x = h.p.x; atY.y = h.p.y; atY.z = h.p.z; } else { ortaNokta(atY); const L = uz3(atY.x - PN.x, atY.y - PN.y, atY.z - PN.z); if (L > 110) { const k = 110 / L; atY.x = PN.x + (atY.x - PN.x) * k; atY.y = PN.y + (atY.y - PN.y) * k; atY.z = PN.z + (atY.z - PN.z) * k; } }
    const L = uz3(atY.x - PN.x, atY.y - PN.y, atY.z - PN.z), s = Math.max(.15, L / A.pence.at); e.x = PN.x; e.y = PN.y - 1; e.z = PN.z; e.birakildi((atY.x - e.x) / s, (atY.y - e.y) / s + 4.905 * s, (atY.z - e.z) / s, true); ses('firlat', PN.x, PN.y, PN.z, 1); KK.yay('firlatti', e);
  };
  // ver(eşya): doğrudan pençeye koyar (yarım kalan görev). birak(): ne tutuluyorsa düşer
  S.ver = e => { if (!e) return; pn.gel = pn.hedef = null; pn.tut = e; pn.ye = 0; e.tutuldu(); O.tut = e.tur; };
  S.birak = () => { if (pn.tut) { pn.tut.birakildi(O.v.x * .5, 0, O.v.z * .5, false); pn.tut = null; } pn.gel = pn.hedef = null; pn.ye = 0; O.tut = O.pence = null; };

  /* ==================== düşman mermileri ==================== */
  const MR = S.mermiler = []; let mSon = 0; for (let i = 0; i < 180; i++) MR.push({ canli: false, no: i, g: -1, tur: 'ok', T: MER.ok, x: 0, y: 0, z: 0, ox: 0, oy: 0, oz: 0, vx: 0, vy: 0, vz: 0, t: 0, sapli: 0, dx: 0, dy: 0, dz: -1, gecti: false, bos: false, sesli: false, hx: 0, hy: 0, hz: 0, sure: 0 });
  const mermiBirak = m => { m.canli = false; m.sapli = 0; if (m.g !== -1) { KK.Arac.mermiSil(m.g); m.g = -1; } };
  S.mermi = (tur, x, y, z, vx, vy, vz) => { // önce boş yer, yoksa bitmek üzere olan saplı ok; o da yoksa atlanır
    let m = null; for (let i = 0; i < MR.length; i++) { const k = MR[(mSon + i) % MR.length]; if (!k.canli) { m = k; break; } } if (!m) { let b = 1e9; for (let i = 0; i < MR.length; i++) { const k = MR[i]; if (k.sapli > 0 && k.sapli < b) { b = k.sapli; m = k; } } if (!m) return null; mermiBirak(m); } mSon = (m.no + 1) % MR.length;
    const T = MER[tur] || MER.ok, L = uz3(vx, vy, vz) || 1; m.canli = true; m.tur = tur; m.T = T; m.x = m.ox = x; m.y = m.oy = y; m.z = m.oz = z; m.vx = vx; m.vy = vy; m.vz = vz; m.t = 0; m.sapli = 0; m.gecti = m.bos = m.sesli = false; m.sure = 0; m.dx = vx / L; m.dy = vy / L; m.dz = vz / L; if (T.cizim) { const g = KK.Arac.mermi(T.cizim, x, y, z, m.dx, m.dy, m.dz); m.g = g === undefined || g === null ? -1 : g; } else m.g = -1; return m;
  };
  // noktanın gövdeye (boyundan kuyruk ortasına çizgi) uzaklığı; kanat: açıklık boyunca ince levha
  const govde = S.govde = (x, y, z) => { const a = x - O.p.x, b = y - O.p.y, c = z - O.p.z, il = M.clamp(a * F[0] + b * F[1] + c * F[2], -6, 6.5); return uz3(a - F[0] * il, b - F[1] * il, c - F[2] * il) - 1.45; };
  const kanat = (x, y, z) => { const a = x - O.p.x, b = y - O.p.y, c = z - O.p.z; if (Math.abs(a * SA[0] + b * SA[1] + c * SA[2]) > 11.5) return false; const f = a * F[0] + b * F[1] + c * F[2], u = a * U[0] + b * U[1] + c * U[2]; return f > -2.6 && f < 2.2 && u > -.6 && u < 2.2; };
  const SY = { tur: '', tam: false };
  const sapla = (m, x, y, z, toz) => { m.x = x; m.y = y; m.z = z; m.sapli = m.T.sap; if (toz) { KK.Efekt.toz(x, y, z, 1.7); ses('civata_yer', x, y, z, .75); } if (m.g !== -1) KK.Arac.mermiAyar(m.g, x, y, z, m.dx, m.dy, m.dz); };
  const mermiAdim = (m, w) => {
    const T = m.T; if (m.sapli > 0) { m.sapli -= w; if (m.sapli <= 0) mermiBirak(m); return; } m.t += w; if (m.t > T.omur) { mermiBirak(m); return; }
    m.ox = m.x; m.oy = m.y; m.oz = m.z; m.vy -= T.g * w; m.x += m.vx * w; m.y += m.vy * w; m.z += m.vz * w; const L = uz3(m.vx, m.vy, m.vz) || 1, px = O.p.x - m.x, py = O.p.y - m.y, pz = O.p.z - m.z, d2 = px * px + py * py + pz * pz; m.dx = m.vx / L; m.dy = m.vy / L; m.dz = m.vz / L; if (m.g !== -1) KK.Arac.mermiAyar(m.g, m.x, m.y, m.z, m.dx, m.dy, m.dz);
    if (T.gec && !m.sesli && d2 < 6400) { m.sesli = true; if (KK.Ses.gecis) KK.Ses.gecis(T.gec, m.x, m.y, m.z, m.vx, m.vy, m.vz, 1); }
    if (T.patlar) { const su = suYuk(m.x, m.z, m.y), ye = yerYuk(m.x, m.z), yere = m.y < Math.max(su, ye); if (d2 < 81 || m.sure > 0 && m.t >= m.sure || yere) { const x = m.x, y = m.y, z = m.z; mermiBirak(m); burst(T, x, y, z, yere && su > ye); } else KK.Efekt.iz(100 + m.no, m.x, m.y, m.z, .5, 2); return; }
    if (d2 < 400 && !m.bos && !O.olu) { // yolun ortasına ve sonuna bak: civata adımda iki metre gider
      for (let k = 0; k < 2; k++) { const s = k ? 1 : .5, x = m.ox + (m.x - m.ox) * s, y = m.oy + (m.y - m.oy) * s, z = m.oz + (m.z - m.oz) * s; if (govde(x, y, z) < T.r || T.kanat && (m.no & 1) && kanat(x, y, z)) { if (S.oyuncuVur(T.vur, x, y, z, m.dx, m.dy, m.dz, 1)) { if (T.zincir) KK.Patron.zincirTak(m); mermiBirak(m); return; } m.bos = true; if (!T.kanat) siyir(m); break; } }
      if (!m.gecti && px * m.dx + py * m.dy + pz * m.dz < 0) { m.gecti = true; if (T.kanat) { if (m.no % 4 === 0 && d2 < 90) ses('ok_gec', m.x, m.y, m.z, .5); } else if (govde(m.x, m.y, m.z) < 9) siyir(m); } }
    if (T.iz) KK.Efekt.iz(100 + m.no, m.x, m.y, m.z, T.iz); if (T.kanat && (m.no + adimNo) % 3) return;
    const su = suYuk(m.x, m.z, m.y), ye = yerYuk(m.x, m.z); if (m.y < Math.max(su, ye)) { if (su > ye) { if (!T.kanat || m.no % 3 === 0) KK.Efekt.sicrat(m.x, m.z, T.kanat ? .25 : .9, 0, 0); mermiBirak(m); } else sapla(m, m.x, ye + .1, m.z, !T.kanat); return; }
    if (!T.kanat && m.t > .12) { const y = KK.Yapi.isin(m.ox, m.oy, m.oz, m.dx, m.dy, m.dz, L * w + .5); if (y) sapla(m, y.x, y.y, y.z, true); }
  };
  const siyir = m => { if (m._sy === m.t) return; m._sy = m.t; const g = Math.max(0, govde(m.x, m.y, m.z)); salla(.12 * Math.max(0, 1 - g / 12), m.x, m.y, m.z); SY.tur = m.tur; SY.tam = !!O.takla; S.say.siyirma++; KK.yay('siyirdi', SY); };
  const burst = (T, x, y, z, suda) => { S.patlat(x, y, z, T.patlar, .8, 'dusman', -1, suda); const d = Math.max(0, govde(x, y, z)); if (d >= T.patlar) return; const dx = O.p.x - x, dy = O.p.y - y, dz = O.p.z - z, L = uz3(dx, dy, dz) || 1; S.oyuncuVur(T.vur, x, y, z, dx / L, dy / L, dz / L, 1 - d / T.patlar * .75); };

  /* ==================== oyuncunun canı ==================== */
  const H = { miktar: 0, x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0, tur: '', can: 0 }, OL = { neden: '' }, it = { x: 0, y: 0, z: 0 }, ol = { t: 0, vx: 0, vy: 0, vz: 0, x: 0, y: 0, z: 0, istendi: false }; let vurT = -99; S.sonVurus = () => t - vurT;
  S.oyuncuVur = (tur, x, y, z, dx, dy, dz, carpan) => {
    if (!S.acik || guvende()) return false; const v = VUR[tur] || VUR.ok, m = v[0] * (carpan === undefined ? 1 : carpan) * S.kolay, d = gir(); vurT = Math.max(vurT, m < 3 ? t - A.can.bekle + A.can.okBekle : t); O.can -= m;
    S.say.hasar += m; H.miktar = m; H.x = x; H.y = y; H.z = z; H.dx = dx; H.dy = dy; H.dz = dz; H.tur = tur; H.can = Math.max(0, O.can);
    ses(v[3], x, y, z, m < 3 ? .5 : 1, .94 + rast() * .12); if (m > 5) ses('ejder_aci', AG.x, AG.y, AG.z, .9, .95 + rast() * .1); if (v[4]) if (tur !== 'ok') KK.Efekt.kivilcim(x, y, z, v[4], 9); /* ok pula saplanır: parlama yok */ salla(v[2], x, y, z); if (v[1]) S.it(dx * v[1], dy * v[1] * .6, dz * v[1]);
    if (d && d.sars && typeof d.sars === 'object') { const s = d.sars, k = v[1] * .1 + .1; s.x += (dx * SA[0] + dy * SA[1] + dz * SA[2]) * k; s.y += (dx * U[0] + dy * U[1] + dz * U[2]) * k; s.z -= (dx * F[0] + dy * F[1] + dz * F[2]) * k; }
    if (m > 4) { ek.vur = Math.min(1, ek.vur + .2 + m * .025); ek.kay = Math.min(1, ek.kay + m * .025); } if (KK.Hud.yara) KK.Hud.yara(m, x, y, z); KK.yay('hasar', H); if (O.can <= 0) S.oldur(tur); return true;
  };
  // ejderhayı savur: uçuş modülü biliyorsa ona, bilmiyorsa burada söner
  S.it = (x, y, z) => { if (KK.Ucus.it) KK.Ucus.it(x, y, z); else { it.x += x; it.y += y; it.z += z; } };
  const itAdim = w => { if (Math.abs(it.x) + Math.abs(it.y) + Math.abs(it.z) < .01) return; O.p.x += it.x * w; O.p.y += it.y * w; O.p.z += it.z * w; const k = Math.exp(-3.2 * w); it.x *= k; it.y *= k; it.z *= k; };
  S.oldur = neden => {
    if (O.olu) return; if (koz) { koz = false; O.can = O.azami * .6; S.dokunulmaz = 2.5; S.patlat(O.p.x, O.p.y, O.p.z, 24, 1.2, 'oyuncu', -1); ses('kukreme', AG.x, AG.y, AG.z, 1); KK.yay('kozDogdu'); return; } // Köz: uçuş başına bir kez ateşten doğar
    O.can = 0; O.olu = true; O.olum = 0; ol.t = 0; ol.istendi = false; ol.x = O.p.x; ol.y = O.p.y; ol.z = O.p.z; ol.vx = O.v.x * .7; ol.vy = Math.min(2, O.v.y * .5); ol.vz = O.v.z * .7; S.say.dusme++; S.zincirSifirla(); if (pn.tut && pn.tut.tur !== 'yumurta') S.birak();
    ses('ejder_olum', AG.x, AG.y, AG.z, 1); if (KK.Ana && KK.Ana.yavaslat) KK.Ana.yavaslat(.45, .9); if (KK.Ucus.dus) KK.Ucus.dus(); OL.neden = neden; KK.yay('oldu', OL);
  };
  const olumAdim = (dt, w) => {
    const d = gir(); ol.t += dt; O.olum = M.clamp(ol.t / 1.4, 0, 1); if (d) d.olum = O.olum;
    if (!KK.Ucus.dus) { // uçuş modülü düşüşü bilmiyorsa: ağır ağır döne döne iner
      ol.vy -= 13 * w; const k = Math.exp(-.5 * w); ol.vx *= k; ol.vz *= k; ol.x += ol.vx * w; ol.y += ol.vy * w; ol.z += ol.vz * w; const ye = yerYuk(ol.x, ol.z), su = suYuk(ol.x, ol.z), y = Math.max(ye, su) + 1.2;
      if (ol.y < y) { if (ol.vy < -4) { if (su > ye) KK.Efekt.sicrat(ol.x, ol.z, 5, ol.vx * .3, ol.vz * .3); else KK.Efekt.toz(ol.x, ol.y, ol.z, 7); salla(.6, ol.x, ol.y, ol.z); } ol.y = y; ol.vy = 0; ol.vx *= .9; ol.vz *= .9; } O.p.x = ol.x; O.p.y = ol.y; O.p.z = ol.z; O.v.x = ol.vx; O.v.y = ol.vy; O.v.z = ol.vz; }
    if (ol.t >= A.olum.sure && !ol.istendi) { ol.istendi = true; if (KK.Gorev.don) KK.Gorev.don(); else S.dogur(); }
  };
  const canAdim = w => { if (S.dokunulmaz > 0) S.dokunulmaz -= w; if (O.can >= O.azami) return; const su = O.siyir > .5 && yavru('liman') ? 5 : 0, d = (t - vurT > A.can.bekle ? A.can.dolum : 0) + su; if (d) O.can = Math.min(O.azami, O.can + d * w); };
  // resmin kendisi (çizerin KK.C.efekt'i): ağır vuruşta kızaran kenar ve renk kayması, can azalınca solan dünya
  const ek = { vur: 0, kay: 0, kar: 0 }, ekranEtki = dt => { const e = KK.C && KK.C.efekt; if (!e) return; const c = O.can / O.azami, h = O.olu ? 1 : S.acik && c < .35 ? (1 - c / .35) * .7 : 0; ek.vur = Math.max(0, ek.vur - dt * 2.4); ek.kay = Math.max(0, ek.kay - dt * 3); e.vurus = ek.vur; e.renkKay = ek.kay; e.cansiz += (h - e.cansiz) * (1 - Math.exp(-4 * dt)); if (e.cansiz < .004) e.cansiz = 0;
    /* düşüşün sonunda kararır, doğuşta açılır: yer değiştirmesi görünmez */ const kr = O.olu ? M.clamp((ol.t - A.olum.sure + .6) / .5, 0, 1) : Math.max(0, ek.kar - dt * 1.9); if (kr > 0 || ek.kar > 0) { ek.kar = kr; e.karart = kr * kr * (3 - 2 * kr); } };
  // yeniden doğuş: yer görev yürütücüsünden gelir
  S.dogur = (x, y, z, yon) => { const d = gir(); O.olu = false; O.olum = 0; O.can = O.azami; O.kor = 1; O.top = hakSay(); tk.dol = tk.cek = 0; nf.bitti = false; kk.t = -1; S.dokunulmaz = A.dogum.korunma; vurT = -99; it.x = it.y = it.z = 0; if (d) { d.olum = 0; d.nefes = 0; d.kukre = 0; } if (x !== undefined) S.yerlestir(x, y, z, yon); S.sustur(); KK.yay('dogdu'); };
  S.yerlestir = (x, y, z, yon, hiz) => { if (KK.Ucus.koy) KK.Ucus.koy(x, y, z, yon, hiz); else { O.p.set(x, y, z); O.yon = yon || 0; O.yunus = O.yatis = 0; O.hiz = hiz || 26; O.v.set(Math.sin(O.yon) * O.hiz, 0, -Math.cos(O.yon) * O.hiz); } eksen(); };

  /* ==================== zincir ve kor ==================== */
  const Z = S.zincir, OD = { tur: '', x: 0, y: 0, z: 0, grup: null, n: 0 }, TO = { tur: '', miktar: 0, carpan: 1, toplam: 0 }, KR = S.korlar = []; for (let i = 0; i < 48; i++) KR.push({ canli: false, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0, d: 0 });
  S.zincirSifirla = () => { Z.n = 0; Z.carpan = 1; Z.kalan = 0; };
  const topla = (tur, miktar, carpan) => { TO.tur = tur; TO.miktar = miktar; TO.carpan = carpan; if (tur === 'kor') { S.kor += miktar; if (KK.Oyun) KK.Oyun.kor = Math.round(S.kor); if (KK.Hud.kor) KK.Hud.kor(miktar, carpan); } TO.toplam = S.kor; KK.yay('toplandi', TO); };
  // vuruş anı: yakında büyük bir şey yıkılınca dünya göz açıp kapayana kadar yavaşlar, kendiliğinden toparlanır (90-ana.js yavasH). Zincirde üst üste binmez
  let vurusT = -9; const AN = { kule: .12, kapi: .1, sur: .2, kayik: .2, gemi: .1, balista: .4, mancinik: .3, araba: .4, patron: .1 }, vurusAn = S.vurusAn = (k, x, y, z) => { const a = KK.Ana; if (!a || !(a.yavasH > .9) || t - vurusT < .8 || !S.acik || O.olu) return; const q = 1 - (1 - k) * M.clamp((240 - uz3(x - O.p.x, y - O.p.y, z - O.p.z)) / 170, 0, 1); if (q < .96) { vurusT = t; a.yavasH = q; } };
  // bir şey öldü ya da yıkıldı: zincir büyür, korlar ejderhaya uçar
  // (sessiz: sesini ve sarsıntısını yıkılan yapının modülü yapıyor)
  // S.sayma: yarım kalan görev kurulurken eskiden yıkılanlar yeniden sayılmaz, ses çıkarmaz
  S.oldurdu = (tur, x, y, z, grup, sessiz) => {
    if (S.sayma === false) return;
    const o = OLUS[tur] || OLUS.yapi; S.say.oldurme++; if (AN[tur]) vurusAn(AN[tur], x, y, z); if (o[1] > 0) { Z.n++; Z.carpan = Math.min(A.zincir.enCok, Z.carpan + (Z.n > 1 ? o[1] : 0)); Z.kalan = A.zincir.sure; } if (!sessiz) { if (o[2]) ses(o[2], x, y, z, 1, .9 + rast() * .2); if (o[3]) salla(o[3], x, y, z); }
    if (o[0] > 0 && S.acik) { const n = Math.min(7, 1 + Math.floor(o[0] / 3)), pay = o[0] * Z.carpan / n; let k = n; for (let i = 0; i < KR.length && k > 0; i++) { const q = KR[i]; if (q.canli) continue; const a = rast() * 6.283, h = 5 + rast() * 7; k--; q.canli = true; q.t = -rast() * .18; q.x = x + Math.cos(a); q.y = y + 1; q.z = z + Math.sin(a); q.vx = Math.cos(a) * h; q.vz = Math.sin(a) * h; q.vy = 7 + rast() * 8; q.d = pay; } if (k > 0) topla('kor', pay * k, Z.carpan); }
    OD.tur = tur; OD.x = x; OD.y = y; OD.z = z; OD.grup = grup || null; OD.n = Z.n; KK.yay('oldurdu', OD);
  };
  const korAdim = w => {
    let bu = 0; const C = KK.SavasCiz; for (let i = 0; i < KR.length; i++) { const k = KR[i]; if (!k.canli) continue; k.t += w; if (k.t < .4) { k.vx *= .97; k.vz *= .97; k.vy -= 6 * w; } else { const dx = O.p.x - k.x, dy = O.p.y - k.y, dz = O.p.z - k.z, L = uz3(dx, dy, dz) || 1, s = O.hiz + 24 + (k.t - .4) * 110, c = 1 - Math.exp(-(5 + k.t * 5) * w); if (L < 4.5 || k.t > 3.2) { k.canli = false; bu += k.d; O.kor = Math.min(1, O.kor + .02); continue; } k.vx += (dx / L * s - k.vx) * c; k.vy += (dy / L * s - k.vy) * c; k.vz += (dz / L * s - k.vz) * c; } k.x += k.vx * w; k.y += k.vy * w; k.z += k.vz * w; if (C) { C.par(k.x, k.y, k.z, .36, 7, 2.1, .38); const q = Math.min(.05, .9 / (uz3(k.vx, k.vy, k.vz) + .1)); C.serit(k.x, k.y, k.z, k.x - k.vx * q, k.y - k.vy * q, k.z - k.vz * q, .1, 3.2, .85, .12); } } // turuncu kıvılcım ve en çok bir metrelik kuyruğu
    if (bu > 0) { ses('kor', O.p.x, O.p.y, O.p.z, .5, .9 + Z.carpan * .15); topla('kor', bu, Z.carpan); }
  };

  /* ==================== tehditler ==================== */
  const TD = S.tehditler, TH = []; for (let i = 0; i < 8; i++) TH.push({ p: { x: 0, y: 0, z: 0 }, x: 0, y: 0, z: 0, k: 0, siddet: 0, sure: 0, tur: '' });
  S.tehdit = (x, y, z, k, sure, tur) => { // en çok sekiz; dolunca en önemsizin yerini alır; acil olan başa geçer
    let o = null; if (TD.length < TH.length) { for (let i = 0; i < TH.length; i++) if (!TD.includes(TH[i])) { o = TH[i]; break; } TD.push(o); } else { o = TD[TD.length - 1]; if (o.k >= k) return; }
    o.x = o.p.x = x; o.y = o.p.y = y; o.z = o.p.z = z; o.k = o.siddet = k; o.sure = sure; o.tur = tur || ''; for (let i = TD.length - 1; i > 0 && TD[i].k > TD[i - 1].k; i--) { const a = TD[i]; TD[i] = TD[i - 1]; TD[i - 1] = a; }
  };
  // uçan civata ve varil de tehdittir; varilin patlayacağı yer halkayla gösterilir (en çok iki halka: fazlası okunmaz)
  let halkaSay = 0; const HO = { x: 0, y: 0, z: 0 };
  const mermiTehdit = m => { if (m.bos || m.gecti) return; const dx = O.p.x - m.x, dy = O.p.y - m.y, dz = O.p.z - m.z, L = uz3(dx, dy, dz), C = KK.SavasCiz; if (m.T.patlar) { if (!(m.sure > 0)) return; const k = M.clamp(m.t / m.sure, 0, 1), R = m.T.patlar; S.tehdit(m.hx, m.hy, m.hz, .2 + .7 * k, m.sure - m.t, m.tur); const tl = m.sure - m.t; if (C && halkaSay < 2 && tl < 1.7) { /* yalnız gerçekten üstüne gelecek olan, son anda: ince, kızıl, soluk. Sarı ve hep yanan halka 'içinden geç' diye okunuyordu */ S.onGor(Math.max(tl, 0), HO); const u = uz3(HO.x - m.hx, HO.y - m.hy, HO.z - m.hz); if (u < R + 20) { halkaSay++; const g = (.5 + .8 * k) * M.clamp((1.7 - tl) * 3, 0, 1) * M.clamp((R + 20 - u) / 12, 0, 1) * (.8 + .2 * Math.sin(tl * 26)); C.halka(m.hx, m.hy, m.hz, R, g, g * .15, g * .03, k); } } } else if (dx * m.dx + dy * m.dy + dz * m.dz > 0) S.tehdit(m.x, m.y, m.z, 1, L / (uz3(m.vx, m.vy, m.vz) || 1), m.tur); };

  /* ==================== adım ==================== */
  const bakAl = () => { // ejderhanın hareketine: başın bakacağı yön (gövde uzayı), alev, uzanma, tutma
    const d = gir(); if (!d) return; const h = N.h; let x = 0, y = 0, z = 0; // sıfır bakış: hareket modülü kendisi bakınır
    if (nf.guc > .1) { x = nf.x; y = nf.y; z = nf.z; } else if (h && !O.olu) { x = h.p.x - AG.x; y = h.p.y - AG.y; z = h.p.z - AG.z; const L = uz3(x, y, z) || 1; x /= L; y /= L; z /= L; }
    const b = d.bak, bx = x * SA[0] + y * SA[1] + z * SA[2], by = x * U[0] + y * U[1] + z * U[2], bz = -(x * F[0] + y * F[1] + z * F[2]); if (!b) d.bak = { x: bx, y: by, z: bz }; else if (b.length === 3) { b[0] = bx; b[1] = by; b[2] = bz; } else { b.x = bx; b.y = by; b.z = bz; } d.alev = nf.guc; d.uzan = pn.uzan; d.tut = pn.tut ? 1 : 0;
  };
  S.adim = (dt, w) => {
    if (w === undefined) w = dt; adimNo++; S.adimNo = adimNo; t += w; S.t = t; if (KK.SavasCiz) KK.SavasCiz.yeni(); halkaSay = 0; while (TD.length) TD.pop(); itAdim(w); eksen(); if (Z.kalan > 0) { Z.kalan -= w; if (Z.kalan <= 0) S.zincirSifirla(); }
    if (O.olu) { olumAdim(dt, w); eksen(); S.hedef = null; S.nisan.var = false; N.h = null; bakis(); } else { nisanAl(w); canAdim(w); if (!S.acik) { S.hedef = null; S.nisan.var = false; } }
    topGiris(w); kukreAdim(w); penceAdim(w); nefesAdim(w); for (let i = 0; i < TP.length; i++) if (TP[i].canli) topAdim(TP[i], w); esyaAdim(w);
    for (let i = 0; i < MR.length; i++) { const m = MR[i]; if (!m.canli) continue; mermiAdim(m, w); if (m.canli && !m.sapli && !m.T.kanat) mermiTehdit(m); }
    korAdim(w); ekranEtki(dt); bakAl();
  };

  /* ==================== kurma, bırakma ==================== */
  S.koz = () => koz;
  S.basla = o => { o = o || {}; O.azami = A.can.azami * guc('pul'); O.can = O.azami; O.kor = 1; O.top = O.topHak = hakSay(); O.topDolum = 1; koz = yavru('kul'); O.kukreVar = !!o.kukre; O.kukreDolum = 1; if (KK.Girdi.goster) KK.Girdi.goster('kukre', O.kukreVar); kk.dolum = 1; O.olu = false; O.olum = 0; S.kor = 0; if (KK.Oyun) KK.Oyun.kor = 0; S.kolay = 1; for (const a in S.say) S.say[a] = 0; vurT = -99; S.dokunulmaz = 0; S.acik = true; };
  // alev o anda bütünüyle kesilir: film ejderhayı başka yere koyar, sönmekte olan alev yeni ağızdan eski yöne düz bir ışın gibi çıkıyordu
  S.nefesKes = () => { nf.guc = nf.say = 0; nf.acik = false; if (nf.ses !== -1) { KK.Ses.donguSil(nf.ses, .1); nf.ses = -1; } for (let i = 0; i < PK.length; i++) PK[i].t = -1; if (KK.Efekt.nefesKes) KK.Efekt.nefesKes(); };
  // yıkılan yapıya saplanmış civatalar da gider: havada asılı kalmasın
  KK.on('yikildi', o => { const d = o && KK.Yapi.durum(o.id); if (d) for (let i = 0; i < MR.length; i++) { const m = MR[i]; if (m.canli && m.sapli > 0 && m.y > o.y + 1.5 && uz3(m.x - o.x, 0, m.z - o.z) < d.r + 2) mermiBirak(m); } });
  // yalnız uçan şeyleri sil (film, doğuş)
  S.sustur = () => { for (let i = 0; i < MR.length; i++) if (MR[i].canli && !MR[i].sapli) mermiBirak(MR[i]); for (let i = 0; i < PK.length; i++) PK[i].t = -1; while (TD.length) TD.pop(); };
  S.temizle = () => {
    S.sustur(); for (let i = 0; i < MR.length; i++) if (MR[i].canli) mermiBirak(MR[i]); for (let i = 0; i < TP.length; i++) topSus(TP[i]); for (let i = 0; i < ES.length; i++) if (ES[i].yer) esyaBirak(ES[i]); for (let i = 0; i < KR.length; i++) KR[i].canli = false;
    S.hedefler.length = 0; N.h = null; S.hedef = null; S.nisan.var = false; pn.hedef = pn.tut = pn.gel = null; pn.ye = pn.uzan = 0; O.pence = O.tut = null; if (nf.ses !== -1) KK.Ses.donguSil(nf.ses, .1); nf.acik = nf.bitti = false; nf.ses = -1; nf.guc = 0; tk.cek = tk.dol = tk.ara = 0; kk.t = -1; it.x = it.y = it.z = 0; S.dokunulmaz = 0; ek.vur = ek.kay = 0; if (ek.kar > 0) { ek.kar = 0; if (KK.C && KK.C.efekt) KK.C.efekt.karart = 0; } S.onemGrup = null; S.sabirK = 1; S.zincirSifirla(); O.olu = false; O.olum = 0; S.acik = false;
  };
})(window.KK);

/* Savaşın ışıklı çizgileri: kor taneleri, balistanın nişan çizgisi ve parıltısı, varilin uyarı halkası. Hepsi tek çizim, toplamalı.
   Benzetim her adımda baştan doldurur: yeni(); par(x,y,z,boy,r,g,b) kor tanesi; isilti(x,y,z,boy,r,g,b) metal parıltısı (yıldız); serit(x0,y0,z0,x1,y1,z1,yarı en,r,g,b,kip) kip 1: nişan çizgisi, başı parlak, sonu yok olur; halka(x,y,z,yarıçap,r,g,b,k) dünyada yatay duran yumuşak uyarı halkası, k 0-1 ortadan dışa dolar.
   Renkler HDR: 1 gündüz yüzeyi kadar parlaktır, göze çarpması istenen 4 ve üstü olur; biçimin ortası küçük ve sıcak, kenarı yumuşaktır (yoksa düz bir top gibi görünür) */
(function (KK) {
  'use strict';
  const EN = 160, a = new Float32Array(EN * 4), b = new Float32Array(EN * 4), c = new Float32Array(EN * 4), C = KK.SavasCiz = { n: 0, mesh: null }; const gD = [];
  const yaz = (x, y, z, w, q0, q1, q2, tip, r, g, k, ek) => { if (C.n >= EN) return; const i = C.n++ * 4; a[i] = x; a[i + 1] = y; a[i + 2] = z; a[i + 3] = w; b[i] = q0; b[i + 1] = q1; b[i + 2] = q2; b[i + 3] = tip; c[i] = r; c[i + 1] = g; c[i + 2] = k; c[i + 3] = ek || 0; };
  C.yeni = () => { C.n = 0; }; C.par = (x, y, z, boy, r, g, k) => yaz(x, y, z, boy, 0, 0, 0, 0, r, g, k); C.serit = (x0, y0, z0, x1, y1, z1, en, r, g, k, kip) => yaz(x0, y0, z0, en, x1, y1, z1, 1, r, g, k, kip); C.halka = (x, y, z, R, r, g, k, dolu) => yaz(x, y, z, R, 0, 0, 0, 2, r, g, k, dolu); C.isilti = (x, y, z, boy, r, g, k) => yaz(x, y, z, boy, 0, 0, 0, 3, r, g, k);
  C.kur = () => {
    if (C.mesh || !KK.C || !KK.C.hazir) return; const T = THREE, g = new T.InstancedBufferGeometry(), oz = (d, ad) => { const q = new T.InstancedBufferAttribute(d, 4); q.setUsage(T.DynamicDrawUsage); g.setAttribute(ad, q); return q; }; g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); gD.push(oz(a, 'iA'), oz(b, 'iB'), oz(c, 'iC')); g.instanceCount = 0;
    const m = KK.C.malzeme({ isik: false, vs: `in vec3 position; in vec4 iA, iB, iC; out vec2 vQ; out vec3 vR, vO; flat out float vT, vD;
      void main(){ vT = iB.w; vD = iC.w; vQ = position.xy; vR = iC.rgb; vec3 P; if (vT > .5 && vT < 1.5) { vec3 o = mix(iA.xyz, iB.xyz, position.y * .5 + .5), y = normalize(cross(iB.xyz - iA.xyz, o - uGoz)); float u = distance(o, uGoz), e = clamp(iA.w, u * .0013, u * .0032); /* ekranda bir ile üç nokta arası: yakında boru gibi kalınlaşmaz */ vR *= (iA.w + u * .0006) / (e + u * .0006); P = o + y * position.x * e; }
        else if (vT > 1.5 && vT < 2.5) { /* halka: yatay, okunsun diye göze biraz eğik */ vec3 n = normalize(vec3(0., 1., 0.) + normalize(uGoz - iA.xyz) * .5), s = normalize(cross(vec3(0., 0., 1.), n)); P = iA.xyz + (s * position.x + cross(n, s) * position.y) * iA.w; }
        else { vec3 s = vec3(uG[0][0], uG[1][0], uG[2][0]), y = vec3(uG[0][1], uG[1][1], uG[2][1]); P = iA.xyz + (s * position.x + y * position.y) * iA.w * (vT < .5 ? clamp(distance(iA.xyz, uGoz) / 18., .12, 1.) : 1.); /* merceğe yaklaşan kor koca bir top olmasın */ } vO = P; gl_Position = uGP * vec4(P, 1.); }`,
      fs: `in vec2 vQ; in vec3 vR, vO; flat in float vT, vD; out vec4 o; void main(){ float k, d = dot(vQ, vQ);
        if (vT < .5) k = d > 1. ? 0. : (exp(-d * 26.) + .10 * exp(-d * 5.)) * (1. - d);
        else if (vT < 1.5) { float e = 1. - vQ.x * vQ.x; float s = vQ.y * .5 + .5; k = e * e * (vD > .5 ? (1. - smoothstep(.12, .8, s)) * (.5 + .5 * smoothstep(0., .03, s)) : 1. - .6 * smoothstep(-.5, 1., vQ.y)) * smoothstep(5., 34., distance(vO, uGoz)); }
        else if (vT < 2.5) { float r = sqrt(d), w = fwidth(r) * 1.1 + .005, a = (r - .95) / w; k = exp(-a * a) * .5 + (.06 * exp(-(.95 - r) * 9.) + .022 * smoothstep(vD + .02, vD - .3, r)) * step(r, .95); /* ince halka, içe doğru sönen pus */ }
        else { vec2 q = abs(vQ); float y = exp(-q.y * 46.) * pow(max(1. - q.x, 0.), 2.5), z = exp(-q.x * 46.) * pow(max(1. - q.y, 0.), 2.5) * .6; k = exp(-d * 90.) + .5 * (y + z) + .025 * exp(-d * 12.) * max(1. - d, 0.); }
        if (k < .004) discard; /* boş yer alfaya dokunmasın: alfa 'geçmişe güvenme' demektir */ o = vec4(vR * k, 1.); }`,
      ayar: { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide /* şeridin yüzü hep geriye bakar: tek yüzlü çizimde hiç görünmez */ } });
    C.mesh = new T.Mesh(g, m); C.mesh.frustumCulled = false; C.mesh.renderOrder = 80; C.mesh.matrixAutoUpdate = false; KK.C.sahne.ana.add(C.mesh);
  };
  C.ciz = () => { const m = C.mesh; if (!m) return; const n = C.n; m.geometry.instanceCount = n; m.visible = n > 0; if (!n) return; for (let i = 0; i < 3; i++) { const q = gD[i]; q.clearUpdateRanges(); q.addUpdateRange(0, n * 4); q.needsUpdate = true; } };
})(window.KK);
