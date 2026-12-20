# TV stand v22

Model: `tv_stand_v22.forma` (renders: `tv_stand_v22_iso/back/right.png`). Open it in the viewer (`viewer/`, pick v22).

## What changed from v21
- **No tilt.** The TV arms and the 4 tilt screws are gone. The TV bolts straight to the two hangers through its VESA 300 holes, on 12 mm spacers.
- **Console tray on a T-bar rail:** the tray rail copies the lower rail. It's one stock 304 stainless T-bar, 50 × 50 × 6 mm, 842 mm long. Its stem runs through the slot in both posts just above the leg bend and is clamped by the two bottom frame-joint screws (it replaces the joint spacers). The flange stops short of each post, and the walnut board (20 mm, 742 × 380 mm) sits on it, held by 4 stainless wood screws from below. No collars, round tubes or clips. The cable channel stays under the board's back edge.
- **Lower rail and PC shelf, separate:** the lower rail is 40 × 6 mm stainless flat bar like the crossbar, through both post slots, one M8 × 110 through-bolt per end. The PC shelf is its own folded 2 mm stainless tray (734 × 260, vented) behind it; its front edge hooks over the rail's top, with no screws. Both move with the TV height. The hangers' lower J tucks under the shelf floor, and an M8 star knob goes up through a slot in the floor into a square nut, so the hanger can slide sideways for VESA 200 / 300 / 400 TVs.
- **Adjustable TV height.** Each post has three pairs of bolt holes, 40 mm apart: TV centre 115, 111 or 107 cm. To change it, take the TV off, undo the four bar bolts, move the crossbar and lower rail to the next hole pair and re-bolt. The hangers, TV and PC shelf move with the bars. The stainless angles (590 mm, slots every 20 mm) stay put, because every hole position lines up with a slot. The cables are routed to work at all three heights. In the viewer, use the "TV height" menu.
- **Top frame joints removed (old screw points 2 and 7).** Each post's two tubes are now joined by three bolts: the bottom frame joint just above the bend (through the tray rail's stem) and the two bar through-bolts. That's 6 Allen-key screws in total, plus hand knobs on the hangers.
- **Crossbar and lower rail inside the posts:** the crossbar is 40 × 6 mm stainless flat bar on edge, 842 mm; the lower rail is the same bar (see below). Each post's front and back tube stand 7 mm apart, and the bars sit in that slot, flush with the posts' sides. One M8 × 110 through-bolt per end clamps front tube, bar, back tube and the stainless angle. The bottom frame joint (M8 × 100) has a Ø16 × 7 mm spacer in the slot instead.
- **Device plates:** one flat 2 mm polished stainless plate per post, 148 × 465 mm with rounded corners, against the inner side of the post. Each hangs tool-free by two keyholes on two M6 button-head screws in the back tube, so you lift it off with its devices on. Each back tube has 3 pairs of M6 rivet nuts, 40 mm apart, so a plate can sit at its top setting or 4 / 8 cm lower (only as far as the TV is lowered). Two pairs of long slots take velcro straps round the devices, and an oval pass-through lets the console's power cable cross from behind the post.
- **No cable channels or leg conduit.** The power-strip cord runs behind the right back tube (2 white cable ties), then along the leg (3 more white cable ties) to the floor.
- **Cables run along the frame.** Each device has its own cable and it comes off with the device.
  - PS5 power and HDMI drop over the back edge of the shelf into the cable channel (a stock steel U-channel screwed under the shelf's back edge, its back wall flush with the shelf top). They run along it hidden, leave from its right end, and go up the inner side of the right post. The post's two cable ties hold them along with the strip's cord.
  - Higher up they lie against the device plate, bundled with velcro straps, and each one peels off to its own outlet. The lanes are 7 mm apart and never cross.
  - Modem and router run along the underside of the crossbar, then down to the strip.

## Stock parts
| Part | Qty |
|---|---|
| M8 socket cap screws: 2 × M8×90, 4 × M8×110, 2 × M8×16 | 8 |
| M8 rivet nuts (frame joints) | 2 |
| M8 serrated flange nuts (behind the back tubes) | 4 |
| 6 mm Allen key + 13 mm spanner | 1 + 1 |
| Ø42.4 × 2 mm 304 stainless tube (bent: 4 frames) | 4 |
| 40 × 6 mm stainless flat bar (crossbar 842 mm; hangers from the same stock) | 1 |
| Lower rail, 40 × 6 stainless flat bar, 842 mm | 1 |
| PC shelf, 2 mm stainless, folded (734 × 260) | 1 |
| Stainless T-bar 50 × 50 × 6 mm, 842 mm (console tray rail) | 1 |
| Stainless pan-head wood screw No. 8 × 16 (tray) | 4 |
| M8 star-knob screw (4 × VESA, 2 × hanger lock) + 2 M8 square nuts | 6 |
| Device plate, 2 mm polished stainless, 148 × 465, keyholes + strap slots | 2 |
| M6 × 12 button-head screw (plates hang on them) | 4 |
| M6 rivet nut in the back tubes (3 plate positions) | 12 |
| White nylon cable ties | 5 |
| Velcro straps + dual-lock pads (devices to plates) | 1 set |
| 75 mm twin-wheel locking caster, M12 threaded stem, 50 kg rated | 4 |
| 12 mm velcro cable straps | 4 |
| Walnut board, 20 mm, cut to 723 × 380 mm | 1 |
| Steel U-channel / cable trunking, 80 mm wide, cut to 640 mm, + 4 short wood screws | 1 |
| 6-outlet power strip | 1 |

Fabricated (simple bending / folding, no welding except the turned stainless feet on the leg ends): the 4 bent frames, the 2 hangers (40×6 flat bar), the folded PC shelf, and the 2 device plates.

## Stress (hand calculation, not FEA)
Loads are doubled for bumps when rolling. Each part is checked against the 304 stainless yield (205 MPa); casters are checked against their 50 kg rating. Most loaded: **casters at about 57 %**, then front frame bend 32 %, back frame 26 %, modem bracket 20 %. Everything else is under 20 %. The full ranking is in the viewer under "Stress heatmap".
