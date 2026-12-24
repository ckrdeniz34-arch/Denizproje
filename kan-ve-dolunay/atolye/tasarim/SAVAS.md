# SAVAŞ: open world, region war, progression, pacing

**The promise in one sentence:** you wake up with one piece of land left, turn a whole valley into your own colour stone by stone in three-minute fights, lose the one who fought beside you, and knock on the enemy's door with the valley behind you.

**Reading keys**
- `s` = how many of the 9 regions the player holds when something starts (0-8). Everything that changes, changes with `s`, never with the place. So any order of conquest works and is fair.
- Fighting, control, units, health, powers, defeat and the first five minutes belong to `HIS.md`. This file uses its words and numbers: `S` small, `F` fighter, `R` ranged, `H` heavy; pack = Orman Kurdu, Pençeli, Mızrakçı, Kayasırt; castle = Solgun, Kale Muhafızı, Kan Cadısı, Gulyabani. Enemy health never grows with the campaign.
- Captain = an `F` body x1.25 with cape and own colour, 900 health, denge 240. Elçi (envoy) = an `F` body x1.1 with a glowing shard, 400 health, denge 120. No further models.
- **Four people carry both campaigns.** Leaders: **Lâl Hatun** (vampires), **Karayel** (wolves). Heroes: **Zifir** and **Ayaz**. The one you do not choose is your **Rakip**. Your own leader fights for you; in the second campaign that same leader is the final boss, and the hero you played first is the rival.
- Language traps: never "ay çiçeği" (reads as sunflower), write "gece çiçeği"; never "ayı" for "the moon" (reads as bear), write "dolunayı"; "Lâl" takes thin endings (Lâl'e, Lâl'in). Region names with endings come from `ek` in the data, never glued on by code. Capitals with `toLocaleUpperCase("tr")`. Do not use: Bozkurt, Asena, Ülkü, Ocak, Hilal, Dokuz Işık, Kurultay, Başbuğ, Reis, Kızılelma, Turan, Ergenekon, Kızıl Ay, Kızıl Muhafız. Graves are plain slabs.

## 1. The board: nine stones, two homes
```
                     1 KIZILKALE (vampir)
                   /        |        \
   3 GÜL BAHÇESİ ---- 10 TAŞKÖPRÜ ---- 4 ESKİ MEZARLIK
         |                  |                 |
   5 SİSLİKÖY -------- 6 GÜMÜŞGÖL ------ 7 KERVANSARAY
         |                  |                 |
   8 DEĞİRMENTEPE ---- 11 KARAÇAM ------ 9 ESKİ MADEN
                   \        |        /
                     2 ULUORMAN (kurt)
```
A plain 3 x 3 grid with a home above and below: 18 links, each one a real border in the valley (checked with the coordinates), longest leg 331 m, 15-28 s of travel. **War bar** = the small moon at the top of the screen: its red part is `v / 9` (`v` = regions in vampire hands), the two counts stand beside it. **Map** = the grid itself, nine beads of 54 x 54 px beside Duraklat (`HIS.md` 1.2; it takes the place of the map button in the mock-ups): red or silver = owner, blinking = raid, ring = you are here. A tap enlarges it with names, a tap on a field there = go there next. No other icons, no other map.

**Start:** the enemy owns all nine, you own only your home. Reasons: nine big colour changes instead of six, no third "neutral" look to build, and a comeback is the strongest story for one evening. Suggested order (bats or howls point there, the player may ignore it): vampires 10-4-7-6-3-5-11-8-9, wolves 11-8-5-6-9-7-10-3-4.

**Rules for every place:** stone in an open round yard (radius 13-16 m, slope under 15°) without anything taller than 3 m; no ceilings, the portrait camera needs height; 3 guard posts 22-54 m from the stone (on the lake 69 and 82 m), each visible from the last; two ways in at least; one perch (*tünek*) of 12 m or more from which one glide or leap reaches the stone; one pair of walls 5-8 m apart for wall kicks. Once owned, the launcher (bat column or moon path) stands 24 m from the stone on the road to the next suggested region. The twist of each place is one of five small code blocks: `dusur` (knock off edges), `alarm`, `gizli` (hidden approach), `kapan` (closing arena), `kir` (things to break). Captain names: vampire / wolf. If the visual part has its own line under a place name, theirs wins.
#### 10 Taşköprü · *"İki yaka, tek köprü. Herkes buradan geçti."* · Captain: Köprücü Asaf / Taşkıran
- Place: stone bridge running north-south, 64 m long, 9 m wide, 14 m above the river, widened to 28 x 28 m in the middle where the stone stands. Gorge 22 m wide, ramps to the water at (-60,-178) and (58,-202). Perch: broken south tower, 12 m. Wall pair: the bridge piers.
- Rule `dusur`: the parapet has gaps every 6-8 m. A knock-back within 2.5 m of a gap throws the enemy into the river: beaten at once, splash 1.1 s later.
- Gift: *"Köprüyü tutan akını tutar. Düşman akınları eksik gelir."* Raids arrive 2 soldiers short.
- Find: a ledge under the middle arch. Lay a hand on the wall for 2 s and two letters glow. *"Köprünün altında iki harf kazılı: L ve K. Taş aşınmış, harfler aşınmamış."*
#### 11 Karaçam · *"Ağaçlar birbirine çok yakın. Gözler de."* · Captain: Avcıbaşı Nevres / Dikkulak
- Place: black pines, trunks 4.5 m apart on the paths, denser between; sight 25-30 m. The stone stands in the clearing (-15,268) below the cliff of `HIS.md` 6.2. The three posts are tree platforms 9 m up, joined by rope bridges of 40-46 m. Perch: Fener Ağacı, 16 m. Wall pair: two rocks at (8,246).
- Rule `alarm`: every platform has a horn-blower. He needs 2.5 s to blow (`consume`, hand to mouth, horn in hand). A blown horn brings one extra group 5S1F after 8 s. Take him first and the forest stays quiet.
- Gift: *"Orman seni saklıyor. Fark edilmeden vurursan üç kat acıtır."* First hit on an enemy who has not noticed you x3 (without the gift x1.5).
- Find: Fener Ağacı (-66,216). Seven old lanterns hang along the ropes; touch all seven within 40 s and the giant tree lights up for good, visible from half the valley. *"Karayel o kış avcıydı. Lâl her gece bir fener yaktı, dönüş yolunu bulsun diye."*
#### 5 Sisliköy · *"Perdelerin arkasında biri nefesini tutuyor."* · Captain: Fenerci Şebnem / Boğuk
- Place: 12 timber houses with bay windows around a square with a well and the stone; lanes 5 m wide from east, north and south (wall pairs everywhere); ground mist 1.6 m deep. Roofs 6-8 m with 5 plank bridges, a full round trip without touching the ground. Perch: the old plane tree, 13 m.
- Rule `gizli`: in the mist enemies see 9 m instead of 18, but they carry lanterns (`idle-lantern`, `walk-cautious`) that you see from 45 m. You are the thing in the fog.
- Gift: *"Kuyu sana fısıldıyor. Her zaferden sonra gizli bir anının yerini öğrenirsin."* Crows circle over one undiscovered memory for 3 min; XP +10 %.
- Find: lean over the well for 2 s. *"Açlık kışında köy, taşlardan yardım istedi. Taşlar cevap verdi."* And: 24 windows are dark at first; once the village is yours, 24 x s / 9 of them are lit. After it survives a raid, a door opens a hand's width and somebody leaves a bowl on the step (broth for Ayaz, dark red şerbet for Zifir): full health, once every 5 min.
#### 6 Gümüşgöl · *"Burada düştün. Yüz yıl önce."* · Captain: Kayıkçı Nigâr / Islakpençe
- Place: lake of 85 m radius, island of 26 m radius with the stone. Two piers 4 m wide: south-west (-40,72) and north-east (42,-54). Third way: Zifir walks over the water, Ayaz swims. Perch: ruined tower, 24 m; wall pair: the broken walls at its foot.
- Rule `dusur`: whoever is knocked into the water is out. Four archers on the tower mark the ground 1.2 s before their arrows land, so the tower is worth taking first.
- Gift: *"Su yolu açıldı. Taşa dokun, başka bir taşından çık."* Fast travel between your stones, 2.5 s, not during a fight.
- Find: Ay Dalışı. Jump from the tower into the moon's reflection (14,40); on the lake bed two pale figures sink (`freefall`). *"Biri kanı seçti, biri dolunayı. İkisi de diğerini kurtardığını sandı."*
#### 7 Kervansaray · *"Ateş hâlâ yanıyor. Başında kimse yok."* · Captain: Kervanbaşı Rıza / Yarma
- Place: walls 64 x 52 m, 8 m high, 4 m thick and walkable; courtyard 36 x 30 m with the stone and a fire; gate in the west (298,-10); a rubble ramp in the south-east corner (356,12). Perch: north-west corner tower, 13 m. Wall pair: the stable passage, 6 m.
- Rule `kapan`: when the stone wakes, the gate drops. Each wave comes out of one of four arches, and that arch glows 1.5 s earlier. The rubble corner always stays open, nobody is locked in.
- Gift: *"Yolcular sana katıldı. Her savaşa iki yoldaş fazla gelir."* +2 allies.
- Find: button **OTUR** at the fire (346,6), clip `sitting-idle`. A pale traveller plays the saz (`guitar-playing`), up to 4 of your fighters come and sit down (`sit-ground-idle`), the camera circles slowly, full health. After 8 s: *"Son sabahı bu ateşin başında beklediler. Sabah hiç gelmedi."*
#### 8 Değirmentepe · *"Değirmen dönüyor. Rüzgâr yok."* · Captain: Değirmenci Ferhunde / Homurtu
- Place: hill of 26 m, four wheat terraces on the south and east slopes, plateau of 18 m radius with windmill and stone, on the north side one straight slope of 100 m at 20° (the long slide). Perch: the sails, 24 m. Wall pair: barn and stone wall at (-280,292).
- Rule `alarm`: a war drummer on top (`drumming`). While he plays, enemies within 80 m are 25 % faster. You hear the beat quicken as you get closer. When he goes down there is sudden silence and every enemy staggers for 1.5 s. In the wheat you are seen only from 9 m as long as you walk.
- Gift: *"Değirmen senin için dönüyor. Güçlerin daha çabuk dolar."* Powers, Kan and Öfke 20 % faster.
- Find: ride the sail. Grab a tip when it is low (`ledge-hang`), let go at the top, 24 m up, and fly about 90 m. At the top: *"Değirmen yandığında herkes karşı tarafı suçladı. Kimse taşın kızgın olduğunu görmedi."*
#### 9 Eski Maden · *"Taş, derinde kendi kendine mırıldanıyor."* · Captain: Ustabaşı Kadri / Kırıkdiş
- Place: open pit 90 m wide, 22 m deep, three ledges of 8 m joined by ramps and scaffolds, stone at the bottom, crystals are the only light. Perch: crane arm on the west rim, 32 m above the stone. Wall pair: the cut at (300,276).
- Rule `kir`: 9 big crystals, 3 per ledge. A heavy hit or a power within 3 m bursts one: 60 damage and 60 denge to all enemies within 5 m, nothing to you. It grows back in 45 s. The ledges also count as `dusur`.
- Gift: *"Kristalle bilendin. Artık daha sert vurursun."* Damage +12 %.
- Find: Kristal Ezgisi (318,276). Five small crystals sound five notes, one after another; repeat them in order and the rock opens into the miners' room (`mining` figures). *"Taşlar savaşla doyar. Madenciler bunu öğrendi, sonra maden sustu."*
#### 3 Gül Bahçesi · *"Burada mevsim hiç değişmedi."* · Captain: Bahçıvan Cavidan / Dikenpost
- Place: 120 x 90 m, hedges 2.6 m high (below the camera, you are never blind), paths 5 m wide, stone in the dry fountain basin, broken greenhouse in the west. Perch: palace roof edge (-268,-310), 14 m, reached over the balcony. Wall pair: greenhouse and palace, 6 m.
- Rule `kir`: each post's chain grows out of a root knot of 90 health. While the knot lives, its guards heal 6 % per second; cut it and the chain snaps, whether the guards still stand or not. So this place can be won by speed instead of force.
- Gift: *"Çiçekler artık senin için açıyor. Dövüşte daha çabuk iyileşirsin."* All healing in fights x1.3.
- Find: once it is yours the fountain rises every 20 s and throws you 30 m into the air. From up there you reach the greenhouse roof and a single black rose. *"Lâl bahçıvanın kızıydı. Siyah gülü bir tek kişiye gösterdi."*
#### 4 Eski Mezarlık · *"Burada herkes birini bekliyor."* · Captain: Mezarcı Sermet / Topraktırnak
- Place: five terraces of graves climbing 14 m to the east, iron fences 1.2 m (vaulted by themselves), three crypts, bare trees. Perch: dead plane tree in the east, 13 m. Wall pair: two crypts, 6 m.
- Rule `kir`: four slabs glow, 18 m from the stone. Each lets one `S` climb out every 10 s (`zombie-rise`: hand out at 0.3 s, on his feet at 3.1 s, takes double damage until then). Break the slab, 80 health, and it stays shut.
- Gift: *"Mezarlık seni geri verir. Her savaşta bir kez, düştüğün yerde kalkarsın."* On the spot with full health, everything within 6 m thrown down; it does not count as a defeat.
- Find: a nameless grave (316,-268) with **fresh flowers**. It is yours. *"Mezar senin, içi boş. Çiçekler her gece taze."* Who brings them is answered only after the victory (section 7).
#### Homes
Kızılkale: front terrace (0,-360) high above the gate, long bridge from (0,-255) to the gate (0,-345), courtyard (0,-382), leader's terrace (0,-415) radius 22 m. Uluorman: cliff and waterfall (-15,300), root road from its foot (10,285) in a curve up to the root gate (0,322), yard (0,338), Aytaşı ring (0,372) radius 24 m, hollow tree behind it. The enemy home is closed until you hold seven stones; its gate shows seven notches that light up one by one: *"Bu kapıyı yedi taş açar. Sende 3 var."* Once open it stays open, even if a region is lost. Within 150 m of it the enemy leader's silhouette stands above the gate and turns to follow you.

## 2. Taking and losing a region
The enemy's seal (*mühür*) lies on the stone and hangs on three chains of light. **Break the seal, then wake the stone.** Goal line: *"Karaçam'a git, mührü kır."*, then *"Taşı uyandır."*

| Step | Rule | What the player sees |
|---|---|---|
| 1 Yaklaş | Name card at 90 m, 2.5 s | Three chains of light run from three fires to the stone. The rule explains itself without words. |
| 2 Nöbetler | 3 posts, any order. A post falls when its guards are down (Gül Bahçesi: when its root is cut). | Its fire jumps to your colour, the chain snaps and whips back, a third of the seal breaks off. **From now on this fire is where you return if you fall.** |
| 3 Dokun | All chains gone: button **DOKUN**, hold 1 s | A ring of light opens around the yard. You need not stay inside it. |
| 4 Dalgalar | Two waves from the side of their nearest land; the next when 3 are left. Together they fill 75 %, every enemy the same share. | From every beaten enemy a ribbon of light flies into the stone (0.6 s). It fills from the bottom up; its hum rises a step every 25 %. |
| 5 Komutan | Lands at 60 % (`land-three-point` 500-1000), holds the last 25 % | Name card 1.5 s. His one special blow is a move of his leader with 0.3 s more warning (vampires Kızıl Atılım or Diken Yelpazesi, wolves Av Sıçrayışı or Sarsıntı, in turn): **the captains teach the alphabet of the last fight.** |
| 6 Uyandır | At 100 % button **UYANDIR**, hold 1 s (by itself after 4 s) | Ayaz: `attack-ground-pound`, hands hit at 0.73 s. Zifir: `power-burst` from 1.5 s, arms open at 2.3 s. |

The **first region** is the short form, exactly as in `HIS.md` 6: seal already broken, no posts, no captain, three waves fill 100 %, the last blow wakes the stone by itself at about 1:55. An enemy who is stuck or more than 45 m from the stone for 12 s is moved to it, so a fight can never hang.
#### The colour wave: the signature moment, 6.3 s, may be skipped by touch from 2.5 s
| Sec | What happens |
|---|---|
| 0.0 | Hand on the stone. All sound stops except one heartbeat (Zifir) or one breath (Ayaz). |
| 0.3 | The beam above the stone changes colour from the ground upwards in 0.5 s. |
| 0.5 | The ring leaves the stone at 38 m/s. Every plant flips in 0.4 s as it passes: the old shape shrinks, the new one springs up to 1.08 and settles. Lamps, fires, mist and banners flip in the same instant. Enemies are thrown down, get up and run. |
| 0.5-2.1 | Camera pulls back to 26 m behind and 14 m above the hero and **always looks north-north-west**: moon on top, running wave in the middle, hero below. One composition for all nine places, made for portrait. |
| 3.7 | Ring at 120 m, now 95 m/s to the borders of the region (365 m at most). |
| 5.0 | The moon slides to its new colour and overshoots a little, the count beside it changes. Title **KARAÇAM SENİN**, below it the gift line, small "Kaydedildi". |
| 6.3 | Control back. Full health. Then the card, if a level was reached. |
#### Who stands there, written against the pack; against the castle S 2, 3, 5, 6, 8 become 3, 4, 7, 8, 10
| s | Posts | Waves | Enemy damage | Allies | New idea in this fight |
|---|---|---|---|---|---|
| 0 | none | 5S, 5S1F, 5S2F | x0.55 / x0.7 | 4 | `HIS.md` 6 |
| 1 | 3S, 2S1F, 3S | 5S1F, 5S1F | x0.8 | 4 | fire, chain, seal, captain |
| 2 | 3S, 2S1F, 3S | 6S1F1R, 6S2F | x0.9 | 6 | ranged ones; a background battle of 8 simple fighters 45-70 m away (grows to 20) |
| 3 | 3S1F, 3S, 2S1R | 6S2F1R, 6S2F1R1H | x1 | 6 | the first heavy; raids begin |
| 4 | 3S1F, 2S1F, 2S1R | 6S3F1R, 6S2F1R1H | x1 | 6 | |
| 5 | 3S1F, 2S1F1R, 2S2F | 8S2F, 6S3F2R1H | x1.05 | 6 | you have your leader's power |
| 6 | 3S1F, 2S1F1R, 2S2F | 8S3F, 6S4F2R1H | x1.1 | 8 | |
| 7 | 3S1F, 2S1F1R, 3S1H | 8S3F, 5S3F2R2H | x1.15 | 8 | a heavy guards a post |
| 8 | 3S1F, 2S1F1R, 3S1H | 8S4F, 6S3F2R2H | x1.2 | 8 | |

Time per region for an average player 3.0-3.6 min (first one: 1:55 of the opening). **Allies** come 10 s after your first blow from the side of your nearest own land, horn or howl first, and run past you into the fight. +2 with Kervansaray, +2 with G3, at most 10; freed companions are among them. Near enemies at a time = `min(14, 23 - captain - allies)`, so the budget of 24 near fighters always holds. How they fight: `HIS.md` 4.11. They never touch a stone. When the stone falls 3 stay as the visible garrison; they nod when you pass (`head-nod`), wolves sleep by the fire (fox `sleep`, `howl`).

| Case | Rule |
|---|---|
| You fall | `HIS.md` 4.12: 2.5 s, 60 % health, beaten enemies stay beaten. Place: the nearest fire you took (22-54 m), without one your nearest stone. The stone keeps its fill. |
| You fall twice in one fight | *"Yalnız değilsin."* Two extra allies until the end. |
| You walk more than 110 m away | Everything stays as it is for 180 s, then the posts refill one per 60 s and the stone empties. |
| You close the page | Fallen posts are kept, the waves start again. |
| The region does not touch your land | Allowed. Only your freed companions come along. |

A region is **lost** only when an Elçi stays at its stone for 30 s during a raid. It then stays "hot" for 10 min: one post 3S1F, one wave 6S2F, no captain, about 70 s to take back.

First-time hints, one line each, once: *"Zincirler mührü tutuyor. Nöbetleri düşür."* · *"Taş uyandı. Düşen her düşman onu doldurur."* · *"Taşın son payı komutanda."* · *"Akının başında bir Elçi var. Onu devir, gerisi dağılır."* · *"Her akına yetişmek zorunda değilsin. Yoldaşların da dayanır."*

## 3. The living war
**War clock.** One event at a time, chosen in this order: story beat, raid, own march, moon flare, invitation. After every capture 75 s of silence. At least 150 s between two events, 330 s between two raids. Nothing new starts during fights, cards, scenes or the siege; a raid already on the road goes on while you fight elsewhere. While the page is closed everything stands still.
#### Enemy raid
| Time | Rule | What the player sees |
|---|---|---|
| 0 s | From `s` = 3 on; the first one 75 s after the third capture. Target: a border region taken at least 240 s ago (the first raid ignores this) and at most 330 m from you. Strength 6 + s/3 (rounded down), -2 with Taşköprü, at least 5; a third are F, the rest S; plus one Elçi. | A horn or a howl from the true direction, its bead blinks, strip: *"Sisliköy'e düşman yürüyor. 60 saniye."* |
| 0-60 s | They really walk the road at 4.5 m/s and can be met on it | A row of torches, visible from every hill. Met on the road: *"Pusu! Yolda yakaladın."* XP x1.5 |
| 60 s on | They fight the garrison of 4 + own neighbours. If you come, this garrison is your help. | The beam of the region flickers between both colours. *"Köprüyü tut. Kurtlar geliyor."* |
| Garrison down | The Elçi needs 30 s at the stone | The stone drains: *"Elçi taşın başında. 30 saniye."* |
| Elçi falls | The raid ends at once, the rest run | *"Elçi devrildi. Sisliköy artık sağlam."* The region can never be raided again. |
| Nobody stops it | Region lost and hot | A far wave in the enemy's colour. *"Sisliköy düştü. Taşı daha sıcak, çabuk dönersen kolay alırsın."* |

**Battles you do not see** are a race of two counters, one duel every 6 s:
```
asker = max(5, 6 + floor(s / 3) - (Taşköprü ? 2 : 0));  bekci = 4 + n;     // n = your lands touching it, home included
sans  = min(0.64, 0.46 + 0.04 * n);
every 6 s:  random() < sans ? asker-- : bekci--;                            // whoever reaches 0 has lost
```
These counters are the real soldiers. Come within 120 m and exactly `asker` and `bekci` fighters are standing there. Chance that a region holds without you:

| Own neighbours | s 3-5 | s 6-8 | s 3-5 with Taşköprü | s 6-8 with Taşköprü |
|---|---|---|---|---|
| 1 | 27 % | 19 % | 50 % | 38 % |
| 2 | 50 % | 40 % | 72 % | 61 % |
| 3 | 72 % | 64 % | 87 % | 80 % |
| 4 | 88 % | 83 % | 96 % | 93 % |

So a well connected front looks after itself and a lonely outpost does not. The player learns this by feel. If it holds: *"Sisliköy sensiz de dayandı."* and the region is sağlam as well.

**Your side attacks too.** From `s` = 2, alternating with raids, 6 of your fighters march to a neighbouring enemy region: *"Sürü, Eski Maden'e yürüyor."* / *"Muhafızlar Eski Maden'e yürüyor."* Go along and you find one post already down and 2 extra allies. Stay away and after 90 s: *"Eski Maden yıprandı. Bir nöbeti düştü."* (one post fewer for 6 min). They never take a stone alone: only you and the Elçi can turn stones, so nobody ever steals your big moment.

**Why this never becomes whack-a-mole**
- One raid at a time, never while one of your regions is lost, five per campaign at most; the simulation gives 2-4 for an average player.
- Every region is raided at most once: won or held, it is sağlam for ever.
- Only border regions, only where you can be within 30 s. With Gümüşgöl the strip gets a button **GİT**. None during the siege, none on your home except in the eclipse.
- One marked Elçi ends it: 30-45 s of play, not a second siege. Ignoring it costs at most one region, and 70 s bring that back.
- Every second war event is good news.

**The moon.** `hedef = v / 9`. When a colour wave ends, `ay` runs in 1.3 s from its old value to `hedef ± 0.12` in the direction of change (kept within 0-1), then settles with `ay += (hedef - ay) * (1 - exp(-dt / 2.2))`. Colour by five stops: 0 `#E8F0FF` silver, 0.25 `#F3E6CF`, 0.5 `#F0B98A` copper, 0.75 `#D85A3C`, 1 `#B3121F` blood (other hues from the visual part: keep the five positions). World moonlight is only tinted: `mix(#C9DBFF, #FF9A86, ay * 0.7)`; baked light is untouched. In the leader fight `ay` follows the leader's health to the extreme of your side.

## 4. Between the battles
| Activity | When and where | What you do | Reward |
|---|---|---|---|
| **Kafes** (3 per campaign) | After captures 1, 5, 7 the patrol on the road ahead (5S1F) leads a cage cart. Crows circle above it (bird `glide`). | Break the cage, 60 health; 40-50 s | A named companion for good. Vampires: Selvi (F), Kuzgun (R), Heybet (H). Wolves: Yaman (F), Çevik (S), Kütük (H). 60 XP |
| **Gece Uçuşu / Ay Koşusu** (5 routes) | Between regions 8-5, 11-6, 7-4, 10-3, 9-7, from perch to perch, either way, once one end is yours | 12 rings of light that keep *Akış* (`HIS.md` 7) alive; gold time 26-30 s. A route ends at the next region, so it is never a detour. | 40 XP, gold 80 |
| **Ay Geyiği** | From `s` = 3, every 12 min in one of your meadows | A white stag (horse skeleton with antlers: `eating`, `run`, `rear`) flees at 90-105 % of your speed, zigzag, tires after 40 s. Touch it and it rears and turns into light. It is never killed. | 80 XP, 3 min +15 % speed, silver hoof prints. *"Geyik sana yolunu bıraktı."* |
| **Hatıralar** (9) | One per region, the "Find" lines above, also in enemy land | A pale scene of two figures, two lines of text | 35 XP each; all nine open the other ending |
| **Rakip** (3 duels) | After captures 2 and 6 on the road ahead, last in the siege | Ring of 14 m, allies stay outside, 2600 health, denge 420, 45-60 s. He has the other hero's moves. | 70 / 90 / 120 XP and the story |
| **Ay Taşması** | Every 9 min, out of fights | The moon flares, a white pillar stands on the nearest enemy region. 60 s, counted from your next blow: damage +30 %, powers, Kan and Öfke charge twice as fast. *"Ay taştı. Bir dakika boyunca daha güçlüsün."* | The best reason for "one more region" |

**How the world invites, instead of a map full of icons**
- Always visible: nine beams of 140 m in the owner's colour. They are the compass.
- 4 s without input: bats stream, or a howl answers, from the next region (`HIS.md` 7).
- 100 s without a goal: exactly one invitation, the nearest one not yet done, for 90 s. Crows = cage or memory. Torches in a row = marching soldiers, their colour says whose. Silver trail = stag. Ring on the ground = run. Lone lantern on a ridge = the rival. White pillar = moon flare.
- A small arrow appears only within 120 m, and only one at a time. No quest list, no counters except the memories (3 / 9).
- Every capture is a good place to stop. The next start says *"Kaldığın yer: 5 taş senin."* and points to the next region. After more than 6 h away: *"Ay seni bekledi."*, full health and a moon flare.

## 5. Progression
**Experience:** S 2, F 6, R 5, H 15, captain 40, Elçi 25, region 100 + 10 x s, retaken region 50, raid beaten 60, plus section 4, eclipse 150, each siege step 40. **Levels** 1-13 at 0, 110, 330, 590, 880, 1200, 1550, 1930, 2340, 2900, 3700, 4800, 6000. Each level: health +3.5 %, damage +3 % (small ones still fall to the same 3 or 2 hits), one card. A straight player reaches level 9 before the leader: +28 % health = 22 % less damage taken, 8 cards = two full roads. A mixed player 10, an explorer 11. The tree is only complete after the victory. **Powers:** first one after region 1 (2:05), second one after region 3, the ultimate from the start, cheaper after the eclipse.

**The tree is never shown as a tree.** After a capture, never in a fight or a script, up to three large cards appear: the next step of each road. *"Bir yol seç. Dördüncü adımda büyük güç var."* One tap, done.
#### Zifir, vampir
| No | Ad | Karttaki yazı | Exact effect (numbers in the units of `HIS.md`) |
|---|---|---|---|
| | **KAN YOLU** | *Yaklaş, iç, biç.* | Mark on the hero: blade and eyes leave red trails |
| K1 | Kan Susuzluğu | Düşürdüğün her düşman sana daha çok can verir. | +8 instead of +4 per kill, heavies and captains +30 |
| K2 | Derin Isırık | Isırığın daha çok iyileştirir, çevredekiler korkar. | Isırık 35 instead of 25 %, Yudum 14 instead of 10 %; nobody within 5 m attacks for 1.5 s |
| K3 | Kan Borcu | Canın azaldıkça daha sert vurursun. | +0.5 % damage per 1 % missing health, at most +35 % |
| K4 | **Kızıl Hasat** | Dördüncü kesiğin çevrendeki herkesi biçer. | V4 also cuts a full circle of 5 m: 30 damage, 22 denge, up to 10 enemies, +2 health each |
| | **SİS YOLU** | *Sana dokunamazlar.* | Mark: the cape ends in mist |
| S1 | Üçüncü Adım | Art arda üç kez sise dönüşürsün. | KAÇ gets a third charge; passing through an enemy: 10 damage, 30 % slower for 2 s |
| S2 | Geniş Kanat | Daha uzun uçar, indiğin yeri sarsarsın. | Kanat 9 s instead of 6; plunge circle 4 m instead of 2.6 |
| S3 | Gölge İkiz | Kaçtığın yerde gölgen kalır, ona saldırırlar. | Every 6 s a KAÇ leaves a decoy: 3 s, draws enemies within 7 m, bursts for 24 in 3 m |
| S4 | **Sis Bedeni** | KAÇ'ı basılı tut, üç saniye sis ol. | 3 s untouchable, speed +60 %, 10 damage and 8 denge every 0.5 s to all you pass; ready again after 18 s |
| | **GECE YOLU** | *Gece senin ordun.* | Mark: two bats always circle you |
| G1 | Yarasa Dostları | İki yarasa yanında uçar, sırayla dalar. | Each strikes every 3 s: 8 damage, 12 m |
| G2 | Sivri Dikenler | DİKEN daha uzağa gider, daha uzun havada tutar. | 14 m instead of 10, 8 enemies instead of 5, 1.4 s in the air |
| G3 | Kale Muhafızları | Savaşlara iki muhafız fazla gelir, hepsi daha sert vurur. | +2 allies, allies' damage +40 % |
| G4 | **Kara Bulut** | FIRTINA büyür, küçükleri havaya kaldırır. | 7 m instead of 4.5, 8 s instead of 5, small ones are carried up and fall |
#### Ayaz, kurt adam
| No | Ad | Karttaki yazı | Exact effect |
|---|---|---|---|
| | **PENÇE YOLU** | *Tek başına bir sürü.* | Mark: glowing claws |
| P1 | Keskin Pençe | Açtığın yara kanamaya devam eder. | 4 damage per second for 4 s, stacks 3 times |
| P2 | Kemik Kıran | Pençen düşmanı daha çabuk sersemletir. | All denge damage +30 % |
| P3 | Yara Kokusu | Yaralı düşmana daha uzaktan atılır, daha sert vurursun. | Enemies below 40 % health: lunge 5 m instead of 2.8, damage +30 % |
| P4 | **Yer Yaran** | Üçüncü pençen toprağı yarar. | W3 sends a crack 8 m forward, 2 m wide: 32 damage, 30 denge |
| | **AY YOLU** | *Yıkılmazsın.* | Mark: silver edge on the fur |
| A1 | Kalın Post | Daha az yara alırsın. | Damage taken -12 %, W3 cannot be interrupted |
| A2 | Gümüş Kükreyiş | KÜKRE yaralarını kapatır. | Heals 20 % over 4 s |
| A3 | Ay Işığı | Solan canın seni daha uzun bekler. | Pale health stays 7 s instead of 4, every hit brings back 18 instead of 12 % |
| A4 | **Dolunay Derisi** | Düşmek üzereyken ay seni sarar. | Below 20 % health: 4 s unhurt, 8 m push, +25 % health; once per 90 s |
| | **SÜRÜ YOLU** | *Hep beraber.* | Mark: ghost paw prints beside yours |
| U1 | Kalabalık Sürü | KÜKRE dört kurt çağırır, daha uzun kalırlar. | 4 wolves instead of 3, 14 s instead of 9 |
| U2 | Omuz Omuza | Yanındaki her yoldaş seni güçlendirir. | +3 % damage per ally within 15 m, at most +24 % |
| U3 | Av Düzeni | Vurduğun düşmana sürün de saldırır. | The two nearest allies join your target, +25 % damage on it |
| U4 | **Vahşi Koşu** | Dörtnala koşunca sürü de koşar, önünüze çıkan devrilir. | After 1.5 s of gallop 6 ghost wolves run along: 30 damage and knock-down within 3 m, once per enemy every 5 s |

**How the choice is felt:** the first big power comes with the fourth card on one road, around `s` = 4-5, just before the eclipse. Road 1 plays "in the middle", road 2 "I decide when I get hit", road 3 "I bring people". The two roads you finish give you a title in the end screen and in the save: KAN+SİS *Kızıl Gölge*, KAN+GECE *Kanlı Kanat*, SİS+GECE *Görünmeyen*, PENÇE+AY *Yıkılmayan*, PENÇE+SÜRÜ *Av Önderi*, AY+SÜRÜ *Sürünün Kalbi*.

**Difficulty that follows quietly.** Damage to the hero = unit damage (`HIS.md` 5.3) x column "Enemy damage" x `z` x 0.85 per defeat in this region (at most three, back to 1 when it is taken) x chosen level (Rahat 0.7, Zor 1.3). `z` is the memory across regions: start 1, always 0.85-1.15; after each region +0.03 if health never fell below 50 %, -0.05 per defeat. Never touched: enemy health, warnings, XP, rewards. Never shown, never mentioned.

## 6. The campaign, about 50 minutes for an average player
**0:00-3:20** is `HIS.md` section 6, unchanged; its first line *"Yüz yıl uyudun."* is also the story. Added: at 2:00, when the first wave has run, your leader's voice (sound and one line of text, nothing stops). The patrol at 3:00 leads the first cage.
#### Course (times from the simulation: average player, 8 regions, some side activities; the order of regions is free)
| Min | s | Beat | Text (Zifir / Ayaz; one version = same for both) |
|---|---|---|---|
| 1:55 | 1 | **First colour wave**, first moon tint, level 2; 2:05 first power. The first card waits until the scripted part is over (3:20). | Lâl: *"Bak. Yüz yıl sonra açan ilk gül."* / Karayel: *"Dinle. Orman yeniden nefes alıyor."* |
| 3:30 | 1 | Kafes 1, first companion. Enemy leader on the wind: | Karayel: *"Toprak titredi. Demek yine sen."* / Lâl: *"Ormanda bir nefes duydum. Seni tanıyorum."* |
| 4-7 | 2 | Second region: first full seal, first captain | |
| 8 | 2 | **Rakip 1.** At 35 % health he leaps away (`backflip`) | Ayaz: *"Kokunu göl bile silememiş."* / Zifir: *"Seni göle ben düşürdüm. Yüz yıldır aynı rüyayı görüyorum."* |
| 9-12 | 3 | Third region, second power | Own leader: *"Üç taş. Artık oturup beklemezler."* Enemy: *"Üç taş aldın. Ben yüz yıldır dokuzunu tutuyorum."* |
| 12-14 | 3 | A run, then the first raid | |
| 14-18 | 4 | Fourth region (suggested: Gümüşgöl), then **Göl Gecesi**, see below | Own leader: *"O gece kıyıdaydım. Sana yetişemedim."* |
| 18-21 | 5 | Fifth region, first big power | Enemy: *"Gölün dibi soğuktu, değil mi?"* |
| 21-25 | 5 | **The eclipse**, see below | |
| 25-31 | 6 | Kafes 2, stag, raid or own march, sixth region. No leader speaks any more, on either side. The silence is the point. | |
| 32 | 6 | **Rakip 2.** He now has a big power: Ayaz *Yer Yaran*, Zifir *Sis Bedeni* | Ayaz: *"Yuvaya saldırılmaz. Ona da söyledim. O geceden beri ulumuyor."* / Zifir: *"Yuvana gitmesini ben istemedim. O geceden beri adı gibi susuyor."* |
| 32-35 | 7 | Seventh region, the seventh notch burns | *"Yedi taş senin. Kapı açıldı."* |
| 35-41 | 8 | Optional: eighth and ninth region, raid, Kafes 3, last memories | Eighth: one courtyard wave fewer in the siege. Ninth: the leader starts at 90 % health. |
| 41-52 | | Siege until 46, leader until 50, then the ending and the walk to a grave | |

**Göl Gecesi (4th capture, 58 s, playable, GEÇ after 2 s).** The fourth stone shows you the night you fell. *"Yüz yıl önce."* You stand on the island in Gümüşgöl, **the whole valley is in your colour**, your army around you, the ultimate is always full, enemies fly into the water. At 34 s the rival lands, twelve seconds of equal duel. At 46 s the enemy leader raises an arm on the tower, all nine beams turn, one blow, you fall into the lake (`hit-knockback`). At 50 s from high above: nine regions lose your colour one after another, 0.35 s apart (only the owner blend of each region moves, no ring needed). Then the present again. Now the player knows what was taken from him, and the next chapter takes the last thing.
#### The twist: Tutulma, right after the 5th capture, about 3:30 min, saved at every mark •
| Time | What happens |
|---|---|
| 0:00 | The wave of the fifth region has just ended. In 6 s a black disc covers the moon. All beams go out one by one. Only home still burns, **in the enemy's colour**. *"Ay tutuldu."* Your leader: *"Yuvaya dön. Hemen."* |
| 0:10 | The way home in the dark, only fireflies or red lamps for light. Farther than 350 m: the stone takes you there. |
| 0:40 • | Home. Broken gate, 8S4F. |
| 1:10 • | The enemy leader in person, moves of phase 1. Cannot drop below 80 % health. Karayel: *"Duvarların yüksek. Gece daha uzun."* Lâl: *"Yakmaya gelmedim. Sönmeni izlemeye geldim."* |
| 1:55 | After 45 s, or below 30 % health: the great move of phase 3, which nobody can stand yet. You are down (`tired-kneeling`). The last blow falls, and **your leader steps in front of you.** Slow motion. *"Yüz yıl önce yetişemedim. Bu gece yetiştim."* Colour drains out of the body from the feet up: stone. |
| 2:10 | The enemy leader stands still for 3 s, looks at the statue (`idle-hurt`), lets go of the attack and walks out without a word. Whoever knows the memories understands: **this blow hit the one they once loved.** *"Tek kelime etmeden gitti."* |
| 2:20 | Silence. Button **KALK**, hold 2 s. The power passes to you: *"Lâl'in kanı artık sende."* / *"Karayel'in soluğu artık sende."* |
| 2:25 | 25 s in which Kan or Öfke never runs out: KANLI AY again and again, or DOLUNAY without end, against 16S4F with half health. Pure release. |
| 3:00 • | The moon comes back as a ring of your colour, your five beams light up again one after another, 0.4 s apart. For good: the ultimate needs 70 instead of 100. The statue stays at home; touching it heals fully. |
#### The siege, saved after every step
| Step | Ayaz attacks Kızılkale | Zifir attacks Uluorman | Numbers |
|---|---|---|---|
| 1 Boru | Bridge head (0,-255) | Foot of the root road (10,285) | **KUŞATMAYI BAŞLAT**. 8 near and 24 far fighters gather behind you, 20 s. *"Vadi arkanda."* |
| 2 Mühür | Your silver beams bend over the hills and strike the red gate, one by one | Your red beams strike the wall of living roots | 7-9 strikes, 0.9 s apart, each shows the name of a region you took. No fight, only pride. |
| 3 Yol | 90 m of bridge with two 5 m gaps to leap | 90 m of root road beside the waterfall, two gaps | Arrow marks of 2.5 m, one volley per 2.4 s, 1.2 s warning; groups 6S2F, 5S3F1R; about 75 s |
| 4 Kapı | Two winches on the gate towers | Two root hearts left and right | 300 health each, guarded by 3S2F, 18 m left and right of the gate. It falls, the army storms in. |
| 5 Avlu | Courtyard | Yard under the hollow tree | 8S4F, 6S3F2R2H, then **Rakip 3** at full health |
| 6 Taht | Terrace, 22 m, 4 columns at 17 m | Aytaşı, 24 m, 8 standing stones at 18 m | The leader |

When Rakip 3 is beaten he kneels (`kneel`) and is not finished: *"Geç. O başlattı, sen bitir."* You may walk on or press **ELİNİ UZAT** (`help-one-arm`). If you do, he steps in once per leader phase and takes one hit for you.
#### Leader fights: shared rules
12000 health; phases at 100 / 65 / 30 %; damage in % of your full health. Signs and stagger as in `HIS.md`: amber can be broken, violet cannot, white in the last 200 ms, denge 420, every break = a finisher worth 35 % of the current phase. **Every special trick below, once solved, empties the denge at once.** `Uyarı` = seconds from the first sign to the first hit: play the clip slowly until just before its strike, then at normal speed. 0.9 s of calm between two moves. At every phase change 40 % health for you and a 3 s pause. If you fall, the leader keeps his wounds. In the simulation: average 3 min, beginner 4.5-5.5 min, expert 2.5 min.

Strike moments measured in the clips (s): `sword-regular-combo` 0.23 / 0.73 / 1.53, a waltz by itself · `sword-dash-rm` 0.33 · `spell-simple-enter` arm up 0.57 · `zombie-scratch` 0.60 · `melee-hook` 0.23 · `jump-attack` top 0.80, down 1.30 · `attack-ground-pound` arms up 0.40, impact 0.73, arms up again 1.37 · `land-three-point` falls 5 m, touches at 0.70.
#### Lâl Hatun, boss of Ayaz. She fights like a dance: count to three, then hit
| Hamle | Uyarı | What it is | Damage | Answer | Opening |
|---|---|---|---|---|---|
| Üç Adım, amber | 0.9 | `sword-regular-combo`, three cuts at 0 / +0.5 / +1.3 s, 3.6 m, 120°. Blade rings like glass. | 7+7+12 % | KAÇ on the third, or stay outside | 1.4 s |
| Kızıl Atılım, amber | 0.8 | `sword-dash-rm`, lane of 14 x 1.6 m | 15 % | One step sideways. If she hits a column she is stuck 2.5 s. | 1.2 s |
| Diken Yelpazesi, amber | 1.0 | `spell-simple-enter`, then `spell-simple-shoot`: 5 / 7 / 9 thorns by phase, fan of 70 / 90 / 110°, 13 m/s | 6 % each | Go close or pass between | 1.5 s |
| Sis Dönüşü | 0.6 | `dodge-back-rm`, dissolves, forms again 8 m away; the mist gathers there first | - | Follow | 0.3 s |
| Kan Gülleri, phase 2 | 1.0 | 3 roses of 60 health at the edge. Each takes 20 % off your damage while it blooms. | - | Break them: each one costs her a third of her denge | - |
| Aynalar, amber, phase 2 | 1.2 | 3 copies and herself circle at 9 m (`run-stealth`), lunge one after another every 1.1 s. Only the real one has a heartbeat: red glow in the chest, a beat in the sound. | 10 % each | Hit the real one: all copies burst, she reels 4.5 s | 1.0 s |
| Ay İniyor, violet, phase 3 | 1.9 | Rises 6 m (`levitate-entrance`), a red moonbeam 5 m wide sweeps 270° in 4.5 s | 28 % | Stand behind one of 4 columns (each saves you once, then falls) or outrun it on all fours | Reels 5.5 s (`tired-kneeling`) |

Order, repeated until the phase ends: 1) Üç Adım, Kızıl Atılım, Üç Adım, Diken, Sis. 2) Güller, Atılım, Aynalar, Üç Adım, Diken, Atılım. 3) Ay İniyor, Atılım, Üç Adım, Diken, Sis, Atılım, Üç Adım; below 12 % the music stops, only the heartbeat stays.

Her words: *"Geldin. Yerinde olsam ben de gelirdim."* · phase 2 *"Hangisi benim? Ben de uzun zamandır bilmiyorum."* · phase 3 *"Ay inerse ikimizi de örter."* · end *"Karayel'e söyle… fener hâlâ yanıyor."*
#### Karayel, boss of Zifir. 3.3 m tall. He is weather: read him, use him
| Hamle | Uyarı | What it is | Damage | Answer | Opening |
|---|---|---|---|---|---|
| Çifte Pençe, amber | 0.85 | `zombie-scratch`, then `melee-hook` at +0.55 s, 4.2 m, 140°. Claws scrape sparks first. | 9+9 % | KAÇ twice or stay outside | 1.3 s |
| Av Sıçrayışı, violet | 1.3 | `jump-attack`, up to 16 m. Circle of 3.2 m follows you and locks 0.35 s before landing. | 15 % | Leave the circle at the last moment | 1.7 s, claws stuck |
| Sarsıntı, violet | 1.1 | `attack-ground-pound`, ring of 1.2 m runs out to 18 m at 12 m/s | 12 % | ZIPLA or KAÇ through the ring | 1.6 s |
| Uluma, phase 2 | 1.6 | `zombie-yell`, calls 4 Orman Kurdu | theirs | 3 hits or one power on his glowing throat stop the call. If they come: drink from them. | 1.6 s |
| Taş Koşusu, violet, phase 2 | 1.2 | `zombie-run`, lane of 28 m at 18 m/s | 17 % | Stand in front of a standing stone and step aside: it breaks, he reels 4.5 s | 1.3 s if he misses |
| Karayel, violet, phase 3 | 1.4 | `zombie-yell` held 5 s, storm pushes you out at 4 m/s, thorn edge | 8 % | Spread your wings: the storm lifts you, plunge on him for x2 | 2.0 s |
| Ay Düşüşü, violet, phase 3 | 1.4 | Leaps out of the picture (`jump-start`) and comes down three times, 0.7 s apart, each time on a circle of 3.6 m; stays down after the third (`land-three-point`) | 12+12+15 % | Keep moving, then turn back | Reels 5.0 s |

Order: 1) Pençe, Sıçrayış, Pençe, Sarsıntı. 2) Uluma, Taş Koşusu, Pençe, Sarsıntı, Taş Koşusu, Sıçrayış. 3) Karayel, Sıçrayış, Pençe, Ay Düşüşü, Pençe, Taş Koşusu (Sarsıntı once all stones are broken).

His words: *"Geldin. Kaçsaydın peşinden gelmezdim."* · phase 2 *"Sürü beni hiç bırakmadı. Bir tek o bıraktı."* · phase 3 *"Bu rüzgâr adımı taşır. Duyuyor mudur?"* · end *"Lâl'e söyle… fenerini gördüm. Her gece."* **The two last sentences answer each other, but only a player who finishes both sides hears both.**

**Endings.** Button **BİTİR**: the leader turns to stone, the last and largest wave runs over all 1024 m in 11 s, the moon reaches its extreme. *"Vadi senin. Taşlar doydu. Yüz yıl susacaklar."* With all nine memories a second button appears, **BAĞIŞLA**: you show the letters L and K, nobody feeds the stones, they crack. Your leader's statue wakes, the two meet on Taşköprü. Every region goes to ownership 0.5, roses and night flowers side by side, half the moon red, half silver. *"Taşlar ilk kez aç kaldı. O gece vadide gül de açtı, gece çiçeği de."*

## 7. After the victory
1. **One last quiet thing to do.** *"Kaybeden yüz yıl uyur."* (Then the stones are hungry again and give everybody back: both leaders and the losing hero. That is why every campaign can begin.) The free valley in your colour, no enemies. In Eski Mezarlık a new grave: your rival's. Button **ÇİÇEK BIRAK**. This answers who left the flowers on yours: the one who defeated you.
2. **The second campaign grows out of that grave.** The camera sinks into the earth, *"Yüz yıl sonra"*, a hand breaks through (`zombie-rise`). You are the rival now, in the middle of a valley that has the colours you painted yourself, and the way home is shown (Ayaz 710 m, Zifir 330 m, enemies too surprised to be dangerous). Touching the home stone gives the home back; then the first region and everything after it as before. This replaces the first two minutes of `HIS.md` 6. If you left flowers they lie there; if not: *"Mezar senin. Çiçek bırakan olmamış."*
   - Your rival is now **your own first hero**, with your title and your big powers as moves: K4 circle after every 4th cut (warning 0.6 s), S4 2 s of mist every 12 s, G4 bat circle of 6 m under you (1.0 s), P4 crack of 12 m (0.8 s), A4 once at 25 % health, U4 ghost pack in a lane (0.9 s).
   - The final boss is the leader who fought for you in the first campaign.
   - After BAĞIŞLA there is no loser and no grave: the second campaign then starts with the normal opening, *"Bu gecenin bir de öteki yüzü var."*
   - Both sides finished: two statues stand side by side on Taşköprü, a lantern burns on the title screen.
3. **Bitmeyen Gece**, endless, no new content. Each night (10-12 min) the enemy takes back 3 connected border regions, enemy damage +8 % per night, war events 40 % more often. Win them back, then beat a captain who has two of the leaders' moves. Every night has one mood: *Kan Yağmuru* (healing x2, one more strike permit) · *Sessiz Gece* (no allies, unnoticed hits x4) · *Dev Ay* (powers charge x2) · *Kalabalık* (small ones x1.5) · *Kör Sis* (sight 25 m) · *Elçiler Gecesi* (raids every 120 s, XP x2). Reward: levels up to 13, then cape and fur colours.

**Save**, one string under 700 bytes, every access in `try/catch`, written after each fallen post, wave, card and capture, every 20 s outside fights, and when the page is hidden:
```json
{"v":1,"t":2,"sefer":2,"sn":1980,"b":"010022101","l":8,"x":2075,"y":[4,2,1],"z":1.04,"can":82,
 "yer":[0,-150],"saat":{"olay":61,"akin":214,"tasma":300,"geyik":95},"akinSayi":2,"sicak":[0,0],
 "ytd":3,"hat":"001101001","kosu":"10010","rakip":1,"tut":1,"kapi":0,"kus":0,"el":0,"ip":31,
 "savas":[10,5],"eski":{"t":1,"guc":["K4","S4"],"son":"bitir","cicek":1},"gece":0}
```
`b`, `hat`: one digit per region 3 to 11 (`b`: 0 enemy, 1 mine, 2 mine and sağlam). `t` side, `y` steps on the three roads (sum = level - 1), `ytd`, `ip` bit masks for companions and shown hints, `savas` region and fallen posts of an interrupted fight, `kus` siege step, `eski` what the first campaign left behind. While the page is closed the war stands still.

## 8. Data file (goes in as it is)
Unit health, damage and moves come from `HIS.md` 5. The simulations in section 9 ran on exactly this block.

```js
var KD_SAVAS = {
  bolge: { // k: komşular, r: taş meydanı, nobet: [x, z, yükseklik], tunek: yüksek yer, duvar: 5-8 m aralıklı duvar çifti, ani: anı yeri, ek: [-e, -i, -de, -in]
    3: { ad: "Gül Bahçesi", x: -250, z: -260, k: [1, 5, 10], tas: [-250, -260], r: 16, nobet: [[-236, -214, 0], [-296, -272, 0], [-206, -284, 0]], tunek: [-268, -310, 14], duvar: [-284, -290], ani: [-303, -279, 6], ozel: "kok", odul: "iyilesme", ek: ["Gül Bahçesi'ne", "Gül Bahçesi'ni", "Gül Bahçesi'nde", "Gül Bahçesi'nin"] },
    4: { ad: "Eski Mezarlık", x: 260, z: -250, k: [1, 7, 10], tas: [260, -250], r: 15, nobet: [[216, -236, 0], [284, -292, 0], [300, -214, 0]], tunek: [300, -210, 13], duvar: [278, -296], ani: [316, -268, 0], ozel: "kapak", odul: "kalkis", ek: ["Eski Mezarlık'a", "Eski Mezarlık'ı", "Eski Mezarlık'ta", "Eski Mezarlık'ın"] },
    5: { ad: "Sisliköy", x: -330, z: 0, k: [3, 6, 8], tas: [-330, 0], r: 15, nobet: [[-288, 8, 0], [-334, -46, 0], [-350, 40, 0]], tunek: [-352, -12, 13], duvar: [-312, 10], ani: [-322, 6, 0], ozel: "sis", odul: "fisilti", ek: ["Sisliköy'e", "Sisliköy'ü", "Sisliköy'de", "Sisliköy'ün"] },
    6: { ad: "Gümüşgöl", x: 0, z: 10, k: [5, 7, 10, 11], tas: [0, 16], r: 16, nobet: [[-40, 72, 0], [42, -54, 0], [-8, -4, 24]], tunek: [-8, -4, 24], duvar: [-14, -6], ani: [14, 40, -5], ozel: "dusur", odul: "gecis", ek: ["Gümüşgöl'e", "Gümüşgöl'ü", "Gümüşgöl'de", "Gümüşgöl'ün"] },
    7: { ad: "Kervansaray", x: 330, z: -10, k: [4, 6, 9], tas: [330, -10], r: 15, nobet: [[290, -10, 0], [352, -10, 8], [330, -46, 0]], tunek: [304, -34, 13], duvar: [330, -40], ani: [346, 6, 0], ozel: "kapan", odul: "yolcu", ek: ["Kervansaray'a", "Kervansaray'ı", "Kervansaray'da", "Kervansaray'ın"] },
    8: { ad: "Değirmentepe", x: -270, z: 250, k: [2, 5, 11], tas: [-262, 262], r: 15, nobet: [[-218, 236, 0], [-286, 300, 0], [-276, 244, 0]], tunek: [-270, 250, 24], duvar: [-280, 292], ani: [-270, 250, 24], ozel: "davul", odul: "guc", ek: ["Değirmentepe'ye", "Değirmentepe'yi", "Değirmentepe'de", "Değirmentepe'nin"] },
    9: { ad: "Eski Maden", x: 270, z: 260, k: [2, 7, 11], tas: [270, 260], r: 15, nobet: [[222, 252, 0], [276, 214, 0], [312, 270, -14]], tunek: [228, 256, 10], duvar: [300, 276], ani: [318, 276, -14], ozel: "kristal", odul: "hasar", ek: ["Eski Maden'e", "Eski Maden'i", "Eski Maden'de", "Eski Maden'in"] },
    10: { ad: "Taşköprü", x: 0, z: -190, k: [1, 3, 4, 6], tas: [0, -190], r: 14, nobet: [[0, -146, 0], [0, -234, 0], [-26, -190, -12]], tunek: [9, -158, 12], duvar: [18, -190], ani: [-20, -188, -12], ozel: "dusur", odul: "akin", ek: ["Taşköprü'ye", "Taşköprü'yü", "Taşköprü'de", "Taşköprü'nün"] },
    11: { ad: "Karaçam", x: 0, z: 200, k: [2, 6, 8, 9], tas: [-15, 268], r: 14, nobet: [[-54, 238, 9], [22, 234, 9], [-14, 216, 9]], tunek: [-66, 216, 16], duvar: [8, 246], ani: [-66, 216, 0], ozel: "boru", odul: "pusu", ek: ["Karaçam'a", "Karaçam'ı", "Karaçam'da", "Karaçam'ın"] }
  },
  ev: { // yol: kuşatmanın başladığı yer, avlu: son dalgalar, arena: [x, z, r], içi 18 m düz
    1: { ad: "Kızılkale", x: 0, z: -390, k: [3, 4, 10], teras: [0, -360], yol: [0, -255], kapi: [0, -345], avlu: [0, -382], arena: [0, -415, 22], ek: ["Kızılkale'ye", "Kızılkale'yi", "Kızılkale'de", "Kızılkale'nin"] },
    2: { ad: "Uluorman", x: 0, z: 390, k: [8, 9, 11], ucurum: [-15, 300], yol: [10, 285], kapi: [0, 322], avlu: [0, 338], arena: [0, 372, 24], ek: ["Uluorman'a", "Uluorman'ı", "Uluorman'da", "Uluorman'ın"] }
  },
  oneri: { 1: [10, 4, 7, 6, 3, 5, 11, 8, 9], 2: [11, 8, 5, 6, 9, 7, 10, 3, 4] }, // yarasaların / ulumanın gösterdiği sıra
  odul: { iyilesme: 1.3, kalkisCan: 100, kalkisR: 6, fisiltiTp: 1.1, gecisSn: 2.5, yolcu: 2, guc: 1.2, hasar: 1.12, akin: -2, pusu: 3, pusuTaban: 1.5 },
  ozel: { gorus: 18, gorusGizli: 9, fener: 45, dusurM: 2.5, boruSn: 2.5, boruGrup: "5S1F", boruGelis: 8, kemerSn: 1.5, davulR: 80, davulHiz: 1.25, davulSusSn: 1.5, kristal: 9, kristalR: 5, kristalHasar: 60, kristalDenge: 60, kristalSn: 45, kokCan: 90, kokIyi: 6, kapak: 4, kapakCan: 80, kapakSn: 10, okUyari: 1.2 },
  kademe: { // sıra = s (0-8). S küçük, F savaşçı, R menzilli, H iri: HIS.md 5.1. Kurt sürüsüne karşı yazıldı; kaleye karşı S sayısı kaleS ile büyür
    nobet: [[], ["3S", "2S1F", "3S"], ["3S", "2S1F", "3S"], ["3S1F", "3S", "2S1R"], ["3S1F", "2S1F", "2S1R"], ["3S1F", "2S1F1R", "2S2F"], ["3S1F", "2S1F1R", "2S2F"], ["3S1F", "2S1F1R", "3S1H"], ["3S1F", "2S1F1R", "3S1H"]],
    dalga: [["5S", "5S1F", "5S2F"], ["5S1F", "5S1F"], ["6S1F1R", "6S2F"], ["6S2F1R", "6S2F1R1H"], ["6S3F1R", "6S2F1R1H"], ["8S2F", "6S3F2R1H"], ["8S3F", "6S4F2R1H"], ["8S3F", "5S3F2R2H"], ["8S4F", "6S3F2R2H"]],
    kaleS: { 2: 3, 3: 4, 5: 7, 6: 8, 8: 10 }, komutan: [0, 1, 1, 1, 1, 1, 1, 1, 1], komutanHamle: { 1: ["atilim", "diken"], 2: ["sicrayis", "sarsinti"] }, komutanUyariEk: 0.3,
    yoldas: [4, 4, 6, 6, 6, 6, 8, 8, 8], arka: [0, 0, 8, 10, 12, 14, 16, 18, 20], hasar: [0.7, 0.8, 0.9, 1, 1, 1.05, 1.1, 1.15, 1.2], hasarIlkVampir: 0.55
  },
  can: { komutan: 900, elci: 400, rakip: 2600, rakipPay: [0.65, 0.8, 1], lider: 12000, kafes: 60, makara: 300 },
  denge: { komutan: 240, elci: 120, rakip: 420, lider: 420 },
  tas: { adM: 90, dalgaPayi: 75, komutanEsigi: 60, komutanPayi: 25, dokunSn: 1, uyandirSn: 1, kendiSn: 4, kalanEsik: 3, tikanmaM: 45, tikanmaSn: 12, birakmaM: 110, hatirlaSn: 180 },
  renk: { hiz1: 38, r1: 120, hiz2: 95, rMax: 365, bitkiSn: 0.4, enCokDalga: 2, kameraGeri: 26, kameraYukari: 14, bakisDerece: -22, atlaSn: 2.5, topluSn: 6.3 },
  ay: { sure: 2.2, tasma: 0.12, tasmaSn: 1.3, durak: [[0, "#E8F0FF"], [0.25, "#F3E6CF"], [0.5, "#F0B98A"], [0.75, "#D85A3C"], [1, "#B3121F"]], isik: ["#C9DBFF", "#FF9A86"], isikPay: 0.7 },
  yoldas: { ilkSn: 10, enCok: 10, bekci: 3 },
  sinir: { yakinDusman: 14, yakinToplam: 24, uzak: 40 },
  firlat: { tasUzak: 24, sutunM: 45, ayYoluM: 90 },
  akin: { enAzBolge: 3, ilkBekleme: 75, araSn: 330, olayAraSn: 150, sessizSn: 75, yuruyus: 4.5, asker: 6, askerBol: 3, enAzAsker: 5, savasciPay: 0.3, bekci: 4, duelloSn: 6, sans: 0.46, sansKomsu: 0.04, sansUst: 0.64, elciSn: 30, korumaSn: 240, enCok: 5, enUzak: 330, pusuTp: 1.5, sicakSn: 600, sicakNobet: "3S1F", sicakDalga: "6S2F" },
  sefer: { enAzBolge: 2, araSn: 330, asker: 6, savasSn: 90, yipranmaSn: 360, eksiNobet: 1, ekYoldas: 2 },
  cagri: { davetSn: 100, davetSure: 90, okM: 120, isinM: 140 },
  isler: { kafes: { bolgeden: [1, 5, 7] }, kosu: { yol: [[8, 5], [11, 6], [7, 4], [10, 3], [9, 7]], altinSn: [30, 28, 26, 26, 28], halka: 12 }, geyik: { enAzBolge: 3, araSn: 720, kovalaSn: 40, hizPay: [0.9, 1.05], iziSn: 180, iziHiz: 1.15 }, tasma: { araSn: 540, sure: 60, hasar: 1.3, dolum: 2 }, rakip: { bolgeden: [2, 6], r: 14, ikinciGuc: { 1: "S4", 2: "P4" } } },
  bul: { elSn: 2, fener: 7, fenerSn: 40, tasSn: 300, pencere: 24, kargaSn: 180, atesSn: 8, kanatM: 24, kanatUcusM: 90, ezgi: 5, fiskiyeSn: 20, fiskiyeM: 30, siluetM: 150 },
  tp: { S: 2, F: 6, R: 5, H: 15, komutan: 40, elci: 25, bolge: 100, bolgeArtis: 10, geriAlma: 50, akin: 60, kafes: 60, kosu: 40, kosuAltin: 80, hatira: 35, geyik: 80, rakip: [70, 90, 120], tutulma: 150, kusatma: 40 },
  seviye: { esik: [0, 110, 330, 590, 880, 1200, 1550, 1930, 2340, 2900, 3700, 4800, 6000], can: 0.035, hasar: 0.03 }, // 1-13. seviyenin toplam tecrübesi; her yeni seviye bir kart
  gucAc: { guc1: 1, guc2: 3, ulti: 0, ultiEsik: 100, ultiTutulma: 70 }, // kaç bölgeden sonra açılır
  zorluk: { bas: 1, enAz: 0.85, enCok: 1.15, temiz: 0.03, dusme: -0.05, bolgeIci: 0.85, bolgeIciEnCok: 3 },
  guc: { // hasar ve denge HIS.md birimiyle; r: metre, sn: saniye, bekle: yeniden dolma
    K1: { can: 8, iri: 30 }, K2: { isirik: 35, yudum: 14, r: 5, korku: 1.5 }, K3: { pay: 0.5, enCok: 35 }, K4: { r: 5, hasar: 30, denge: 22, enCok: 10, can: 2 },
    S1: { hak: 3, hasar: 10, yavas: 30, sn: 2 }, S2: { kanat: 9, r: 4 }, S3: { bekle: 6, sn: 3, r: 7, hasar: 24, patlaR: 3 }, S4: { sn: 3, hiz: 1.6, hasar: 10, denge: 8, her: 0.5, bekle: 18 },
    G1: { adet: 2, her: 3, hasar: 8, r: 12 }, G2: { boy: 14, enCok: 8, havada: 1.4 }, G3: { yoldas: 2, hasar: 1.4 }, G4: { r: 7, sn: 8 },
    P1: { hasar: 4, sn: 4, kat: 3 }, P2: { denge: 1.3 }, P3: { esik: 40, atilma: 5, hasar: 1.3 }, P4: { boy: 8, en: 2, hasar: 32, denge: 30 },
    A1: { eksi: 12 }, A2: { can: 20, sn: 4 }, A3: { solukSn: 7, geri: 18 }, A4: { esik: 20, sn: 4, r: 8, can: 25, bekle: 90 },
    U1: { kurt: 4, sn: 14 }, U2: { pay: 3, r: 15, enCok: 24 }, U3: { yoldas: 2, hasar: 1.25 }, U4: { sonra: 1.5, kurt: 6, hasar: 30, r: 3, her: 5 }
  },
  golGecesi: { bolge: 4, sn: 58, atlaSn: 2, rakipSn: 34, dususSn: 46, dalgaAra: 0.35 },
  tutulma: { bolge: 5, kararmaSn: 6, gecisM: 350, evDusman: "8S4F", liderCanTabani: 0.8, sahneSn: 45, dusukCan: 30, kalkSn: 2, ultiSn: 25, temizlik: "16S4F", temizlikCan: 0.5, isinAra: 0.4 },
  kusatma: { gerekli: 7, yakin: 8, uzak: 24, isinAra: 0.9, okAra: 2.4, okR: 2.5, yolGrup: ["6S2F", "5S3F1R"], makara: 2, makaraX: 18, makaraGrup: "3S2F", avlu: ["8S4F", "6S3F2R2H"], sekizinci: 1, dokuzuncu: 0.9 },
  lider: { // uyari: şeklin görünmesinden ilk vuruşa kadar. ara: ilk vuruşa göre öteki vuruşlar. hasar: tam canın yüzdesi. acik: sana kalan boşluk. mor: durdurulamaz. dizi: evre evre hamle sırası
    faz: [1, 0.65, 0.30], fazIyilesme: 40, bitirici: 0.35, ara: 0.9,
    1: { ad: "Lâl Hatun", boy: 1.15, hamle: {
      ucadim: { klip: "sword-regular-combo", uyari: 0.9, ara: [0, 0.5, 1.3], hasar: [7, 7, 12], menzil: 3.6, aci: 120, acik: 1.4 },
      atilim: { klip: "sword-dash-rm", uyari: 0.8, ara: [0], hasar: [15], menzil: 14, en: 1.6, acik: 1.2, sutunSersem: 2.5 },
      diken: { klip: "spell-simple-enter", uyari: 1.0, ara: [0], hasar: [6], adet: [5, 7, 9], aci: [70, 90, 110], hiz: 13, acik: 1.5 },
      sis: { klip: "dodge-back-rm", uyari: 0.6, ara: [], hasar: [], mesafe: 8, acik: 0.3 },
      gul: { klip: "levitate-idle", uyari: 1.0, ara: [], hasar: [], adet: 3, can: 60, koruma: 0.2, denge: 140, acik: 0.5 },
      ayna: { klip: "run-stealth", uyari: 1.2, ara: [0, 1.1, 2.2, 3.3], hasar: [10, 10, 10, 10], kopya: 3, bulma: 0.6, sersem: 4.5, acik: 1.0 },
      ay: { klip: "levitate-entrance", uyari: 1.9, ara: [0], hasar: [28], mor: 1, supurme: 270, sure: 4.5, sutun: 4, sersem: 5.5, acik: 0 } },
      dizi: [["ucadim", "atilim", "ucadim", "diken", "sis"], ["gul", "atilim", "ayna", "ucadim", "diken", "atilim"], ["ay", "atilim", "ucadim", "diken", "sis", "atilim", "ucadim"]] },
    2: { ad: "Karayel", boy: 1.8, hamle: {
      pence: { klip: "zombie-scratch", uyari: 0.85, ara: [0, 0.55], hasar: [9, 9], menzil: 4.2, aci: 140, acik: 1.3 },
      sicrayis: { klip: "jump-attack", uyari: 1.3, ara: [0], hasar: [15], mor: 1, menzil: 16, r: 3.2, kilit: 0.35, acik: 1.7 },
      sarsinti: { klip: "attack-ground-pound", uyari: 1.1, ara: [0], hasar: [12], mor: 1, halka: 18, hiz: 12, acik: 1.6 },
      uluma: { klip: "zombie-yell", uyari: 1.6, ara: [], hasar: [], kurt: 4, kesVurus: 3, acik: 1.6 },
      kosu: { klip: "zombie-run", uyari: 1.2, ara: [0], hasar: [17], mor: 1, menzil: 28, hiz: 18, bulma: 0.55, sersem: 4.5, acik: 1.3 },
      ruzgar: { klip: "zombie-yell", uyari: 1.4, ara: [0], hasar: [8], mor: 1, sure: 5, itme: 4, acik: 2.0 },
      aydusu: { klip: "land-three-point", uyari: 1.4, ara: [0, 0.7, 1.4], hasar: [12, 12, 15], mor: 1, r: 3.6, sersem: 5.0, acik: 0 } },
      dizi: [["pence", "sicrayis", "pence", "sarsinti"], ["uluma", "kosu", "pence", "sarsinti", "kosu", "sicrayis"], ["ruzgar", "sicrayis", "pence", "aydusu", "pence", "kosu"]] }
  },
  rakipGuc: { K4: { uyari: 0.6, r: 5 }, S4: { sn: 2, her: 12 }, G4: { uyari: 1, r: 6 }, P4: { uyari: 0.8, boy: 12 }, A4: { esik: 25 }, U4: { uyari: 0.9 } }, // ikinci seferde rakip: ilk kahramanın büyük güçleri
  gece: { kayip: 3, dusmanArtis: 0.08, olayAra: 0.6, sampiyonHamle: 2, huy: { kanYagmuru: { iyilesme: 2, izin: 1 }, sessiz: { yoldas: 0, pusu: 4 }, devAy: { dolum: 2 }, kalabalik: { S: 1.5 }, korSis: { gorus: 25 }, elciler: { araSn: 120, tp: 2 } } }
};
```

## 9. What was tested, what was not, what to cut first
Simulated with this data (1500 campaigns per cell, minutes; fight speed and defeat rates derived from the simulation in `HIS.md` 4.12, side activities are assumptions; a beginner falls about 5 times as Zifir, 2 times as Ayaz, an average player 0-1 times):

| | Straight, 7 regions | Mixed, 8 | Everything, 9 |
|---|---|---|---|
| Beginner | 54 | 65 | 79 |
| Average | 41 | 50 | 61 |
| Expert | 36 | 42 | 51 |
| Level at the siege | 9 | 10 | 11 |

Real players stop and look around, so expect 10-15 % more. Tools in the same scratchpad, folder `kd_savas_tools`: `denetle.js` checks this file (clips, tables against the data block, save example) and writes the block to `belgeden.js`; `node sim2.js ./belgeden.js` and `node lider_sim2.js ./belgeden.js` rerun the numbers. The model proves travel, fight lengths, XP, raid counts and leader length. It does **not** prove that a fight feels good or that `z` settles in the right place. Check on a real phone: every capture after the first between 2:30 and 4:30 · 2-4 raids · no moment longer than 40 s without a sign of where to go · 24 near fighters in Kervansaray at 60 fps · a tester can say after region 2 how a stone is taken.

**If a region feels short or long:** one wave of 6S2F or one post more or less = about 15 s per region, 2 min per campaign; one `F` in every wave = 8 s; the captain's health hardly matters (400 points = 5 s). If the leader drags, change `can.lider`, never the warnings.

**Cut in this order if time runs out:** 1 Ay Geyiği (the only extra model) · 2 Bitmeyen Gece · 3 runs · 4 the background battle · 5 cages. **Never cut:** the colour wave, the 3 x 3 board, the fires as return points, the Elçi, the rival, Göl Gecesi and the eclipse, the flowers.
