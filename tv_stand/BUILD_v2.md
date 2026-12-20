# 55" TV rolling stand (v2): round tube, Y base, console shelf

A welded steel rolling stand for a 55" TV with a VESA 300 × 300 mount, about 15 kg. Seen from above, the base is a Y: two arms spread forward to the front casters, and one stem runs back to the rear caster. The two round posts stand on the arms, so the TV's weight sits inside the wide front of the Y. The model is in `tv_stand_v2.forma`.

| Iso | Side | Top |
|---|---|---|
| ![iso](tv_stand_v2_iso.png) | ![side](tv_stand_v2_side.png) | ![top](tv_stand_v2_top.png) |

- **Footprint:** about 1110 × 1080 mm, measured over the casters.
- **Height:** 1520 mm to the post tops.
- **TV centre:** 1150 mm from the floor. The VESA bars clamp onto the posts, so you can slide them anywhere from about 850 to 1300 mm.
- **Console shelf:** 760 × 380 mm with its top at 480 mm. There's about 310 mm of clear height under the TV, enough for a console lying flat or a 300 mm tall console standing up. The shelf clamps on too, so it can move.
- **Interactive 3D view:** `tv_stand_v2_preview.html`.

## Cut list

| Part | Qty | Tube | Length | Notes |
|---|---|---|---|---|
| Post | 2 | Ø50.8 × 2 mm steel (2") | 1370 | Saddle-cut at the bottom to sit on top of its arm |
| Front arm | 2 | Ø50.8 × 2 mm | 872 | Centre to centre, 36.6° either side of the stem (73° between the arms) |
| Stem | 1 | Ø50.8 × 2 mm | 300 | Centre of the junction to the centre of the rear caster |
| Top crossbar | 1 | Ø25.4 × 1.5 mm (1") | 549 | Between the posts, saddle-cut both ends, centred 30 mm below the post tops |
| VESA bar | 2 | 40 × 6 mm flat bar | 680 | Holes at ±150 mm from the centre |
| Shelf bracket | 2 | 40 × 6 mm flat bar | 360 | Front to back, on the inside of each post |
| Shelf | 1 | 18 mm plywood | 760 × 380 | Two 55 mm slots from the back edge, centred ±300 mm from the middle and 147 mm deep, so the post centres sit 120 mm in from the back edge |

The posts stand on the arms 300 mm out from the centreline, which puts them 404 mm forward of the junction.

## Hardware

- 3 locking casters with 75 mm wheels, rated at least 50 kg each, on 4 mm steel plates welded to the tube ends. You can use threaded-stem casters in 2" round tube inserts instead.
- 6 clamps for 2" (50.8 mm) tube, such as U-bolts or two-piece pipe clamps: 4 for the VESA bars and 2 for the shelf brackets.
- 4 VESA bolts, usually M6 (check the TV manual), about 30 mm long, plus 12 mm spacers.
- 4 end caps for the post and stem tubes.

## Build notes

- **Welding:** the Y junction, the posts onto the arms and the top crossbar all need welding. A local fabrication shop can do this from the cut list. If you can't weld, buy a mobile TV cart frame and use this design for the dimensions and the shelf.
- **Cables:** drill a 25 mm hole in the back of each post, one just behind the TV and one just above the shelf, so you can run cables inside the post.
- **Finish:** have it powder-coated matte black, or paint it.
- **Stability:** the TV's centre of mass sits about 220 mm behind the front caster line. Lock the casters when the stand isn't moving, and push it low down on the posts, never by the TV.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v2_iso.png --view iso tv_stand_v2.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v2_preview.glb tv_stand_v2.forma
```
