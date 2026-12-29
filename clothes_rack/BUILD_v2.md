# Clothes rack v2: black steel and walnut

> **Older design.** `BUILD_v3.md` bolts together too, has far fewer parts, and is the one in the room viewer.

A rolling rack for 20 shirts, 10 pairs of trousers, 3 pairs of shoes and 20 underwear.
800 mm wide (900 with the hooks) × 500 mm deep × 1683 mm high, about 21 kg empty.
Model: `clothes_rack_v2.forma` (renders: `clothes_rack_v2_iso/quad.png`). All dimensions in mm.

## What changed from v1
- Two walnut boards: a clear one at the bottom and a light shelf on top.
- **Three slanted steel shoe rails** stacked under the drawer, one pair each, toes to the front, so no shoes sit under the trousers.
- 800 wide instead of 600: 36 per shirt instead of 26.
- **An underwear drawer** at hand height, hung under the right end of the low rail: 219 × 296 inside, for 20 pieces folded to about 100 wide and stood in two rows of 10. The trousers take the other 480 of the rail, 46 each.
- **No visible bolts.** Each screw sits inside the tube, behind a black 14 mm hole plug. It clamps only the inner wall, so the tube can't be crushed.
- Smaller 40 mm wheels, set in under the shelf.
- Two hooks on the outside of each post.
- Rails at **1610** and **780** (v1: 1570 and 725). For someone 170 cm tall, that is still about eye level and hand height.

Room below the rails: 810 mm for shirts, hanger included, before they touch the low rail's hangers. Trousers need 610 mm and end 80 above the bottom shelf; flat sandals or slippers fit there.
Each shoe rail takes a pair up to 240 wide and 130 high at the heel. Boots don't fit.

## Steel: 20 × 20 × 1.5 square tube
| Part | Cut length | Qty |
|---|---|---|
| Post | 1573 | 2 |
| Foot | 496 | 2 |
| Bar (2 rails, 2 base bars) | 754 | 4 |
| Arm under the top shelf | 236 | 2 |
| Shoe rail post | 524 | 1 |
| End plate, 20 × 3 flat bar, one Ø9 centre hole | 20 | 9 |
| Top plate of the shoe rail post, 20 × 3 flat bar, Ø4.5 holes 20 either side of the middle | 60 | 1 |
| Shoe rail side, 20 × 3 flat bar, Ø5.5 hole 95 from the front end | 170 | 6 |
| Shoe rail bar, Ø10 round steel bar | 244 | 6 |

Total tube: 8150 plus saw cuts. One 6 m length gives both posts, three bars and a foot; a 2.5 m piece gives the rest.

## Wood: walnut, or cheaper pine or plywood stained walnut, 18 thick
| Part | Size | Work |
|---|---|---|
| Bottom shelf | 800 × 500 | A 21.5 × 21.5 notch in the middle of each short side. Underneath, 4 pockets Ø22 × 11 deep for the caster nuts: 65 from the short sides, 25 from the long sides. For the shoe rail post: Ø9 right through at 520 from the left end, 250 from the front, with a Ø14 × 8 recess underneath |
| Top shelf | 800 × 260 | None |

Drawer, from 12 thick board of the same wood:
| Part | Size | Qty |
|---|---|---|
| Box top and bottom; the top gets a notch in its front edge, 60 wide × 25 deep, behind the one in the drawer face | 270 × 340 | 2 |
| Box sides | 126 × 340 | 2 |
| Box back | 246 × 126 | 1 |
| Drawer bottom | 243 × 320 | 1 |
| Drawer sides | 320 × 108 | 2 |
| Drawer front and back, inside the sides | 219 × 108 | 2 |
| Drawer face, with a finger notch of radius 32 in the top edge | 270 × 150 | 1 |

Round the shelf corners to 12, sand, then oil or varnish.

## Hardware
| Part | Qty |
|---|---|
| M8 × 16 socket cap screw (6 mm Allen key) | 8 |
| M8 × 20 socket cap screw (shoe rail post) | 1 |
| M8 plain (unplated) hex nut, welded inside the bars and the shoe rail post | 9 |
| Black plastic hole plug, 14 mm | 8 |
| 40 mm swivel caster, M8 × 30 stem, 52 high, at least 30 kg each; two with a brake | 4 |
| M8 nylon lock nut + washer (13 mm spanner) | 4 |
| Wood screw 4 × 35 | 8 |
| Wood screw 4 × 12 (shoe rail post to the drawer box) | 2 |
| Wood screw 4 × 30 (drawer box to the rail) | 2 |
| M5 × 16 socket cap screw + M5 rivet nut (drawer box to the post) | 2 + 2 |
| Small magnet catch for the drawer | 1 |
| Black single coat hook, at most 20 wide, two holes | 4 |
| M5 × 12 socket cap screw + M5 rivet nut (hooks 8, shoe rails 6) | 14 + 14 |
| Medium-strength threadlocker | 1 |

Buy the casters and hooks first. If the casters are not 52 high, everything moves up or down by the difference. Drill the hook holes to match your hooks (the model has them 42 apart).

## 3D printed part (order from a print service)
`print_cap.stl`, **8 pieces**, black PETG, flat face down, no supports. The plug is 16.6 square for a 17 bore; try one before gluing.
Stock alternative: black 20 × 20 plastic tube plugs.

## Build
1. **Side holes.** Each one is Ø9 through the inner wall and Ø14 through the outer wall. Drill Ø9 through both walls first, then open only the outer wall with a step drill.
   - Posts, from the bottom end: **708** and **1538**.
   - Feet: **23** from each end.
2. **Hook holes.** In the outer wall of each post, for the M5 rivet nuts, centred at **1178** and **1378** from the bottom end.
   - Drawer box, right post only: in the **inner** wall at **578** and **663** from the bottom end, for two more M5 rivet nuts.
   - Shoe rails: in the right post's **inner** wall at **56**, **216** and **376** from the bottom end, and in the shoe rail post's facing wall at **35**, **195** and **355** from the tube's bottom end (without the plate).
3. **Base bars** (two of the four), top to bottom: measured from each finished end (end plate included): Ø9 at **45** for the casters, Ø4.5 at **180** for the wood screws. Drill after step 6.
   Low rail, top to bottom: Ø4.5 at **50** and **220** from its right end, for the drawer box.
4. **Arms**, top to bottom: Ø4.5 at **38** from each end.
5. Weld an M8 nut centred over the hole on each end plate. Use a screw to line it up, then remove it.
6. Weld a plate on each end of the four bars, nut inside. Finished bar length: **760**. Grind the end faces flat.
7. Weld each side: post in the middle of the foot, arm in the middle of the post's top. Make one left and one right, with the Ø14 holes facing out. Check they are square.
   Shoe rail post: end plate with its nut inside at the bottom, 60 mm plate across the top, long side front to back.
   Shoe rails, three the same: weld two round bars between two sides, 13 from the front end and 17 from the back end. Finished width **250**. Weld them on a flat board so they don't twist.
8. Dry-fit, take apart, paint matte black. Keep paint off the threads. Fit the rivet nuts.
9. Put the casters on the base bars, washer and lock nut on top. The braked ones go at the front.
10. Bolt the base bars and rails to one side. Slide the bottom shelf's notch onto that post, then bolt on the other side. Use a drop of threadlocker, about 12 N·m.
11. **Drawer.** Glue the box and the drawer; the drawer should slide with about 1.5 of play on each side (rub wax on the runners). In the box's right side, drill Ø5.5 at 30 and 115 up from its underside, 170 from the front, with a Ø10 × 5 recess on the inside for the screw heads. Hold the box under the low rail against the right post, put in the two M5 screws from inside, then the two 4 × 30 screws down through the rail. Fit the magnet catch at the back.
12. **Shoe rails.** Stand the shoe rail post under the left edge of the drawer box: M8 × 20 up through the bottom shelf, two 4 × 12 screws up into the box. Set each rail between the two posts, front end 12° down, and tighten its two M5 screws. Loosen both to change the angle.
13. Screw both boards on from below. Press in the plugs, glue in the caps, fit the hooks.

## Strength (hand calculation, not FEA)
Clothes and shoes weigh about 18 kg. Checked with 60 kg, all of it on one rail.
- Rail: 88 MPa, against 235 MPa yield. It bends under 3 mm; with the 20 shirts, under 0.5 mm.
- Casters: about 27 kg each at that load if only three touch the floor.
- Tipping, wheels locked, pushed at the very top from the front: about 2.5 kg empty (v1: 0.7), 4.8 kg full (v1: 2.5).

Keep the top shelf under about 5 kg and share bags between both sides. Roll it by a post at waist height and lift it over door sills. Keep small children away.
