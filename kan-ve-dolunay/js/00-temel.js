/* Kan ve Dolunay: her dosyanın kullandığı temel. Bütün oyun tek ad altında durur: KD */
window.KD = window.KD || {};
(function (KD) {
  'use strict';
  // Android'de (V8) Math.hypot her çağrıda bellek ayırır ve yavaştır; oyun onu saniyede yüz binlerce kez çağırır. Aynı işi yapan düz işlev (oyunda en çok dört sayı verilir)
  { const kok = Math.sqrt; Math.hypot = (a, b, c, d) => d !== undefined ? kok(a * a + b * b + c * c + d * d) : c !== undefined ? kok(a * a + b * b + c * c) : kok(a * a + b * b); }
  const TAU = Math.PI * 2, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
  const M = KD.M = {
    TAU, clamp, lerp,
    // kare hızından bağımsız yaklaşma: k büyüdükçe hızlanır
    damp: (a, b, k, dt) => b + (a - b) * Math.exp(-k * dt),
    smooth: (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); },
    wrap: a => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; },
    angDiff: (a, b) => { const d = (b - a + Math.PI) % TAU; return d < 0 ? d + Math.PI : d - Math.PI; },
    dampAng: (a, b, k, dt) => a + M.angDiff(a, b) * (1 - Math.exp(-k * dt)),
    yaklas: (a, b, d) => a < b ? Math.min(b, a + d) : Math.max(b, a - d),
    RNG(seed) { // mulberry32
      let s = seed >>> 0; const r = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      r.range = (a, b) => a + (b - a) * r(); r.pick = a => a[Math.floor(r() * a.length)]; r.sign = () => r() < 0.5 ? -1 : 1; r.int = (a, b) => a + Math.floor(r() * (b - a + 1)); return r;
    },
    hash: s => { let h = 2166136261; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; },
    ease: { outCubic: t => 1 - Math.pow(1 - t, 3), inCubic: t => t * t * t, outBack: t => 1 + 2.7 * Math.pow(t - 1, 3) + 1.7 * Math.pow(t - 1, 2), inOut: t => t * t * (3 - 2 * t) },
    fmt: n => Math.round(n).toLocaleString('tr-TR'),
  };
  // Küçük olay hattı: KD.on('bolgeAlindi', f), KD.yay('bolgeAlindi', veri)
  const L = {}; KD.on = (n, f) => { (L[n] = L[n] || []).push(f); }; KD.yay = (n, d) => { const l = L[n]; if (l) for (let i = 0; i < l.length; i++) l[i](d); };
  // Ton eğrisinin tersi: KD.hedef('#rrggbb') ışık değeri, ekranda tam o renk olarak görünür (POZ: genel parlaklık)
  KD.POZ = 1.25; KD.hedef = (h, k) => { const n = parseInt(h.slice(1), 16), f = c => { const y = Math.min(0.985, Math.pow(c / 255, 2.2)), a = 2.51 - 2.43 * y, b = 0.03 - 0.59 * y; return (Math.sqrt(b * b + 4 * a * 0.14 * y) - b) / (2 * a) / KD.POZ * (k || 1); }; return new THREE.Vector3(f(n >> 16 & 255), f(n >> 8 & 255), f(n & 255)); };
  KD.renk = h => { const n = parseInt(h.slice(1), 16), f = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }; return new THREE.Vector3(f(n >> 16 & 255), f(n >> 8 & 255), f(n & 255)); }; // #rrggbb -> doğrusal ışık
})(window.KD);
