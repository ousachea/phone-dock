# 55" TV rolling stand (v21): power strip, modem and Wi-Fi up top, facing in

v21 moves the electronics up behind the TV, onto the **inner** sides of the posts, facing inward. The model is in `tv_stand_v21.forma`.

| Where | What | How it's held |
|---|---|---|
| **Right post, inner side** (90–143 cm up) | **6-outlet power strip**, outlets facing in | A 2 mm stainless **top bracket** with two back tabs that wrap the tube pair where the bar through-bolts pass, so those bolts clamp it (no extra screws) |
| **Left post, inner side** | **Modem**, with the **Wi-Fi router** above it. Only the router's antennas rise above the TV | The same bracket, mirrored |
| **Across the top** | Clip-on cable channel between the two brackets, behind the hangers, carrying the modem and router cables to the strip | Clips on |
| **Back of each back tube**, **right back leg** | Clip-on channels (tray cables up, wall cord down) and the leg conduit, as in v20 | Clip on |

**Power cord route:** the strip's own cord leaves its bottom end and enters the right back-tube channel through a notch in the channel's side. It runs down the channel and out through a second notch into the conduit along the right back leg. It comes out at the foot, next to the caster, and runs along the floor to the wall plug. Nothing hangs loose.

**Universal mounting holes:** each bracket plate has a grid of **5.5 × 70 mm slots every 20 mm**, over its full 53 cm height. M4/M5 or #8 screws with nuts go in at any horizontal spacing, in 20 mm vertical steps, to take most power strips', modems' and routers' keyhole or screw mounts. Swap devices without drilling.

- **Screws:** the bar through-bolts are now **M8 × 140**, because they also pass the bracket's back tab into a clinch nut. The frame joints go back to M8 × 90. The total is still 14.
- **Parts:** 22. The tray channel is gone, a top channel is added, and the router left the tray, so the tray holds just the PS5.

![iso](tv_stand_v21_iso.png) ![back](tv_stand_v21_back.png)

## The frames

| | Front frame (×2) | Back frame (×2) |
|---|---|---|
| Tube | Ø42.4 × 2 mm 304 stainless, polished | Same |
| Post section | 825 mm straight up, the front half of the post | 825 mm, the back half |
| Bend | 90 mm centreline radius, about 57° | 90 mm radius, about 51° |
| Leg | 585 mm straight, 33° below horizontal, splayed out sideways | 506 mm straight, 39° below horizontal, splayed out sideways |
| Cut length before bending | about 1,400 mm | about 1,325 mm |
| Foot | Round boss, Ø30 mm, with an M12 thread for the caster | Same |

The bend isn't flat: each leg also swings 100 mm outward sideways. A CNC tube bender handles this easily, but give the shop the 3D model. Making all four frames from the same jig keeps the two sides matching.

## Joining the two frames: 2 screws per side, each doing two jobs

Both are **M8 × 90** socket cap screws running front to back through both tubes, heads at the front.

| Screw | Height | What it clamps | Second job |
|---|---|---|---|
| Bottom | 525 mm, just above the bends | Tray front tab, front tube, back tube, tray back tab (clinch nut) | Holds the tray. The two tabs wrap the tube pair, so the tray can't twist |
| Top | 713.5 mm | Front tube and back tube, into a rivet nut in the back tube's back wall | Joins the frames |

**The tray's ears:** each tray side wall rises 55 mm, by the posts, into an ear. The ear has two folded tabs, one across the front of the front tube and one across the back of the back tube, both 40 mm tall. They're part of the same folded sheet as the tray, so they add no extra parts.

## Screws: 14, every one clamping two or more parts

| Screw | Count | Size | Clamps |
|---|---|---|---|
| Bottom frame joint | 2 | M8 × 90 | Front frame + back frame + tray |
| Top frame joint | 2 | M8 × 90 | Front frame + back frame |
| Bar through-bolts | 4 | M8 × 140 | Crossbar or lower rail + front frame + back frame + top bracket |
| Hanger lock tab | 2 | M8 × 16 | Hanger + lower rail |
| Tilt pivot | 2 | M8 × 16 | Hanger + TV arm |
| Tilt lock | 2 | M8 × 16 | Hanger + TV arm |


## Parts (22)

| Part | Qty |
|---|---|
| Front frame (bent tube) | 2 |
| Back frame (bent tube) | 2 |
| Console tray | 1 |
| Top bracket, universal slots (strip right, modem + Wi-Fi left) | 2 |
| Clip-on cable channel (2 posts + top) | 3 |
| Leg conduit | 1 |
| PC bracket | 1 |
| Crossbar, Ø38.1 × 1000 | 1 |
| Lower rail, Ø38.1 × 869 | 1 |
| Hanger | 2 |
| TV arm | 2 |
| Stem caster | 4 |

Not supplied: the devices and the power strip.

## Assembly

1. **Casters:** screw one into the foot of each frame, by hand.
2. **Sides:** stand a front frame and a back frame together and fit the **top** joint screws.
3. **Tray:** lower it between the two sides so its ears wrap the tube pairs. Then fit the **bottom** joint screws, which hold the frames and the tray in one go.
4. **Bars and top brackets:** hold each top bracket against the inner side of its post, its tabs behind the back tube. Hold the crossbar and lower rail against the front of the posts and fit the 4 M8 × 140 through-bolts, which go through the bar, both tubes and the bracket tab.
5. **PC bracket:** hook it over the crossbar between the hangers' places, so its front wall rests against the lower rail.
6. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 4 tilt screws.
7. **Devices and cables:** put screws into the bracket slots to match each device's mounts. Hang the power strip on the right bracket and the modem and router on the left. Clip on the channels and the leg conduit, lay the cables in, and snap the lids shut.

## Things to know

- **Load on the crossbar:** it now carries the TV (about 15 kg) plus the PC (about 5–8 kg). Check the crossbar and its two through-bolts for about 25 kg with a safety factor.
- **Heat:** the PC bracket floor is vented. Point the PC's exhaust up or backward, not at the TV, the modem or the router.
- **Wi-Fi:** the router sits on the front right of the tray, clear of the frame. Keep its antennas upright.
- **Power strip:** use one with overload protection. Its outlets face in, toward the PC; there's about 12 cm for plugs.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v21_iso.png --view iso tv_stand_v21.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v21_preview.glb tv_stand_v21.forma
python3 make_preview.py v21
```
