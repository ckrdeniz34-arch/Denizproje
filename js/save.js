/* Kayıt: önce telefonun kendi belleği (localStorage), varsa claude.ai hesabındaki özel alan.
   İkisi de yoksa oyun yine çalışır, sadece ilerleme hatırlanmaz. */
(function (DD) {
  'use strict';
  const KEY = 'dissiz-drakula';
  const fresh = () => ({
    v: 1, seq: 0, ders: false, altin: 0, takim: 'dis', takimlar: { dis: 1 }, kalici: {}, album: {}, tanis: {}, yenik: {},
    rekor: { gece: 0, skor: 0, seri: 0 }, gunluk: {}, toplam: { oyun: 0, isirik: 0, vole: 0, kendi: 0, sure: 0, zafer: 0 },
    ayar: { ses: 1, muzik: 1, titresim: 1, sarsinti: 1, solak: 0 }, yarim: null,
  });
  // Eski ya da eksik kaydı güncel şekle tamamla
  function fill(d) {
    const f = fresh(); if (!d || typeof d !== 'object') return f;
    const out = Object.assign(f, d); ['rekor', 'toplam', 'ayar'].forEach(k => { out[k] = Object.assign(fresh()[k], d[k] || {}); }); ['takimlar', 'kalici', 'album', 'gunluk', 'tanis', 'yenik'].forEach(k => { out[k] = Object.assign({}, fresh()[k], d[k] || {}); }); return out;
  }
  let mem = null, doc = null, ready = false, timer = 0, writing = false, dirty = false;

  const S = DD.Save = {
    d: fresh(), onRemote: null,
    load() { try { const t = localStorage.getItem(KEY); if (t) mem = JSON.parse(t); } catch (e) { mem = null; } S.d = fill(mem); S.remote(); return S.d; },
    write() {
      S.d.seq++; try { localStorage.setItem(KEY, JSON.stringify(S.d)); } catch (e) { /* bellek kapalı olabilir */ }
      dirty = true; if (ready && !timer) timer = setTimeout(S.push, 1500);
    },
    async push() {
      timer = 0; if (!doc || !ready || writing || !dirty) return; writing = true; dirty = false;
      try { await doc.set({ json: JSON.stringify(S.d), seq: S.d.seq }); } catch (e) { /* çevrimdışı: yerel kayıt duruyor */ }
      writing = false; if (dirty && !timer) timer = setTimeout(S.push, 4000);
    },
    // Hesaptaki kayıt daha ilerideyse onu al. Okuma cevap vermeden asla yazma.
    async remote() {
      try {
        if (!window.claude || !window.claude.use) return;
        const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]); if (!db || !user) return;
        const id = await user.id(); if (!id) return; doc = db.doc('data/users/' + id + '/oyun'); const snap = await doc.get();
        if (snap && snap.exists) { const r = snap.data(); if (r && r.json && (r.seq || 0) > S.d.seq) { const got = fill(JSON.parse(r.json)); if (S.onRemote) S.onRemote(got); else S.d = got; try { localStorage.setItem(KEY, r.json); } catch (e) { /* yok say */ } } else if (r && (r.seq || 0) < S.d.seq) dirty = true; } else if (snap && snap.metadata && snap.metadata.fromCache) return; else dirty = S.d.seq > 0;
        ready = true; if (dirty && !timer) timer = setTimeout(S.push, 800);
      } catch (e) { /* hesap alanı yok: yerel kayıt yeter */ }
    },
    reset() { const seq = S.d.seq, ayar = S.d.ayar; S.d = fresh(); S.d.seq = seq; S.d.ayar = ayar; S.write(); },
  };
})(window.DD = window.DD || {});
