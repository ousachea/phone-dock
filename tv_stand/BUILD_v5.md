# 55" TV rolling stand (v5): telescoping height, nothing above the TV

This is v4 (side-Y legs and a built-in console tray) with a new way to set the height. Each 2" post is now a sleeve 1050 mm tall. An inner tube slides inside it, and a pull pin locks it every 50 mm. The VESA bars and the crossbar are welded to the inner tubes, so they move up and down with the TV. At every height they stay hidden behind the TV, and the posts never stick out above it. The model is in `tv_stand_v5.forma`, and you set the height with `zc`.

| Lowest (TV centre 1000 mm) | Highest (TV centre 1300 mm) | Frame |
|---|---|---|
| ![low](tv_stand_v5_front_1000.png) | ![high](tv_stand_v5_front_1300.png) | ![frame](tv_stand_v5_frame.png) |

- **TV centre:** 1000 to 1300 mm in 50 mm steps, which is 7 positions. The model shows 1150.
- **Behind the TV:** the crossbar sits about 97 mm below the TV's top edge. The outer post tops (1050 mm) stay behind the TV at every setting.
- **Console clearance:** with the TV at its lowest there's about 190 mm of clear height above the tray, enough for a console lying flat. Raise the TV to stand a console upright.
- **Footprint:** 670 × 880 mm over the casters. The tray is the same as v4's.
- **Interactive 3D view:** `tv_stand_v5_preview.html`. Hover or tap any part to see its name, spec and size.

## Cut list (changes from v4)

| Part | Qty | Tube | Length | Notes |
|---|---|---|---|---|
| Outer post | 2 | Ø50.8 × 2 mm (2") | 600 | From the junction (450 mm) to 1050 mm. Its 46.8 mm bore takes the inner tube |
| Inner tube | 2 | Ø44.45 × 2 mm (1.75") | 780 | At least 250 mm always stays inside the outer post |
| Crossbar | 1 | Ø38.1 × 2 mm (1.5") | 800 | Welded across the backs of both inner tubes, 20 mm below their tops, sticking out 100 mm past each one. Cap the ends |
| VESA bar | 2 | 40 × 6 mm flat bar | 670 | Welded across the inner tubes' front faces, 130 and 430 mm below their tops. Holes at ±150 mm from the centre |

The legs, tray and casters are the same as in `BUILD_v4.md`. The v4 top crossbar and the VESA clamps are gone.

## Height lock

- **Pin holes:** drill a 10 mm hole front to back through each inner tube, 7 holes 50 mm apart, starting 260 mm below the tube top and ending 560 mm below it.
- **Pull pin:** weld a 10 mm spring-loaded indexing plunger (pull pin) to the back of each outer post, 30 mm below its top. A 10 mm bolt through a drilled hole also works.
- **Bushing:** wrap a strip of 0.8 mm PTFE or UHMW tape around the bottom 100 mm of each inner tube, or fit a printed sleeve. That takes up the 1.2 mm of play so the TV doesn't wobble.
- **End caps:** cap the inner tube tops.

## Finish

The model shows a brushed-steel silver. To get that look, have the frame powder-coated silver metallic, or brush the welded steel and clear-coat it so it doesn't rust. Stainless tube looks the same with no coating, but it costs more and is harder to weld.

## Changing the height

The moving part (TV, inner tubes and bars) weighs about 21 kg, so it's a two-person job. One person lifts the TV from both sides while the other pulls both pins. Move it, then let the pins click into the new holes. Check both pins have locked before letting go.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v5_iso.png --view iso tv_stand_v5.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v5_preview.glb tv_stand_v5.forma
python3 make_preview.py   # rebuilds the hover preview; part labels and specs live in this script
```
