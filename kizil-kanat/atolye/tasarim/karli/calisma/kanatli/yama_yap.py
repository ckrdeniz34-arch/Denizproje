# yamaları tek yerden üretir: yama metni (karli/yama_<dosya>_kanatli.md) ve üst klasördeki yamalı kopya
import os
P='/home/user/Denizproje/kizil-kanat/'; C='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/'; U=C+'kanatli/ust/'
Y={
'js/31-dusman.js':('Kanatlılar (js/39-kanatli.js) düşman listesine girer: görev motoru gruplarını sayar, işaretler, uyandırır. js/39 yoksa hiçbir şey değişmez.',[
 ("uçanların listesi (js/39-kanatli.js bu diziyi kendi listesi yapar)","kayiklar: [], yapilar: [], baris: false,","kayiklar: [], ucanlar: [], yapilar: [], baris: false,"),
 ("gruplar uçanları da sayar; mangalar sonda kalır (en yakın aranırken en son bakılır)","const LISTE = [D.yapilar, D.makineler, D.kayiklar, D.mangalar],","const LISTE = [D.yapilar, D.makineler, D.kayiklar, D.ucanlar, D.mangalar],"),
 ("sağ kalan","D.sag = grup => { let n = 0; for (let j = 0; j < 4; j++) {","D.sag = grup => { let n = 0; for (let j = 0; j < 5; j++) {"),
 ("toplam: düşen kanatlı listeden çıkar, toplamı modülün kendisi bilir","D.toplam = grup => { let n = 0; for (let j = 0; j < 4; j++) { const L = LISTE[j];","D.toplam = grup => { let n = KK.Kanatli ? KK.Kanatli.toplam(grup) : 0; for (let j = 0; j < 5; j++) { if (j === 3) continue; const L = LISTE[j];"),
 ("en yakın","for (let j = 0; j < 4; j++) { const L = LISTE[j]; if (j === 3 && en) break;","for (let j = 0; j < 5; j++) { const L = LISTE[j]; if (j === 4 && en) break;"),
 ("uyandırma ve uyutma sürünün kendisine de gider","D.uyandir = grup => D.gez(grup, h => { h.uyanik = true; h.uyku = false; }); D.uyut = grup => D.gez(grup, h => { h.uyku = true; });","D.uyandir = grup => { D.gez(grup, h => { h.uyanik = true; h.uyku = false; }); if (KK.Kanatli) KK.Kanatli.uyandir(grup); }; D.uyut = grup => { D.gez(grup, h => { h.uyku = true; }); if (KK.Kanatli) KK.Kanatli.uyut(grup); };"),
 ("geçilmiş aşama: sessizce kaldırılır","const oldur = h => { if (h.birim) {","const oldur = h => { if (h.tur === 'kanatli') h.oldur(); else if (h.birim) {"),
 ("aynı: gez sırasında liste kısalabilir, uçanlar modülün kendi işleviyle silinir","D.grupOldur = grup => D.gez(grup, h => { if (h.canli()) oldur(h); });","D.grupOldur = grup => { if (KK.Kanatli) KK.Kanatli.grupOldur(grup); D.gez(grup, h => { if (h.canli()) oldur(h); }); };"),
 ("yerleşim listesi: kanatlilar [{ grup, n, x, z, y?, yon?, tunek, uyku }]","for (const v of l.esyalar || []) S.esyaKoy(v.tur, v.x, v.y === undefined ? yer(v.x, v.z) : v.y, v.z, v); return kim;","for (const v of l.esyalar || []) S.esyaKoy(v.tur, v.x, v.y === undefined ? yer(v.x, v.z) : v.y, v.z, v); if (l.kanatlilar && KK.Kanatli) KK.Kanatli.kur(l.kanatlilar); return kim;"),
 ("temizlik","D.temizle = () => { for (const b of BR) if (b.var) birak(b);","D.temizle = () => { if (KK.Kanatli) KK.Kanatli.temizle(); for (const b of BR) if (b.var) birak(b);")]),
'js/30-savas.js':('Kanatlıya üç hak: ateş topu ona daha çevik döner (cömert öne nişan), pençe havada yanından geçeni kapar, elde tutulan fırlatılınca kendi yolunu izler.',[
 ("top kanatlıya 1,5 yerine 3 rad/sn döner","const f = Math.min(1, A.top.don * w / aci);","const f = Math.min(1, A.top.don * (h.tur === 'kanatli' ? 2 : 1) * w / aci);"),
 ("pençe: kanatlı kendi hızıyla değil ejderhaya göre hızıyla ölçülür","const penceAra = () => {\n    const R = A.pence.r, hz = uz3(O.v.x, O.v.y, O.v.z); let en = null, es = R * R;","const penceAra = () => {\n    const R = A.pence.r, hz = uz3(O.v.x, O.v.y, O.v.z); let en = null, es = R * R; if (KK.Kanatli && hz < 60) { const k = KK.Kanatli.tutulur(PN.x, PN.y, PN.z, R * 1.15, O.v); if (k) return k; }")]),
'js/33-gorev.js':('Kanatlının modeli ve dokuları onu isteyen haritayla iner. Bölüm verisine `kanatli: true` yazılır.',[
 ("yükleme listesine satır","[() => KK.Efekt.yukle(), 6, 'efekt'],","[() => KK.Efekt.yukle(), 6, 'efekt'], [() => KK.Kanatli && (b.kanatli ? KK.Kanatli.yukle() : KK.Kanatli.bosalt()), 5, 'kanatlı'],")]),
'js/05-yukle.js':('Kanatlının dokuları düşük düzeylerde küçük iner (Y 1024, O 1024, D 512).',[
 ("KUCUK'e satır","[/^arazi_.*_iz$/, 512, 512, 1024],","[/^arazi_.*_iz$/, 512, 512, 1024], [/^kanatli_/, 512, 1024, 1024],")]),
}
for f,(neden,L) in Y.items():
    k=os.path.realpath(U+f) if os.path.islink(U+f) else P+f; s=open(k,encoding='utf8').read(); m='# %s: kanatlılar\nNeden: %s\n'%(f,neden)
    for i,(ad,a,b) in enumerate(L):
        assert s.count(a)==1,(f,i,s.count(a),a[:90]); s=s.replace(a,b); m+='\n## %d. %s\nESKİ:\n```\n%s\n```\nYENİ:\n```\n%s\n```\n'%(i+1,ad,a,b)
    if os.path.islink(U+f): os.unlink(U+f)
    os.makedirs(os.path.dirname(U+f),exist_ok=True); open(U+f,'w',encoding='utf8').write(s); open(C+'yama_'+f.split('/')[1].replace('.js','_kanatli.md'),'w',encoding='utf8').write(m)
for ad in ('index','dene'):
    open(C+'yama_%s_kanatli.md'%ad,'w').write('# %s.html: kanatlıların betiği (31-dusman.js ve 30-savas.js\'ten sonra gelmeli)\nESKİ:\n```\n<script src="js/40-ses.js"></script>\n```\nYENİ:\n```\n<script src="js/39-kanatli.js"></script>\n<script src="js/40-ses.js"></script>\n```\n'%ad)
open(C+'yama_yayinla_kanatli.md','w').write("# atolye/yayinla.py: kanatlının dosyaları yalnız karli haritasının paketine girsin\nHARITA sözlüğündeki 'karli' listesine şu desen eklenir: 'kanatli*'\n")
print('tamam')
