/* Ses: hepsi WebAudio ile anlık üretilir, dosya yok.
   Müzik: Hicaz makamında 9/8 roman havası; vampir orgu + darbuka + klarnet.
   Yoğunluk (0..4) arttıkça katmanlar açılır, seri büyüdükçe müzik de coşar. */
(function (DD) {
  'use strict';
  const { clamp } = DD.U;

  let ac = null, master, sfxBus, musBus, rev, noise, waveOrg, waveCla, waveZur, hasPan = false;
  const vol = { sfx: 1, mus: 1 };
  const last = Object.create(null);
  const loops = Object.create(null);
  const hz = n => 440 * Math.pow(2, (n - 69) / 12);

  // k-rate filtre: örnek başına katsayı hesabı yapmaz, telefonda belirgin ucuz
  function bq(type, freq, q) {
    const f = ac.createBiquadFilter();
    try { f.frequency.automationRate = 'k-rate'; f.Q.automationRate = 'k-rate'; f.gain.automationRate = 'k-rate'; f.detune.automationRate = 'k-rate'; } catch (e) { /* eski tarayıcı */ }
    if (type) f.type = type;
    if (freq) f.frequency.value = freq;
    if (q) f.Q.value = q;
    return f;
  }
  // Mahzen yankısı: dört tarak süzgeç, konvolüsyona göre çok ucuz. Efektler de müzik de bunu kullanır
  function tankReverb(dest) {
    const inp = ac.createGain(), lp = bq('lowpass', 2700, 0.5), wet = ac.createGain();
    inp.gain.value = 0.6; wet.gain.value = 0.26; inp.connect(lp);
    [[0.0297, 0.79], [0.0371, 0.76], [0.0419, 0.74], [0.0533, 0.7]].forEach(([d, g], i) => {
      const dl = ac.createDelay(0.1), fb = ac.createGain(), out = ac.createGain();
      dl.delayTime.value = d; fb.gain.value = g; out.gain.value = i % 2 ? -1 : 1;
      lp.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(out); out.connect(wet);
    });
    wet.connect(dest);
    return inp;
  }
  function makeWaves() {
    const wave = arr => { const re = new Float32Array(arr.length + 1), im = new Float32Array(arr.length + 1); arr.forEach((v, i) => { im[i + 1] = v; }); return ac.createPeriodicWave(re, im); };
    waveOrg = wave([1, 0.75, 0.42, 0.5, 0.06, 0.26, 0.03, 0.34, 0, 0.08, 0, 0.14, 0, 0, 0, 0.12]);
    waveCla = wave([1, 0.06, 0.62, 0.05, 0.36, 0.06, 0.24, 0.04, 0.13, 0.03, 0.07]);
    waveZur = wave([0.6, 0.8, 1, 0.85, 0.7, 0.55, 0.42, 0.3, 0.24, 0.18, 0.12, 0.1, 0.06]);
  }

  function makeNoise() { const b = ac.createBuffer(1, 44100, 44100), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; }

  function build(ctx) {
    ac = ctx;
    hasPan = typeof ac.createStereoPanner === 'function';
    const comp = ac.createDynamicsCompressor();
    comp.threshold.value = -14; comp.knee.value = 18; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.16;
    master = ac.createGain(); master.gain.value = 0.9;
    master.connect(comp); comp.connect(ac.destination);
    sfxBus = ac.createGain(); sfxBus.gain.value = vol.sfx * 0.9; sfxBus.connect(master);
    musBus = ac.createGain(); musBus.gain.value = vol.mus * 0.5; musBus.connect(master);

    rev = tankReverb(master);

    noise = makeNoise();
    makeWaves();
  }

  /* ---------- yapı taşları ---------- */
  function sink(o, bus) {
    let node = bus || sfxBus;
    if (hasPan && o && o.pan) { const p = ac.createStereoPanner(); p.pan.value = clamp(o.pan, -1, 1); p.connect(node); node = p; }
    return node;
  }
  function amp(t, a, d, v, dest, o) {
    const g = ac.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(Math.max(0.0002, v), t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
    g.connect(dest);
    if (o && o.rev) { const s = ac.createGain(); s.gain.value = o.rev; g.connect(s); s.connect(rev); }
    return g;
  }
  function tone(type, f0, f1, t, a, d, v, o) {
    const os = ac.createOscillator();
    if (typeof type === 'string') os.type = type; else os.setPeriodicWave(type);
    os.frequency.setValueAtTime(Math.max(20, f0), t);
    if (f1 && f1 !== f0) os.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + a + d * (o && o.glide || 1));
    const g = amp(t, a, d, v, (o && o.dest) || sink(o), o);
    os.connect(g); os.start(t); os.stop(t + a + d + 0.03);
    return os;
  }
  function hiss(ftype, f0, f1, q, t, a, d, v, o) {
    const s = ac.createBufferSource(); s.buffer = noise; s.loop = true;
    const f = bq(); f.type = ftype; f.Q.value = q;
    f.frequency.setValueAtTime(f0, t);
    if (f1 && f1 !== f0) f.frequency.exponentialRampToValueAtTime(Math.max(30, f1), t + a + d);
    s.connect(f); f.connect(amp(t, a, d, v, (o && o.dest) || sink(o), o));
    s.start(t, Math.random() * 0.9); s.stop(t + a + d + 0.03);
    return f;
  }

  /* Formantlı ses: insanlar gerçekten "ay!", "oy!", "of!" diye bağırsın */
  const VOW = { a: [760, 1240, 2600], e: [480, 1900, 2600], i: [300, 2250, 3000], ı: [380, 1450, 2500], o: [480, 860, 2500], ö: [420, 1550, 2350], u: [330, 760, 2300], ü: [300, 1720, 2250], y: [290, 2350, 3050] };
  function voice(seq, pitch, dur, v, t, o) {
    o = o || {};
    const src = ac.createOscillator(); src.type = 'sawtooth';
    const g = ac.createGain(), dest = sink(o);
    const f = [0, 1, 2].map(i => { const b = bq(); b.type = 'bandpass'; b.Q.value = [7, 10, 12][i]; const k = ac.createGain(); k.gain.value = [1, 0.62, 0.28][i]; src.connect(b); b.connect(k); k.connect(g); return b; });
    const n = seq.length;
    for (let i = 0; i < n; i++) {
      const w = VOW[seq[i]] || VOW.a, tt = t + dur * (n === 1 ? 0 : i / (n - 1)) * 0.85;
      f.forEach((b, j) => i === 0 ? b.frequency.setValueAtTime(w[j], t) : b.frequency.linearRampToValueAtTime(w[j], tt));
    }
    const c = o.contour || [1, 1.18, 0.82];
    c.forEach((k, i) => { const p = pitch * k, tt = t + dur * i / (c.length - 1); if (i === 0) src.frequency.setValueAtTime(p, t); else src.frequency.linearRampToValueAtTime(p, tt); });
    if (o.vib) { const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = o.vib; lg.gain.value = pitch * 0.045; l.connect(lg); lg.connect(src.frequency); l.start(t); l.stop(t + dur + 0.1); }
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(v * 1.5, t + 0.018);
    g.gain.setValueAtTime(v * 1.5, t + dur * 0.55);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.06);
    g.connect(dest);
    if (o.rev) { const s = ac.createGain(); s.gain.value = o.rev; g.connect(s); s.connect(rev); }
    src.start(t); src.stop(t + dur + 0.08);
  }
  const click = (t, f, v, o) => { tone('square', f, f * 0.6, t, 0.001, 0.028, v * 0.5, o); hiss('highpass', 2600, 2600, 0.7, t, 0.001, 0.018, v * 0.6, o); };

  /* ---------- efektler ---------- */
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const S = {
    at(t, o) { hiss('bandpass', 500, 2600, 1.1, t, 0.03, 0.2, 0.5, o); click(t, 1500, 0.35, o); },
    vole(t, o) {
      const k = Math.pow(2, Math.min(o.lv || 0, 12) / 12);
      tone('triangle', 420 * k, 170 * k, t, 0.001, 0.09, 0.85, o); hiss('bandpass', 1900, 700, 1.2, t, 0.001, 0.06, 0.8, o);
      hiss('bandpass', 700, 3400, 1, t + 0.02, 0.04, 0.22, 0.34, o);
      tone('sine', 880 * k, 880 * k, t, 0.002, 0.22, 0.2, { pan: o.pan, rev: 0.3 });
    },
    tam(t, o) {
      const k = Math.pow(2, Math.min(o.lv || 0, 12) / 12);
      S.vole(t, o);
      [1, 1.5, 2.01, 2.52].forEach((m, i) => tone('sine', 1046 * k * m, 1046 * k * m, t + i * 0.022, 0.002, 0.42 - i * 0.05, 0.17, { rev: 0.5 }));
      tone('sine', 95, 45, t, 0.002, 0.2, 0.7, o); tone('triangle', 300, 120, t, 0.001, 0.12, 0.5, o);
    },
    iska(t, o) { hiss('bandpass', 900, 380, 1.4, t, 0.02, 0.14, 0.32, o); },
    yakala(t, o) { click(t, 1250, 0.6, o); click(t + 0.055, 980, 0.6, o); tone('sine', 210, 130, t, 0.002, 0.08, 0.4, o); },
    banka(t, o) {
      const n = clamp(o.n || 3, 2, 9), sc = [74, 78, 81, 86, 90, 93, 98, 102, 105];
      for (let i = 0; i < n; i++) tone('triangle', hz(sc[i]), hz(sc[i]), t + i * 0.045, 0.002, 0.2, 0.26, { rev: 0.35 });
    },
    isir(t, o) {
      const k = Math.pow(2, clamp(o.n || 0, 0, 14) / 12);
      hiss('bandpass', 2300 * k, 700, 1.6, t, 0.001, 0.055, 1.0, o); hiss('lowpass', 900, 260, 0.8, t, 0.001, 0.085, 0.6, o);
      click(t, 1700 * k, 0.55, o); tone('sine', 190 * k, 80, t, 0.001, 0.1, 0.6, o);
    },
    doydu(t, o) { voice('oı', 105, 0.2, 0.5, t, { contour: [0.9, 1.05, 0.7], vib: 22, rev: 0.15 }); click(t, 700, 0.5, o); },
    zirh(t, o) { [1, 1.47, 2.09].forEach(m => tone('square', 640 * m, 610 * m, t, 0.001, 0.12, 0.12, o)); hiss('highpass', 3000, 3000, 1, t, 0.001, 0.05, 0.5, o); },
    pffrt(t, o) {
      const d = 0.55 + Math.random() * 0.45, s = ac.createBufferSource(), f = bq(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain();
      s.buffer = noise; s.loop = true; f.type = 'bandpass'; f.Q.value = 5; const b = 700 + Math.random() * 700;
      f.frequency.setValueAtTime(b * 1.5, t); f.frequency.exponentialRampToValueAtTime(b * 0.35, t + d);
      l.type = 'sawtooth'; l.frequency.setValueAtTime(46, t); l.frequency.exponentialRampToValueAtTime(13, t + d); lg.gain.value = 0.45; l.connect(lg);
      const am = ac.createGain(); am.gain.value = 0.55; lg.connect(am.gain);
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(1.9, t + 0.03); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      s.connect(f); f.connect(am); am.connect(g); g.connect(sink(o)); s.start(t, Math.random() * 0.8); l.start(t); s.stop(t + d + 0.03); l.stop(t + d + 0.03);
    },
    ay(t, o) { voice(pick(['ay', 'ay', 'oy', 'a', 'uy', 'ay']), (o.hz || 210) * (0.92 + Math.random() * 0.16), 0.2 + Math.random() * 0.1, 0.62, t, { pan: o.pan, rev: 0.12, contour: pick([[1, 1.25, 0.8], [1.3, 1.05, 0.75], [0.9, 1.4, 1.1]]) }); },
    dede(t, o) { voice(pick(['oy', 'ay', 'öf']), 132, 0.26, 0.55, t, { rev: 0.2, contour: [1.2, 1.35, 0.7], vib: 9 }); },
    kendi(t, o) { S.isir(t, o); S.dede(t + 0.05, o); S.dus(t + 0.12, o); },
    dus(t, o) { let k = t; for (let i = 0; i < 6; i++) { click(k, 1500 - i * 130, 0.5 - i * 0.06, o); k += 0.09 * Math.pow(0.8, i); } },
    tik(t, o) { click(t, 1300 + Math.random() * 500, 0.22, o); },
    zipla(t, o) { tone('sine', 190, 460, t, 0.005, 0.14, 0.34, o); hiss('bandpass', 420, 1100, 1.2, t, 0.02, 0.16, 0.2, o); },
    kon(t, o) { tone('sine', 120, 55, t, 0.002, 0.09, 0.4, o); tone('triangle', 280, 150, t, 0.002, 0.06, 0.3, o); hiss('lowpass', 500, 180, 0.7, t, 0.002, 0.07, 0.4, o); },
    hasar(t, o) { tone('sawtooth', 210, 60, t, 0.002, 0.22, 0.45, o); hiss('lowpass', 1400, 220, 0.8, t, 0.002, 0.18, 0.7, o); S.dede(t + 0.03, o); },
    yan(t, o) { hiss('highpass', 1800, 4200, 0.8, t, 0.02, 0.34, 0.42, o); hiss('bandpass', 600, 1700, 2, t, 0.02, 0.22, 0.35, o); },
    kalkan(t, o) { [523, 784, 1046].forEach((f, i) => tone('triangle', f, f * 1.02, t + i * 0.03, 0.004, 0.3, 0.22, { rev: 0.4 })); },
    horoz(t, o) {
      const p = o.hz || 560, q = { pan: o.pan, rev: 0.35 };
      voice('ü', p, 0.13, 0.6, t, Object.assign({ contour: [0.9, 1.05] }, q));
      voice('üü', p * 1.25, 0.16, 0.66, t + 0.17, Object.assign({ contour: [0.95, 1.1, 1] }, q));
      voice('ü', p * 1.1, 0.1, 0.62, t + 0.36, Object.assign({ contour: [1, 1.05] }, q));
      voice('üüü', p * 1.62, 0.72, 0.78, t + 0.49, Object.assign({ contour: [0.9, 1.08, 1.02, 0.62], vib: 17 }, q));
    },
    yay(t, o) { tone('sawtooth', 330, 90, t, 0.001, 0.16, 0.4, o); hiss('bandpass', 2400, 700, 1.4, t, 0.002, 0.12, 0.45, o); },
    kurul(t, o) { for (let i = 0; i < 4; i++) click(t + i * 0.07, 700 + i * 120, 0.22, o); },
    sarimsak(t, o) { hiss('lowpass', 1100, 200, 0.9, t, 0.004, 0.24, 0.65, o); tone('sine', 150, 70, t, 0.002, 0.12, 0.45, o); },
    flas(t, o) { click(t, 2600, 0.8, o); hiss('highpass', 5200, 2400, 0.6, t, 0.002, 0.25, 0.42, o); tone('sine', 3100, 5200, t + 0.03, 0.05, 0.3, 0.07, o); },
    sarj(t, o) { tone('sine', 900, 3800, t, 0.3, 0.42, 0.08, o); },
    peri(t, o) { const sc = [86, 90, 93, 98, 102]; for (let i = 0; i < 6; i++) { const f = hz(pick(sc)); tone('sine', f, f, t + i * 0.055, 0.002, 0.3, 0.13, { pan: o.pan, rev: 0.6 }); } },
    kahkaha(t, o) { for (let i = 0; i < 5; i++) voice('ie', 620 - i * 45, 0.085, 0.3, t + i * 0.115, { rev: 0.4, contour: [1.2, 0.9] }); },
    korna(t, o) { [0, 0.16].forEach(k => { tone('square', 392, 392, t + k, 0.006, 0.1, 0.16, o); tone('square', 494, 494, t + k, 0.006, 0.1, 0.13, o); }); },
    cekic(t, o) { tone('square', 180, 70, t, 0.001, 0.12, 0.4, o); hiss('bandpass', 1500, 500, 1, t, 0.001, 0.1, 0.6, o); },
    tabut(t, o) { tone('sine', 85, 38, t, 0.002, 0.4, 1, { rev: 0.4 }); hiss('lowpass', 700, 120, 0.8, t, 0.002, 0.3, 0.9, { rev: 0.4 }); tone('sawtooth', 95, 160, t + 0.2, 0.05, 0.35, 0.12, { rev: 0.5 }); },
    kapak(t, o) { tone('sawtooth', 210, 120, t, 0.05, 0.34, 0.12, { rev: 0.5 }); click(t + 0.42, 420, 0.8, o); tone('sine', 90, 42, t + 0.42, 0.002, 0.25, 0.9, { rev: 0.4 }); },
    roket(t, o) { hiss('lowpass', 260, 2600, 0.8, t, 0.25, 1.3, 0.9, { rev: 0.3 }); tone('sawtooth', 48, 190, t, 0.2, 1.3, 0.3, { rev: 0.2 }); },
    uyari(t, o) { [0, 0.18, 0.36].forEach(k => tone('triangle', 660, 640, t + k, 0.005, 0.13, 0.28, { rev: 0.2 })); },
    genc(t, o) {
      tone('sawtooth', 110, 880, t, 0.02, 0.6, 0.22, { rev: 0.4 }); hiss('bandpass', 400, 5000, 1, t, 0.3, 0.35, 0.5, { rev: 0.3 });
      [62, 66, 69, 74, 78].forEach((n, i) => tone(waveZur, hz(n), hz(n), t + 0.55 + i * 0.012, 0.005, 0.7, 0.11, { rev: 0.5 }));
      tone('sine', 120, 40, t + 0.55, 0.002, 0.4, 1, {});
    },
    yasli(t, o) { tone('sawtooth', 520, 90, t, 0.02, 0.55, 0.16, { rev: 0.3 }); voice('of', 128, 0.42, 0.42, t + 0.35, { contour: [1.1, 0.95, 0.65], vib: 7 }); },
    sec(t, o) { tone('triangle', 520, 780, t, 0.003, 0.09, 0.3, o); },
    dokun(t, o) { click(t, 900, 0.3, o); },
    al(t, o) { [74, 81, 86].forEach((n, i) => tone('triangle', hz(n), hz(n), t + i * 0.06, 0.003, 0.22, 0.25, { rev: 0.3 })); },
    olmaz(t, o) { tone('square', 196, 180, t, 0.004, 0.1, 0.16, o); tone('square', 165, 150, t + 0.11, 0.004, 0.14, 0.16, o); },
    kart(t, o) { hiss('bandpass', 1300, 2600, 0.9, t, 0.01, 0.09, 0.3, o); },
    kalp(t, o) { [[0, 1], [0.19, 0.7]].forEach(([k, v]) => { tone('sine', 72, 44, t + k, 0.004, 0.14, 0.8 * v, {}); tone('triangle', 230, 130, t + k, 0.004, 0.09, 0.42 * v, {}); }); },
    can(t, o) { [69, 74, 78, 81].forEach((n, i) => tone('sine', hz(n), hz(n), t + i * 0.05, 0.004, 0.3, 0.26, { rev: 0.35 })); },
    kazan(t, o) {
      const m = [[62, 0], [66, 0.11], [69, 0.22], [74, 0.33], [73, 0.5], [74, 0.61], [78, 0.72], [81, 0.95]];
      m.forEach(([n, k]) => { tone(waveOrg, hz(n), hz(n), t + k, 0.01, n === 81 ? 0.9 : 0.24, 0.17, { rev: 0.5 }); tone(waveOrg, hz(n - 12), hz(n - 12), t + k, 0.01, 0.24, 0.1, {}); });
    },
    bitti(t, o) { [[69, 0], [67, 0.2], [66, 0.4], [63, 0.6], [62, 0.85]].forEach(([n, k]) => { tone(waveOrg, hz(n), hz(n), t + k, 0.02, n === 62 ? 1.3 : 0.3, 0.17, { rev: 0.7 }); tone(waveOrg, hz(n - 12), hz(n - 12), t + k, 0.02, n === 62 ? 1.3 : 0.3, 0.13, { rev: 0.5 }); }); },
    toka(t, o) { // Toccata selamı: la-sol-la, sol fa mi re do# re
      [[81, 0, 0.1], [79, 0.09, 0.1], [81, 0.18, 0.75], [79, 1.05, 0.09], [77, 1.14, 0.09], [76, 1.23, 0.09], [74, 1.32, 0.09], [73, 1.41, 0.22], [74, 1.66, 0.8]].forEach(([n, k, d]) => {
        tone(waveOrg, hz(n), hz(n), t + k, 0.008, d + 0.1, 0.17, { rev: 0.7 }); tone(waveOrg, hz(n - 12), hz(n - 12), t + k, 0.008, d + 0.1, 0.15, { rev: 0.7 });
      });
    },
  };
  // aynı sesin üst üste binmesini engelleyen en kısa aralıklar (sn)
  const GAP = { isir: 0.028, pffrt: 0.05, ay: 0.09, tik: 0.05, yan: 0.22, kon: 0.08, peri: 0.12, sarimsak: 0.06, yay: 0.05 };

  function sfx(name, o) {
    if (!ac || ac.state !== 'running' || vol.sfx <= 0 || !S[name]) return;
    const t = ac.currentTime, gap = GAP[name] || 0.02;
    if (last[name] && t - last[name] < gap) return;
    last[name] = t;
    try { S[name](t + 0.001, o || {}); } catch (e) { /* ses hatası oyunu durdurmasın */ }
  }

  /* Süren sesler (güneşte cızırdama, dişçi matkabı, dişin vınlaması): 0..1 düzey */
  function loop(name, level, pitch) {
    if (!ac || ac.state !== 'running') return;
    let l = loops[name];
    if (!l) {
      if (level <= 0.001) return;
      const g = ac.createGain(); g.gain.value = 0; g.connect(sfxBus);
      if (name === 'ates') {
        const s = ac.createBufferSource(); s.buffer = noise; s.loop = true; const f = bq(); f.type = 'highpass'; f.frequency.value = 2400;
        const am = ac.createGain(); am.gain.value = 0.6; const lf = ac.createOscillator(); lf.type = 'square'; lf.frequency.value = 17; const lg = ac.createGain(); lg.gain.value = 0.35; lf.connect(lg); lg.connect(am.gain);
        s.connect(f); f.connect(am); am.connect(g); s.start(); lf.start(); l = { g, k: 0.32, f: null };
      } else if (name === 'matkap') {
        const o = ac.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 420; const o2 = ac.createOscillator(); o2.type = 'square'; o2.frequency.value = 423; const f = bq(); f.type = 'bandpass'; f.frequency.value = 2200; f.Q.value = 1.4;
        o.connect(f); o2.connect(f); f.connect(g); o.start(); o2.start(); l = { g, k: 0.16, f: o.frequency, b: 420 };
      } else { // vin: yörüngedeki dişin vınlaması
        const o = ac.createOscillator(); o.type = 'triangle'; o.frequency.value = 220; const f = bq(); f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = 2;
        const n = ac.createBufferSource(); n.buffer = noise; n.loop = true; const ng = ac.createGain(); ng.gain.value = 0.5; n.connect(ng); ng.connect(f); o.connect(f); f.connect(g); o.start(); n.start(); l = { g, k: 0.3, f: f.frequency, b: 900 };
      }
      loops[name] = l;
    }
    l.g.gain.setTargetAtTime(clamp(level, 0, 1) * l.k, ac.currentTime, 0.04);
    if (l.f && pitch) l.f.setTargetAtTime(l.b * pitch, ac.currentTime, 0.05);
  }

  /* ---------- müzik ----------
     Her ölçü katmanlara ayrılır (darbuka, bas, org vuruşu, ezgi...). Bir katman ilk kez gerektiğinde
     canlı çalınır, bir yandan arka planda pişirilip belleğe alınır; sonraki turlarda sadece kayıt çalar.
     Böylece işlemci yükü telefonda neredeyse sıfıra iner. */
  const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  const midi = s => { let n = NOTE[s[0]], i = 1; if (s[i] === '#') { n++; i++; } else if (s[i] === 'b') { n--; i++; } return n + 12 * (parseInt(s.slice(i), 10) + 1); };
  // "A4:2 Bb4 -:2" -> sekizlik birimle [başlangıç, nota, uzunluk]; '-' es
  function parse(str) {
    const ev = []; let p = 0;
    str.trim().split(/[\s|]+/).forEach(tok => { if (!tok) return; const [n, l] = tok.split(':'); const L = l ? parseFloat(l) : 1; if (n !== '-') ev.push([p, midi(n), L]); p += L; });
    return ev;
  }
  const bars = list => list.map(parse);

  // Hicaz: re mi♭ fa♯ sol la si♭ do
  const MEL = [
    bars(['A4:2 A4 Bb4 A4 G4 F#4 G4 A4', 'Bb4:2 A4 G4 F#4:2 Eb4 D4:2', 'G4:2 G4 A4 G4 F#4 Eb4 F#4 G4', 'F#4:2 Eb4:2 D4:4 -',
      'D5:2 D5 C5 Bb4 C5 A4 Bb4 C5', 'Bb4:2 A4 G4 A4:2 G4 F#4 G4', 'G4 A4 G4 F#4 Eb4:2 F#4 G4 A4', 'F#4 Eb4 D4:2 D4:2 -:3']),
    bars(['D5 D5 Eb5 D5 C5 Bb4 C5:3', 'Bb4 Bb4 C5 Bb4 A4 G4 A4:3', 'G4 A4 Bb4 A4 G4 F#4 G4 F#4 Eb4', 'D4:2 F#4 A4 D5:4 -',
      'F#5:2 Eb5 D5 Eb5 D5 C5 D5 Eb5', 'D5:2 C5 Bb4 C5 Bb4 A4 Bb4 C5', 'Bb4 A4 G4 F#4 G4 A4 F#4 G4 A4', 'F#4 Eb4 D4:2 D5:2 D4:3']),
  ];
  const YOUNG = bars(['D5 D5 Eb5 F#5 G5 F#5 Eb5 D5', 'C5 D5 Eb5 D5 C5 Bb4 A4:2', 'D5 F#5 A5 F#5 G5 F#5 Eb5 F#5', 'D5:2 A4 D5 D5:4', 'A5 A5 Bb5 A5 G5 F#5 G5 A5', 'G5 F#5 Eb5 F#5 G5 F#5 Eb5 D5', 'Eb5 F#5 G5 F#5 Eb5 D5 C5 Eb5', 'D5 A4 D5 F#5 D5:4']);
  const CH = { D: [62, 66, 69], Eb: [63, 67, 70], Gm: [62, 67, 70], Cm: [60, 63, 67] };
  const PRO = [['D', 'D', 'Eb', 'D', 'Gm', 'Gm', 'Eb', 'D'], ['D', 'Gm', 'Eb', 'D', 'D', 'Gm', 'Cm', 'D']];
  const ROOT = { D: 38, Eb: 39, Gm: 43, Cm: 36 };
  const YROOT = [38, 38, 39, 38, 43, 43, 36, 38];
  // ölçü = 18 onaltılık: D düm, T tek, k ka
  const DAR = ['D.k.T.kkD.k.T.T.kk', 'D.kkT.k.D.kkT.TkT.', 'D.T.kkT.D.k.TkkkT.', 'DkkkTkkkDkkkTkTkkk', 'D...k...D...k.k...', 'D.....k.D...k...k.'];

  const dum = (t, v) => { tone('sine', 118, 58, t, 0.002, 0.2, 0.75 * v, { dest: musBus }); tone('triangle', 330, 165, t, 0.001, 0.1, 0.42 * v, { dest: musBus }); hiss('lowpass', 700, 200, 0.8, t, 0.001, 0.05, 0.3 * v, { dest: musBus }); };
  const tek = (t, v, f) => { hiss('bandpass', f || 3300, (f || 3300) * 0.8, 1.6, t, 0.001, 0.045, 0.75 * v, { dest: musBus }); tone('sine', 520, 430, t, 0.001, 0.05, 0.26 * v, { dest: musBus }); };
  const zil = (t, v) => { tone('square', 6300, 6280, t, 0.001, 0.13, 0.05 * v, { dest: musBus, rev: 0.2 }); tone('square', 8850, 8800, t, 0.001, 0.09, 0.035 * v, { dest: musBus }); };
  const sak = (t, v) => { [0, 0.011, 0.024].forEach(k => hiss('bandpass', 1500, 1200, 1.3, t + k, 0.001, 0.05, 0.42 * v, { dest: musBus, rev: 0.25 })); };
  const org = (n, t, d, v, r) => tone(waveOrg, hz(n), hz(n), t, 0.012, d, 0.12 * v, { dest: musBus, rev: r === undefined ? 0.35 : r });
  function bass(n, t, d, v) {
    const o = ac.createOscillator(), f = bq('lowpass', 0, 3); o.type = 'sawtooth'; o.frequency.value = hz(n);
    f.frequency.setValueAtTime(900, t); f.frequency.exponentialRampToValueAtTime(180, t + d);
    o.connect(f); f.connect(amp(t, 0.004, d, 0.5 * v, musBus)); o.start(t); o.stop(t + d + 0.03);
    tone('sine', hz(n), hz(n), t, 0.004, d, 0.36 * v, { dest: musBus }); tone('triangle', hz(n + 12), hz(n + 12), t, 0.004, d * 0.7, 0.2 * v, { dest: musBus }); tone('triangle', hz(n + 24), hz(n + 24), t, 0.004, d * 0.4, 0.09 * v, { dest: musBus });
  }
  function lead(wave, n, t, d, v, from) {
    const o = ac.createOscillator(), f = bq('lowpass', 0, 0.8), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain(), h = hz(n);
    o.setPeriodicWave(wave);
    o.frequency.setValueAtTime(from ? hz(from) : h * 0.955, t); o.frequency.exponentialRampToValueAtTime(h, t + 0.045);
    l.frequency.value = 5.6; lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(h * 0.011, t + Math.min(0.25, d)); l.connect(lg); lg.connect(o.frequency);
    f.frequency.setValueAtTime(1500, t); f.frequency.linearRampToValueAtTime(2900, t + 0.05);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.2 * v, t + 0.022); g.gain.setValueAtTime(0.17 * v, t + Math.max(0.03, d - 0.05)); g.gain.linearRampToValueAtTime(0.0001, t + d + 0.02);
    o.connect(f); f.connect(g); g.connect(musBus); const s = ac.createGain(); s.gain.value = 0.3; g.connect(s); s.connect(rev);
    o.start(t); l.start(t); o.stop(t + d + 0.05); l.stop(t + d + 0.05);
  }
  // Ezgi çalgıları önceki notadan kayarak girer (klarnetin yayması)
  function melody(ev, t, e, play) { let prev = 0, end = -9; ev.forEach(([p, n, l]) => { play(n, t + p * 2 * e, e * 2 * l * 0.93, p - end < 0.6 ? prev : 0); prev = n; end = p + l; }); }

  const TEMPO = { menu: 0.098, harita: 0.088, oyun: 0.079, boss: 0.07, genc: 0.106, dugun: 0.114 };
  const STEPS = { genc: 16, dugun: 16 };

  /* Katman çizerleri: ad -> (t, e, a, b) => bütün ölçüyü t anından itibaren kur */
  const LAYER = {
    dar(t, e, i) { const p = DAR[i], v = i > 3 ? 0.6 : 0.95; for (let k = 0; k < 18; k++) { const c = p[k]; if (c === 'D') dum(t + k * e, v); else if (c === 'T') tek(t + k * e, 0.62 * v); else if (c === 'k') tek(t + k * e, 0.22 * v, 2500); } },
    zil(t, e) { [3, 7, 11, 14, 15, 17].forEach(k => zil(t + k * e, 0.8)); },
    sak(t, e) { sak(t + 4 * e, 0.7); sak(t + 12 * e, 0.7); },
    bas(t, e, ch, odd) { const r = ROOT[ch]; bass(r, t, e * 3.4, 0.8); bass(r, t + 8 * e, e * 3.4, 0.7); bass(r + 7, t + 12 * e, e * 1.6, 0.55); bass(r + (+odd ? 1 : 0), t + 16 * e, e * 1.6, 0.55); },
    vur(t, e, ch) { [2, 6, 10, 14, 16].forEach(k => CH[ch].forEach(n => org(n, t + k * e, e * 1.25, 0.52, 0.2))); },
    kla(t, e, s, b) { melody(MEL[s][b], t, e, (n, tt, d, from) => lead(waveCla, n, tt, d, 0.95, from)); },
    org(t, e, s, b) { melody(MEL[s][b], t, e, (n, tt, d) => org(n + 12, tt, d, 0.85, 0.5)); },
    zur(t, e, s, b) { melody(MEL[s][b], t, e, (n, tt, d, from) => { lead(waveZur, n, tt, d, 0.42, from); org(n - 12, tt, d, 0.8); }); },
    ped(t, e) { [38, 45, 50].forEach(n => org(n, t, e * 30, 0.8, 0.8)); },
    mpad(t, e, ch) { CH[ch].forEach(n => org(n - 12, t, e * 17, 0.55, 0.6)); bass(ROOT[ch], t, e * 8, 0.55); },
    mmel(t, e, s, b) { melody(MEL[s][b], t, e, (n, tt, d) => org(n, tt, d, 1.0, 0.6)); },
    hbas(t, e, ch) { bass(ROOT[ch], t, e * 5, 0.6); bass(ROOT[ch], t + 8 * e, e * 5, 0.6); [4, 12, 14].forEach(k => CH[ch].forEach(n => org(n, t + k * e, e * 1.4, 0.5))); },
    grit(t, e) {
      for (let k = 0; k < 16; k += 4) { tone('sine', 150, 44, t + k * e, 0.002, 0.17, 0.9, { dest: musBus }); tone('triangle', 420, 150, t + k * e, 0.001, 0.08, 0.5, { dest: musBus }); }
      [4, 12].forEach(k => sak(t + k * e, 1.1)); [2, 6, 10, 14].forEach(k => zil(t + k * e, 1.3));
      const p = 'T.kkT.k.T.kkTkTk'; for (let k = 0; k < 16; k++) { if (p[k] === 'T') tek(t + k * e, 0.37); else if (p[k] === 'k') tek(t + k * e, 0.13, 2500); }
    },
    gbas(t, e, r) { for (let k = 0; k < 16; k += 2) bass(+r + (k % 4 === 2 ? 12 : 0), t + k * e, e * 1.7, 0.75); },
    gmel(t, e, b) { melody(YOUNG[b], t, e, (n, tt, d, from) => lead(waveZur, n, tt, d, 0.62, from)); },
  };

  // Bu ölçüde hangi katmanlar çalsın?
  function layersFor(m, bar, lvl) {
    const b = bar % 8, out = [];
    if (m === 'menu') { const s = Math.floor(bar / 8) % 2, ch = PRO[s][b]; out.push('dar:' + (4 + bar % 2), 'mpad:' + ch, 'mmel:' + s + ':' + b); return out; }
    if (m === 'harita') { out.push('dar:' + (4 + bar % 2), 'hbas:' + PRO[1][b]); return out; }
    if (m === 'genc' || m === 'dugun') { out.push('grit', 'gbas:' + YROOT[b], 'gmel:' + b); return out; }
    const boss = m === 'boss', sec = Math.floor(bar / 8) % 4, s = sec % 2, ch = PRO[s][b];
    if (boss) lvl = 4;
    out.push('dar:' + (lvl < 0.5 ? 4 + bar % 2 : b === 7 ? 3 : (bar + sec) % 3));
    if (lvl >= 0.5) out.push('bas:' + ch + ':' + b % 2);
    if (lvl >= 1.6) out.push('vur:' + ch);
    if (lvl >= 2.2) out.push('zil');
    if (lvl >= 3) out.push('sak');
    if (boss) { out.push('zur:' + s + ':' + b); if (b === 0 || b === 4) out.push('ped'); } else if (sec < 2) { if (lvl >= 0.9) out.push('kla:' + s + ':' + b); } else if (lvl >= 1.6) { out.push('org:' + s + ':' + b); if (lvl >= 3) out.push('kla:' + s + ':' + b); }
    return out;
  }

  const TAIL = 0.75, PAN = { kla: 0.18, org: -0.2, zur: 0.12, vur: -0.12, zil: 0.3, gmel: 0.1, mmel: -0.1 };
  const cache = new Map(), queue = [];
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  let baking = false, quick = true, nextBake = 0; // quick: menüdeyiz, acele edilebilir

  function renderLayer(key, m, t) { const [n, a, b] = key.split(':'); LAYER[n](t, TEMPO[m], a, b); }

  // Katmanı arka planda pişir: modül değişkenlerini kısa süreliğine çevrimdışı bağlama çevir
  function withContext(ctx, fn) {
    const keep = [ac, musBus, rev, waveOrg, waveCla, waveZur, hasPan];
    try { ac = ctx; hasPan = false; if (!noise) noise = makeNoise(); const g = ctx.createGain(); g.connect(ctx.destination); musBus = g; rev = tankReverb(g); makeWaves(); fn(); } finally { [ac, musBus, rev, waveOrg, waveCla, waveZur, hasPan] = keep; }
  }
  function bake() {
    if (baking || !queue.length || !OAC || performance.now() < nextBake) return;
    const id = queue.shift(); if (cache.get(id)) { bake(); return; }
    const [m, key] = id.split('|'), n = key.split(':')[0];
    const secs = (STEPS[m] || 18) * TEMPO[m] + TAIL, want = /^(dar|zil|sak|grit)$/.test(n) ? 32000 : 24000;
    baking = true;
    const make = sr => new OAC(1, Math.ceil(secs * sr), sr);
    let ctx; try { ctx = make(want); } catch (e) { try { ctx = make(ac ? ac.sampleRate : 44100); } catch (e2) { baking = false; cache.set(id, false); return; } }
    // Oyun oynanırken araları aç: her katman ana iş parçacığını 10 ms kadar tutar, art arda gelirse takılma olur
    const done = buf => { const gap = quick ? 30 : 320; baking = false; cache.set(id, buf || false); nextBake = performance.now() + gap; setTimeout(bake, gap + 2); };
    try {
      withContext(ctx, () => renderLayer(key, m, 0.004));
      ctx.oncomplete = e => done(e.renderedBuffer);
      const pr = ctx.startRendering(); if (pr && pr.catch) pr.catch(() => done(null));
    } catch (e) { done(null); }
  }
  function want(id, now) { if (!cache.has(id)) { cache.set(id, null); queue.push(id); } if (now) { const i = queue.indexOf(id); if (i > 0) { queue.splice(i, 1); queue.unshift(id); } } }
  // Bir kip başlamadan bütün katmanlarını sıraya al
  function prebake(m) {
    const n = m === 'oyun' || m === 'boss' ? 32 : m === 'menu' ? 16 : 8;
    for (let b = 0; b < n; b++) layersFor(m, b, 4).forEach(k => want(m + '|' + k));
    if (m === 'oyun') { want('oyun|dar:4'); want('oyun|dar:5'); }
    bake();
  }

  const M = { mode: null, next: null, hard: false, inten: 1, want: 1, bar: 0, t: 0, timer: 0, bus: null };

  function playBar(t) {
    const m = M.mode, id = m + '|';
    // Her ölçünün kendi kazancı var: ani geçişte (Delikanlı!) yumuşakça kısılabilsin
    const g = ac.createGain(); g.connect(musBus); M.bus = g;
    for (const key of layersFor(m, M.bar, M.inten)) {
      const buf = cache.get(id + key);
      if (buf) {
        const s = ac.createBufferSource(); s.buffer = buf; let d = g; const pan = PAN[key.split(':')[0]];
        if (hasPan && pan) { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(g); d = p; }
        s.connect(d); s.start(Math.max(0, t - 0.004));
      } else {
        // hazır değilse: menüde canlı çal, oyunda bu ölçüyü es geç (canlı çalmak takılma yapar)
        if (quick || buf === false || !OAC) { const keep = musBus; musBus = g; try { renderLayer(key, m, t); } catch (e) { /* yut */ } musBus = keep; }
        want(id + key, true);
      }
    }
  }

  function tick() {
    if (!ac || ac.state !== 'running') return;
    const now = ac.currentTime;
    if (M.t < now - 0.3) M.t = now + 0.06; // arka plandan dönünce geçmişi çalmaya kalkma
    if (M.hard && M.next !== null) {
      if (M.bus) { M.bus.gain.setTargetAtTime(0, now, 0.05); M.bus = null; }
      M.mode = M.next === 'sus' ? null : M.next; M.next = null; M.hard = false; M.bar = 0; M.t = now + 0.08;
    }
    let guard = 0;
    while (M.t < now + 0.2 && guard++ < 3) {
      if (M.next !== null) { M.mode = M.next === 'sus' ? null : M.next; M.next = null; M.bar = 0; }
      if (!M.mode) { M.t = now + 0.2; break; }
      M.inten += clamp(M.want - M.inten, -1, 1);
      if (vol.mus > 0) playBar(M.t);
      M.t += TEMPO[M.mode] * (STEPS[M.mode] || 18); M.bar++;
    }
    bake();
  }

  const A = DD.Audio = {
    get ctx() { return ac; },
    unlock() {
      try {
        if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; build(new C({ latencyHint: 'interactive' })); }
        if (ac.state !== 'running') { const p = ac.resume(); if (p && p.catch) p.catch(() => {}); }
        if (!M.timer) M.timer = setInterval(tick, 45);
      } catch (e) { ac = null; }
    },
    sfx, loop, prebake,
    hurry(on) { quick = on; if (on) { nextBake = 0; bake(); } },
    busy: () => baking || queue.length > 0,
    stopLoops() { if (ac) Object.keys(loops).forEach(k => loops[k].g.gain.setTargetAtTime(0, ac.currentTime, 0.03)); },
    // mode: menu | harita | oyun | boss | genc | sus;  hard: ölçü sonunu bekleme
    music(mode, hard) { if (M.next === mode || (M.mode === mode && M.next === null)) return; if (M.mode === mode) { M.next = null; return; } M.next = mode; M.hard = !!hard; },
    intensity(x) { M.want = clamp(x, 0, 4); },
    volume(kind, v) {
      vol[kind] = v; if (!ac) return;
      (kind === 'sfx' ? sfxBus : musBus).gain.setTargetAtTime(kind === 'sfx' ? v * 0.9 : v * 0.5, ac.currentTime, 0.03);
    },
    duck(k, sec) { if (!ac) return; const g = musBus.gain, t = ac.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(vol.mus * 0.5 * k, t, 0.03); g.setTargetAtTime(vol.mus * 0.5, t + sec, 0.18); },
    suspend() { if (ac && ac.state === 'running') { const p = ac.suspend(); if (p && p.catch) p.catch(() => {}); } },
    resume() { if (ac && ac.state !== 'running') { const p = ac.resume(); if (p && p.catch) p.catch(() => {}); } },
    names: Object.keys(S),
    // Sadece testler için
    _test: { build, S, withContext, renderLayer, layersFor, TEMPO, STEPS, cache, queue, M },
  };
})(window.DD = window.DD || {});
