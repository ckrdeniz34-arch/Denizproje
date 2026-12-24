/* Kamera: üçüncü şahıs takip. Kipler (keşif, koşu, dövüş, uçuş...) dikey ve yatay ekran için ayrı ölçülüdür; aralarında yumuşakça geçer.
   Kendiliğinden arkaya döner, dövüşte hedefe hizalanır, duvara ve dağa girmez, sarsılır, sahneler için devralınabilir. */
(function (KD) {
  'use strict';
  const M = KD.M, T = THREE, D2 = Math.PI / 180, K = KD.Kam = { yaw: 0, pit: 0, kip: 'kesif', sars: 0, hedef: null };
  // uzaklık, bakış yüksekliği, aşağı eğim, dikey görüş açısı, resmi aşağı kaydırma: [dikey ekran], [yatay ekran]
  K.KIP = { kesif: [[6.8, 1.55, 11, 66, .06], [5.8, 1.6, 9, 50, .03]], kosu: [[7.6, 1.5, 9, 72, .07], [6.2, 1.5, 8, 56, .04]], dortnal: [[8.8, 1.3, 9, 76, .07], [7, 1.3, 8, 60, .04]], suzul: [[8.5, 1.4, 16, 76, .03], [6.5, 1.4, 12, 56, .02]], yarasa: [[10, 1, 14, 80, .03], [7.5, 1, 10, 62, .02]], dovus: [[9.2, 1.2, 27, 68, .05], [7.2, 1.2, 20, 50, .02]], kalabalik: [[11.2, 1.1, 32, 70, .04], [8.6, 1.1, 24, 52, .03]], lider: [[11.5, 1.6, 20, 70, .10], [9, 1.6, 14, 52, .08]], bitiris: [[3.7, 1.15, 5, 52, 0], [3.4, 1.15, 4, 42, 0]], manzara: [[14, 2, -4, 62, .16], [11, 2, -3, 46, .14]] };
  const s = { D: 7, P: 1.5, e: 12, V: 66, s: .05 }, L = new T.Vector3(), po = new T.Vector3(), bk = [0, 0]; let ilk = true, elle = -9, geri = 0, dusX = 0, dusZ = 0, uz = 1, vt = 0, vv = 0, top = 0, t = 0, ust = 0; K.bakis = L; K.fovEk = 0; K.donEk = 0; K.uzEk = 0;
  K.kip_ = (ad, sure) => { K.kip = ad; K.gec = sure || 0.45; };
  K.vur = (cm, yon) => { K.sars = Math.min(0.28, K.sars + cm / 100 * (K.sarsma === undefined ? 1 : K.sarsma)); };
  K.tekme = (derece, sn) => { vt = derece; vv = sn; };
  K.cevir = yaw => { K.cev = yaw; }; // kısa sürede bu yöne dön
  K.sifirla = yaw => { ilk = true; K.yaw = yaw; K.pit = 0; elle = -9; };
  // sahne: f(kam, bakış, dt, geçen) her karede kamerayı kurar; true dönerse biter
  K.sahne = null; K.sahneBasla = f => { K.sahne = f; K.st = 0; };
  // h: {x,y,z, hiz (m/sn), yonK (koşu yönü, dünya açısı ya da null), dususte, taban}, dovus: {x,z, m, yan} hedefler
  K.guncelle = (dt, h, dv) => {
    t += dt; const c = KD.C.kam, W = KD.C.w, Hh = KD.C.h, or = W / Hh, G = KD.Girdi; const yat = M.smooth(0.7, 1.6, or); if (K.sahne) { K.st += dt; const bit = K.sahne(c, L, dt, K.st); if (bit) { K.sahne = null; ilk = true; } else { c.updateMatrixWorld(); return; } }
    if (K.kip === 'kesif' && h.manzara) K.kip = 'manzara'; const A = K.KIP[K.kip], kk = ilk ? 1 : 1 - Math.exp(-dt / (K.gec || 0.45) * 3), al = (q, i) => { const v = A[0][i] + (A[1][i] - A[0][i]) * yat; s[q] += (v - s[q]) * kk; }; al('D', 0); al('P', 1); al('e', 2); al('V', 3); al('s', 4);
    G.bakma(bk); if (K.cev !== undefined && K.cev !== null) { const f = M.angDiff(K.yaw, K.cev); K.yaw += f * Math.min(1, dt * 9); K.pit = M.damp(K.pit, 0, 9, dt); if (Math.abs(f) < .03) K.cev = null; } if (bk[0] || bk[1]) { K.cev = null; K.yaw -= bk[0]; K.pit = M.clamp(K.pit + bk[1], -40 * D2, 45 * D2); elle = t; geri = 0; } const boş = M.clamp((t - elle - 1.2) / 0.5, 0, 1);
    // koşarken arkaya dönme
    if (h.yonK !== null && h.yonK !== undefined && h.hiz > 1.2 && boş > 0) { const f = M.angDiff(K.yaw, h.yonK + Math.PI), ab = Math.abs(f) / D2; const hz = (h.donus || 45) * (yat > .5 ? 1 : 1.15) * D2; if (ab > 8) K.yaw += Math.sin(M.clamp(f, -Math.PI / 2, Math.PI / 2)) * hz * boş * dt; if (ab > 150) { geri += dt; if (geri > 1) K.yaw += Math.sign(f) * 120 * D2 * dt; } else geri = 0; if (Math.abs(K.pit) > 0.01) K.pit = M.damp(K.pit, 0, 0.7 * boş, dt); }
    // dövüşte: hedefi görüntüde tut
    let ox = 0, oz = 0, ek = 0; if (dv) { const dx = dv.x - h.x, dz = dv.z - h.z, m = Math.hypot(dx, dz); if (m > 0.6) { const a = Math.atan2(-dx, -dz) + (yat > .5 ? 25 * D2 * (dv.yan || 1) : 0), f = M.angDiff(K.yaw, a), es = (yat > .5 ? 30 : 18) * D2; if (Math.abs(f) > es && boş > 0) K.yaw += M.clamp((f - Math.sign(f) * es) * 3, -110 * D2, 110 * D2) * boş * dt; const g = Math.min(m, 7) * 0.31; ox = dx / m * g; oz = dz / m * g; } ek = dv.ek || 0; }
    dusX = M.damp(dusX, ox, 5, dt); dusZ = M.damp(dusZ, oz, 5, dt); top = M.damp(top, ek + K.uzEk, 3, dt);
    const iy = h.y + s.P; if (ilk) { L.set(h.x, iy, h.z); ust = iy; } const kx = 1 - Math.exp(-dt / 0.10 * 1.6), on = Math.min(1.5, h.hiz * 0.12), yx = h.yonK == null ? 0 : Math.sin(h.yonK) * on, yz = h.yonK == null ? 0 : Math.cos(h.yonK) * on; L.x += (h.x + dusX + yx - L.x) * kx; L.z += (h.z + dusZ + yz - L.z) * kx; { const f = iy - ust; if (h.havada && Math.abs(f) < 0.5) { } else ust += (f - (h.havada ? Math.sign(f) * 0.5 : 0)) * (ilk ? 1 : 1 - Math.exp(-dt / 0.16)); L.y = ust; }
    const p = M.clamp(s.e * D2 + K.pit, -14 * D2, 58 * D2), yw = K.yaw + K.donEk, cp = Math.cos(p), fx = -Math.sin(yw) * cp, fy = -Math.sin(p), fz = -Math.cos(yw) * cp, D = s.D + top; po.set(L.x - fx * D, L.y - fy * D, L.z - fz * D); const o = KD.Carp.isin(L.x, L.y, L.z, po.x, po.y, po.z, 0.25), hd = Math.max(1.8 / D, o); uz = ilk ? hd : hd < uz ? M.damp(uz, hd, 40, dt) : Math.min(hd, uz + 3 / D * dt); K.yakin = uz * D;
    c.position.set(L.x - fx * D * uz, L.y - fy * D * uz, L.z - fz * D * uz); const yz2 = KD.Arazi.y(c.position.x, c.position.z) + 0.6; if (c.position.y < yz2) c.position.y = yz2; const su = KD.Su && KD.Su.SU ? KD.Su.kot(c.position.x, c.position.z) : -99; if (c.position.y < su + 0.4) c.position.y = su + 0.4;
    K.sars = Math.max(0, K.sars - dt * (0.12 + K.sars * 5)); const sx = (Math.sin(t * 61) + Math.sin(t * 97 + 1)) * K.sars * 0.5, sy = (Math.sin(t * 71 + 2) + Math.sin(t * 113)) * K.sars * 0.5; if (vv > 0) { vv -= dt; K.fovEk = M.damp(K.fovEk, vt, 22, dt); } else K.fovEk = M.damp(K.fovEk, 0, 7, dt);
    c.rotation.set(-p + sy * 0.05, yw + sx * 0.05, (K.yuv || 0), 'YXZ'); c.position.x += Math.cos(yw) * sx; c.position.y += sy; c.position.z -= Math.sin(yw) * sx; c.fov = s.V + K.fovEk; c.aspect = or; c.setViewOffset(W, Hh, 0, -s.s * Hh, W, Hh); c.updateMatrixWorld(); ilk = false; K.p = p;
  };
  // çubuk yönünü dünya yönüne çevir: ekranda yukarı = kameranın baktığı yer. Döner: açı (yon) ya da null
  K.yonu = (x, y) => { if (!x && !y) return null; const a = K.yaw, fx = -Math.sin(a), fz = -Math.cos(a), rx = Math.cos(a), rz = -Math.sin(a); return Math.atan2(fx * y + rx * x, fz * y + rz * x); };
  const iz = new T.Vector3(); K.ekranda = (x, y, z, o) => { iz.set(x, y, z).applyMatrix4(KD.C.kam.matrixWorldInverse); const d = -iz.z; iz.applyMatrix4(KD.C.kam.projectionMatrix); o[0] = (iz.x * .5 + .5) * KD.C.w; o[1] = (.5 - iz.y * .5) * KD.C.h; o[2] = d; return d > 0 && Math.abs(iz.x) < 0.92 && Math.abs(iz.y) < 0.95; };
})(window.KD);
