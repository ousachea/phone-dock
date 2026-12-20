# 55" TV rolling stand (v4): side-Y legs with a built-in console tray

This builds on v3: round steel tube, with each post splitting into a front leg and a back leg. The console now sits in the frame itself. The legs split at tray height, and a 1" tube tray is welded through both Y junctions. Its rounded rim stands about 11 mm above a vented steel floor, so the console can't slide off and gets air from underneath. The model is in `tv_stand_v4.forma`.

| With TV and console | Side | Empty frame |
|---|---|---|
| ![iso](tv_stand_v4_iso.png) | ![side](tv_stand_v4_right.png) | ![tray](tv_stand_v4_tray.png) |

- **Footprint:** 670 × 880 mm, measured over the casters. Height 1520 mm.
- **Console tray:** 625 × 405 mm outside and about 575 × 355 mm inside the rim. The floor is 450 mm off the floor, with about 340 mm of clear height under the TV. A console lying flat fits, and so does one up to about 300 mm tall standing up.
- **TV centre:** 1150 mm. The VESA bars still clamp on, so you can slide them from about 850 to 1300 mm.
- **Interactive 3D view:** `tv_stand_v4_preview.html`.

## Cut list

The tube is steel, Ø50.8 × 2 mm (2") unless noted.

| Part | Qty | Length (centre to centre) | Notes |
|---|---|---|---|
| Post | 2 | 1070 | From the junction (450 mm high) to the top |
| Front leg | 2 | 555 | 35.8° below horizontal, reaching 450 mm forward |
| Back leg | 2 | 477 | 42.8° below horizontal, reaching 350 mm back |
| Top crossbar | 1 | 549 | Ø25.4 × 1.5 mm (1"), centred 30 mm below the post tops |
| Tray rim | 1 | about 1860 | Ø25.4 × 1.5 mm, bent into a 600 × 380 mm rectangle (to the tube centreline) with 60 mm corner radius. The sides pass through the post junctions |
| Tray floor | 1 | 600 × 380 | 3 mm steel sheet, corners rounded to 60 mm, 187 vent holes of Ø10 mm at 30 mm pitch. Welded inside the rim, near the bottom of the tube |
| VESA bar | 2 | 680 | 40 × 6 mm flat bar, with holes at ±150 mm from the centre |

The tray runs 260 mm in front of the posts and 120 mm behind them. You could swap the flat sheet for bought perforated sheet.

## Hardware

- 4 locking casters with 75 mm wheels, rated at least 40 kg each, on 4 mm plates welded level under the leg ends.
- 4 clamps for 2" tube, for the VESA bars.
- 4 VESA bolts, usually M6 (check the TV manual), about 30 mm long, plus 12 mm spacers.
- 6 end caps.

## Build notes

- **Welding:** the leg junctions, the tray rim and floor, and the top crossbar all need welding. Get the rim bent first, then weld the legs and posts to its side rails at the junctions.
- **Cables:** drill a 25 mm hole in the back of each post just above the tray and another just behind the TV, and run the HDMI and power cables inside the post. The rear rim leaves room behind the console for plugs.
- **Stability:** lock the casters when the stand isn't moving. Push it from the posts, never the TV.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v4_iso.png --view iso tv_stand_v4.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v4_preview.glb tv_stand_v4.forma
```
