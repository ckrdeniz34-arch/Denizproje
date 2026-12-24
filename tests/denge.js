/* Denge ölçümü: farklı ustalıktaki botlara tam oyun oynatır.
   Kullanım: node tests/denge.js [oyun sayısı] [en çok gece] [takım] */
require('../js/util.js'); require('../js/data.js'); require('../js/sim.js'); require('../js/bot.js');
const { RNG, hash } = DD.U, D = DD.Data, N = +process.argv[2] || 40, MAXG = +process.argv[3] || 16, TAKIM = process.argv[4] || 'dis';
const min = { koy: 1, bostan: 2, sahil: 2, sehir: 3, safari: 3, kutup: 3, klinik: 5, lunapark: 5 };
function route(g, r, last) { if (g === 1) return { key: 'koy', ek: [] }; if (g % 4 === 0) return { key: ['b_helsing', 'b_basdisci', 'b_peri'][(g / 4 - 1) % 3], ek: [] }; const p = D.SECILEBILIR.filter(k => min[k] <= g && k !== last), ek = Object.keys(D.EK).filter(k => !(k === 'cift' && g < 5) && !(k === 'av' && g < 3)); return { key: r.pick(p), ek: r() < 0.72 ? [r.pick(ek)] : [] }; }
function card(run, r) { const pool = Object.keys(D.KART).filter(k => (run.kart[k] || 0) < D.KART[k].en); if (!pool.length) return; const id = r.weighted(pool.map(k => [k, [0, 6, 3.4, 1.2][D.KART[k].n]])); run.kart[id] = (run.kart[id] || 0) + 1; if (id === 'tansiyon') { run.maxHp++; run.hp++; } }
const pct = (a, p) => a.slice().sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))], avg = a => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length);
for (const usta of [0.1, 0.4, 0.7, 0.95]) {
  const nights = [], score = [], death = {}, tt = {}, per = {}, series = [], coffin = [], bossT = {}, kend = [], hpLoss = {};
  for (let g = 0; g < N; g++) {
    const seed = g * 977 + 13, r = RNG(seed), run = DD.Sim.newRun({ seed, takim: TAKIM }); let last = null, total = 0, heal = 80;
    for (;;) {
      const s = route(run.gece, r, last); last = s.key; const w = DD.Sim.create({ key: s.key, ek: s.ek, run, seed: hash(seed + ':' + run.gece) }), bot = DD.Bot(usta, seed + run.gece), dt = 1 / 120; const hp0 = run.hp; let coffinAt = 0;
      while (w.phase !== 'bitti' && w.phase !== 'oldu' && w.t < 240) { w.step(dt, bot(w, dt)); if (w.phase === 'tabut' && !coffinAt) coffinAt = w.t; for (const e of w.ev) if (e.e === 'hasar') hpLoss[e.cause] = (hpLoss[e.cause] || 0) + 1; w.ev.length = 0; }
      total += w.t; const b = 'g' + String(run.gece).padStart(2, '0'); (tt[b] = tt[b] || []).push(w.t); if (coffinAt) coffin.push(w.t - coffinAt); if (w.G.boss) (bossT[w.G.boss] = bossT[w.G.boss] || []).push([w.t, w.phase === 'bitti' ? 1 : 0]);
      if (w.phase !== 'bitti') { death[w.cause || 'sure'] = (death[w.cause || 'sure'] || 0) + 1; break; }
      if (w.G.boss && run.hp < run.maxHp) run.hp++; if (run.kart.tirnak) run.kan += Math.min(40 * run.kart.tirnak, Math.round(run.kan * 0.2 * run.kart.tirnak)); run.gece++; if (run.gece > MAXG) break; card(run, r); while (run.kan >= heal && run.hp < run.maxHp) { run.kan -= heal; run.hp++; heal += 50; }
    }
    nights.push(run.gece); score.push(run.skor); series.push(run.ist.seri); kend.push(run.ist.kendi); (per.sure = per.sure || []).push(total);
  }
  console.log(`\nUSTALIK ${usta}  gece ort ${avg(nights).toFixed(1)} (10%:${pct(nights, .1)} ortanca:${pct(nights, .5)} 90%:${pct(nights, .9)})  skor ${avg(score).toFixed(0)}  seri ${avg(series).toFixed(1)}  oyun ${(avg(per.sure) / 60).toFixed(1)} dk  kendi ensesi ${avg(kend).toFixed(1)}  tabuta ${avg(coffin).toFixed(1)}sn`);
  console.log('  süre/gece ', Object.keys(tt).sort().slice(0, 13).map(k => k + ':' + avg(tt[k]).toFixed(0)).join(' '));
  console.log('  ölüm ', JSON.stringify(death), ' can kaybı ', JSON.stringify(hpLoss)); console.log('  boss ', Object.keys(bossT).map(k => `${k}: ${avg(bossT[k].map(x => x[0])).toFixed(0)}sn %${(avg(bossT[k].map(x => x[1])) * 100).toFixed(0)}`).join('  '));
}
