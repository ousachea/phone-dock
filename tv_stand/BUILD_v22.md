# TV stand v22

Model: `tv_stand_v22.forma` (renders: `tv_stand_v22_iso/back/right.png`). Open it in the viewer (`viewer/`, pick v22).

## What changed from v21
- **No tilt.** The TV arms and the 4 tilt screws are gone. The TV bolts straight to the two hangers through its VESA 300 holes, on 12 mm spacers.
- **Floating walnut console shelf, no screws into the frame.** The shelf is a solid walnut board (stock 20 mm, 723 × 380 mm, oiled) on two round stainless tray rails (Ø25.4 × 1.5 mm, 730 mm) that run straight between the posts. There are no side plates. Each rail end drops into an open cradle on the rounded collar that wraps each post just above the leg bend. The collar has the same shape as the frame and hides the bottom joint screw; it is open at the back, so it slides on from behind and its lips snap round the back tube. Four stock Ø25 pipe-saddle clips, screwed into the board's underside, hold the shelf to the rails so it can't tip.
- **PC shelf:** as wide as the console tray (734 mm), spanning post to post behind the lower rail, hidden behind the TV. It has no screws of its own. An ear at each end hooks over the lower-rail through-bolt (the 3rd screw up the post), behind the stainless angle. That one bolt clamps the rail, both frame tubes, the stainless angle and the shelf ear. A grommet hole lets the strip's cord through.
- **Adjustable TV height.** Each post has three pairs of bolt holes, 40 mm apart: TV centre 115, 111 or 107 cm. To change it, take the TV off, undo the four bar bolts, move the crossbar and lower rail to the next hole pair and re-bolt. The hangers, TV and PC shelf move with the bars. The stainless angles (590 mm, slots every 20 mm) stay put, because every hole position lines up with a slot. The cables are routed to work at all three heights. In the viewer, use the "TV height" menu.
- **Top frame joints removed (old screw points 2 and 7).** Each post's two tubes are now joined by three bolts: the bottom frame joint just above the bend (hidden by the tray collar) and the two bar through-bolts. That's 8 screws in total.
- **Flat crossbar and lower rail:** both are 40 × 6 mm stainless flat bar on edge, the same stock as the hangers. They lie flat against the front of both posts, one M8 × 110 through-bolt per end. Each hanger hooks over the crossbar, its tab tucks under the lower rail, and one M8 × 16 lock screw goes through it into the rail from the front.
- **Device brackets are one stock part each:** a polished 304 stainless angle, 40 × 40 × 2 mm, cut to 590 mm, with a row of Ø8.5 mm holes every 20 mm and rounded ends, matching the frame. The back leg sits on the back of the post, and the two bar through-bolts pass through its holes (M8 flange nut behind). The power strip, modem and router screw or velcro to the inner leg.
- **No cable channels or leg conduit.** The power-strip cord runs behind the right back tube (2 cable ties), then along the leg (3 snap-on clips) to the floor.
- **Cables run along the frame.** Each device has its own cable and it comes off with the device.
  - PS5 power and HDMI drop over the back edge of the shelf into the cable channel (a stock steel U-channel screwed under the shelf's back edge, its back wall flush with the shelf top). They run along it hidden, leave from its right end, and go up the inner side of the right post. The post's two cable ties hold them along with the strip's cord.
  - Higher up they lie against the stainless angle, bundled with velcro straps, and each one peels off to its own outlet. The lanes are 7 mm apart and never cross.
  - Modem and router run along the underside of the crossbar, then down to the strip.

## Stock parts
| Part | Qty |
|---|---|
| M8 socket cap screws: 2 × M8×90, 4 × M8×110, 2 × M8×16 | 8 |
| M8 rivet nuts (frame joints) + clinch nuts (lock screws) | 4 |
| M8 serrated flange nuts (behind the stainless angles) | 4 |
| Stainless angle 40 × 40 × 2 mm, 590 mm, Ø8.5 holes every 20 mm | 2 |
| 6 mm Allen key + 13 mm spanner | 1 + 1 |
| Ø42.4 × 2 mm 304 stainless tube (bent: 4 frames) | 4 |
| 40 × 6 mm stainless flat bar (crossbar 1000 mm, lower rail 869 mm; hangers from the same stock) | 2 |
| 75 mm locking caster, M12 threaded stem, 50 kg rated | 4 |
| Nylon cable ties | 2 |
| Snap-on Ø42 mm tube cable clips | 3 |
| 12 mm velcro cable straps | 4 |
| Walnut board, 20 mm, cut to 723 × 380 mm | 1 |
| Stainless round tube Ø25.4 × 1.5 mm, 730 mm (tray rails) | 2 |
| Ø25 mm pipe-saddle clip + 2 short wood screws each | 4 |
| Steel U-channel / cable trunking, 80 mm wide, cut to 640 mm, + 4 short wood screws | 1 |
| 6-outlet power strip | 1 |

Fabricated (simple bending / folding, no welding except the shoes and caster bosses): the 4 bent frames, the 2 hangers (40×6 flat bar), the 2 tray collars (bent strip with two small rail cradles), the PC shelf.

## Stress (hand calculation, not FEA)
Loads are doubled for bumps when rolling. Each part is checked against the 304 stainless yield (205 MPa); casters are checked against their 50 kg rating. Most loaded: **casters at about 57 %**, then front frame bend 32 %, back frame 26 %, modem bracket 20 %. Everything else is under 20 %. The full ranking is in the viewer under "Stress heatmap".
