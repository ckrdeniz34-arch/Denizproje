/* Gök: gerçek gökyüzü fotoğrafından gelen kubbe, güneş yuvarlağı, ışık değerleri ve havanın (sisin) ayarı.
   await KK.Gok.yukle('altin', { sis: [yoğunluk, 1/yükseklik, taban, sınır], sis2: [güneş saçılması, yön, ufuk payı, 0], poz: 1 }) */
(function (KK) {
  'use strict';
  const T = THREE, G = KK.Gok = { ad: null }, U = KK.U, u = v => ({ value: v });
  G.kur = () => {
    const yap = tanim => KK.C.malzeme({ tanim, vs: 'in vec3 position; out vec3 vD; uniform mat4 uTers; void main(){ gl_Position = vec4(position.xy, 1., 1.); vec4 a = uTers * vec4(position.xy, 1., 1.); vD = a.xyz / a.w; }',
      fs: `in vec3 vD; uniform sampler2D uGok, uGokK; uniform vec4 uGokA; void main(){ vec3 d = normalize(vD); float el = asin(clamp(d.y, -1., 1.)) * 57.29578, a = atan(d.x, -d.z) / TAU + .5; vec2 uv = vec2(a, clamp((90. - el) / (90. - uGokA.x), .001, .999)); vec2 q = vec2(fract(a + .5) - .5, 0.); vec2 gx = vec2(dFdx(q.x), dFdx(uv.y)), gy = vec2(dFdy(q.x), dFdy(uv.y)); gx.x = abs(gx.x) > .5 ? 0. : gx.x; gy.x = abs(gy.x) > .5 ? 0. : gy.x;
        vec3 c = textureGrad(uGok, uv, gx, gy).rgb * exp2(textureLod(uGokK, uv, 0.).r * uGokA.y); float mu = dot(d, uGunYon), ac = acos(min(mu, 1.)) * 57.29578; float disk = smoothstep(.52, .40, ac) * 90.;
#ifdef AYNA
        disk = 0.;
#endif
        c += uGunRenk * (disk + exp(-ac * 1.1) * 1.1 + exp(-ac * .16) * .05) * uGokA.z; oRenk = cik(mix(sis(c, uGoz + d * 9000.), c, smoothstep(-1.5, 5., el))); }`,
      u: { uGok: u(null), uGokK: u(null), uGokA: u(new T.Vector4(-4, 6, 1, 0)), uTers: U.uTers }, ayar: { depthWrite: false, depthFunc: T.LessEqualDepth } }); G.m = yap(''); G.mA = yap('#define AYNA'); for (const a of ['uGok', 'uGokK', 'uGokA']) G.mA.uniforms[a] = G.m.uniforms[a];
    G.mesh = new T.Mesh(KK.C.ucgen, G.m); G.mesh.frustumCulled = false; G.mesh.renderOrder = 50; KK.C.sahne.ana.add(G.mesh); G.meshA = new T.Mesh(KK.C.ucgen, G.mA); G.meshA.frustumCulled = false; G.meshA.renderOrder = 50; KK.C.sahne.yansima.add(G.meshA); };
  G.yukle = async (ad, o) => {
    o = o || {}; if (!G.m) G.kur(); const [d, a, k] = await Promise.all([KK.Y.kkv('gok_' + ad), KK.Y.doku('gok_' + ad, { srgb: true, yatay: true, mip: true }), KK.Y.doku('gok_' + ad + '_k', { yatay: true, mip: false })]), b = d.bilgi; const n = G.m.uniforms; if (n.uGok.value) { n.uGok.value.dispose(); n.uGokK.value.dispose(); } n.uGok.value = a; n.uGokK.value = k; n.uGokA.value.set(b.e0, b.kazanc, o.gunes === undefined ? 1 : o.gunes, 0);
    U.uGunYon.value.fromArray(b.gunYon).normalize(); U.uGunRenk.value.fromArray(b.gunRenk); b.sh.forEach((v, i) => U.uSH.value[i].fromArray(v));
    const mip = []; let p = 0; for (let i = 0; i < 9; i++) { const w = Math.max(256 >> i, 1), h = Math.max(128 >> i, 1); mip.push({ data: d.yans.slice(p, p + w * h * 4), width: w, height: h }); p += w * h * 4; } const t = new T.DataTexture(mip[0].data, 256, 128, T.RGBAFormat, T.HalfFloatType); t.mipmaps = mip; t.generateMipmaps = false; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.wrapS = T.RepeatWrapping; t.needsUpdate = true; if (G.kure) G.kure.dispose(); G.kure = t; U.uYansK.value = t;
    if (o.sis) U.uSis.value.fromArray(o.sis); if (o.sis2) U.uSis2.value.fromArray(o.sis2); if (o.poz) KK.C.mSon.uniforms.uR.value.y = 1.05 * o.poz; G.ad = ad; KK.yay('gok', ad); };
})(window.KK);
