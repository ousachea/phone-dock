# 55" TV rolling stand (v8): 12 parts, 10 screws

v8 works the same as v7: square tube, height adjustment, a tilting hook-on TV mount, and a console tray. The difference is that the metal shop welds everything that never comes apart. You get **12 parts and 10 screws** to put together with **one 6 mm Allen key**, down from about 40 parts and 78 screws in v7. The model is in `tv_stand_v8.forma`.

| Kit | Built (frame) | With TV, tilted 12° |
|---|---|---|
| ![kit](tv_stand_v8_kit.png) | ![frame](tv_stand_v8_frame.png) | ![tilt](tv_stand_v8_tilt_down.png) |

- **Footprint:** 651 × 910 mm over the feet.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Console tray:** 548 × 380 mm with a 40 mm wall.
- **Interactive 3D view:** `tv_stand_v8_preview.html`. Hover over any part to see what it is, and click the TV to try the tilt.

## The kit

| # | Part | Qty | Made from |
|---|---|---|---|
| 1 | Side frame (welded) | 2 | 2" × 0.083" square tube. Each is a post (to 1275 mm), a front leg (555 c-c, 35.8°), a back leg (477 c-c, 42.8°) and two 110 mm feet, welded into one piece. An M12 nut is welded under each foot, 2 M8 rivet nuts go in the post's inner face for the tray, and 7 × 10 mm pin holes run 760 to 1060 mm up |
| 2 | Console tray | 1 | 2 mm steel, folded into a 548 × 380 × 40 mm tray with 187 vents and 2 × 9 mm holes in each side wall |
| 3 | Carriage (welded) | 1 | Two 2.25" × 0.083" sleeves (560 mm), the 1.5" crossbar (800 mm) and the 1.5" lower rail (677 mm), welded into one H-frame. A threaded boss on the back of each sleeve takes the pull pin, and 2 M8 rivet nuts under the rail take the lock tabs |
| 4 | Hanger | 2 | 40 × 6 mm flat bar, formed: a J-hook, a lock tab, and an ear with 2 M8 clinch nuts |
| 5 | TV arm | 2 | 40 × 6 mm flat bar, formed: VESA 200/300 slots, a pivot hole and a curved lock slot |
| 6 | Caster | 4 | 75 mm locking, M12 threaded stem, rated at least 40 kg |
| | Pull pin | 2 | 10 mm spring indexing plunger. It screws into the carriage by hand and comes with it |

**Screws:** 10 × M8 × 16 socket cap screws:

- 4 for the tray
- 2 for the lock tabs
- 2 for the tilt pivots
- 2 for the tilt locks

The TV's own VESA screws (usually M6) come extra, with 4 × 12 mm spacers.

## Assembly (about 15 minutes, two people for the TV)

1. **Casters:** screw one into each foot by hand, then snug it up. No Allen key needed.
2. **Base:** stand the two side frames up and put the tray between the posts. Fit its **4 screws**. The tray is what holds the two sides together, so tighten them firmly.
3. **Carriage:** lower it over both posts at once. Screw in the pull pins and let them click into the height you want.
4. **TV arms:** screw the arms to the TV with the VESA screws and spacers.
5. **Hang it:** hook the hangers over the crossbar and fit the **2 lock-tab screws**. Lift the TV, line each arm's ear up with its hanger's ear, and fit the **2 pivot screws** and **2 lock screws**.

## Tilting and height

- **Tilt:** loosen the 2 lock screws about one turn, tilt the TV (it pivots at its centre), then tighten them again. The preview's angle panel shows this step by step.
- **Height:** this takes two people. One lifts the TV while the other pulls both pins. Slide the carriage, then let the pins click in.

## Trade-offs against v7

- **Welding:** the shop has to weld the side frames and the carriage. You still never weld anything.
- **Shipping size:** each side frame is one piece, about 910 × 1175 × 51 mm, so the box is bigger than a flat pack.
- **Stiffness:** the tray is the only bottom cross-tie, so it's a taller, 40 mm folded tray with 2 screws per side. If the stand ever sways sideways, add a second tie low between the back legs (2 more screws).

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v8_iso.png --view iso tv_stand_v8.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v8_preview.glb tv_stand_v8.forma
python3 make_preview.py v8
```
