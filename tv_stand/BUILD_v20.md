# 55" TV rolling stand (v20): power strip and modem on the posts, cables along the frame

v20 is v19 (wider, no sleeves, fixed height) with the cable spine gone. The model is in `tv_stand_v20.forma`.

| Where | What | How it's held |
|---|---|---|
| **Right post, outer side** (50–105 cm up) | **6-outlet power strip**, standing upright, outlets facing out sideways | A 2 mm stainless **bracket** whose tabs wrap the tube pair at both frame joints, so the two joint screws clamp it. The strip is held by two hook-and-loop straps through slots |
| **Left post, outer side** | **Modem**, on its own keyhole mounts | The same bracket, mirrored |
| **Back of each back tube** (56–142 cm) | Clip-on **cable channel**, 30 × 22 mm with a snap-off lid. TV and PC cables run down it; tray cables run up it | Clips onto the tube, no screws |
| **Back of the tray** | Clip-on channel, 76 cm, carrying the modem cable across to the power strip | Clips on |
| **Right back leg** | Ø22 mm split **conduit** for the strip's wall cord, which leaves near the caster | Clips along the leg |

- **Screws:** the bottom frame joints are now **M8 × 100**, because they also pass through the bracket's tabs. The total is still 14 screws.
- **Parts:** 22 in all: the two brackets, three channels and the leg conduit replace the spine and its cover.

![iso](tv_stand_v20_iso.png) ![back](tv_stand_v20_back.png)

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

Both run front to back through both tubes, heads at the front, and both also pass through the side bracket's tabs into a clinch nut in its back tab: the bottom one is **M8 × 100** (it also passes the tray's tabs), the top one **M8 × 90**.

| Screw | Height | What it clamps | Second job |
|---|---|---|---|
| Bottom | 525 mm, just above the bends | Bracket front tab, tray front tab, front tube, back tube, tray back tab, bracket back tab (clinch nut) | Holds the tray and the side bracket. The tabs wrap the tube pair, so neither can twist |
| Top | 713.5 mm | Bracket front tab, front tube, back tube, bracket back tab (clinch nut) | Joins the frames and holds the side bracket |

**The tray's ears:** each tray side wall rises 55 mm, by the posts, into an ear. The ear has two folded tabs, one across the front of the front tube and one across the back of the back tube, both 40 mm tall. They're part of the same folded sheet as the tray, so they add no extra parts.

## Screws: 14, every one clamping two or more parts

| Screw | Count | Size | Clamps |
|---|---|---|---|
| Bottom frame joint | 2 | M8 × 100 | Front frame + back frame + tray + side bracket |
| Top frame joint | 2 | M8 × 90 | Front frame + back frame + side bracket |
| Bar through-bolts | 4 | M8 × 130 | Crossbar or lower rail + front frame + back frame |
| Hanger lock tab | 2 | M8 × 16 | Hanger + lower rail |
| Tilt pivot | 2 | M8 × 16 | Hanger + TV arm |
| Tilt lock | 2 | M8 × 16 | Hanger + TV arm |


## Parts (22)

| Part | Qty |
|---|---|
| Front frame (bent tube) | 2 |
| Back frame (bent tube) | 2 |
| Console tray | 1 |
| Side bracket (strip right, modem left) | 2 |
| Clip-on cable channel (2 posts + tray) | 3 |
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
2. **Sides and brackets:** stand a front frame and a back frame together, hold the side bracket against the outer side (power-strip bracket on the right, modem bracket on the left), and fit the **top** joint screws through the bracket tabs and both tubes.
3. **Tray:** lower it between the two sides so its ears wrap the tube pairs. Then fit the **bottom** joint screws (M8 × 100), which hold the frames, the tray and the bracket in one go.
4. **Bars:** hold the crossbar and lower rail against the front of the posts, with their shoes on the tubes, and fit the 4 M8 × 130 through-bolts.
5. **PC bracket:** hook it over the crossbar between the hangers' places, so its front wall rests against the lower rail.
6. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 4 tilt screws.
7. **Devices and cables:** strap the power strip to the right bracket and hang the modem on the left one. Clip the channels onto the back tubes and the tray, and the conduit onto the right back leg. Lay each cable in, then snap the lids shut.

## Things to know

- **Load on the crossbar:** it now carries the TV (about 15 kg) plus the PC (about 5–8 kg). Check the crossbar and its two through-bolts for about 25 kg with a safety factor.
- **Heat:** the PC bracket floor is vented. Point the PC's exhaust sideways or up, not at the TV's back.
- **Wi-Fi:** the router sits on the front right of the tray, clear of the frame. Keep its antennas upright.
- **Power strip:** use one with overload protection; its outlets face sideways, so leave about 10 cm clear beside the right post for plugs.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v20_iso.png --view iso tv_stand_v20.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v20_preview.glb tv_stand_v20.forma
python3 make_preview.py v20
```
