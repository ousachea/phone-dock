# 55" TV rolling stand (v3): round tube, side-Y legs, console shelf

This is the same stand as v2, with the Y moved to the side. Seen from the side, each post is an upside-down Y: at 350 mm off the floor it splits into a front leg and a back leg, and each leg ends in a locking caster. A 1" crossbar joins the two junctions, and another joins the post tops. The model is in `tv_stand_v3.forma`.

| Iso | Side | Front |
|---|---|---|
| ![iso](tv_stand_v3_iso.png) | ![side](tv_stand_v3_right.png) | ![front](tv_stand_v3_front.png) |

- **Footprint:** 670 × 880 mm, measured over the casters. The posts are 600 mm apart on centres.
- **Height:** 1520 mm to the post tops.
- **TV centre:** 1150 mm from the floor. The VESA bars clamp onto the posts, so you can slide them from about 850 to 1300 mm.
- **Console shelf:** 760 × 380 mm, with its top at 480 mm and about 310 mm of clear height under the TV. It's slotted from the back so it slides onto the posts.
- **Balance:** the TV's centre of mass sits about 375 mm behind the front caster line.
- **Interactive 3D view:** `tv_stand_v3_preview.html`.

## Cut list

The tube is steel, Ø50.8 × 2 mm (2") unless noted.

| Part | Qty | Length (centre to centre) | Notes |
|---|---|---|---|
| Post | 2 | 1170 | From the junction to the top |
| Front leg | 2 | 503 | 26.5° below horizontal, reaching 450 mm forward |
| Back leg | 2 | 416 | 32.7° below horizontal, reaching 350 mm back |
| Junction crossbar | 1 | 549 | Ø25.4 × 1.5 mm (1"), between the post faces at 350 mm high, saddle-cut |
| Top crossbar | 1 | 549 | Ø25.4 × 1.5 mm, centred 30 mm below the post tops, saddle-cut |
| VESA bar | 2 | 680 | 40 × 6 mm flat bar, with holes at ±150 mm from the centre |
| Shelf bracket | 2 | 360 | 40 × 6 mm flat bar, front to back, inside each post |
| Shelf | 1 | 760 × 380 | 18 mm plywood. Two 55 mm slots from the back edge at ±300 mm, 147 mm deep |

The front legs are longer than the back ones, which puts more base in front where the TV's weight is.

## Hardware

- 4 locking casters with 75 mm wheels, rated at least 40 kg each, on 4 mm steel plates welded level under the leg ends.
- 6 clamps for 2" tube (U-bolts or pipe clamps): 4 for the VESA bars and 2 for the shelf brackets.
- 4 VESA bolts, usually M6 (check the TV manual), about 30 mm long, plus 12 mm spacers.
- 6 end caps for the post tops and leg ends.

## Build notes

- **Welding:** the leg junctions and both crossbars need welding. A fabrication shop can work from this cut list. The leg ends are cut at an angle, so weld the caster plates level with the floor.
- **Cables:** drill a 25 mm hole in the back of each post just behind the TV and another just above the shelf, so you can run cables inside the post.
- **Stability:** lock the casters whenever you aren't moving the stand. Push it low down on the posts, never by the TV.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v3_iso.png --view iso tv_stand_v3.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v3_preview.glb tv_stand_v3.forma
```
