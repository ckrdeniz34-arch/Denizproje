# Görüntü sınavı (26 Aralık 2026)

Her kusurun nasıl bulunduğu ve denenmiş çaresi. 0-12 arası işlendi (12: dip gölgesi yalnız biraz güçlendi).

## 0. While flying, every contour of a near object against a brighter or darker background gets a second thin dark line and a bright line beside it (arch against the sky, nest rock, castle walls).
- dosya: js/10-cizer.js (P.taa, block 'uT2.w > .5', switch C.taaEski)
- çare: Cause: the raw samples of the previous frame are put into the clip box at places the near object has just uncovered; there they are the colour of that object, so its ghost survives. Switching taaEski off is not good: flickering pixels in a still castle view rise from 81 to 244. Tested cure: use the four old samples only if one of them lies inside the present box, and not at all if something nearer stands both 3 and 7 px away. Result 8.4 %, thin things as calm as before. Exact texts: /tmp/claude-0/s/783266936784/scratchpad/ej/sinav/goz/care.py no 1 (without --uygula it only checks; every text fitted the sources of 06:36).

## 1. The orange light of the braziers at the castle jumps on and off: whole wall and gate areas brighten or go dark from one frame to the next, 11 to 21 times a second.
- dosya: js/10-cizer.js (KK.Isik, I.topla)
- çare: The flames flicker, so fires of nearly equal weight swap places every few frames. Tested cure: a fire chosen in the last frame gets 1.6 times its weight. Measured afterwards: 0, 4 and 7 changes in the same three flights. care.py no 2. Fading a light in and out over about 0.3 s would hide the few real changes too.

## 2. Film 'Ejder Kıran': in the first quarter second after the cut the war machine with its crew whips round, and the picture breaks into coloured double men and beams.
- dosya: js/52-film.js (gol_patron.basla) and js/26-arac.js (A.ayar, damping of o.ny in A.adim)
- çare: Set the drawn angle at once at the cut: a field 'hemen' in A.ayar that copies nisanY/nisanE into ny/ne, called in basla(). Tested: sharp from the first frame. care.py no 3.

## 3. Last film, close-up of the newborn in the egg: at about 11.45 s its head suddenly wrings round, throat on top and eyes one above the other, and stays like that until the cut at 11.75 s.
- dosya: js/52-film.js (gol_son, shot s 10.05), js/28-yavru.js (dogumAdim, bakSerbest), js/21-ejder-hareket.js (etrafaBak)
- çare: All inputs are constant at that time (yunus 1.02, sahlan 1, bak neutral). Most likely cause: without a given target the perched dragon looks about at random up to 77 deg to the side, which twists the neck when the body is pitched up. Tested cure: give the newborn a target in this shot (the camera) and clear it at 11.75 s. It then looks at the player with a tilted head: /tmp/claude-0/s/783266936784/scratchpad/ej/sinav/goz/tekrar/n3_son.jpg. The tilt is about 50 deg; soften it if you find it too much. care.py no 4.

## 4. In the films the lens blur leaves a dark blue and purple halo round the dragon's head against the sky and a smeared red trail behind the running hatchling.
- dosya: js/52-film.js (mercekKur, history clamp with t1, t2, sg)
- çare: The box that limits the old frame is built from all taps, including those rejected because they belong to the sharp body in front; so the body's dark colour is allowed in the sky. Tested cure: count a tap in t1/t2 only with its own weight v, and take more of the new frame where the old one was clipped. Halo gone, trail gone. care.py no 5.

## 5. Every explosion begins as a see-through disc with a sharp edge, and near the ground this disc is cut off along a dead straight horizontal line.
- dosya: js/17-parcacik.js (FSK, tip 3 'parıltı'; mK) called from js/18-efekt.js E.patla (parilti)
- çare: The glow card (17 m) is tested hard against the depth and is discarded at k <= .002, which is still bright because its colour is about 20. Tested cure: subtract .0022 from k and multiply by yumusak(5.), with KK.GL.derin in front of FSK: /tmp/claude-0/s/783266936784/scratchpad/ej/sinav/goz/tekrar/cure_yak.png. care.py no 6. The flame cards still have a rather flat bottom on the ground; a larger 'yum' for D.pat, D.patK and D.barut should help (not tested).

## 6. Opening film, take-off shot (about 15 to 16.3 s): the left edge of the nest ledge is a smooth pale band with streaks, like a planed board, beside detailed rock.
- dosya: js/13-arazi.js (terrain FS, 'float dik')
- çare: The steep normal selects the wall projection, whose texture is stretched on a flat mesh. Tested cure: dik = smoothstep(.80, .60, max(N0.y, smoothstep(.80, .97, Ng.y))). care.py no 7. I checked only the nest; look once at other cliff edges from above for visible triangle borders.

## 7. A yellow tree, a small fir and eight bushes grow through the stone steps of the causeway in front of the castle gate.
- dosya: js/15-bitki.js (yerlestir, 'yasak' covers only the castle rectangle) with veri/kale_gol.json (5 x 'rampa', ileri 102 to 182)
- çare: The castle rectangle ends 100 m from its centre and the ramp starts at 92 m. Tested cure: after planting, on map 'gol' only, for (let z = -1140; z <= -1036; z += 8) KK.Bitki.ac(-60, z, 7.5). Result: /tmp/claude-0/s/783266936784/scratchpad/ej/sinav/goz/n3/merdiven.png. Do not add a 'yasak' rectangle: it would use other random numbers and change the whole forest. Not in care.py.

## 8. On the whole flight home the egg in the claws is smeared and has a pale see-through second shell beside it, while the dragon around it is sharp.
- dosya: js/26-arac.js (egg material YFS; carried things are missing from the motion scene C.sahne.hiz)
- çare: Only the dragons write motion vectors (js/20-ejder.js), so the filter and the motion blur treat the egg as part of the landscape. Clean fix: draw whatever is held in the claws into the 'hiz' scene with C.hizMalzeme. Tested stopgap: cikT(..., .85) in the egg shader removes the pale double, but the motion streaks remain: /tmp/claude-0/s/783266936784/scratchpad/ej/sinav/goz/tekrar/cure_yum.png. care.py no 9. Barrels, rocks and soldiers in the claws should show the same, I did not photograph them.

## 9. On the 'Yuva' screen the dragon floats: the soles of all four feet hang above the rock and its shadow starts a little away from the paws.
- dosya: js/20-ejder.js (taban 3.1) and js/91-oyun.js:38 (sahneKur, yv.y + 3.1); the films use the same height
- çare: Lower the perched height by about 0.12 m in all places that use 3.1, so that the claws dig in and the soles touch. Not tested; check the last film too, where the chin has to meet the egg.

## 10. When the target is up to the right, the arrow's metres lie on the hint line and neither can be read ('135 m' on 'Kepenk açılınca ateş topu at').
- dosya: js/50-hud.js (isaretCiz: avoids goal text, boss bar, subtitle and claw button, but not the hint .ip)
- çare: Treat the hint box like the boss bar: if arrow or metres would touch .ip while it is visible, hide the metres (they also stand at the top left) or push the mark above the line.

## 11. The mist at the foot of the waterfall behind the castle is one dense white lump with straight sides, much brighter than the shaded cliff behind it.
- dosya: js/13-arazi.js (selaleKur: 22 cards at 'dip', strength .42; FSP: yumusak(3.5))
- çare: Too many strong cards lie on one spot, so the mist saturates and shows the card borders where it meets the wall and trees. Lower the strength to about .2, spread the cards wider and fade over 8 to 10 m instead of 3.5. Not tested.

## 12. In the shaded castle yard carts, barrels and soldiers seem to float, because hardly any contact shadow lies under them.
- dosya: js/10-cizer.js (P.dip, A.dip .75)
- çare: Make the contact shading stronger or wider where no sun reaches, or put a soft dark patch under carts, machines and units there.
