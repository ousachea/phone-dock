# 55" TV rolling stand (v14): two bent-tube frames per side

In v14 each side of the stand is **two parts: a front frame and a back frame**. Each frame is **one bent tube**. It stands up as half of the post, bends at the junction, and runs straight down to its caster as the leg. The two tubes stand side by side to form the post and are joined by **two screws, one at the bottom and one higher up**. All tubes are round 304 stainless, polished. Everything above the tray works as in v13: height, tilt, and one 6 mm Allen key. The model is in `tv_stand_v14.forma`.

| With TV | One side | Frame | Side, tilted 12° |
|---|---|---|---|
| ![iso](tv_stand_v14_iso.png) | ![leg](tv_stand_v14_leg.png) | ![frame](tv_stand_v14_frame.png) | ![side](tv_stand_v14_tilt_down.png) |

- **Footprint:** 800 × 900 mm at the casters.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Interactive 3D view:** `tv_stand_v14_preview.html`. Hover over a part for details, click the TV to tilt it, and click **Take apart** to see how it goes together.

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

## Joining the two frames: 2 screws per side

The front and back tubes touch along the post. Two M8 screws go straight through both tubes, front to back, with the heads on the front and nuts or rivet nuts at the back:

- **Bottom screw:** 45 mm above the bend, at 495 mm from the floor.
- **Top screw:** at 690 mm, just below the lowest the sleeve ever goes (720 mm), so the sleeve never hits it.

Above that, the sleeve wraps both tubes and holds the tops together.

## Sleeve

Because the post is now two tubes side by side, the sleeve is an **obround** tube, 49 × 92 mm, 1.65 mm wall. It slides over the pair with about 1.7 mm of play. Because the post isn't round, the sleeve **can't spin**, which fixes the turning problem v13 had. The pull pin goes in from the back through both tubes, which have holes every 50 mm.

## Screws: 18 M8 socket cap (14 × M8 × 16, plus 4 × M8 × 90 for the frame joints, which pass through both tubes)

| Where | Count |
|---|---|
| Frame joints (bottom + top, each side) | 4 |
| Tray into the frame tubes (one per tube) | 4 |
| Crossbar and rail into the sleeve saddles | 4 |
| Hanger lock tabs | 2 |
| Tilt pivots and tilt locks | 4 |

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
2. **Sides:** stand a front frame and a back frame together and fit the 2 joint screws. Repeat for the other side.
3. **Tray:** set it between the two sides and fit 4 screws, one into each tube.
4. **Carriage:** slide the sleeves down over the tube pairs and screw in the pull pins. Drop the crossbar and rail into the saddles and fit 4 screws.
5. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 4 tilt screws.

## Things to know

- **Height of the top screw:** it can't go right at the top of the post, because the sleeve slides over that area. So it sits at 690 mm, just below the sleeve's lowest position, and the sleeve holds the tube tops together. The two screws are 195 mm apart.
- **Tray gap:** the tray now sits only about 0.5 mm from the tubes. Its four screws pull it against them, so the shop should check that fit.
- **Strength:** I haven't calculated it. Two Ø42.4 × 2 tubes side by side are stiffer front to back than v13's single 2" post and similar side to side. The bends are where the load concentrates, so have the fabricator confirm the design for a 15 kg TV plus the stand's own weight.
- **Bending stainless:** 304 tube work-hardens. A 90 mm radius on Ø42.4 tube (about 2 × the diameter) is a normal mandrel bend. Polish after bending.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v14_iso.png --view iso tv_stand_v14.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v14_preview.glb tv_stand_v14.forma
python3 make_preview.py v14
```
