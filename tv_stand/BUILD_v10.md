# 55" TV rolling stand (v10): two-piece curved legs

v10 builds on v9's flat-pack design with three changes. Each side's base is now **two pieces**, a front leg and a back leg, joined by one screw. The legs are **curved**. The wheels **screw in from the bottom** of the legs. Everything else works the same as v9: height adjustment, a tilting hook-on TV mount, a console tray, and one 6 mm Allen key. The model is in `tv_stand_v10.forma`.

| Kit (exploded) | Built (frame) | Side, tilted 12° |
|---|---|---|
| ![kit](tv_stand_v10_kit.png) | ![frame](tv_stand_v10_frame.png) | ![side](tv_stand_v10_tilt_down.png) |

- **Footprint:** 651 × 851 mm at the leg ends. The casters are at ±400 mm front to back.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Interactive 3D view:** `tv_stand_v10_preview.html`. Hover over a part for its details, and click the TV to try the tilt.

## What changed from v9

| | v9 | **v10** |
|---|---|---|
| Base, per side | post + 2 legs + Y-hub + 2 feet = 6 parts, 5 screws | **post + front leg + back leg = 3 parts, 2 screws** |
| Legs | Straight | **Bent, landing vertically on the casters** |
| Casters | Screw into a foot block | **Screw up into the leg end from below** |
| Whole stand | 27 parts, 24 screws | **22 parts, 18 screws** |

## The two leg pieces

- **Front leg (one welded piece):**
  - A bent 2" square tube, about 560 mm long before bending.
  - Welded to a small junction block. The block has a **post socket** on top and a **back-leg socket** behind, both 2.25" tube, 75 mm deep.
  - The tray screws to the block's inner face.
- **Back leg:**
  - A bent 2" square tube, about 480 mm long before bending.
  - Its top end stays straight for 70 mm, slides into the front leg's socket, and **one M8 screw** through the socket wall locks it.
- **Both legs:**
  - Each leaves the junction at the old leg angle (35.8° front, 42.8° back) and curves down until it's vertical at the floor.
  - A welded M12 threaded plug in the bottom end takes a stem caster, which screws straight up from underneath by hand.

**Bending:** 2" square tube needs a bend radius of about 150 mm or more, using a mandrel or roll bender, to avoid kinks. The tightest curve in the model is about 170 mm (`rb` sets it). Ask the shop to bend both legs on each side from the same template so the stand sits level.

## Screws: 18 × M8 × 16 socket cap

| Where | Count |
|---|---|
| Posts into the front-leg sockets | 2 |
| Back legs into the front-leg sockets | 2 |
| Tray into the junction blocks | 4 |
| Crossbar and rail into the sleeve saddles | 4 |
| Hanger lock tabs | 2 |
| Tilt pivots and tilt locks | 4 |

The TV's VESA screws (usually M6) and spacers come extra.

## Assembly

1. **Casters:** screw one up into the bottom of each leg by hand.
2. **Legs:** push each back leg into its front leg's socket and fit 1 screw.
3. **Posts:** push each post into the top socket and fit 1 screw.
4. **Tray:** set it between the two junction blocks and fit 4 screws. It's the tie between the two sides, so tighten them firmly.
5. **Carriage:** slide the sleeves over the posts and screw in the pull pins. Drop the crossbar and lower rail into the saddles and fit 4 screws.
6. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 2 pivot and 2 lock screws.

## Things to know

- **Footprint:** the curves bring the leg ends in slightly, to 851 mm front to back, compared with 910 mm for v9's feet. The TV's centre of mass is still well inside the base.
- **One screw per joint** needs the 2"/2.25" telescoping tube pair for a close fit. There's room for a second screw on each socket if a joint ever feels loose.
- **Sideways stiffness:** the tray is still the only bottom tie between the sides.
- I haven't calculated the strength of the bends, the joints or the tray. The fabricator should check them before cutting.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v10_iso.png --view iso tv_stand_v10.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v10_preview.glb tv_stand_v10.forma
python3 make_preview.py v10
```
