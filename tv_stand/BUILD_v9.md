# 55" TV rolling stand (v9): flat-pack, small parts, one screw per joint

Every piece of v9 is small and screws together, and the longest part is the 800 mm crossbar. The tubes slide into small steel socket fittings, and **one M8 screw locks each joint**. That's 24 screws in total, all the same size, with **one 6 mm Allen key**. It works the same as v7 and v8: height adjustment, a tilting hook-on TV mount, and a console tray. The model is in `tv_stand_v9.forma`.

| Kit (exploded) | Built (frame) | With TV, tilted 12° |
|---|---|---|
| ![kit](tv_stand_v9_kit.png) | ![frame](tv_stand_v9_frame.png) | ![tilt](tv_stand_v9_tilt_down.png) |

- **Footprint:** 657 × 910 mm over the feet.
- **TV centre:** 1000 to 1300 mm in 50 mm steps.
- **Tilt:** 5° up to 12° down.
- **Box size:** about 830 × 400 × 150 mm.
- **Interactive 3D view:** `tv_stand_v9_preview.html`. Hover over any part for its name, size and screws, and click the TV to try the tilt.

## How it compares

| | v7 | v8 | **v9** |
|---|---|---|---|
| Parts | ~40 | 12 | 27 |
| Screws | 78 | 10 | **24** |
| Biggest part | 825 mm | 1175 mm welded frame | **800 mm** |
| Welding at the shop | none | 2 big frames + carriage | 6 small fittings + 2 sleeve saddles |

## Parts

| Part | Qty | Made from | Size | Screws |
|---|---|---|---|---|
| Post | 2 | 2" × 0.083" square tube | 785 | 1 into the Y-hub |
| Front leg | 2 | 2" square tube | 480, both ends 35.8° | 1 into the hub, 1 into the foot |
| Back leg | 2 | 2" square tube | 402, both ends 42.8° | 1 into the hub, 1 into the foot |
| Y-hub | 2 | Small welded fitting: an 80 mm core with three 75 mm sockets of 2.25" tube | 206 × 206 × 57 | Takes the post, both legs and the tray |
| Foot | 4 | Small welded fitting: an angled 2.25" socket on a flat block, with an M12 nut underneath | 157 × 110 × 57 | Takes the leg and a caster |
| Console tray | 1 | 2 mm folded steel, 187 vents | 542 × 380 × 40 | 2 into each hub |
| Sleeve | 2 | 2.25" tube with two welded saddles on the front and a pull-pin boss on the back | 560 | Takes the crossbar and rail |
| Crossbar | 1 | 1.5" square tube | 800 | 1 into each top saddle |
| Lower rail | 1 | 1.5" square tube | 677 | 1 into each lower saddle |
| Hanger | 2 | 40 × 6 mm formed flat bar | 512 tall | 1 lock tab, plus 2 clinch nuts for the tilt |
| TV arm | 2 | 40 × 6 mm formed flat bar | 385 tall | Pivot and lock screws |
| Caster | 4 | 75 mm locking, M12 threaded stem | | Screws in by hand |
| Pull pin | 2 | 10 mm spring indexing plunger | | Screws in by hand |

Each tube has an M8 rivet nut near each end for its socket screw. Every socket is 2.25" × 0.083" tube over 2" tube, the same telescoping pair as the sleeves, with about 1 mm of play per side. Each screw pulls its tube tight against one socket wall, which takes up the play.

## Screws: 24 × M8 × 16 socket cap

| Where | Count |
|---|---|
| Posts into the hubs | 2 |
| Legs into the hubs | 4 |
| Legs into the feet | 4 |
| Tray into the hubs | 4 |
| Crossbar and rail into the saddles | 4 |
| Hanger lock tabs | 2 |
| Tilt pivots | 2 |
| Tilt locks | 2 |

The TV's VESA screws (usually M6) and 4 × 12 mm spacers come extra.

## Assembly

1. **Feet:** screw a caster into each foot by hand. Push each leg into its foot (front legs at 35.8°, back legs at 42.8°) and fit 1 screw.
2. **Hubs:** push the tops of a front leg and a back leg into each Y-hub, then the post. Fit 3 screws per hub.
3. **Tray:** set it between the two hubs and fit 4 screws. It holds the two sides together, so tighten them firmly.
4. **Sleeves:** slide a sleeve down over each post and screw in the pull pins so they click into the height you want.
5. **Bars:** drop the crossbar into the top saddles and the lower rail into the lower ones. Fit 1 screw at each end.
6. **TV:** screw the TV arms to the TV. Hook the hangers over the crossbar and fit the 2 lock-tab screws. With two people, lift the TV on, line up the ears, and fit the 2 pivot and 2 lock screws.

Tilt and height work as in v7 and v8: loosen the lock screws to tilt, and pull the pins to change height. The preview's angle panel shows the tilt steps.

## Things to know

- **One screw per joint** relies on the tube fitting closely in its socket, so ask for the 2"/2.25" × 0.083" telescoping pair. If a joint feels loose, the hubs and feet have room for a second screw on the opposite face.
- **Sideways stiffness:** the tray is the only bottom tie between the two sides. If the stand sways, a bar between the back legs would add 2 more screws.
- I haven't calculated the strength of the joints or the tray. A fabricator should check them before cutting.

## Rebuild

```bash
npx -y forma-3d eval --strict --unit mm --scene --render tv_stand_v9_iso.png --view iso tv_stand_v9.forma
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v9_preview.glb tv_stand_v9.forma
python3 make_preview.py v9
```
