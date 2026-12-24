/* Ortak yardımcılar: matematik, rastgelelik, yumuşatma, biçimleme.
   Tarayıcıda da Node'da (bot testleri) da çalışır. */
(function (root) {
  'use strict';
  const DD = root.DD = root.DD || {};

  const TAU = Math.PI * 2;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const lerp = (a, b, t) => a + (b - a) * t;
  // Kare hızından bağımsız yumuşatma: rate = saniyede ne kadar yaklaşsın
  const damp = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-rate * dt));
  const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const sign = v => v < 0 ? -1 : 1;

  // Açıyı -PI..PI arasına al
  const wrap = a => { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; };
  // a'dan b'ye en kısa işaretli açı farkı
  const angDiff = (a, b) => wrap(b - a);

  /* Tohumlu rastgele sayı üreteci (mulberry32). Aynı tohum = aynı gezegen. */
  function RNG(seed) {
    let s = seed >>> 0;
    const r = () => {
      s = (s + 0x6D2B79F5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    r.range = (a, b) => a + (b - a) * r();
    r.int = (a, b) => a + Math.floor((b - a + 1) * r());
    r.pick = arr => arr[Math.floor(r() * arr.length)];
    r.chance = p => r() < p;
    r.sign = () => r() < 0.5 ? -1 : 1;
    r.shuffle = arr => {
      const a = arr.slice();
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = a[i]; a[i] = a[j]; a[j] = t; }
      return a;
    };
    // {anahtar: ağırlık} ya da [[değer, ağırlık], ...]
    r.weighted = w => {
      const list = Array.isArray(w) ? w : Object.keys(w).map(k => [k, w[k]]);
      let sum = 0;
      for (const e of list) sum += e[1];
      let x = r() * sum;
      for (const e of list) { x -= e[1]; if (x < 0) return e[0]; }
      return list[list.length - 1][0];
    };
    r.state = () => s;
    return r;
  }

  const hash = str => {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  };

  const ease = {
    outCubic: t => 1 - Math.pow(1 - t, 3),
    inCubic: t => t * t * t,
    inOut: t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
    outBack: t => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    outElastic: t => t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * TAU / 3) + 1,
    outBounce: t => {
      const n = 7.5625, d = 2.75;
      if (t < 1 / d) return n * t * t;
      if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
      if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
      return n * (t -= 2.625 / d) * t + 0.984375;
    },
  };

  // 12500 -> "12.500" (Türkçe binlik ayırıcı)
  const fmt = n => {
    const s = String(Math.max(0, Math.round(n)));
    return s.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  };
  const mmss = s => { s = Math.max(0, Math.floor(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };

  // Yerel tarih (UTC değil): günün gezegeni bunun üstünden tohumlanır
  const dayKey = d => { d = d || new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };

  DD.U = { TAU, clamp, lerp, damp, smooth, sign, wrap, angDiff, RNG, hash, ease, fmt, mmss, dayKey };
})(typeof globalThis !== 'undefined' ? globalThis : window);
