# js/30-savas.js: kanatlılar
Neden: Kanatlıya üç hak: ateş topu ona daha çevik döner (cömert öne nişan), pençe havada yanından geçeni kapar, elde tutulan fırlatılınca kendi yolunu izler.

## 1. top kanatlıya 1,5 yerine 3 rad/sn döner
ESKİ:
```
const f = Math.min(1, A.top.don * w / aci);
```
YENİ:
```
const f = Math.min(1, A.top.don * (h.tur === 'kanatli' ? 2 : 1) * w / aci);
```

## 2. pençe: kanatlı kendi hızıyla değil ejderhaya göre hızıyla ölçülür
ESKİ:
```
const penceAra = () => {
    const R = A.pence.r, hz = uz3(O.v.x, O.v.y, O.v.z); let en = null, es = R * R;
```
YENİ:
```
const penceAra = () => {
    const R = A.pence.r, hz = uz3(O.v.x, O.v.y, O.v.z); let en = null, es = R * R; if (KK.Kanatli && hz < 60) { const k = KK.Kanatli.tutulur(PN.x, PN.y, PN.z, R * 1.15, O.v); if (k) return k; }
```
