# 55" TV rolling stand (v15): every screw does double duty

v15 is v14 with **every screw clamping two or more parts**, so the stand needs **14 screws instead of 18**:

- **Bottom frame screw:** it clamps the front frame, the back frame and the tray. The tray's side walls rise into ears with tabs that wrap the tube pair, and the screw passes through both tabs. That replaces the 4 separate tray screws.
- **Top frame screw:** it joins the two frames, and its head is the sleeve's **bottom stop**. With the pin out, the TV can't drop below the lowest setting.

Still one 6 mm Allen key, and now **no loose nuts**: every screw threads into a clinch nut or rivet nut. The model is in `tv_stand_v15.forma`.

| With TV | Joint close-up (sleeve at its lowest) | Frame | Side, tilted 12° |
|---|---|---|---|
| ![iso](tv_stand_v15_iso.png) | ![joint](tv_stand_v15_joint.png) | ![frame](tv_stand_v15_frame.png) | ![side](tv_stand_v15_tilt_down.png) |

- **Footprint:** 800 × 900 mm at the casters.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Interactive 3D view:** `tv_stand_v15_preview.html`. Hover over a part for details, click the TV to tilt it, and click **Take apart** to see how it goes together.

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

Both are **M8 × 90** socket cap screws running front to back through both tubes, with the heads at the front.

| Screw | Height | What it clamps | Second job |
|---|---|---|---|
| Bottom | 525 mm, just above the bends | Tray front tab, front tube, back tube, tray back tab. It threads into a clinch nut pressed into the back tab | Holds the tray. The two tabs wrap the tube pair, so the tray can't twist |
| Top | 713.5 mm | Front tube and back tube. It threads into a rivet nut in the back tube's back wall | Its head sticks out 8 mm in front of the post, right at the sleeve's lowest position (720 mm), so the sleeve rests on it. If the pull pin is out, the TV stops there instead of dropping |

**The tray's ears:** each tray side wall rises 55 mm, by the posts, into an ear. The ear has two folded tabs, one across the front of the front tube and one across the back of the back tube, both 40 mm tall. They're part of the same folded sheet as the tray, so they add no extra parts.

## Sleeve

Because the post is now two tubes side by side, the sleeve is an **obround** tube, 49 × 92 mm, 1.65 mm wall. It slides over the pair with about 1.7 mm of play. Because the post isn't round, the sleeve **can't spin**, which fixes the turning problem v13 had. The pull pin goes in from the back through both tubes, which have holes every 50 mm.

## Screws: 14, every one clamping two or more parts

| Screw | Count | Size | Clamps |
|---|---|---|---|
| Bottom frame joint | 2 | M8 × 90 | Front frame + back frame + tray |
| Top frame joint | 2 | M8 × 90 | Front frame + back frame; its head is the sleeve stop |
| Saddle screws | 4 | M8 × 16 | Crossbar or lower rail + sleeve |
| Hanger lock tab | 2 | M8 × 16 | Hanger + lower rail |
| Tilt pivot | 2 | M8 × 16 | Hanger + TV arm |
| Tilt lock | 2 | M8 × 16 | Hanger + TV arm |

The pull pins also pass through three parts each: the sleeve and both frame tubes.

## Parts (20)

| Part | Qty |
|---|---|
| Front frame (bent tube) | 2 |
| Back frame (bent tube) | 2 |
| Console tray | 1 |
| Sleeve (obround) | 2 |
| Crossbar, Ø38.1 × 800 | 1 |
| Lower rail, Ø38.1 × 669 | 1 |
| Hanger | 2 |
| TV arm | 2 |
| Stem caster | 4 |
| Pull pin | 2 |

## Assembly

1. **Casters:** screw one into the foot of each frame, by hand.
2. **Sides:** stand a front frame and a back frame together and fit the **top** joint screw. Repeat for the other side.
3. **Tray:** lower it between the two sides so its ears wrap the tube pairs. Then fit the **bottom** joint screws, which hold the frames and the tray in one go.
4. **Carriage:** slide the sleeves down over the tube pairs and screw in the pull pins. Drop the crossbar and rail into the saddles and fit 4 screws.
5. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 4 tilt screws.

## Things to know

- **Top screw as a stop:** the sleeve rests on the screw head only at the lowest setting. At other heights the pull pin carries the load and the screw just joins the tubes. The two frame screws are 188 mm apart.
- **Tray fit:** the tray's tabs and ears clear the tubes by only 0.2 mm, so they should be folded to fit snugly. When the bottom screw is tightened, it pulls the tabs onto the tubes.
- **Strength:** I haven't calculated it. Two Ø42.4 × 2 tubes side by side are stiffer front to back than v13's single 2" post and similar side to side. The bends are where the load concentrates, so have the fabricator confirm the design for a 15 kg TV plus the stand's own weight.
- **Bending stainless:** 304 tube work-hardens. A 90 mm radius on Ø42.4 tube (about 2 × the diameter) is a normal mandrel bend. Polish after bending.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v15_iso.png --view iso tv_stand_v15.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v15_preview.glb tv_stand_v15.forma
python3 make_preview.py v15
```
