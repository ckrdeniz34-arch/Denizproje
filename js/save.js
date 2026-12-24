/* Kayıt: önce telefonun kendi belleği (localStorage), varsa claude.ai hesabındaki özel alan.
   İkisi de yoksa oyun yine çalışır, sadece ilerleme hatırlanmaz.
   İki kayıt karşılaşınca biri öbürünü ezmez: birleştirilir, kazanılmış hiçbir şey kaybolmaz. */
(function (DD) {
  'use strict';
  const KEY = 'dissiz-drakula';
  const fresh = () => ({
    v: 1, seq: 0, ders: false, altin: 0, takim: 'dis', takimlar: { dis: 1 }, kalici: {}, album: {}, tanis: {}, yenik: {},
    rekor: { gece: 0, skor: 0, seri: 0 }, gunluk: {}, toplam: { oyun: 0, isirik: 0, vole: 0, kendi: 0, sure: 0, zafer: 0 },
    ayar: { ses: 1, muzik: 1, titresim: 1, sarsinti: 1, solak: 0 }, yarim: null, biten: [], sil: 0,
  });
  const isObj = x => !!x && typeof x === 'object' && !Array.isArray(x), num = (x, d) => typeof x === 'number' && isFinite(x) ? x : d;
  const SAYI = ['rekor', 'toplam', 'ayar', 'takimlar', 'kalici', 'album', 'tanis', 'yenik'];

  // Eski, eksik ya da bozuk kaydı güncel şekle tamamla
  function fill(d) {
    const f = fresh(); if (!isObj(d)) return f;
    f.seq = num(d.seq, 0); f.altin = Math.max(0, num(d.altin, 0)); f.ders = !!d.ders;
    SAYI.forEach(k => { if (isObj(d[k])) Object.keys(d[k]).forEach(q => { f[k][q] = num(d[k][q], f[k][q] || 0); }); });
    if (isObj(d.gunluk) && typeof d.gunluk.gun === 'string') f.gunluk = { gun: d.gunluk.gun, skor: num(d.gunluk.skor, 0) };
    if (typeof d.takim === 'string' && f.takimlar[d.takim] && DD.Data.TAKIM[d.takim]) f.takim = d.takim;
    ['genc', 'doydu'].forEach(k => { if (d[k]) f[k] = 1; });
    if (Array.isArray(d.biten)) f.biten = d.biten.filter(x => num(x, 0)).slice(-20); f.sil = num(d.sil, 0);
    const y = d.yarim, D = DD.Data, sel = y => y.asama === 'kart' || y.asama === 'harita' || (isObj(y.sel) && !!D.GEZEGEN[y.sel.key]);
    if (isObj(y) && isObj(y.run) && isObj(y.run.kart) && isObj(y.run.ist) && num(y.run.gece, 0) >= 1 && num(y.run.hp, 0) >= 1 && D.TAKIM[y.run.takim] && num(y.run.kan, -1) >= 0 && num(y.run.maxHp, 0) >= 1 && sel(y)) {
      Object.keys(y.run.kart).forEach(k => { if (!D.KART[k]) delete y.run.kart[k]; }); if (!isObj(y.run.sec) || !D.GEZEGEN[y.run.sec.key]) y.run.sec = null; if (!isObj(y.run.ist.tur)) y.run.ist.tur = {}; f.yarim = y;
    }
    return f;
  }
  // Her oyunun numarası var; numarasız eski kayıtta tohum iş görür
  const runId = r => r.no || r.seed;
  // Yeni olan (seq'i büyük) para, takım ve ayarlarda söz sahibi; kazanımlar ikisinden de alınır
  function merge(a, b) {
    const nw = a.seq >= b.seq ? a : b, od = nw === a ? b : a, m = JSON.parse(JSON.stringify(nw));
    if (nw.sil && od.seq <= nw.sil) return m; // kayıt silindikten sonra eski kopya geri gelmesin
    ['rekor', 'toplam', 'album', 'takimlar', 'kalici', 'tanis'].forEach(k => { Object.keys(od[k]).forEach(q => { m[k][q] = Math.max(m[k][q] || 0, od[k][q] || 0); }); });
    if (od.gunluk.gun && (!m.gunluk.gun || od.gunluk.gun > m.gunluk.gun)) m.gunluk = od.gunluk; else if (od.gunluk.gun && od.gunluk.gun === m.gunluk.gun) m.gunluk.skor = Math.max(m.gunluk.skor || 0, od.gunluk.skor || 0);
    m.ders = a.ders || b.ders; if (a.genc || b.genc) m.genc = 1; if (a.doydu || b.doydu) m.doydu = 1; m.seq = Math.max(a.seq, b.seq);
    m.biten = [...new Set(od.biten.concat(nw.biten))].slice(-20); m.yarim = [nw.yarim, od.yarim].find(y => y && !m.biten.includes(runId(y.run))) || null; // bitmiş oyun geri dirilmesin
    return m;
  }

  let doc = null, ready = false, timer = 0, writing = false, dirty = false;
  const local = () => { try { localStorage.setItem(KEY, JSON.stringify(S.d)); } catch (e) { /* bellek kapalı ya da dolu olabilir */ } };
  const later = ms => { if (!timer) timer = setTimeout(S.push, ms); };

  const S = DD.Save = {
    d: fresh(), onRemote: null, hazir: null, fill, merge,
    load() { let mem = null; try { const t = localStorage.getItem(KEY); if (t) mem = JSON.parse(t); } catch (e) { mem = null; } S.d = fill(mem); S.hazir = S.remote(0); return S.d; },
    write() { S.d.seq++; local(); dirty = true; if (ready) later(1500); },
    async push() {
      clearTimeout(timer); timer = 0; if (!doc || !ready || !dirty) return; if (writing) return later(1500); writing = true; dirty = false;
      try { await doc.set({ json: JSON.stringify(S.d), seq: S.d.seq }); } catch (e) { dirty = true; /* çevrimdışı: yerel kayıt duruyor, sonraki yazışta yine denenir */ }
      writing = false;
    },
    // Hesaptaki kayıt okunmadan hesaba asla yazma
    async remote(nth) {
      try {
        if (!window.claude || !window.claude.use) return;
        const got = await Promise.all([window.claude.use('db'), window.claude.use('user')]), db = got[0], user = got[1]; if (!db || !user) return;
        const id = await user.id(); if (!id) return; doc = db.doc('data/users/' + id + '/oyun'); const snap = await doc.get(), there = !!(snap && snap.exists);
        if (!there && snap && snap.metadata && snap.metadata.fromCache) { if (nth < 4) setTimeout(() => S.remote(nth + 1), 4000); return; }
        const r = there ? snap.data() : null; let far = null; if (r && typeof r.json === 'string') { try { far = fill(JSON.parse(r.json)); } catch (e) { far = null; } }
        if (far) { const before = JSON.stringify(S.d), m = merge(S.d, far); if (JSON.stringify(m) !== before) { S.d = m; local(); if (S.onRemote) S.onRemote(m); } if (JSON.stringify(m) !== JSON.stringify(far)) dirty = true; } else dirty = dirty || S.d.seq > 0;
        ready = true; if (dirty) later(800);
      } catch (e) { /* hesap alanı yok ya da ulaşılamıyor: yerel kayıt yeter */ }
    },
    done(run) { const no = run && runId(run); if (no) S.d.biten = S.d.biten.concat(no).slice(-20); },
    reset() { const seq = S.d.seq, ayar = S.d.ayar; S.d = fresh(); S.d.seq = seq; S.d.ayar = ayar; S.d.sil = seq; S.write(); S.push(); },
  };
})(window.DD = window.DD || {});
