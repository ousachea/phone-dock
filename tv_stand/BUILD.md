# 55" TV rolling stand (v1)

A wooden rolling stand for a 55" TV with a VESA 300 × 300 mount, about 15 kg. It's built from 2x4 lumber and four locking casters, so nothing here is 3D printed. The model is in `tv_stand_v1.forma`.

| Iso | Side |
|---|---|
| ![iso](tv_stand_v1_iso.png) | ![side](tv_stand_v1_side.png) |

- **Footprint:** 689 × 800 mm. The posts are 600 mm apart on centres.
- **Height:** 1538 mm to the post tops.
- **TV centre:** 1150 mm from the floor as modelled. You can move it from 850 to 1300 mm in 50 mm steps.

The TV bolts straight through two horizontal rails, and the rails bolt across the front of the posts. To change the height, unbolt the rails and move them to another pair of holes.

## Cut list

A "2x4" is 38 × 89 mm actual. Four 2.4 m (8 ft) boards are enough.

| Part | Qty | Length | Notes |
|---|---|---|---|
| Post | 2 | 1400 | Upright, 89 mm side front to back |
| Foot | 2 | 800 | Laid flat, casters go underneath |
| VESA rail | 2 | 700 | On edge, across the front of the posts |
| Stretcher | 1 | 562 | Between the posts, flush with their backs, top at 603 mm from the floor |
| Brace | 4 | 385 | Long point to long point, 45° at both ends, cuts not parallel |

## Hardware

- 4 locking plate casters with 75 mm wheels, rated at least 40 kg each. Plates up to about 85 mm wide fit under the 89 mm feet.
- 4 M8 × 90 carriage bolts with washers and nuts, to bolt the rails to the posts.
- 4 VESA bolts, usually M6 (some TVs use M8; check the TV manual). They need to be about 60 mm long: 38 mm of rail, a 12 mm spacer, and about 10 mm into the TV.
- 4 spacers, 12 mm long, for the VESA bolts.
- Wood screws, 4.5 × 70 mm (#10 × 2¾") or similar, for the posts, braces and stretcher. You'll need about 30.
- 4 steel L-brackets, to fix each post to its foot (inside and outside faces).

## Holes

- **VESA rails:** drill two holes in each rail at ±150 mm from its centre, through the 38 mm thickness. The rail centres sit 300 mm apart vertically.
- **Posts:** drill an 8 mm hole column on the post centreline, front to back through the 89 mm side, every 50 mm from 700 to 1450 mm above the floor (that's 562 to 1312 mm up from the post's bottom end): 16 holes per post. The rails bolt to the posts at ±300 mm from the rail centre.

## Assembly

1. Screw the casters under the foot ends, 50 mm in from each end.
2. Stand each post on its foot 60 mm behind the foot's centre, so the TV's weight sits over the middle of the base. Fix it with the two L-brackets.
3. Screw the braces in, front and back, from the foot up to the post. Drive two screws through each end.
4. Screw the stretcher between the posts.
5. Bolt the rails to the posts at your chosen height.
6. With two people, lift the TV on and bolt it through the rails with the spacers behind the rails.

## Before you build

- **Check your TV's VESA pattern and bolt size.** Some 55" TVs use 400 × 300 or 200 × 200. For a 400-wide pattern, drill the rail holes at ±200 mm instead, which the 700 mm rails still fit.
- **Lock the casters** whenever the stand isn't being moved. Push it from the posts low down, never from the TV.
- **Sideways stability:** the base is 689 mm wide under a 1232 mm wide TV. That's normal for TV carts, but keep it away from where kids could climb or pull on it.

## Rebuild the renders

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v1_iso.png --view iso tv_stand_v1.forma
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v1_side.png --view right tv_stand_v1.forma
```
