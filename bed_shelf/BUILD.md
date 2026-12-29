# Headboard shelf v1

Two decks at the head of the bed, like the clothes rack: two welded steel frames bolted together and two walnut boards. The lower deck is for the electronics, the upper one for stuffed toys.
1800 wide × 200 deep; lower deck 520 high (level with the mattress), upper deck 858 high; both decks and both frames end flush. About 19 kg, without the things on it.
Model: `headboard_shelf_v1.forma`. All dimensions in mm. The width, the depth and the pillar notch are yours; **the two heights are a proposal**.

**First measure** the pillar (at the floor and at 520 high), the skirting board and the mattress height. The lower deck's notch is 266 × 47 for a pillar of 216 × 44.5 (8.5 × 1.75 in): that leaves a 25 wide slot on each side of it for the cables. The back legs stand 20 off the wall, for a skirting board of up to 18 deep.

## Lower frame: matte black, 1.5 mm wall tube
| Piece | Tube | Length | Qty |
|---|---|---|---|
| Leg | 20 × 20 | 498 | 4 |
| Top bar, on edge | 40 × 20 | 1760 | 2 |
| Top end bar, on edge | 40 × 20 | 140 | 2 |

1. Weld two ends: front leg, back leg and an end bar between them, flush with the leg tops. Each end is 180 deep. Close the leg tops.
2. Join them with the two long bars, flush with the leg tops; the frame is then 1800 wide. Bar middles, measured from the front face: 10 and 140. The back bar passes in front of the pillar, so it stays straight. Check that the legs are square: nothing ties them together lower down.
3. Drill Ø4.5 straight through the long bars, at the middle and 720 either side of it. Drill Ø9 straight through each end bar, 40 and 140 from the front face.
4. Paint, then push a stock 20 × 20 plastic foot into each leg.

## Upper frame: matte black, 20 × 20 × 1.5 tube
| Piece | Length | Qty |
|---|---|---|
| Leg | 320 | 4 |
| Foot bar and top end bar, between the legs | 140 | 4 |
| Long bar | 1760 | 2 |

1. Weld two ends, each a closed rectangle 180 deep × 320 high. In each foot bar first drill Ø9 through the lower wall, 40 and 140 from the front face, and weld an M8 nut inside over each hole.
2. Join them with the long bars, flush with the top, bar middles 10 and 125 from the front face. The back bar is 15 further forward than on the lower frame, to leave room for the arm's clamp.
3. Drill Ø4.5 through the long bars, at the middle and 720 either side of it. Try it on the lower frame: the four M8 holes must line up. Then paint.

## Boards: 18 mm walnut (or veneered plywood)
| Board | Size | Qty |
|---|---|---|
| Lower deck, notched 266 × 47 in the middle of its back edge; four Ø9 holes 890 either side of the middle, 40 and 140 from the front edge | 1800 × 200 | 1 |
| Upper deck, notched 220 × 62 in the middle of its back edge | 1800 × 200 | 1 |

## Bought things
| Item | Qty |
|---|---|
| Stick-on cable cover, about 20 × 16, cut to 325 (or painted in the wall colour) | 1 |
| Power strip with USB ports, no more than about 500 × 80 × 38 | 1 |
| Wireless phone charging stand | 2 |
| Tray, about 230 × 150 | 2 |
| Clamp-on tablet arm. Its clamp must open to at least 45 and its screw must sit 30 to 45 in from the edge: it goes round the 20 back bar and presses on the board in front of it. The part behind the board must be no thicker than 15 | 1 |

## Assembly
1. Screw the power strip under the lower deck, between where the bars will be, with its cord towards the wall socket. Its screws must not go deeper than 12.
2. Lay the lower deck on, flush all round, and screw it from below: 6 wood screws 4 × 50. Drill Ø2.5 pilot holes, no deeper than 8.
3. Stand the upper frame on it and bolt it from below, through the end bars and the deck: 4 screws M8 × 70 with washers.
4. Lay the upper deck on and screw it from below: 6 wood screws 4 × 30.
5. Clamp the arm to the back edge of the upper deck, in the middle of the pillar's notch. This has to be done before the shelf goes against the wall.
6. Push the shelf against the wall, the pillar in the middle of the notches.
7. Stand the chargers right beside the slot, 185 either side of the middle. Each cable goes from the back of the stand straight down the slot, under the back bar and up into the strip, so the phone hides it. Coil what is left over between the two bars and tie it there. Plugs up to about 22 × 40 pass through the slot; keep bigger power bricks below.
   Lead the strip's own cord under the back bar and down the cable cover, stuck in the corner beside the pillar, just above the skirting board.

## Use
Lower deck: phones, chargers and small things, with 300 free below the upper frame. Upper deck: stuffed toys, light things only, as they stand above your heads.
Sitting up in bed, your back meets the front edge of the upper deck, so put a pillow in between.

The iPhone and both Galaxy Notes charge on the stands. The first Pixel XL has no wireless charging: run a USB-C cable up through the slot for it.
The arm is for a tablet or a phone, up to about 1 kg. Not for a monitor.
The M8 holes are only 10 from the ends of the lower deck. Drill them with scrap wood held underneath, before cutting the notch, so the ends do not split.

## In the room viewer
Tab "Headboard" (`/#headboard`). After changing the model, from this folder:
```bash
npx -y forma-3d eval --strict --scene --out headboard_shelf_v1_preview.glb headboard_shelf_v1.forma
python3 ../tv_stand/make_preview.py bed --data
```
