# 55" TV rolling stand (v11): straight splayed oval legs

v11 redesigns the base to fix what you didn't like about v10's legs. The joint where the legs meet the post was bulky, the S-curve looked awkward, and the tube size looked wrong. The legs are now **straight and splayed**, made of **tapered flat-oval tube**. The joint is **slim**: the post comes straight down to the legs with nothing sticking out. The footprint is **wider, 800 × 900 mm**. Everything above the tray is the same as v10: the sliding carriage, the tilting hook-on TV mount, and one 6 mm Allen key. The model is in `tv_stand_v11.forma`.

| With TV | One side | Front | Side, tilted 12° |
|---|---|---|---|
| ![iso](tv_stand_v11_iso.png) | ![leg](tv_stand_v11_leg.png) | ![front](tv_stand_v11_front.png) | ![side](tv_stand_v11_tilt_down.png) |

- **Footprint:** 800 × 900 mm at the casters, up from 651 × 851.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Interactive 3D view:** `tv_stand_v11_preview.html`. Hover over a part for details, click the TV to tilt it, and click **Take apart** to see how it goes together.

## The legs

| | Front leg | Back leg |
|---|---|---|
| Tube | Flat oval, 60 × 30 mm tapering to 42 × 21 mm | Same |
| Length (centreline) | 602 mm | 522 mm |
| Angle below horizontal | 32° | 38° |
| Splay outward | 11° | 14° |
| Top end | A 1.75" square **crown**, 120 mm tall, is welded on. It has a slot in its back face | A flat 40 × 6 mm **tongue** is welded on and drops into the crown's slot |
| Foot | A round boss, Ø30 mm, with an M12 thread for the caster | Same |

- **Why the oval is upright:** its 60 mm side stands vertical. That's the stiff direction for the weight the legs carry, so from the front each leg looks only 30 mm wide.
- **Taper:** both legs narrow toward the floor, which makes them look lighter.
- **Splay:** the legs spread outward sideways as well as front and back, so the base is wider without moving the posts or changing the TV mount.

## The slim joint, one screw per side

1. Drop the back leg's tongue into the slot in the front leg's crown.
2. Slide the post down over the crown. The crown is 1.75" square, so it fits the 2" post like the telescoping sleeves do, and the post's bottom sits right where the legs meet.
3. Drive **one M8 screw** through the post's outer face, which locks the post, the crown and the tongue together.

The crown and tongue are hidden inside the post, so all you see is the post meeting two slim legs.

## Screws: 16 × M8 × 16 socket cap

| Where | Count |
|---|---|
| Leg joints (post + crown + tongue) | 2 |
| Tray through the posts into the crowns | 4 |
| Crossbar and rail into the sleeve saddles | 4 |
| Hanger lock tabs | 2 |
| Tilt pivots and tilt locks | 4 |

## Parts (22)

| Part | Qty |
|---|---|
| Post | 2 |
| Front leg, with crown | 2 |
| Back leg, with tongue | 2 |
| Console tray | 1 |
| Sleeve | 2 |
| Crossbar | 1 |
| Lower rail | 1 |
| Hanger | 2 |
| TV arm | 2 |
| Stem caster | 4 |
| Pull pin | 2 |

## Assembly

1. **Casters:** screw one up into the boss at the foot of each leg, by hand.
2. **Joints:** on each side, drop the back leg's tongue into the front leg's crown, slide the post down over the crown, and fit 1 screw.
3. **Tray:** set it between the posts and fit 4 screws. They pass through the posts into the crowns.
4. **Carriage:** slide the sleeves on and screw in the pull pins. Drop the crossbar and rail into the saddles and fit 4 screws.
5. **TV:** screw the TV arms to the TV. Hook the hangers on and fit the 2 lock-tab screws. With two people, lift the TV on and fit the 4 tilt screws.

## Things to know

- **Oval tube:** flat-oval tube (sometimes sold as "flat oval" or "elliptical" tube, 60 × 30 mm) is standard. Tapering it is a press operation the shop will need to quote. If that's too costly, straight 60 × 30 oval looks almost the same, with no taper.
- **Joint strength:** the one-screw joint relies on the crown fitting closely in the post and the tongue fitting closely in the slot. I haven't calculated its strength. The fabricator should check it, and the joint has room for a second screw.
- **Footprint:** the wider stance makes it steadier side to side than v10, but the tray is still the only bottom tie between the two sides.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v11_iso.png --view iso tv_stand_v11.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v11_preview.glb tv_stand_v11.forma
python3 make_preview.py v11
```
