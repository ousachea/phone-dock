# Clothes rack v1

Older design. The current one is in `BUILD_v3.md`.

A rolling rack for 20 shirts and 10 pairs of trousers. 600 mm wide × 500 mm deep × 1610 mm high, about 5.6 kg empty.
Model: `clothes_rack_v1.forma` (renders: `clothes_rack_v1_iso/quad.png`). All dimensions in mm.

Sized for someone 170 cm tall:
- **Top rail at 1570**, just below eye level: shirts, about 26 each.
- **Low rail at 725**, at hand height, so no bending: trousers folded over hangers, 50 each.
- Room below the rails: 780 mm for shirts (hanger included), 610 mm for trousers. Longer shirts or coats touch the low rail.
- Use slim hangers, up to about 20 mm thick with the shirt on. Bulky wooden hangers won't fit 20 across.

## Steel: 20 × 20 × 1.5 square tube, one 6 m length
| Part | Cut length | Qty |
|---|---|---|
| Post | 1518 | 2 |
| Foot | 496 | 2 |
| Bar (top rail, low rail and brace, identical) | 554 | 3 |
| End plate, 20 × 3 flat bar, one Ø9 centre hole | 20 | 6 |

Total tube: 5690 mm plus saw cuts.

## Hardware
| Part | Qty |
|---|---|
| M8 × 35 socket cap screw (6 mm Allen key) | 6 |
| M8 washer (6 under the screws, 4 on the casters) | 10 |
| M8 plain (unplated) hex nut, welded inside the bars | 6 |
| 50 mm swivel caster with brake, M8 × 30 threaded stem, 70 mm high, rated at least 30 kg | 4 |
| M8 nylon lock nut (13 mm spanner) | 4 |
| Medium-strength threadlocker | 1 |

If your casters are not 70 mm high, the rails move up or down by the difference.

## 3D printed part (order from a print service)
`print_cap.stl`, 6 pieces, PETG, flat face down, no supports. The plug is 16.6 square for a 17 bore; try one before gluing.
Stock alternative: 20 × 20 plastic tube plugs from a hardware shop.

## Build
1. Posts: drill Ø9 straight through, side to side, at **635** and **1480** from the bottom end.
2. Feet: drill Ø9 straight through, top to bottom, **23** from each end, for the casters. Then drill Ø9 side to side at **98** from the back end, for the brace.
3. Weld an M8 nut centred over the hole on each end plate. Use a screw to line it up, then remove the screw.
4. Weld a plate on each end of the three bars, nut inside. Finished bar length: **560**. Grind the end faces flat.
5. Weld each post centred on top of its foot, all round. The post holes must face across the foot. Check it is square. Make sure both brace holes end up at the back.
6. Dry-fit with the screws, then take apart and paint. Keep paint off the threads.
7. Put the caster stems up through the feet; washer and lock nut on top.
8. Bolt on the three bars: washer under each head, a drop of threadlocker, snug only, so the tube does not crush.
9. Press in the six caps with a dab of glue.

## Strength (hand calculation, not FEA)
The clothes weigh about 15 kg. Checked for more: 60 kg in total, all of it on the top rail.
- Top rail: 65 MPa, against 235 MPa yield. It bends about 1 mm.
- Feet: 52 MPa. Casters: about 22 kg each if only three touch the floor.
- Tipping: with the clothes on, a push of about 2.5 kg at the very top, front to back, tips it when the wheels are locked. Empty: about 0.7 kg.

Roll it by a post, held at about waist height, and lift it over door sills. Lock all four brakes when it is parked. Hang the trousers first: they keep the weight low. Keep it away from small children.
