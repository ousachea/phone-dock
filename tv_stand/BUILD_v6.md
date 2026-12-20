# 55" TV rolling stand (v6): square tube

This is v5 rebuilt in square steel tube. The layout is the same: side-Y legs, a built-in console tray, and telescoping posts that keep the crossbar hidden behind the TV. Every joint is now a straight or mitred cut, and the square sliding tubes can't twist. The TV hangs on two vertical VESA arms that hook over the crossbar, the usual way rolling carts do it. The model is in `tv_stand_v6.forma`.

| With TV | Side | Frame |
|---|---|---|
| ![iso](tv_stand_v6_iso.png) | ![side](tv_stand_v6_right.png) | ![frame](tv_stand_v6_frame.png) |

- **Footprint:** 670 × 910 mm over the feet. The posts are 600 mm apart on centres.
- **TV centre:** 1000 to 1300 mm in 50 mm steps (`zc` in the model). Nothing shows above the TV at any height. See `tv_stand_v6_front_1000.png` and `tv_stand_v6_front_1300.png`.
- **Console tray:** 625 × 405 mm outside and about 575 × 355 mm inside, with a 14 mm lip.
- **Finish:** brushed-steel silver.
- **Interactive 3D view:** `tv_stand_v6_preview.html`. Hover over a part to see its name, spec and size.

## Cut list

The tube is steel, 2.1 mm (0.083") wall, unless noted.

| Part | Qty | Tube | Length | Cuts |
|---|---|---|---|---|
| Outer post | 2 | 50.8 mm (2") square | 625 | Square cut. Runs from the bottom of the junction (425 mm) to 1050 mm |
| Front leg | 2 | 50.8 mm square | 555 c-c | 35.8° to horizontal. The top end is cut to meet the post and back leg |
| Back leg | 2 | 50.8 mm square | 477 c-c | 42.8° to horizontal. The top end is cut to meet the post and front leg |
| Foot | 4 | 50.8 mm square | 110 | Square cut, laid flat. The leg welds on top and the caster plate goes underneath |
| Sliding tube | 2 | 44.45 mm (1.75") square | 780 | Square cut, with 7 pin holes (below) |
| Crossbar | 1 | 38.1 mm (1.5") square | 800 | Welded across the fronts of both sliding tubes, 20 mm below their tops. Cap the ends |
| Lower rail | 1 | 25.4 mm (1") square | 670 | Welded across the fronts of the sliding tubes, 480 mm below their tops, front face flush with the crossbar |
| VESA arm | 2 | 40 × 6 mm flat bar | about 600 before bending | Bent into a J-hook (below), with two 7 mm holes 300 mm apart |
| Tray rim, long side | 2 | 25.4 mm (1") square | 625 | 45° mitres both ends |
| Tray rim, short side | 2 | 25.4 mm square | 405 | 45° mitres both ends. These run through the leg junctions |
| Tray floor | 1 | 3 mm steel sheet | 577 × 357 | 187 square vents, 9 mm, at 30 mm pitch. Welded inside the rim, 14 mm below its top edge |

2" × 0.083" and 1.75" × 0.083" square are a standard telescoping pair. The bore is 46.6 mm, which leaves about 1 mm of play per side.

## Hardware

- 4 locking casters with 75 mm wheels, rated at least 40 kg each, on 4 mm plates welded under the feet.
- 2 spring pull pins (10 mm indexing plungers), welded to the back of each outer post, 30 mm below its top.
- 4 VESA bolts, usually M6 (check the TV manual), about 25 mm long, plus 12 mm spacers.
- 2 M6 thumb screws for the lock tabs. Tap M6 into the bottom of the lower rail, or use a rivet nut.
- End caps: 4 for the feet, 2 for the sliding tube tops, 2 for the crossbar ends.
- PTFE or UHMW tape, 0.5 mm, for the bottom 100 mm of each sliding tube, to take up the play.

## VESA arms (hook-on mount)

| Mount close-up | Side profile |
|---|---|
| ![mount](tv_stand_v6_mount.png) | ![side](tv_stand_v6_mount_side.png) |

Each arm is one strip of 40 × 6 mm flat bar, 505 mm tall, bent to this side profile:

- **Hook:** at the top it turns 45 mm back over the crossbar, then drops 31 mm down behind it. Leave about 1 mm of clearance so it drops on easily.
- **Arm:** runs straight down the front of the crossbar and the lower rail. Two 7 mm holes, 300 mm apart, line up with the TV's VESA holes.
- **Lock tab:** at the bottom it turns 26 mm back under the lower rail. Drill a 6 mm hole through the tab and fit a thumb screw up into the rail, so the TV can't be bumped off the hooks.

To hang the TV, bolt the arms to the TV at x = ±150 mm with the 12 mm spacers. With two people, lift the TV, hook the arms over the crossbar, and let it drop. Then tighten the thumb screws. The TV can slide sideways along the crossbar to centre it before you lock it.

## Pin holes

Drill a 10 mm hole front to back through each sliding tube, 7 holes 50 mm apart, starting 260 mm below the tube top and ending 560 mm below it.

## Build notes

- **Order:** weld the legs to the feet first, then join each pair of legs and the post at the junction. Weld the tray rim's short sides through both junctions, then the long sides, then the floor.
- **Junction:** the two legs and the post meet at one node. Grind it flush and add a small triangular gusset on each side if you want it stiffer.
- **Cables:** drill a 25 mm hole in the back of each post just above the tray and another behind the TV, and run the cables inside the post.
- **Changing the height:** it's a two-person job, because about 21 kg moves. One person lifts the TV while the other pulls both pins.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v6_iso.png --view iso tv_stand_v6.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v6_preview.glb tv_stand_v6.forma
python3 make_preview.py v6
```
