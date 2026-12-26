/* Kızıl Kanat: her dosyanın kullandığı temel. Bütün oyun tek ad altında durur: KK */
window.KK = window.KK || {};
(function (KK) {
  'use strict';
  // Android'de (V8) Math.hypot her çağrıda bellek ayırır; aynı işi yapan düz işlev
  { const kok = Math.sqrt; Math.hypot = (a, b, c, d) => d !== undefined ? kok(a * a + b * b + c * c + d * d) : c !== undefined ? kok(a * a + b * b + c * c) : kok(a * a + b * b); }
  const TAU = Math.PI * 2, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
  const M = KK.M = {
    TAU, clamp, lerp, doy: x => x < 0 ? 0 : x > 1 ? 1 : x,
    damp: (a, b, k, dt) => b + (a - b) * Math.exp(-k * dt), // kare hızından bağımsız yaklaşma
    smooth: (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); },
    wrap: a => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; },
    angDiff: (a, b) => { const d = (b - a + Math.PI) % TAU; return d < 0 ? d + Math.PI : d - Math.PI; },
    dampAng: (a, b, k, dt) => a + M.angDiff(a, b) * (1 - Math.exp(-k * dt)),
    yaklas: (a, b, d) => a < b ? Math.min(b, a + d) : Math.max(b, a - d),
    RNG(seed) { // mulberry32: aynı tohum hep aynı dizi
      let s = seed >>> 0; const r = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      r.range = (a, b) => a + (b - a) * r(); r.pick = a => a[Math.floor(r() * a.length)]; r.sign = () => r() < 0.5 ? -1 : 1; r.int = (a, b) => a + Math.floor(r() * (b - a + 1)); return r;
    },
    hash: s => { let h = 2166136261; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; },
    ease: { outCubic: t => 1 - Math.pow(1 - t, 3), inCubic: t => t * t * t, outBack: t => 1 + 2.7 * Math.pow(t - 1, 3) + 1.7 * Math.pow(t - 1, 2), inOut: t => t * t * (3 - 2 * t) },
    fmt: n => Math.round(n).toLocaleString('tr-TR'),
    // yarım duyarlıklı sayı (16F dokular için)
    yarim: (() => { const f = new Float32Array(1), u = new Uint32Array(f.buffer); return x => { f[0] = x; const b = u[0], s = b >>> 16 & 0x8000; let e = (b >>> 23 & 255) - 112, m = b & 0x7fffff; if (e >= 31) return s | 0x7bff; if (e <= 0) { if (e < -10) return s; m |= 0x800000; const k = 14 - e; return s | (m >> k) + (m >> k - 1 & 1); } return (s | e << 10 | m >> 13) + (m >> 12 & 1); }; })(),
  };
  // Küçük olay hattı: KK.on('yikildi', f), KK.yay('yikildi', veri). Dönen işlev dinlemeyi bırakır
  const L = {}; KK.on = (n, f) => { (L[n] = L[n] || []).push(f); return () => { const i = L[n].indexOf(f); if (i >= 0) L[n].splice(i, 1); }; }; KK.yay = (n, d) => { const l = L[n]; if (l) for (let i = 0; i < l.length; i++) l[i](d); };
  KK.renk = h => { const n = parseInt(h.slice(1), 16), f = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }; return [f(n >> 16 & 255), f(n >> 8 & 255), f(n & 255)]; }; // '#rrggbb' -> doğrusal ışık [r, g, b]
  // hatanın yazısı: ileti hep ilk satırda. Safari'de e.stack iletiyi taşımaz (yalnız satırlar), resim hatası ise ileti yerine olay verir; yükleme hatasını iletisinden tanırız (91-oyun.js dunya)
  const ileti = e => { const m = String(e.message || (e.type ? 'olay ' + e.type : e)), s = String(e.stack || ''); return ' ' + (s.indexOf(m) >= 0 ? s : s ? m + '\n' + s : m); };
  KK.HATA = (m, e) => { KK.hatalar = KK.hatalar || []; if (KK.hatalar.length < 50) KK.hatalar.push(String(m) + (e ? ileti(e) : '')); if (KK.GELISTIR) console.error(m, e || ''); };
})(window.KK);
