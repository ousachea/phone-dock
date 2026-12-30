"""Build tv_stand_<version>_preview.html: a 3D viewer that names and measures each part on hover.

Run after re-exporting the .glb:
  npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v6_preview.glb tv_stand_v6.forma
  python3 make_preview.py v22       # or v5 to v21
In v7, clicking the TV opens an angle panel that tilts the TV live and lists the steps.

  python3 make_preview.py v14 --data   # instead: write viewer/public/models/v14.{json,glb} for the React viewer
"""
import base64
import json
import pathlib
import re
import sys

here = pathlib.Path(__file__).parent

# Part name prefix -> (label, spec). Sizes on hover come from the model itself.
COMMON = {
    "caster": ("Locking caster", "75 mm wheel on a plate, rated at least 40 kg."),
    "console": ("Games console (mock)", "Shown lying flat, 390 × 260 × 104 mm."),
    "tv": ('55" TV (mock)', "VESA 300 × 300, about 15 kg."),
}
V5 = {
    "outer_post": ("Outer post (sleeve)", "Ø50.8 × 2 mm steel tube, 600 mm from the junction. Pull pin 30 mm below the top."),
    "leg_front": ("Front leg", "Ø50.8 × 2 mm tube, 555 mm centre to centre, 35.8° below horizontal."),
    "leg_back": ("Back leg", "Ø50.8 × 2 mm tube, 477 mm centre to centre, 42.8° below horizontal."),
    "inner_tube": ("Inner tube (slides)", "Ø44.45 × 2 mm tube, 780 mm. 7 pin holes, 50 mm apart, 260–560 mm below the top."),
    "crossbar": ("Crossbar", "Ø38.1 × 2 mm tube, 800 mm, welded across the back of both inner tubes, 100 mm past each, 20 mm below their tops. Hidden behind the TV."),
    "vesa_bar_top": ("VESA bar, top", "40 × 6 mm flat bar, 670 mm. TV bolt holes at ±150 mm."),
    "vesa_bar_bottom": ("VESA bar, bottom", "40 × 6 mm flat bar, 670 mm. TV bolt holes at ±150 mm."),
    "tray_rim": ("Console tray rim", "Ø25.4 × 1.5 mm tube bent to 600 × 380 mm (centreline), 60 mm corner radius, about 1860 mm long."),
    "tray_floor": ("Console tray floor", "3 mm steel sheet, 600 × 380 mm, 187 vent holes Ø10 mm at 30 mm pitch."),
}
V6 = {
    "outer_post": ("Outer post (sleeve)", "50.8 mm (2\") square × 2.1 mm steel tube, 625 mm from the bottom of the junction. Pull pin 30 mm below the top."),
    "leg_front": ("Front leg", "50.8 mm square tube, 555 mm centre to centre, 35.8° below horizontal. Both ends cut to fit."),
    "leg_back": ("Back leg", "50.8 mm square tube, 477 mm centre to centre, 42.8° below horizontal. Both ends cut to fit."),
    "foot": ("Foot", "50.8 mm square tube, 110 mm, horizontal. Leg welds on top, caster plate underneath."),
    "inner_tube": ("Sliding tube", "44.45 mm (1.75\") square × 2.1 mm tube, 780 mm. Slides in the post with ~1 mm play per side. 7 pin holes, 50 mm apart, 260–560 mm below the top."),
    "tray_rim": ("Console tray rim", "25.4 mm (1\") square tube, 625 × 405 mm outside, 45° mitred corners. The sides run through both leg junctions."),
    "tray_floor": ("Console tray floor", "3 mm steel sheet, 577 × 357 mm, 187 square vents (9 mm) at 30 mm pitch. Welded inside the rim, 14 mm below its top edge."),
    "crossbar": ("Crossbar", "38.1 mm (1.5\") square tube, 800 mm, welded across the front of both sliding tubes, 20 mm below their tops. The VESA arms hook over it. Hidden behind the TV."),
    "lower_rail": ("Lower rail", "25.4 mm (1\") square tube, 670 mm, welded across the front of the sliding tubes 200 mm below the TV centre. The arms' lock tabs tuck under it."),
    "vesa_arm": ("VESA arm", "40 × 6 mm flat bar formed in one piece: J-hook with rounded bends over the crossbar, lock tab with a thumb-screw hole under the lower rail. 505 mm tall. Bolts to the TV at x = ±150 mm; slots fit VESA 200 or 300 tall. Centre cut-out saves weight."),
}

V7 = {
    "post": ("Fixed post", "50.8 mm (2\") square × 2.1 mm steel tube, 825 mm, from the junction to 1275 mm. 7 pin holes, 50 mm apart, 760–1060 mm above the floor."),
    "leg_front": ("Front leg", "50.8 mm square tube, 555 mm centre to centre, 35.8° below horizontal. Bolts into a junction plate pair at the top and a shoe at the bottom."),
    "leg_back": ("Back leg", "50.8 mm square tube, 477 mm centre to centre, 42.8° below horizontal. Bolts into a junction plate pair at the top and a shoe at the bottom."),
    "junction_plate": ("Junction plate", "5 mm laser-cut steel, one each side of the post and legs. 6 × M8 screws each, plus 2 for the tray on the inner plates."),
    "shoe": ("Leg shoe", "4 mm folded steel U, 110 × 80 mm base. The leg drops in and takes 4 × M8 through the walls; the caster takes 4 × M8 underneath."),
    "tray": ("Console tray", "2 mm folded steel tray, 538 × 380 × 26 mm, rounded corners, 176 square vents. 2 × M8 into each inner junction plate."),
    "sleeve": ("Sliding sleeve", "57.15 mm (2.25\") square × 2.1 mm tube, 560 mm. Slides over the fixed post with ~1 mm play per side. The crossbar and lower rail bolt to it."),
    "crossbar": ("Crossbar", "38.1 mm (1.5\") square tube, 800 mm. 2 × M8 into each sleeve, through 14 mm access holes in its front face. The hangers hook over it."),
    "lower_rail": ("Lower rail", "38.1 mm (1.5\") square tube, 677 mm. 2 × M8 into each sleeve. The hangers' lock tabs screw up into it."),
    "plunger": ("Pull pin", "10 mm spring indexing plunger on a small bracket, 2 × M8 into the back of the sleeve. Pull, slide the TV up or down, let it click into the next hole."),
    "hanger": ("Hanger", "40 × 6 mm formed flat bar: J-hook over the crossbar, lock tab under the lower rail (1 × M8), and a side ear that carries the tilt pivot."),
    "tv_arm": ("TV arm (tilts)", "40 × 6 mm formed flat bar with VESA 200/300 slots and an ear folded back. Pivots on 1 × M8; a second M8 in a curved slot locks the angle. Click the TV to see how."),
    "bolts": ("M8 × 16 socket cap screws", "Every screw on the stand is this one size: 78 in total (54 shown here, plus 8 inside the crossbar and rail and 16 under the casters). One 6 mm Allen key does them all."),
}
V8 = {
    "side_frame": ("Side frame (welded)", "One piece: 2\" square post + front leg (555 c-c, 35.8°) + back leg (477 c-c, 42.8°) + two 110 mm feet. M12 nut under each foot for a caster. 7 pin holes in the post, 760–1060 mm up."),
    "tray": ("Console tray", "2 mm folded steel, 548 × 380 × 40 mm, 187 square vents. 2 × M8 into each post. It also ties the two side frames together."),
    "carriage": ("Carriage (welded)", "One piece: two 2.25\" square sleeves (560 mm), 1.5\" crossbar (800 mm) and lower rail (677 mm). Slides over both posts at once. Threaded bosses on the back for the pull pins."),
    "pull_pin": ("Pull pin", "10 mm spring indexing plunger, screws into the carriage by hand. Pull, slide the TV up or down, let it click into the next hole."),
    "hanger": ("Hanger", "40 × 6 mm formed flat bar: J-hook over the crossbar, lock tab under the lower rail (1 × M8), and a side ear that carries the tilt pivot."),
    "tv_arm": ("TV arm (tilts)", "40 × 6 mm formed flat bar with VESA 200/300 slots and an ear folded back. Pivots on 1 × M8; a second M8 in a curved slot locks the angle. Click the TV to see how."),
    "bolts": ("M8 × 16 socket cap screws", "The whole stand uses 10: 4 for the tray, 2 lock tabs, 2 tilt pivots, 2 tilt locks. One 6 mm Allen key."),
    "caster": ("Locking caster", "75 mm wheel on an M12 threaded stem. Screws into the foot by hand, then snug with a spanner. Rated at least 40 kg."),
}
V9 = {
    "post": ("Post", "2\" (50.8 mm) square × 2.1 mm tube, 785 mm, cut square. Slides 75 mm into the Y-hub, 1 × M8. 7 pin holes, 760–1060 mm above the floor."),
    "leg_front": ("Front leg", "2\" square tube, 480 mm, both ends cut at 35.8°. Slides into the Y-hub and the foot, 1 × M8 at each end."),
    "leg_back": ("Back leg", "2\" square tube, 402 mm, both ends cut at 42.8°. Slides into the Y-hub and the foot, 1 × M8 at each end."),
    "hub": ("Y-hub", "Small welded fitting: a core block with three 2.25\" sockets (post up, legs out at 35.8° and 42.8°). The tray screws to its inner face (2 × M8)."),
    "foot": ("Foot", "Small welded fitting: an angled 2.25\" socket for the leg on a flat block, with an M12 nut underneath for the caster."),
    "tray": ("Console tray", "2 mm folded steel, 542 × 380 × 40 mm, 187 square vents. 2 × M8 into each Y-hub. It ties the two sides together."),
    "sleeve": ("Sleeve", "2.25\" square tube, 560 mm, slides over the post. Two saddles on the front take the crossbar and lower rail (1 × M8 each). Threaded boss on the back for the pull pin."),
    "crossbar": ("Crossbar", "1.5\" (38.1 mm) square tube, 800 mm. Drops into the top saddles, 1 × M8 each end. The hangers hook over it."),
    "lower_rail": ("Lower rail", "1.5\" square tube, 677 mm. Drops into the lower saddles, 1 × M8 each end. The hangers' lock tabs screw up into it."),
    "pull_pin": ("Pull pin", "10 mm spring indexing plunger, screws into the sleeve by hand. Pull, slide the TV up or down, let it click into the next hole."),
    "hanger": ("Hanger", "40 × 6 mm formed flat bar: J-hook over the crossbar, lock tab under the lower rail (1 × M8), and a side ear that carries the tilt pivot."),
    "tv_arm": ("TV arm (tilts)", "40 × 6 mm formed flat bar with VESA 200/300 slots and an ear folded back. Pivots on 1 × M8; a second M8 in a curved slot locks the angle. Click the TV to see how."),
    "bolts": ("M8 × 16 socket cap screws", "24 in total, one per joint: 2 posts, 4 legs at the hubs, 4 legs at the feet, 4 tray, 4 saddles, 2 lock tabs, 2 tilt pivots, 2 tilt locks. One 6 mm Allen key."),
    "caster": ("Locking caster", "75 mm wheel on an M12 threaded stem. Screws into the foot by hand. Rated at least 40 kg."),
}
V10 = {**V9,
    "post": ("Post", "2\" (50.8 mm) square × 2.1 mm tube, 785 mm, cut square. Slides 75 mm into the front leg's top socket, 1 × M8. 7 pin holes, 760–1060 mm above the floor."),
    "front_leg": ("Front leg (one piece)", "Bent 2\" square tube (~560 mm before bending) welded to the junction block, which has the post socket on top and the back-leg socket behind. Curves down to vertical; M12 plug in the end for the caster. The tray screws to the block (2 × M8)."),
    "back_leg": ("Back leg", "Bent 2\" square tube, ~480 mm before bending. The straight top end slides 70 mm into the front leg's socket, 1 × M8. Curves down to vertical; M12 plug in the end for the caster."),
    "tray": ("Console tray", "2 mm folded steel, 542 × 380 × 40 mm, 187 square vents. 2 × M8 into each front leg's junction block. It ties the two sides together."),
    "bolts": ("M8 × 16 socket cap screws", "18 in total: 2 posts, 2 back legs, 4 tray, 4 saddles, 2 lock tabs, 2 tilt pivots, 2 tilt locks. One 6 mm Allen key."),
    "caster": ("Locking caster", "75 mm wheel on an M12 threaded stem. Screws up into the leg end from below, by hand. Rated at least 40 kg."),
}
V11 = {**V10,
    "post": ("Post", "2\" (50.8 mm) square × 2.1 mm tube, 825 mm, from the leg joint to the top. Its bottom slides over the front leg's crown; one M8 locks post, crown and back leg together. 7 pin holes, 760–1060 mm up."),
    "front_leg": ("Front leg", "Tapered flat-oval tube, 60 × 30 mm at the top to 42 × 21 at the foot, 602 mm, 32° below horizontal, splayed 11° out. A 1.75\" square crown is welded to its top (hidden inside the post). M12 boss at the foot for the caster."),
    "back_leg": ("Back leg", "Tapered flat-oval tube, 60 × 30 to 42 × 21 mm, 522 mm, 38° below horizontal, splayed 14° out. A flat tongue on its top drops into the crown's slot (hidden inside the post). M12 boss at the foot."),
    "tray": ("Console tray", "2 mm folded steel, 548 × 380 × 40 mm, 187 square vents. 2 × M8 through each post into the crown. It ties the two sides together."),
    "bolts": ("M8 × 16 socket cap screws", "16 in total: 2 leg joints, 4 tray, 4 saddles, 2 lock tabs, 2 tilt pivots, 2 tilt locks. One 6 mm Allen key."),
    "caster": ("Locking caster", "75 mm wheel on an M12 threaded stem. Screws up into the boss at the foot of the leg, by hand. Rated at least 40 kg."),
}
V12 = {**V11,
    "front_leg": ("Front leg", "Round stainless steel tube (304), Ø48.3 × 2 mm at the top tapering to Ø34 at the foot, 602 mm, 32° below horizontal, splayed 11° out. Polished. A 1.75\" square crown is welded to its top (hidden inside the post). M12 boss at the foot for the caster."),
    "back_leg": ("Back leg", "Round stainless steel tube (304), Ø48.3 × 2 mm tapering to Ø34, 522 mm, 38° below horizontal, splayed 14° out. Polished. A flat tongue on its top drops into the crown's slot (hidden inside the post). M12 boss at the foot."),
}
V13 = {**V12,
    "front_leg": ("Front leg", V12["front_leg"][1].replace("1.75\" square crown", "1.75\" round crown")),
    "post": ("Post", "Round 304 stainless tube, Ø50.8 (2\") × 1.65 mm, 825 mm, polished. Its bottom slides over the front leg's crown; one M8 locks post, crown and back leg together. 7 pin holes, 760–1060 mm up."),
    "sleeve": ("Sleeve", "Round 304 stainless tube, Ø57.15 (2.25\") × 1.65 mm, 560 mm, slides over the post (~1.5 mm play per side). The pull pin also stops it turning. Two saddles on the front take the crossbar and lower rail (1 × M8 each)."),
    "crossbar": ("Crossbar", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 800 mm. Drops into the top saddles, 1 × M8 each end. The hangers hook over it."),
    "lower_rail": ("Lower rail", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 677 mm. Drops into the lower saddles, 1 × M8 each end. The hangers' lock tabs screw up into it."),
}
V14 = {**V13,
    "front_frame": ("Front frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. It stands up as the front half of the post, bends (90 mm radius) at the junction and runs straight down to the front caster: 32° below horizontal, splayed out sideways. M12 boss at the foot."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The back half of the post, bending down to the back caster. Two M8 screws front to back join it to the front frame: one just above the bend, one at 690 mm."),
    "sleeve": ("Sleeve", "Obround 304 stainless tube, 49 × 92 mm, 560 mm, slides over the pair of frame tubes and can't turn. Two saddles on the front take the crossbar and lower rail (1 × M8 each). Threaded boss on the back for the pull pin."),
    "tray": ("Console tray", "2 mm folded stainless, 556 × 380 × 40 mm, 187 square vents. 1 × M8 into each of the four frame tubes. It ties the two sides together."),
    "bolts": ("M8 × 16 socket cap screws", "18 in total: 4 frame joints (2 per side, top and bottom), 4 tray, 4 saddles, 2 lock tabs, 2 tilt pivots, 2 tilt locks. One 6 mm Allen key."),
    "lower_rail": ("Lower rail", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 669 mm. Drops into the lower saddles, 1 × M8 each end. The hangers' lock tabs screw up into it."),
}
V15 = {**V14,
    "tray": ("Console tray", "2 mm folded stainless, 556 × 380 × 40 mm, 187 square vents. Each side wall rises into an ear with two tabs that wrap the tube pair; the bottom frame-joint screw passes through both, into a clinch nut in the back tab. No separate tray screws."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The back half of the post, bending down to the back caster. Two M8 × 90 screws join it to the front frame: the bottom one also clamps the tray, the top one's head is the sleeve's bottom stop."),
    "bolts": ("M8 socket cap screws", "14 in total, each clamping two or more parts: 4 × M8 × 90 frame joints (bottom: both frames + tray; top: both frames + sleeve stop), 4 saddles (bar + sleeve), 2 lock tabs (hanger + rail), 2 tilt pivots and 2 tilt locks (hanger + TV arm). One 6 mm Allen key; no loose nuts."),
}
V16 = {**V15,
    "power_strip_cradle": ("Power-strip cradle", "Folded 2 mm stainless channel across the back of the posts, 640–720 mm up. Inside 596 × 73 × 50 mm: fits a 6-outlet strip up to about 590 × 70 mm, outlets up, held by a hook-and-loop strap through two slots. Its back plate is clamped by the two top frame-joint screws."),
    "power_strip": ("6-outlet power strip (mock)", "Not supplied. Shown 480 × 55 × 38 mm."),
    "lower_shelf": ("Lower shelf", "2 mm folded stainless, 745 × 570 × 30 mm, vented, 183 mm off the floor with 265 mm clear under the top tray. For the ITX PC and the modem. Drops onto the side rails; folded lips outside the rails locate it (no screws)."),
    "shelf_rail": ("Shelf rail", "Ø25.4 × 1.65 mm 304 stainless tube, 680 mm, with a clamp block at each end that grips the leg. One M8 × 40 per clamp grips the leg and holds the rail."),
    "cable_channel": ("Cable channel", "60 × 40 mm folded stainless U-channel, 507 mm, up the back centre from the lower shelf to the power-strip cradle. Hooks over the cradle's back wall (no screws). Cables from both shelves run up it to the power strip."),
    "cable_channel_cover": ("Cable channel cover", "Snap-on 60 mm cover for the cable channel, 480 mm. Pull it off to add or remove a cable."),
    "router": ("Wi-Fi router (mock)", "Not supplied. Shown 150 × 230 × 45 mm with antennas, on the top tray for the best signal."),
    "itx_pc": ("Small ITX PC (mock)", "Not supplied. Shown 180 × 330 × 230 mm (about 13 litres), on the lower shelf."),
    "modem": ("Modem (mock)", "Not supplied. Shown 200 × 160 × 40 mm, on the lower shelf."),
    "console": ("PS4 / PS5 (mock)", "Not supplied. Shown lying flat, 390 × 260 × 104 mm (PS5 size), on the top tray."),
    "bolts": ("M8 socket cap screws", "18 in total, each clamping two or more parts: 4 × M8 × 90 frame joints, 4 × M8 × 40 shelf-rail clamps, 10 × M8 × 16. One 6 mm Allen key; no loose nuts."),
}
V17 = {**{k: v for k, v in V16.items() if k not in ("power_strip_cradle", "lower_shelf", "shelf_rail", "cable_channel", "cable_channel_cover")},
    "cable_spine": ("Cable spine", "2 mm folded stainless box section bridging the two back tubes, 495–720 mm up, 536 × 80 mm inside. Its front plate is clamped by the two top frame-joint screws, so it is part of the frame and stiffens it. The power strip lies inside; cables enter through slots in the top and bottom, the wall cord leaves by the side slot."),
    "cable_spine_cover": ("Cable spine cover", "Snap-on 2 mm stainless back cover for the cable spine. Two pressed-out hooks carry the modem by its keyhole wall mounts."),
    "pc_bracket": ("PC bracket", "2 mm folded stainless tray, 430 × 200 mm, vented, on two 30 mm straps that hook over the crossbar; its front wall rests against the lower rail. Rides up and down with the TV, so the PC stays hidden behind it. No screws. For an ITX PC up to about 330 × 180 × 230 mm (13 L), lying on its side."),
    "power_strip": ("6-outlet power strip (mock)", "Not supplied. Shown 480 × 55 × 38 mm, lying inside the cable spine, outlets up."),
    "itx_pc": ("Small ITX PC (mock)", "Not supplied. Shown 330 × 180 × 230 mm (about 13 litres), on the PC bracket behind the TV."),
    "modem": ("Modem (mock)", "Not supplied. Shown 200 × 160 × 40 mm, hung on the cable spine's cover by its keyhole mounts."),
    "router": ("Wi-Fi router (mock)", "Not supplied. Shown 150 × 230 × 45 mm with antennas, on the front right of the top tray for the best signal."),
    "bolts": ("M8 socket cap screws", "14 in total, each clamping two or more parts: 4 × M8 × 90 frame joints (the top ones also clamp the cable spine), 10 × M8 × 16. One 6 mm Allen key; no loose nuts."),
}
V18 = {**V17,
    "front_frame": ("Front frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The front half of the post, bending down to the front caster. Posts 800 mm apart, footprint 1000 × 900 mm."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The back half of the post, bending down to the back caster. Two M8 × 90 screws join it to the front frame: the bottom one also clamps the tray, the top one holds the cable spine and its head is the sleeve's bottom stop."),
    "tray": ("Console tray", "2 mm folded stainless, 756 × 380 × 40 mm, vented. Each side wall rises into an ear with two tabs that wrap the tube pair; the bottom frame-joint screw passes through both. Room for the PS5 and the router side by side with space to spare."),
    "crossbar": ("Crossbar", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 1000 mm. Drops into the top saddles, 1 × M8 each end. The hangers and the PC bracket hook over it."),
    "lower_rail": ("Lower rail", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 869 mm. Drops into the lower saddles, 1 × M8 each end. The hangers' lock tabs screw up into it."),
    "cable_spine": ("Cable spine", "2 mm folded stainless box section bridging the two back tubes, 495–720 mm up, 732 × 80 mm inside. Its front plate is clamped by the two top frame-joint screws, so it is part of the frame and stiffens it. The power strip lies inside; cables enter through slots in the top and bottom, the wall cord leaves by the side slot."),
}
V19 = {**{k: v for k, v in V18.items() if k not in ("sleeve", "pull_pin")},
    "crossbar": ("Crossbar", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 1000 mm, with a welded shoe at each post. One M8 × 130 through-bolt per end goes across the bar and both frame tubes. Fixed at 1410 mm (TV centre 1150). The hangers and the PC bracket hook over it."),
    "lower_rail": ("Lower rail", "Round 304 stainless tube, Ø38.1 (1.5\") × 1.65 mm, 869 mm, with a welded shoe at each post. One M8 × 130 through-bolt per end goes across the rail and both frame tubes. The hangers' lock tabs screw up into it."),
    "front_frame": ("Front frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The front half of the post (top at 1440 mm, hidden behind the TV), bending down to the front caster. Posts 800 mm apart, footprint 1000 × 900 mm."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The back half of the post, bending down to the back caster. Joined to the front frame by four screws: two frame joints (tray, cable spine) and the two bar through-bolts."),
    "bolts": ("M8 socket cap screws", "14 in total, each clamping two or more parts: 4 × M8 × 130 bar through-bolts (bar + both frames), 4 × M8 × 90 frame joints, 6 × M8 × 16. One 6 mm Allen key; no loose nuts."),
}
V20 = {**{k: v for k, v in V19.items() if k not in ("cable_spine", "cable_spine_cover")},
    "power_strip_bracket": ("Power-strip bracket", "2 mm stainless plate on the outer side of the right post, 505–1050 mm up. Tabs wrap the tube pair at both frame joints, so the two joint screws clamp it (no extra screws). The power strip stands on it, outlets facing out, held by two hook-and-loop straps through the slots."),
    "modem_bracket": ("Modem bracket", "The same plate on the outer side of the left post, clamped by that side's two frame-joint screws. The modem hangs on it by its own keyhole mounts."),
    "cable_channel": ("Clip-on cable channel", "30 × 22 mm stainless channel with a snap-off lid, clipped up the back of the back tube from 560 to 1420 mm. TV and PC cables run down it; tray cables run up it to the power strip."),
    "cable_channel_tray": ("Tray cable channel", "30 × 22 mm clip-on channel along the back of the console tray, 760 mm. Carries the modem cable across from the left post to the power strip on the right."),
    "leg_conduit": ("Leg conduit", "Ø22 mm split conduit clipped along the outer side of the right back leg. The power strip's wall cord runs down it and leaves near the caster."),
    "power_strip": ("6-outlet power strip (mock)", "Not supplied. Shown 480 × 55 × 38 mm, standing on the right post bracket, outlets facing out."),
    "modem": ("Modem (mock)", "Not supplied. Shown 200 × 160 × 40 mm, hung on the left post bracket."),
    "bolts": ("M8 socket cap screws", "14 in total, each clamping two or more parts: 4 × M8 × 130 bar through-bolts, 2 × M8 × 100 bottom frame joints, 2 × M8 × 90 top frame joints, 6 × M8 × 16. One 6 mm Allen key; no loose nuts."),
}
_GRID = " Universal mount: a grid of 5.5 × 70 mm slots every 20 mm takes M4/M5 or #8 screws (with nuts) at any spacing, for any device's keyhole or screw mounts."
V21 = {**{k: v for k, v in V20.items() if k != "cable_channel_tray"},
    "power_strip_bracket": ("Power-strip bracket", "2 mm stainless plate on the INNER side of the right post, 900–1430 mm up, hidden behind the TV. Two back tabs wrap the tube pair where the bar through-bolts pass, so those bolts clamp it (no extra screws). The power strip hangs on it, outlets facing in." + _GRID),
    "modem_bracket": ("Modem and Wi-Fi bracket", "The same plate on the inner side of the left post, clamped by that side's two bar through-bolts. Carries the modem with the Wi-Fi router above it." + _GRID),
    "cable_channel_top": ("Top cable channel", "30 × 22 mm clip-on channel across the top, between the two brackets, behind the hangers. Carries the modem and router cables across to the power strip."),
    "cable_channel": ("Clip-on cable channel", "30 × 22 mm stainless channel with a snap-off lid, clipped up the back of the back tube from 560 to 1420 mm. Tray cables run up it to the power strip; the right one also carries the wall cord down."),
    "power_strip": ("6-outlet power strip (mock)", "Not supplied. Shown 480 × 55 × 38 mm, hung on the right bracket, outlets facing in, behind the TV."),
    "power_cord": ("Power strip cord (mock)", "The strip's own cord: out of its bottom end, through a notch into the right back-tube channel, down the channel, into the conduit along the right back leg, out at the foot and along the floor to the wall plug."),
    "modem": ("Modem (mock)", "Not supplied. Shown 200 × 160 × 40 mm, on the left bracket behind the TV."),
    "router": ("Wi-Fi router (mock)", "Not supplied. Shown 150 × 230 × 45 mm, standing on the left bracket above the modem; its antennas rise above the TV for a clear signal."),
    "bolts": ("M8 socket cap screws", "14 in total, each clamping two or more parts: 4 × M8 × 140 bar through-bolts (bar + both frames + top bracket), 4 × M8 × 90 frame joints, 6 × M8 × 16. One 6 mm Allen key; no loose nuts."),
}
V22 = {**{k: v for k, v in V21.items() if k not in ("leg_conduit", "cable_channel", "cable_channel_top", "tv_arm")},
    "power_strip_bracket": ("Device plate (power strip)", "Flat 2 mm polished 304 stainless plate, 148 × 465 mm, rounded corners, against the inner side of the right post. Hangs tool-free by two keyholes on two M6 button-head screws in the back tube: lift 10 mm and it comes off with the strip. Two pairs of long slots take velcro straps round the strip (dual-lock pads behind it); an oval pass-through lets the console's power cable cross from behind the post."),
    "modem_bracket": ("Device plate (modem + Wi-Fi)", "The same plate as the power-strip side, mirrored, on the left post: the modem and the Wi-Fi router strap to it (velcro through the slots, dual-lock pads behind). Hangs tool-free on two keyhole screws; lift it off with both devices on."),
    "pc_bracket": ("PC shelf", "2 mm folded stainless tray, 734 × 260 × 17 mm (as wide as the console tray), vented, spanning post to post behind the lower rail and hidden behind the TV. No screws of its own: an ear at each end, behind the post, has an open slot that hooks over the lower-rail through-bolt (the 3rd screw up the post). Loosen that bolt, hook the shelf on, tighten. A grommet hole lets the strip's cord through."),
    "itx_pc": ("Small ITX PC (mock)", "Not supplied. Shown 330 × 180 × 230 mm (about 13 litres), on the PC shelf behind the TV."),
    "crossbar": ("Crossbar", "40 × 6 mm 304 stainless flat bar on edge (the same stock as the hangers), 842 mm. It runs INSIDE both posts, through the 7 mm slot between each post's front and back tube, flush with the posts' outer sides. One M8 × 110 through-bolt per end, through a Ø8.5 mm hole 21.2 mm from each end, clamps it between the two tubes. The hangers hook over it."),
    "lower_rail": ("Lower rail", "40 × 6 mm 304 stainless flat bar on edge, 842 mm, the same as the crossbar: inside both posts, in the slot between the tubes, one M8 × 110 through-bolt per end, through a Ø8.5 mm hole 21.2 mm from each end. It moves with the TV height. The PC shelf hooks over its top."),
    "front_frame": ("Front frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished, with a turned stainless foot welded on its end for the caster. The front half of the post: it stands 7 mm in front of the back tube, leaving the slot the crossbar and lower rail sit in. Three pairs of bolt holes, 40 mm apart, set the TV height (TV centre 115, 111 or 107 cm)."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished, with a turned stainless foot welded on its end. The back half of the post, 7 mm behind the front tube. Joined to the front frame by three screws: the frame joint just above the bend (with a spacer in the slot) and the two bar through-bolts (with the bars in the slot)."),
    "tray": ("Console tray (walnut)", "Solid walnut board, 20 mm, 742 × 380 mm, rounded corners. Sits on the T-bar's flange and screws to it from below; the PS5's cables drop over its back edge into the cable channel."),
    "cable_channel": ("Cable channel", "Stock steel U-channel (cable trunking), 1.5 mm, 640 mm long, 80 mm wide. It is screwed under the back edge of the walnut shelf by its front flange (4 short wood screws), and its back wall comes up flush with the shelf top. The PS5's power and HDMI cables drop over the back of the shelf into it, out of sight, and leave from the open right end up the post."),
    "hanger": ("Hanger", "Formed 40 × 6 mm stainless flat bar, like a universal monitor plate. Its two VESA slots run 95 to 205 mm above and below the TV centre, and the hanger slides along the crossbar 100 to 200 mm off centre, so it takes VESA 200, 300 or 400 TVs. The TV fixes to it with hand knobs. A J-hook at the top reaches back over the crossbar; a J at the bottom tucks under the PC shelf floor and a hand knob locks it there."),
    "tv": ("55\" TV (mock)", "VESA 300 × 300, about 15 kg, 25 mm thick. Fixed to the two hangers with 4 hand knobs; the hangers also fit VESA 200 and 400 TVs."),
    "cable_straps": ("Velcro cable strap", "Stock 12 mm hook-and-loop strap (reusable). Four of them hold the cables flat against the power-strip bracket plate, each in its own lane up to its outlet."),
    "tv_cable": ("TV power cable (mock)", "From the TV's back to the right post, then up the bracket plate to its outlet on the strip. Comes off with the TV."),
    "console_cable": ("PS5 cables (mock)", "Power and HDMI, side by side along the tray floor, then up the inner side of the right post (held by the post's cable ties): power up the bracket plate to the strip, HDMI forward to the TV. Comes off with the PS5."),
    "itx_pc_cable": ("PC cables (mock)", "Power across to the right post's bracket plate and up to the strip; HDMI over the PC and forward to the TV. Comes off with the PC."),
    "modem_cable": ("Modem power cable (mock)", "Up beside the router, along the underside of the crossbar, then down the bracket plate to the strip. Comes off with the modem."),
    "router_cable": ("Wi-Fi router power cable (mock)", "Along the underside of the crossbar, then down the bracket plate to the strip. Comes off with the router."),
    "bolts": ("M8 socket cap screws", "6 in total, each clamping two or more parts: 2 × M8 × 100 frame joints (one per post, just above the bend, through both tubes and the console tray rail's stem) and 4 × M8 × 110 bar through-bolts (front tube + bar + back tube, M8 flange nut behind). One 6 mm Allen key and a 13 mm spanner. The hangers and TV use hand knobs."),
    "cable_ties": ("White cable tie", "Stock white nylon cable ties: 2 round the right post's tube pair and the cord, 3 round the right back leg along the bend."),
    "cable_clips": ("Snap-on cable clip", "Stock snap-on tube cable clip for Ø42 mm tube (nylon), 3 along the right back leg. Holds the power strip's cord against the frame."),
    "power_cord": ("Power strip cord (mock)", "The strip's own cord: out of its bottom end to the back of the right back tube, down the post in two cable ties, round the bend and along the top of the right back leg in three snap-on clips, off the leg behind the caster and along the floor to the wall plug."),
    "caster": ("Locking caster", "Stock 75 mm twin-wheel locking caster on an M12 threaded stem: round swivel plate, a hood over the twin wheels and a brake pedal on the outside. Screws up into the turned foot by hand. Rated at least 50 kg each."),
    "bracket_screws": ("Plate hanging screw", "Stock M6 × 12 button-head screw in a rivet nut in the back tube, 2 per plate. Each back tube has 3 pairs of rivet nuts, 40 mm apart (top pair at 100 and 129 cm), so a plate can hang at its top setting or 4 / 8 cm lower: move the two screws and drop the plate's keyholes over them. Lower a plate only as far as you lower the TV."),
    "vesa_knobs": ("VESA knob screw", "Stock M8 star-knob screw (Ø28 knob), 4 in total. From behind the hanger, through its VESA slot and a 12 mm spacer, into the TV's VESA insert. Turned by hand: slide it along the slot to the TV's hole height (100, 150 or 200 mm from the centre) and tighten."),
    "lock_knobs": ("Hanger lock knob", "Stock M8 × 25 star-knob screw and an M8 square nut, 2 in total. Up through the hanger's lower J and a 120 mm slot in the PC shelf floor into the nut. Loosen by hand to slide the hanger sideways to the TV's width spacing; tighten to lock it."),
    "tray_rail": ("Console tray rail", "Stock 304 stainless T-bar, 50 × 50 × 6 mm, 842 mm: the same idea as the lower rail. Its 6 mm stem runs through the slot in both posts just above the leg bend, clamped by the two bottom frame-joint screws. The top flange stops 21 mm short of each post, and the walnut board sits on it, held by 4 screws from below."),
    "std_plate": ("Standard TV wall plate", "Option instead of the hangers: the wall plate from any universal flat TV wall-mount kit (32-65\" TVs, VESA up to 400 × 400, 600-700 mm wide). It bolts to the front of the crossbar with 2 × M8 bolts through the bar's middle holes; its lower edge rests on the lower rail. Black powder-coated steel, store-bought."),
    "std_arms": ("Standard TV arm", "The two vertical arms from the same wall-mount kit, with its spacers. They screw to the TV's VESA holes (200, 300 or 400) and hook over the wall plate's top lip; lift the TV to take it off."),
    "std_bolts": ("Wall plate bolt", "Stock M8 × 20 hex bolt with a nut (13 mm spanner), 2 in total: through the wall plate and the crossbar's middle holes."),
    "std_tv_bolts": ("TV arm bolt", "The M6/M8 bolts that come with the wall-mount kit, 4 in total: through each arm and a spacer into the TV's VESA inserts."),
    "channel_screws": ("Channel screw", "Stock stainless pan-head wood screw, No. 6 × 12 mm, 4 in total, up through the cable channel's top flange into the walnut board."),
    "tray_screws": ("Tray screw", "Stock stainless pan-head wood screw, No. 8 × 16 mm, 4 in total, up through the T-bar's flange into the walnut board."),
    "pc_shelf": ("PC shelf", "Folded 2 mm 304 stainless tray, 734 × 260 mm, vented, 17 mm lips, behind the lower rail. Its front edge folds up and over the rail's top into a 600 mm hook, so it just hangs on the rail with no screws of its own. The hangers' lock knobs go up through the slots in its floor, which also holds it down. A grommet hole lets the strip's cord through."),
}
TILT = {  # pivot in viewer coordinates (metres, Y up, Z toward the viewer); matches tv_stand_v7.forma defaults
    "v7": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v8": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v9": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v10": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v21": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v20": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v19": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v18": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v17": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v16": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v15": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v14": {"pivot": [0, 1.150, 0.0739], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v13": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v12": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
    "v11": {"pivot": [0, 1.150, 0.056675], "min": -5, "max": 12, "parts": ["tv", "tv_arm_l", "tv_arm_r"]},
}

# "Take apart" offsets per part, in model mm (x across, y front-, z up). Versions without an entry
# explode radially from the centre instead.
_ex = {
    "post_l": (-120, 0, 160), "post_r": (120, 0, 160),
    "front_leg_l": (-120, 0, 0), "front_leg_r": (120, 0, 0),
    "back_leg_l": (-120, 140, -40), "back_leg_r": (120, 140, -40),
    "caster_front_l": (-120, 0, -110), "caster_front_r": (120, 0, -110),
    "caster_back_l": (-120, 140, -150), "caster_back_r": (120, 140, -150),
    "tray": (0, -250, 0), "console": (0, -250, 220),
    "sleeve_l": (-120, 0, 420), "sleeve_r": (120, 0, 420), "pull_pin_l": (-120, 90, 420), "pull_pin_r": (120, 90, 420),
    "crossbar": (0, -250, 480), "lower_rail": (0, -250, 400),
    "hanger_l": (0, -380, 420), "hanger_r": (0, -380, 420),
    "tv_arm_l": (0, -560, 420), "tv_arm_r": (0, -560, 420), "tv": (1150, 0, 150),   # TV moves out to the right, clear of the frame
}
_ex9 = {**_ex, "hub_l": (-120, 0, 0), "hub_r": (120, 0, 0),
        "leg_front_l": (-120, -90, -40), "leg_front_r": (120, -90, -40), "leg_back_l": (-120, 90, -40), "leg_back_r": (120, 90, -40),
        "foot_front_l": (-120, -160, -110), "foot_front_r": (120, -160, -110), "foot_back_l": (-120, 160, -110), "foot_back_r": (120, 160, -110),
        "caster_front_l": (-120, -160, -190), "caster_front_r": (120, -160, -190), "caster_back_l": (-120, 160, -190), "caster_back_r": (120, 160, -190)}
_ex11 = {**_ex, "post_l": (-120, 0, 260), "post_r": (120, 0, 260),
         "front_leg_l": (-120, -60, -20), "front_leg_r": (120, -60, -20), "back_leg_l": (-120, 160, -20), "back_leg_r": (120, 160, -20),
         "caster_front_l": (-120, -60, -120), "caster_front_r": (120, -60, -120), "caster_back_l": (-120, 160, -120), "caster_back_r": (120, 160, -120)}
_ex14 = {**_ex, "front_frame_l": (-120, -140, 0), "front_frame_r": (120, -140, 0), "back_frame_l": (-120, 140, 0), "back_frame_r": (120, 140, 0),
         "caster_front_l": (-120, -140, -120), "caster_front_r": (120, -140, -120), "caster_back_l": (-120, 140, -120), "caster_back_r": (120, 140, -120),
         "sleeve_l": (-120, 0, 520), "sleeve_r": (120, 0, 520), "pull_pin_l": (-120, 90, 520), "pull_pin_r": (120, 90, 520)}
# v16: offsets chosen for the staged assembly (each part lines up over its joint, then slides straight in)
_ex16 = {**_ex14,
         "tray": (0, -260, 300), "console": (0, -260, 520), "router": (0, -260, 560),
         "lower_shelf": (0, 0, -150), "shelf_rail_l": (-160, 0, 0), "shelf_rail_r": (160, 0, 0),
         "itx_pc": (0, -420, 0), "modem": (0, -420, 0),
         "power_strip_cradle": (0, 260, 0), "power_strip": (0, 260, 160),
         "cable_channel": (0, 330, 140), "cable_channel_cover": (0, 420, 0),
         "pull_pin_l": (0, 160, 0), "pull_pin_r": (0, 160, 0)}
_ex17 = {**{k: v for k, v in _ex16.items() if k not in ("power_strip_cradle", "lower_shelf", "shelf_rail_l", "shelf_rail_r", "cable_channel", "cable_channel_cover")},
         "cable_spine": (0, 280, 0), "cable_spine_cover": (0, 420, 0), "power_strip": (0, 300, 260), "modem": (0, 560, 0),
         "router": (0, -420, 300), "bracket_screws": (0, -300, 0), "vesa_knobs": (0, 300, 0), "lock_knobs": (0, 0, -250), "pc_shelf": (0, 300, 560), "itx_pc": (0, 520, 300)}
_ex19 = {k: v for k, v in _ex17.items() if not k.startswith(("sleeve", "pull_pin"))}
_ex20 = {**{k: v for k, v in _ex19.items() if not k.startswith("cable_spine")},
         "power_strip_bracket": (240, 0, 0), "modem_bracket": (-240, 0, 0), "power_strip": (420, 0, 0), "modem": (-420, 0, 0),
         "cable_channel_r": (0, 220, 0), "cable_channel_l": (0, 220, 0), "cable_channel_tray": (0, 300, 0), "leg_conduit_r": (160, 160, 0)}
_ex21 = {**{k: v for k, v in _ex20.items() if k != "cable_channel_tray"},
         "power_strip_bracket": (0, 260, 0), "modem_bracket": (0, 260, 0), "power_strip": (-200, 260, 0), "modem": (200, 260, 0),
         "router": (200, 260, 300), "cable_channel_top": (0, 200, 300), "power_cord": (0, 380, 0)}
# v23 / v24: two more styles (gen_styles.py writes their .forma). Common parts: steel tube, walnut, a store-bought
# universal TV wall-mount kit, 2-inch casters, M6 bolts.
_STD_MOUNT = {
    "tv_plate": ("TV wall plate (store-bought)", "The wall plate from any universal flat TV wall-mount kit (32-65\" TVs, VESA up to 400 × 400). Black powder-coated steel."),
    "tv_arms": ("TV arm (store-bought)", "The kit's two vertical arms and spacers: they screw to the TV's VESA holes and hook over the plate's top lip."),
}
V23 = {
    **_STD_MOUNT,
    "caster": ("Locking caster", "2-inch (50 mm) swivel caster with a brake, plate mount (4 × M6), rated 40 kg each."),
    "front_frame": ("Front frame", "Ø32 × 2 mm steel tube, bent, black powder coat: the post (117.5 cm tall) and the front leg in one piece. Two M6 rivet nuts in the post's front wall take the back leg's joint bolts."),
    "back_leg": ("Back leg", "Ø32 × 2 mm steel tube, bent, black powder coat. Its straight top (16 cm) sits against the back of the post and bolts through it (2 × M6 × 65); the bottom bolts down into the foot bar."),
    "foot": ("Walnut foot bar", "Solid walnut, 54 × 6 × 4 cm, rounded corners. The frame's two legs bolt down into it (2 × M6), and two casters screw up under its ends."),
    "lower_bar": ("Lower tie tube", "Ø24 × 1.5 mm steel tube, 90.8 cm, black. Bolts between the two back legs (1 × M6 each end, through a welded tab)."),
    "back_panel": ("Back panel", "Walnut-veneer board, 18 mm, 94 × 44 cm. Screwed to the back of both posts (4 × M6 into rivet nuts); the TV wall plate bolts to its front."),
    "cabinet": ("Cabinet", "Open walnut box, 18 mm board, 90.8 × 40 × 26 cm, with a middle shelf. Its sides bolt to the legs (2 × M6 each side). A slot in the top takes the power strip."),
    "cabinet_glass": ("Glass front", "5 mm tinted glass, 87.2 × 10.3 cm, in front of the lower shelf (slides in a groove)."),
    "power_strip": ("Power strip", "A stock 3-outlet power strip, 30 × 5 cm, dropped into the slot in the cabinet top so it sits flush."),
    "bolts": ("Bolts", "M6 socket cap bolts into rivet nuts and tee nuts (22), plus the 4 M8 VESA bolts from the TV mount kit. A 5 mm and a 6 mm Allen key."),
}
V24 = {
    **_STD_MOUNT,
    "caster": ("Locking caster", "2-inch (60 mm) swivel caster with a brake, plate mount (4 × M6) under a welded cap, rated 40 kg each."),
    "front_frame": ("Front frame", "Ø28 × 2 mm steel tube, bent, black powder coat: the front leg and the post (136.5 cm tall) in one piece, with the shelf tie welded on near the bottom. Rivet nuts take the joint bolts, rails, pegboard and hanging bar."),
    "back_leg": ("Back leg", "Ø28 × 2 mm steel tube, bent, black powder coat. Its straight top (18 cm) sits against the back of the post and bolts through it (2 × M6 × 55); the tie's end bolts to it lower down (1 × M6 × 45)."),
    "mount_rails": ("Mounting rail", "40 × 15 mm steel bar, 68.8 cm, black, 2 in total. Bolted across the front of both posts (1 × M6 into each post), above and below the TV's VESA bolts; the TV arms hook over the top one and rest on the lower one."),
    "tv_arms": ("TV arm (store-bought)", "The kit's two vertical arms and spacers: they screw to the TV's VESA holes and hook over the top mounting rail."),
    "pegboard": ("Pegboard", "Black steel pegboard, 2 mm, 63.2 × 30 cm, Ø6 holes on a 25 mm grid. Hooks, a headphone hanger and a controller rest clip into it."),
    "hang_bar": ("Hanging bar", "Ø24 mm steel tube, black, across the apex of both A-frames. The storage bag hangs from it."),
    "storage_bag": ("Storage bag", "Fabric hanging organiser, 52 × 11 × 22 cm, with pockets; it loops over the hanging bar."),
    "shelf": ("Shelf", "Walnut board, 18 mm, 68 × 26 cm, resting on the two side ties (screwed down from below)."),
    "bolts": ("Bolts", "M6 socket cap bolts into rivet nuts and threaded inserts (20), plus the 4 M8 VESA bolts from the TV mount kit. A 5 mm and a 6 mm Allen key."),
}

V25 = {
    **_STD_MOUNT,
    "side_frame": ("Side frame", "Shop-fitting slotted square upright, 40 × 40 × 2 mm steel, slots every 5 cm down the front, welded to a 55 cm foot of the same tube. Black powder coat. Shelves and hooks drop into the slots at any height. The post stands near the back of the foot, so the stand parks tight to a wall. The two sides stand 90 cm apart. An M10 nut is welded in under each end of the foot for a caster."),
    "mount_rails": ("Mounting rail", "40 × 15 × 1.5 mm rectangular steel tube, 98 cm, black, 2 in total. Bolted across the front of both posts; the TV arms hook over the top one and rest on the lower one."),
    "tv_arms": ("TV arm (store-bought)", "The two vertical arms and spacers from a universal flat TV wall-mount kit: they screw to the TV's VESA holes and hook over the top mounting rail. The kit's wall plate isn't used."),
    "back_panel": ("Back panel", "Veneered board, 18 mm, 98 × 83.5 cm, bolted to the back of both posts. It rests on both feet, and its middle reaches down between them to the bottom of the frame. It hides the cables and network gear and stiffens the frame. Cables pass through two matching 10 cm notches, one in the top edge behind the TV and one in the bottom edge below the base shelf, and two slots of the same size, one behind the soundbar and one behind the lower slot-in shelf, all on the centre line. Six small screw holes in the back, for the modem, router and power strip, don't go through to the front."),
    "shelf": ("Base shelf", "Veneered board, 18 mm, 98 × 37 cm, rounded front corners. It bolts down onto both feet, so it is also the stand's lower cross-brace. Holds a console."),
    "caster": ("Locking caster", "2-inch (50 mm) swivel caster with a brake and an M10 threaded stem, rated at least 50 kg. Screws into the foot by hand: no screws."),
    "acc_shelf": ("Slot-in shelf", "Add-on. Veneered board, 18 mm. The lower one is 98 × 25 cm and fits a 15-inch laptop, the upper one 100 × 18 cm for a 1 m soundbar. Rests on two brackets, up to 5 kg each."),
    "acc_bracket": ("Shelf bracket", "Add-on. Stock slotted-upright shelf bracket, 4 mm steel. Hooks into the post slots without tools and moves in 5 cm steps."),
    "console": ("Games console (mock)", "PS5 size, lying flat: 390 × 260 × 104 mm, on the base shelf."),
    "acc_pc": ("Small ITX PC (mock)", "330 × 230 × 180 mm (about 13 litres), about 4.5 kg, on the base shelf beside the console."),
    "acc_soundbar": ("Soundbar (mock)", "100 × 8.5 × 6 cm, on the upper shelf."),
    "acc_hook": ("Slot-in hook", "Add-on. Stock slotted-upright display hook, 7 cm long. Drops into any post slot without tools."),
    "acc_macbook": ("MacBook Air 15 (mock)", "Closed, 34 × 23.8 × 1.2 cm, on the lower slot-in shelf. There is 23 cm above the shelf: slide it out to open it."),
    "acc_iphone": ("iPhone 16 Pro Max (mock)", "16.3 × 7.8 × 0.8 cm, on a phone stand on the lower slot-in shelf."),
    "acc_phone_stand": ("Phone stand", "Add-on. Any stock desk phone stand up to about 20 cm tall with the phone on it."),
    "acc_magicpad": ("Honor MagicPad 2 (mock)", "27.5 × 18.1 × 0.6 cm, on a tablet stand on the lower slot-in shelf."),
    "acc_note10": ("Samsung Galaxy Note 10 (mock)", "15.1 × 7.2 × 0.8 cm, on its side in the phone rack."),
    "acc_note20": ("Samsung Galaxy Note 20 (mock)", "16.2 × 7.5 × 0.8 cm, on its side in the phone rack."),
    "acc_pixel": ("Google Pixel XL (mock)", "15.5 × 7.6 × 0.9 cm, on its side in the phone rack."),
    "acc_tablet_stand": ("Tablet stand", "Add-on. Any stock desk tablet stand. The tablet on it must stay under 23 cm tall."),
    "acc_phone_rack": ("Phone rack", "Add-on. Stock slotted desk rack for 3 phones, about 9 × 12 cm. The phones stand on their long side with the charging port at the back."),
    "acc_charger": ("USB-C charger (6 ports)", "Add-on. Stock 6-port USB-C desktop charger, about 10 × 6 × 3 cm, 100 W or more. Held behind the back board with velcro or a strap; leave air round it. One charger and one socket for the laptop, tablet and four phones."),
    "acc_pad": ("Game controller (mock)", "Hangs on the left post."),
    "acc_headset": ("Headset (mock)", "Hangs on the right post."),
    "acc_modem": ("Modem (mock)", "Hangs flat on the back of the panel by its own wall-mount keyholes: two screws, 10 cm apart here. Measure yours before drilling."),
    "acc_router": ("Wi-Fi router (mock)", "Hangs flat on the back of the panel by its own wall-mount keyholes: two screws, 8 cm apart here. Measure yours before drilling."),
    "acc_strip": ("Power strip (behind the panel)", "Add-on. Stock 8-socket power strip with a switch and a USB port (for the shelf lights), 45 × 5 × 3 cm, screwed to the back board through its two keyholes, 34 cm apart. Seven sockets are used, one is spare. About 5.5 cm is left to the wall for plugs, so use flat or angled ones."),
    "acc_sockets": ("Power sockets (mock)", "Part of the power strip."),
    "acc_screws": ("Wood screw 4 × 16 mm", "Add-on. Stock pan-head wood screw, 6 in total: two each for the modem, router and power strip. Leave the head about 3 mm proud and hang the device on it."),
    "acc_lan": ("Ethernet cable", "Add-on. Stock Cat 6 patch lead. Modem to router (1 m), and router to console (1.5 m), PC (1.5 m) and TV (2 m). They run behind the back board and through its notches; hold them with stick-on cable clips."),
    "acc_hdmi": ("HDMI cable", "Add-on. Stock HDMI cable to the TV: console (2 m), PC (2 m) and soundbar (1.5 m). Plug the soundbar into the TV's HDMI port marked ARC or eARC."),
    "acc_power": ("Power cable", "Add-on. Each device's own power lead, one per socket: modem, console, TV, PC, router, soundbar and USB-C charger, plus the strip's lead to the wall. Use flat or angled plugs: about 5.5 cm is free behind the sockets."),
    "acc_glow": ("Shelf LED strip", "Add-on. Self-adhesive 5 V USB RGB strip, cut to 88 cm, under the back edge of a slot-in shelf. Buy the two as one kit with a shared control box, so their colours match."),
    "acc_usb_charge": ("USB-C charging cable", "Add-on. USB-C to USB-C, 1 m each: laptop, tablet and four phones. They run from the charger through the lower slot and along the gap behind the shelf."),
    "acc_usb_shelf": ("USB cable (shelf lights)", "Comes with the shelf light kit. The two leads meet at the control box behind the back board, then one USB plug goes into the power strip. Each lead goes straight back through the slot behind its shelf, about 50 cm at most."),
    "acc_usb": ("USB cable", "Comes with the LED strip: about 50 cm, with a small control box. It stays behind the TV and plugs into the TV's USB port. Check that the port gives as many amps as the strip needs."),
    "acc_led": ("LED strip", "Add-on. Stock self-adhesive USB LED strip, about 3.3 m, stuck round the back of the TV. Powered from the TV's USB port."),
    "bolts": ("Bolts", "12 M6 socket cap bolts into rivet nuts, plus the 4 M8 VESA bolts from the TV mount kit. A 5 mm and a 6 mm Allen key."),
}

D1 = {   # the desk room
    "desk_top": ("Desk top", "The white board of a basic store desk, 190 × 60 cm, 2.5 cm thick. The surface is 70 cm high with the mouse pad on it."),
    "desk_frame": ("Desk leg frame", "Bare-metal look 40 × 40 mm steel end frame, comes with the desk."),
    "desk_beam": ("Desk tie bar", "Comes with the desk. Joins the two leg frames under the top."),
    "desk_tray": ("Cable tray", "Stock under-desk steel cable tray, 80 × 11 × 8 cm, white, screwed under the back of the top. Two end to end cover the full width between the legs. The cables drop in from behind."),
    "desk_raceway": ("Cable raceway (desk back)", "Stock J-shaped cable raceway, 80 × 11 × 8 cm, two end to end along the back edge of the top. The cables between the desk and the wall lie in it, so none hang in view. Open at the front, so you can lay cables in without unplugging them."),
    "desk_lightbar": ("Monitor light bar (mock)", "46 cm, over the seam of the two 27-inch monitors. The clip rests on both inner edges and a weight behind holds it. Check your clip fits: the edges are about 1.4 cm thick, and the screens must not move apart."),
    "desk_usb_lightbar": ("USB cable", "Light bar to the USB-C dock, 2 m (use an extension if yours is 1.5 m). Goes along the back of the left monitor and down its arm."),
    "desk_sleeve": ("Cable sleeve (desk leg)", "Stock cable sleeve, 47 cm, held to the back of the leg with Velcro. Left: the power leads of the strip and the TV. Right: the Ethernet cable."),
    "desk_straps": ("Velcro cable strap", "Two on each monitor arm, two on the laptop arm and two on the Dell's stand. Leave the cables a little loose at the arm joints."),
    "desk_strip": ("Surge-protected strip (6 sockets)", "Stock 6-socket strip with surge protection, about 32 × 5 × 4 cm. Two of them lie end to end in the cable tray, each with its own lead to the wall: never plug one strip into the other. Together they power both 27-inch monitors, the Dell, the soundbar, the dock, the PC, the USB-C charger, the PS4 and the network switch. The phone charging station takes one too. That is ten sockets; two are free."),
    "desk_switch": ("Network switch (5 ports)", "Stock 5-port gigabit switch, about 11 × 7 × 2.5 cm, in the right cable tray. One lead comes from the wall and four go out: PC, TV, PS4 and the MacBook's dock. All five ports are used."),
    "desk_lan_wall": ("Ethernet cable", "Cat 6, wall socket to the switch, 2 m. Down the right leg in its sleeve."),
    "desk_lan_pc": ("Ethernet cable", "Cat 6, switch to the PC, 1 m."),
    "desk_lan_dock": ("Ethernet cable", "Cat 6, switch to the USB-C dock, 0.5 m. Gives the MacBook wired internet; the dock needs an Ethernet port."),
    "desk_lan_tv": ("Ethernet cable", "Cat 6, switch to the wall TV, 3 m. Goes up the wall channel with the TV's other cables."),
    "desk_lan_ps4": ("Ethernet cable", "Cat 6, switch to the PS4, 0.5 m."),
    "desk_power_switch": ("Power cable", "The network switch's own small adapter and lead, 1.5 m."),
    "desk_usb_pad": ("USB cable (controller charger)", "Controller charger to the PC, 1 m. Pick a USB port that stays on while the PC sleeps."),
    "desk_pad": ("PS4 controller (mock)", "On its charger, within reach of your right hand."),
    "desk_pad_dock": ("Controller charger", "Stock USB charging stand for one PS4 controller, about 8 × 6 cm."),
    "desk_remotes": ("Remote holder", "Stock stick-on holder for two remotes (TV and soundbar), on the left side of the PC. Stick it clear of any air vents."),
    "desk_mug": ("Mug (mock)", "On the right, away from the keyboard and the devices."),
    "desk_coaster": ("Coaster", "Cork, 10 cm. Keeps rings off the mouse pad."),
    "desk_footrest": ("Footrest", "Stock sloped footrest, about 45 × 32 cm, 4 to 12 cm high."),
    "desk_dock": ("USB-C dock", "Runs both 27-inch monitors from the MacBook Air, and charges it, over one cable. Buy a Thunderbolt dock with two video outputs (M3 or M4 Air) or a DisplayLink dock (any Air, needs its app). On a plain USB-C dock a Mac usually shows the same picture on both screens."),
    "desk_soundbar": ("Tribit S1 soundbar (mock)", "81 cm wide, tight between the clamps of the two monitor arms. Stands on four 1 cm stick-on rubber feet, so the touch monitor's cables pass underneath. Two inputs in use: HDMI ARC from the wall TV (TV apps, PS4, PC) and AUX from the MSI monitor (MacBook). Choose with its remote."),
    "desk_sub": ("Tribit S1 subwoofer (mock)", "20.5 × 28 × 33 cm, wired to the soundbar. On the floor under the left end of the desk. Measure its own cable: this route needs about 1.8 m."),
    "desk_aux_sub": ("Subwoofer cable", "The one that comes fixed to or packed with the subwoofer. Through the raceway and down beside the leg."),
    "desk_dell": ('21.5" Dell monitor (mock)', "Turned upright, 28.8 × 48.8 cm, on its own stand. The stand must be the kind that rotates; if yours does not, use a VESA arm."),
    "desk_touch": ('15.6" touch monitor (mock)', "36 × 22.5 cm, leaning back on a small folding stand between the keyboard and the soundbar."),
    "desk_pc": ("ITX PC (mock)", "7 × 7 × 4 inches (17.8 × 17.8 × 10.2 cm), on the desk under the laptop, about 6 cm of air above it. Runs the Dell and the touch monitor, so it needs two video outputs."),
    "desk_hdmi_dell": ("HDMI cable", "PC to the Dell, 3 m. Goes down the back of the Dell's stand together with its power cable (two Velcro straps), then through the cable tray. Use DisplayPort instead if that is what the two have."),
    "desk_aux": ("AUX cable", "3.5 mm audio cable, 2 m, from the headphone jack of the MSI monitor to the AUX input of the soundbar."),
    "desk_usb_touch": ("USB-C video cable (Note 10)", "The only lead between the Note 10 and the touch monitor: picture, touch and charging. 1 m USB-C to USB-C that carries video (USB 3.1 or better); a charge-only cable shows no picture."),
    "desk_power_touch": ("USB-C charging cable", "USB-C to USB-C, 1.5 m, to the touch monitor's second USB-C port. Most portable monitors pass this power on to the phone; check yours says power pass-through."),
    "desk_homepod": ("HomePod mini (mock)", "9.8 cm across, 8.4 cm high, beside the left end of the soundbar. Its cable is fixed and 1.5 m long, so it has to stay on the left, near the power strip."),
    "desk_ps4": ("PS4 (mock)", "27.5 × 30.5 × 5.3 cm, hung under the right side of the desk, its front level with the desk edge. Keep the back clear for its warm air."),
    "desk_ps4_mount": ("PS4 under-desk mount", "Stock steel under-desk console bracket, screwed into the desk top. Buy one made for your PS4 model: the first PS4, the Slim and the Pro differ in size."),
    "desk_hdmi_ps4": ("HDMI cable", "PS4 to the wall TV, 3 m. Runs along the wall behind the desk and up the cable channel."),
    "desk_hdmi_soundbar": ("HDMI cable", "Soundbar to the TV's HDMI port marked ARC or eARC, 2 m. Turn on HDMI-CEC on the TV so its remote changes the volume."),
    "desk_hdmi_tv": ("HDMI cable", "PC to the wall TV, 3 m. Runs with the PS4's. The PC needs two video outputs: this and the Dell."),
    "desk_power_tv": ("Power cable", "TV to its own wall socket, next to the one for the power strip, because the strip is full. About 2.5 m: most TVs come with 1.5 m, so check, or add an extension lead."),
    "desk_tv": ('55" TV (mock)', "123 × 71 cm, about 15 kg, on the wall over the monitors. Bottom edge 1.25 m from the floor, top 1.94 m: set for the chair, as low as it goes before the light bar covers its picture. The MacBook shows on it by AirPlay if the TV has it."),
    "desk_tv_led": ("RGB light strip (TV)", "Stock 5 V USB RGB strip, about 3.3 m, stuck round the back of the TV. Lights the wall behind it."),
    "desk_usb_led": ("USB cable", "Light strip to a USB port on the TV, so the light goes on and off with it."),
    "desk_tv_mount": ("Tilting TV wall mount", "Stock extended tilting mount for 55-inch TVs (VESA 300 × 300), 15° tilt, holding the TV about 12 cm off the wall. Fix the plate so its middle is 1.6 m from the floor. Screw it into studs or solid wall, rated for at least twice the TV's weight."),
    "desk_tv_channel": ("Cable channel (wall)", "Stock stick-on plastic channel, 60 × 18 mm, 59 cm long. Holds the TV's four cables; can be painted the colour of the wall."),
    "desk_charger": ("USB-C charger (3 ports)", "Stock 3-port USB-C charger, 65 W or more, in the HomePod mini's old socket. Feeds the HomePod mini (it needs a 20 W port) and the touch monitor (which charges the Note 10), so they take one socket. One port is free."),
    "desk_iphone": ("iPhone 16 Pro Max (mock)", "16.3 × 7.8 × 0.8 cm, on its side in the charging station."),
    "desk_note10": ("Samsung Galaxy Note 10 (mock)", "15.1 × 7.2 × 0.8 cm, on its side in the charging station. Its lead goes to the touch monitor instead of the station: that shows its desktop mode (Samsung DeX) and charges it."),
    "desk_usb_phones": ("USB-C charging cable (short)", "USB-C, 20 to 30 cm: one each for the iPhone, the Note 20 and the Pixel XL, from the front of the charging station. Many stations come with a set."),
    "desk_power_station": ("Power cable", "The charging station's own mains lead, 1.5 m, to the surge strip in the cable tray."),
    "desk_phone_station": ("Phone charging station", "Stock charging station with four or more slots and its charger built in, about 12 × 13 cm. Buy one with USB-C ports and USB Power Delivery, 60 W or more in all, and slots at least 15 mm wide if the phones wear cases. With the phones in it must stay under 13 cm tall, to fit under the monitor. The phones stand on their long side with the charging port towards you."),
    "desk_note20": ("Samsung Galaxy Note 20 (mock)", "16.2 × 7.5 × 0.8 cm, on its side in the charging station."),
    "desk_pixel": ("Google Pixel XL (mock)", "15.5 × 7.6 × 0.9 cm, on its side in the charging station."),
    "desk_watch": ("Huawei Watch GT 4 (mock)", "46 mm case. Its strap closes round the middle cushion and the back snaps onto the charger."),
    "desk_watch_2": ("Watch, left (mock)", "Plain 41 mm analog watch as a stand-in, on the left cushion."),
    "desk_watch_3": ("Watch, right (mock)", "Plain 41 mm analog watch as a stand-in, on the right cushion."),
    "desk_watch_charger": ("Watch charger (mock)", "The one that came with the watch, about 38 × 9 mm, in the pocket of the middle cushion."),
    "desk_watch_stand": ("Watch stand (3D printed)", "Your 3-watch podium stand, 20.4 × 6.4 × 9.2 cm, all three cushions tilted back 30°. The GT 4 charger is in the middle one."),
    "desk_usb_watch": ("USB cable (watch charger)", "The watch charger's own 1 m cable, to a USB port on the back of the PC. Pick a port that stays on while the PC sleeps."),
    "desk_mat": ("Mouse pad (whole desk)", "Grey pad over the whole top, 190 × 60 cm, 3 mm thick. That is longer than most stock pads, so buy one cut to size or off a roll. The arm clamps go over it: tighten them again after a few days, as it settles."),
    "desk_keyboard": ("Lofree Flow Lite84 keyboard (mock)", "Wireless low-profile mechanical keyboard, 84 keys, 31.7 × 13.8 × 2.4 cm, about 550 g. Volume roller at the top right."),
    "desk_mouse": ("Logitech MX Master 3 mouse (mock)", "Wireless, graphite, 12.5 × 8.4 × 5.1 cm. Pairs with up to three computers, so one mouse can serve both the MacBook and the PC."),
    "desk_laptop": ("MacBook Air 15 (mock)", "Open on the arm's tray, 34 × 24 cm. An M4 Air can use its own screen together with the two 27-inch ones; an M3 Air must be closed to run both."),
    "desk_laptop_arm": ("Laptop arm", "Stock monitor arm with a laptop tray, clamped to the back edge at the right end. Its foot must be 8 cm wide or less there, to miss the desk leg."),
    "monitor_arm_l": ("North Bayou F80 arm, black", "North Bayou F80 gas-spring arm, clamped to the back edge right at the end of the soundbar and folded out behind its screen. Carries 2 to 9 kg, screens of 17 to 30 inches, VESA 75 or 100. Reaches 54 cm and moves 26 cm up and down. The clamp takes a top 1 to 9 cm thick and needs 4 cm of clear edge. Holds the Redmi."),
    "monitor_arm_r": ("North Bayou F80 arm, white", "North Bayou F80 gas-spring arm, clamped to the back edge right at the end of the soundbar and folded out behind its screen. Carries 2 to 9 kg, screens of 17 to 30 inches, VESA 75 or 100. Reaches 54 cm and moves 26 cm up and down. The clamp takes a top 1 to 9 cm thick and needs 4 cm of clear edge. Holds the MSI."),
    "monitor_r": ("MSI MD272UPH, white (mock)", "27-inch, 4K, 61.3 × 36.2 cm, turned 10° towards the chair. 6.6 kg by its data sheet, inside the arm's 9 kg. VESA 75 × 75. Connected to the MacBook Air through the dock; its headphone jack feeds the soundbar."),
    "monitor_l": ("Redmi 27 NQS, black (mock)", "27-inch, 2560 × 1440, 61.3 × 36.2 cm, turned 10° towards the chair. About 5.2 kg. Connected to the MacBook Air through the dock."),
    "chair": ("Office chair (mock)", "Seat 49 cm high. Leave about 1 m behind the desk to sit down and roll back."),
    "desk_hdmi": ("HDMI cable", "Dock (MacBook Air) to the 27-inch monitor, 2 m. Strapped along its monitor's arm, then down behind the post and into the tray. Leave a loose loop at the joints so the arm can swing."),
    "desk_power": ("Power cable", "The monitors, soundbar, dock, PC, HomePod mini and PS4 to the two strips in the tray, and one lead from each strip to the wall, in the sleeve on the left leg."),
    "desk_usb": ("USB-C cable (laptop)", "Dock to laptop, 2 m, Thunderbolt: the short cable that comes with most docks will not reach. Follows the laptop arm; leave a loose loop so it can swing."),
}
_exd1 = {"desk_top": (0, 0, 260), "desk_frame_l": (-300, 0, 0), "desk_frame_r": (300, 0, 0), "desk_beam": (0, 0, -200), "desk_tray_l": (-150, 350, -120), "desk_tray_r": (150, 350, -120), "desk_sleeve_l": (-300, 300, 0), "desk_sleeve_r": (300, 300, 0), "desk_straps_arms": (0, 600, 100), "desk_straps_laptop": (0, 600, 100), "desk_straps_dell": (0, 600, 100), "desk_raceway": (0, 480, -60), "desk_lightbar": (0, -200, 620), "desk_strip_l": (-150, 350, -40), "desk_strip_r": (150, 350, -40), "desk_dock": (0, 350, -40),
         "monitor_arm_l": (-250, 250, 450), "monitor_arm_r": (250, 250, 450), "monitor_l": (-250, -150, 550), "monitor_r": (250, -150, 550), "desk_mat": (0, -250, 320), "desk_soundbar": (0, -200, 420), "desk_sub": (-500, -200, 0), "desk_keyboard": (0, -300, 400), "desk_mouse": (0, -300, 400),
         "desk_dell": (-450, -100, 480), "desk_homepod": (-400, -350, 380), "desk_ps4": (350, -350, -150), "desk_tv": (0, -300, 500), "desk_charger": (0, 350, 20), "desk_switch": (0, 350, 20), "desk_pad": (200, -420, 420), "desk_pad_dock": (200, -350, 300), "desk_remotes": (300, -300, 420), "desk_mug": (200, -420, 420), "desk_coaster": (200, -350, 300), "desk_footrest": (0, -300, 0), "desk_phone_station": (-120, -380, 300), **{f"desk_{k}": (-120, -460, 420) for k in ("iphone", "note20", "pixel", "note10")}, "desk_watch_stand": (300, -350, 300), "desk_watch_charger": (300, -420, 400), "desk_watch": (300, -480, 420), "desk_watch_2": (200, -480, 420), "desk_watch_3": (400, -480, 420), "desk_tv_mount": (0, -100, 500), "desk_tv_led": (0, -200, 500), "desk_tv_channel": (0, -50, 300), "desk_ps4_mount": (350, -350, -50), "desk_touch": (0, -350, 480), "desk_pc": (200, -100, 380), "desk_laptop": (300, 0, 480), "desk_laptop_arm": (300, 0, 380), "chair": (0, -500, 0),
         **{f"desk_{k}": (0, 600, 0) for k in ("hdmi_l", "hdmi_r", "power_l", "power_r", "power_soundbar", "power_dock", "power_main", "power_main_2", "usb_laptop", "hdmi_dell", "power_dell", "power_touch", "usb_touch", "power_pc", "lan_pc", "aux_soundbar", "aux_sub", "power_homepod", "hdmi_ps4", "power_ps4", "hdmi_tv", "power_tv", "usb_led", "hdmi_soundbar", "usb_phones", "power_station", "usb_watch", "usb_lightbar", "lan_wall", "lan_dock", "lan_tv", "lan_ps4", "power_switch", "usb_pad")}}
_ex22 = {**{k: v for k, v in _ex21.items() if not k.startswith(("leg_conduit", "cable_channel", "tv_arm"))},
         "cable_ties": (160, 160, 0), "tray": (0, 250, 420), "cable_channel": (0, 420, 300), "tray_rail": (0, 250, 180), "tray_screws": (0, 250, 120), "channel_screws": (0, 420, 240), "std_plate": (0, -300, 300), "std_bolts": (0, 300, 300), "std_arms": (0, -520, 420), "std_tv_bolts": (0, -440, 420), 
         "cable_straps": (200, 0, 700),
         **{k + "_cable": _ex21[k] for k in ("tv", "console", "itx_pc", "modem", "router")}}
_ex23 = {"front_frame_l": (-300, -120, 0), "front_frame_r": (300, -120, 0), "back_leg_l": (-300, 160, 0), "back_leg_r": (300, 160, 0), "foot_l": (-300, 0, -60), "foot_r": (300, 0, -60), "caster": (0, 0, -150),
         "lower_bar": (0, 300, 0), "back_panel": (0, 350, 200), "tv_plate": (0, -250, 250), "tv_arms": (0, -450, 400), "tv": (0, -650, 400),
         "cabinet": (0, -500, 0), "cabinet_glass": (0, -700, 0), "power_strip": (0, 0, 300), "console": (0, -400, 350)}
_ex24 = {"front_frame_l": (-300, -120, 0), "front_frame_r": (300, -120, 0), "back_leg_l": (-300, 160, 0), "back_leg_r": (300, 160, 0), "caster": (0, 0, -150), "mount_rails": (0, -250, 250), "tv_arms": (0, -450, 400),
         "tv": (0, -650, 400), "pegboard": (0, -300, 100), "hang_bar": (0, -450, 0), "storage_bag": (0, -600, -100), "shelf": (0, -350, -100)}
_ex25 = {"side_frame_l": (-300, 0, 0), "side_frame_r": (300, 0, 0), "caster": (0, 0, -150), "shelf": (0, -350, 100), "mount_rails": (0, -200, 200),
         "tv_arms": (0, -400, 350), "tv": (0, -650, 400), "console": (-120, -400, 150), "acc_pc": (120, -400, 150), "back_panel": (0, 250, 0),
         "acc_screws": (0, 520, 0), "acc_strip": (0, 420, 60),
         **{f"acc_{k}": (0, 420, 150) for k in ("modem", "router")},
         "acc_bracket_lower": (0, -250, 0), "acc_bracket_upper": (0, -250, 0), "acc_shelf_lower": (0, -250, 80), "acc_shelf_upper": (0, -250, 80), "acc_soundbar": (0, -250, 170), "acc_macbook": (120, -480, 100), "acc_phone_stand": (-120, -480, 60), "acc_iphone": (-120, -560, 120), "acc_tablet_stand": (0, -480, 60), "acc_magicpad": (0, -560, 120), "acc_phone_rack": (-60, -480, 60), "acc_note10": (-90, -480, 160), "acc_note20": (-60, -480, 200), "acc_pixel": (-30, -480, 240), "acc_charger": (0, 480, 0), "acc_usb_charge": (0, 640, 0),
         "acc_hook_pad": (-150, -200, 0), "acc_pad": (-150, -300, 0), "acc_hook_set": (150, -200, 0), "acc_headset": (150, -300, 0),
         "acc_led": (0, -500, 380), "acc_usb_led": (0, -500, 380), "acc_usb_shelf": (0, 640, 0), "acc_glow_lower": (0, -420, -40), "acc_glow_upper": (0, -420, 40), **{f"acc_lan_{k}": (0, 560, 0) for k in ("modem", "console", "pc", "tv")}, "acc_hdmi_console": (0, 640, 0), "acc_hdmi_pc": (0, 640, 0), "acc_hdmi_soundbar": (0, -300, 300), **{f"acc_power_{k}": (0, 740, 0) for k in ("modem", "console", "tv", "pc", "router", "soundbar", "charger", "main")}}
EXPLODE = {"d1": _exd1, "v25": _ex25, "v24": _ex24, "v23": _ex23, "v22": _ex22, "v21": _ex21, "v20": _ex20, "v19": _ex19, "v18": _ex17, "v17": _ex17, "v16": _ex16, "v15": _ex14, "v14": _ex14, "v13": _ex11, "v12": _ex11, "v11": _ex11, "v10": _ex, "v9": _ex9}

# Screw points for the React viewer's inspect mode (model mm, TV at its default 1150 mm / 0° tilt).
# Positions follow tv_stand_v15.forma's parameters.
def _v15_screws(px=300):
    yp, rt, Ss, Sx, zc = 50, 21.2, 91.6, 38.1, 1150
    yx = yp - Ss / 2 - Sx / 2; yface = yx - Sx / 2; ya = yface - 6.5; ypv = ya - 33.5
    zx = zc + 280 - 20; zl = zc - 200
    ylock = ((yface - 0.5) + (yface + Sx - 2)) / 2 + 2; zlock = zl - Sx / 2 - 1 - 6 - 4
    out = []
    for sd, sx in (("l", -1), ("r", 1)):
        side = "left" if sd == "l" else "right"
        out += [
            {"name": f"Bottom frame joint ({side})", "pos": [sx * px, yp - 2 * rt - 2.2 - 4, 525], "axis": [0, -1, 0], "size": "M8 × 90",
             "into": "A clinch nut pressed into the tray's back tab",
             "clamps": ["tray", f"front_frame_{sd}", f"back_frame_{sd}"],
             "job": "Joins the front and back frames AND holds the tray: its tabs wrap the tube pair and this screw passes through both.",
             "torque": "about 10 N·m"},
            {"name": f"Top frame joint ({side})", "pos": [sx * px, yp - 2 * rt - 4, 713.5], "axis": [0, -1, 0], "size": "M8 × 90",
             "into": "A rivet nut in the back tube's back wall",
             "clamps": [f"front_frame_{sd}", f"back_frame_{sd}"],
             "job": "Joins the two frame tubes, and its head is the sleeve's bottom stop (720 mm): with the pin out, the TV can't drop below the lowest setting.",
             "torque": "about 10 N·m"},
            {"name": f"Crossbar saddle ({side})", "pos": [sx * px, yface - 10, zx], "axis": [0, -1, 0], "size": "M8 × 16",
             "into": "Through the saddle's front cheek into a rivet nut in the crossbar",
             "clamps": ["crossbar", f"sleeve_{sd}"], "job": "Locks the crossbar into the sleeve's top saddle.", "torque": "about 10 N·m"},
            {"name": f"Lower rail saddle ({side})", "pos": [sx * px, yface - 10, zl], "axis": [0, -1, 0], "size": "M8 × 16",
             "into": "Through the saddle's front cheek into a rivet nut in the lower rail",
             "clamps": ["lower_rail", f"sleeve_{sd}"], "job": "Locks the lower rail into the sleeve's lower saddle.", "torque": "about 10 N·m"},
            {"name": f"Hanger lock tab ({side})", "pos": [sx * 150, ylock, zlock], "axis": [0, 0, -1], "size": "M8 × 16",
             "into": "Up through the hanger's lock tab into a rivet nut in the lower rail",
             "clamps": [f"hanger_{sd}", "lower_rail"], "job": "Stops the hanger lifting off the crossbar if the TV is bumped from below.", "torque": "about 10 N·m"},
            {"name": f"Tilt pivot ({side})", "pos": [sx * 150 + 36.5, ypv, zc], "axis": [1, 0, 0], "size": "M8 × 16",
             "into": "Through the hanger's ear into a clinch nut in the TV arm's ear",
             "clamps": [f"hanger_{sd}", f"tv_arm_{sd}"], "job": "The axis the TV tilts on. Leave it snug; it doesn't need loosening to tilt.", "torque": "snug, about 6 N·m"},
            {"name": f"Tilt lock ({side})", "pos": [sx * 150 + 36.5, ypv, zc - 32], "axis": [1, 0, 0], "size": "M8 × 16", "tilt": True,
             "into": "Through the hanger's curved slot into a clinch nut in the TV arm's ear",
             "clamps": [f"hanger_{sd}", f"tv_arm_{sd}"], "job": "Holds the angle. Loosen about one turn to tilt, then retighten.", "torque": "about 10 N·m"},
        ]
    return out
def _v16_screws():
    out = []
    for sc in _v15_screws():
        if sc["name"].startswith("Top frame joint"):
            sd = sc["clamps"][0][-1]
            sc = {**sc, "into": "A clinch nut in the power-strip cradle's back plate",
                  "clamps": sc["clamps"] + ["power_strip_cradle"],
                  "job": "Joins the two frame tubes, holds the power-strip cradle, and its head is the sleeve's bottom stop (720 mm): with the pin out, the TV can't drop below the lowest setting."}
        out.append(sc)
    for sd, sx in (("l", -1), ("r", 1)):
        side = "left" if sd == "l" else "right"
        for end, y, frame in (("front", -335, "front_frame"), ("back", 360, "back_frame")):
            out.append({"name": f"Shelf-rail clamp, {end} ({side})", "pos": [sx * 409, y, 175], "axis": [sx, 0, 0], "size": "M8 × 40",
                        "into": "Across the two halves of the rail's clamp block (a clinch nut in the inner half)",
                        "clamps": [f"shelf_rail_{sd}", f"{frame}_{sd}"],
                        "job": "Grips the leg and holds the shelf rail. The lower shelf then just drops onto the rails.",
                        "torque": "about 10 N·m"})
    return out
def _v17_screws(px=300):
    out = []
    for sc in _v15_screws(px):
        if sc["name"].startswith("Top frame joint"):
            sc = {**sc, "into": "A clinch nut in the cable spine's front plate",
                  "clamps": sc["clamps"] + ["cable_spine"],
                  "job": "Joins the two frame tubes, holds the cable spine, and its head is the sleeve's bottom stop (720 mm): with the pin out, the TV can't drop below the lowest setting."}
        out.append(sc)
    return out
def _v19_screws():
    out = []
    for sc in _v17_screws(400):
        n = sc["name"]
        if n.startswith("Top frame joint"):
            sc = {**sc, "job": "Joins the two frame tubes and holds the cable spine."}
        elif n.startswith(("Crossbar saddle", "Lower rail saddle")):
            bar = "crossbar" if n.startswith("Crossbar") else "lower_rail"
            sd = sc["clamps"][1][-1]
            side = n[n.index("("):]
            sc = {**sc, "name": ("Crossbar" if bar == "crossbar" else "Lower rail") + " through-bolt " + side,
                  "pos": [sc["pos"][0], sc["pos"][1] + 6, sc["pos"][2]], "size": "M8 × 130",
                  "into": "Across the bar and both frame tubes, into a rivet nut in the back tube's back wall",
                  "clamps": [bar, f"front_frame_{sd}", f"back_frame_{sd}"],
                  "job": "Holds the bar on the post AND joins the front and back frames. Crush tubes inside the frame tubes stop it squashing them."}
        out.append(sc)
    return out
def _v20_screws():
    out = []
    for sc in _v19_screws():
        n = sc["name"]; sd = sc["clamps"][-1][-1] if n.startswith(("Bottom", "Top")) else None
        br = "power_strip_bracket" if n.endswith("(right)") else "modem_bracket"
        if n.startswith("Bottom frame joint"):
            sc = {**sc, "pos": [sc["pos"][0], sc["pos"][1] - 2.2, sc["pos"][2]], "size": "M8 × 100",
                  "into": "A clinch nut in the side bracket's back tab", "clamps": sc["clamps"] + [br],
                  "job": "Joins the front and back frames, holds the tray (its tabs wrap the tube pair) AND the side bracket."}
        elif n.startswith("Top frame joint"):
            sc = {**sc, "pos": [sc["pos"][0], sc["pos"][1] - 2.2, sc["pos"][2]],
                  "into": "A clinch nut in the side bracket's back tab",
                  "clamps": [c for c in sc["clamps"] if c != "cable_spine"] + [br],
                  "job": "Joins the two frame tubes and holds the side bracket (power strip on the right, modem on the left)."}
        out.append(sc)
    return out
def _v21_screws():
    out = []
    for sc in _v19_screws():
        if "through-bolt" in sc["name"]:
            br = "power_strip_bracket" if sc["name"].endswith("(right)") else "modem_bracket"
            sc = {**sc, "size": "M8 × 140", "into": "A clinch nut in the top bracket's back tab, behind the back tube",
                  "clamps": sc["clamps"] + [br],
                  "job": "Holds the bar on the post, joins the front and back frames, AND clamps the top bracket (power strip on the right, modem and Wi-Fi on the left). Crush tubes inside the frame tubes stop it squashing them."}
        out.append(sc)
    return out
# Stress estimate for the heatmap (hand calculation, not FEA). Static loads x 2 for bumps when rolling
# (door thresholds), checked against 304 stainless yield (205 MPa) or the caster's load rating.
def _stress_v22():
    import math
    g, dyn, fy = 9.81, 2.0, 205.0
    def tube(D, t):                       # section modulus, mm^3
        d = D - 2 * t; return math.pi * (D**4 - d**4) / (32 * D)
    def flat(b, t): return b * t * t / 6
    tv, pc, ps5, gear = 17.0, 8.5, 4.5, 2.5            # kg: TV + arms, PC + bracket, PS5, strip/modem/router
    stand = 24.0                                       # kg, the stand itself
    out = {}
    def put(key, sigma, where, how, lim=fy, unit="MPa"):
        out[key] = {"util": round(min(1.5, sigma * dyn / lim), 2), "value": round(sigma * dyn, 1), "limit": lim,
                    "unit": unit, "where": where, "how": how}
    # crossbar: simply supported over 800 mm; hangers at x +-150 (TV), PC straps at x +-197
    P1, P2 = tv * g / 2, pc * g / 2
    Mv = P1 * (400 - 150) + P2 * (400 - 197)           # N*mm at mid-span
    Fh = tv * g * 50 / 460 / 2                         # TV sits 50 mm ahead of the bar; couple with the lower rail
    Mh = Fh * 250
    put("crossbar", P1 * 250 / flat(6, 40) + Mh / flat(40, 6), "mid-span", "40 x 6 flat bar on edge, 800 mm span between the posts: the TV's weight on the hangers (strong way) plus the TV's small forward pull (weak way).")
    put("lower_rail", Fh * 250 / flat(40, 6), "mid-span", "Only the backward push of the TV's lower edge (the TV's weight hangs on the crossbar).")
    put("pc_shelf", P2 * 130 / flat(600, 2), "the hook over the rail", "2 mm hook, 600 mm wide, carrying the PC (about 4 kg) about 130 mm behind it.")
    # legs: each bent tube is a cantilever from the post; worst is a front leg (TV pulls the weight forward)
    W = (tv + pc + ps5 + gear + stand) * g
    cg = (-65 * tv + 97 * pc - 60 * ps5 + 60 * gear + 30 * stand) / (tv + pc + ps5 + gear + stand)
    front = W * (450 - cg) / 900 / 2; back = W * (450 + cg) / 900 / 2
    reach_f, reach_b, scf = math.hypot(92, 439), math.hypot(92, 347), 1.3      # horizontal reach to the caster; bend factor
    put("front_frame", front * reach_f * scf / tube(42.4, 2), "the bend, where the leg leaves the post",
        "Each leg works as a cantilever from the post: caster load x 448 mm reach, x 1.3 for the bend.")
    put("back_frame", back * reach_b * scf / tube(42.4, 2), "the bend, where the leg leaves the post",
        "Each leg works as a cantilever from the post: caster load x 359 mm reach, x 1.3 for the bend.")
    # casters: load vs a typical 75 mm locking stem caster's rating (50 kg)
    put("caster_front", front / g, "wheel and stem", "Load per front caster vs a 50 kg rating.", lim=50, unit="kg")
    put("caster_back", back / g, "wheel and stem", "Load per back caster vs a 50 kg rating.", lim=50, unit="kg")
    # hanger: 40 x 6 flat bar; the TV hangs 78 mm in front of it
    put("hanger", P1 * 27.5 / flat(40, 6), "just under the hook", "40 x 6 bar bending: half the TV's weight, 27.5 mm in front of the bar (the TV bolts straight on).")
    tray_Z = 2 * (2 * 40**2 / 6)
    put("tray_rail", (ps5 + 2.5) * g * 1.6 * 757 / 4 / 4500, "mid-span", "50 x 50 x 6 T-bar (section modulus about 4.5 cm3), 757 mm between the posts, the shelf + PS5 on it, x 1.6 for the PS5 sitting forward of the stem.")
    put("tray", (ps5 + 2.5) * g * 150 / (380 * 20 * 20 / 6), "at the front rail", "Walnut board 20 mm, the PS5 overhanging the front rail by about 150 mm. Against 10 MPa (a safe working stress for walnut, well below its ~100 MPa strength).", lim=10.0)
    put("power_strip_bracket", gear / 2 * g * 25 / flat(20, 2), "the keyhole neck", "Light: the strip (1 kg) hangs on two keyholes, 25 mm off the screw.")
    put("modem_bracket", gear / 2 * g * 80 / flat(20, 2), "the keyhole neck", "Light: modem and router (1.5 kg) on two keyholes, their weight about 80 mm off the screws.")
    for k in ("cable_ties",):
        put(k, 1.0, "-", "Carries only cables.")
    # screws: bearing on the 2 mm tube wall (allowable 1.5 x yield) or shear on the M8 (A2-70: 0.6 x 450 MPa)
    leg_couple = front * reach_f / 188.5               # front/back leg moments meet through the two frame joints
    scr = {
        "frame joint": (leg_couple / (8 * 2), 1.5 * fy, "Bearing on the tube wall: the two frame-joint screws pass the leg moment between the front and back tubes."),
        "through-bolt": ((P1 + P2) / (8 * 1.65 * 2), 1.5 * fy, "Bearing on the bar wall: half the crossbar's load at each end."),
        "lock tab": (Fh / 36.6, 270, "Shear: only stops the hanger lifting if the TV is bumped."),
    }
    out["_screws"] = {k: {"util": round(v * dyn / lim, 2), "value": round(v * dyn, 1), "limit": lim, "unit": "MPa", "how": how}
                      for k, (v, lim, how) in scr.items()}
    return out
def _stress_v25():
    """Wall stand, mild steel (235 MPa yield). Same x 2 for bumps. Also checks the lean before tipping for every mix of add-ons."""
    import itertools, math
    g, dyn, fy = 9.81, 2.0, 235.0
    Z = (40**4 - 36**4) / (6 * 40)                          # 40 x 40 x 2 square tube, mm^3 (the weld is below the slots)
    # kg, y (front is -), z of the middle: TV + arms, rails, posts, feet, base shelf, casters, back panel
    frame = [(17.0, -65, 1100), (2.4, -28, 1100), (5.8, 0, 702), (2.6, -155, 75), (4.2, -215, 104), (1.6, -152, 30), (9.5, 29, 475)]
    addons = {"gear": [(0.8, 58, 560), (0.9, 57, 700)], "pc": [(4.5, -215, 205)],
              "shelves": [(2.9, -146, 341), (2.1, -111, 591), (0.7, -90, 265), (0.6, -80, 565)],
              "shelf load": [(5.0, -146, 410), (5.0, -111, 640)], "console": [(4.5, -215, 165)]}
    yf, yb = -400, 95                                      # caster stems
    def cg(ms):
        W = sum(m for m, _, _ in ms); return W, sum(m * y for m, y, _ in ms) / W, sum(m * z for m, _, z in ms) / W
    for n in range(len(addons) + 1):
        for pick in itertools.combinations(addons, n):     # back wheels can swivel in to 8 mm nearer the front
            _, y, z = cg(frame + [m for k in pick for m in addons[k]])
            assert math.degrees(math.atan((yb - 8 - y) / z)) >= 10, f"leans back less than 10 degrees before tipping with {pick}"
    W, y, z = cg(frame + [m for ms in addons.values() for m in ms])          # everything on
    back, front = W * (y - yf) / (yb - yf) / 2, W * (yb - y) / (yb - yf) / 2     # kg per caster
    # hardest pull forward on the TV before the front casters become the hinge, shared by two posts
    post = W * g * (y - yf) / 2 + 17 * g * 65 / 2 + (5 * 146 + 5 * 111) * g / 2
    def e(v, lim, unit, where, how):
        return {"util": round(v * dyn / lim, 2), "value": round(v * dyn, 1), "limit": lim, "unit": unit, "where": where, "how": how}
    shelf = lambda kg, d: kg * g * 940 / 4 / (d * 18**2 / 6)
    return {
        "side_frame": e(post * 1.5 / Z, fy, "MPa", "the weld between post and foot", "Every add-on fitted and loaded, plus the hardest forward pull on the TV before the stand would tip, x 1.5 for the weld."),
        "mount_rails": e(17 * g / 2 * 320 / ((15 * 40**3 - 12 * 37**3) / 240) + 17 * g * 41 / 380 / 2 * 320 / ((40 * 15**3 - 37 * 12**3) / 90), fy, "MPa",
                         "between the two TV arms", "The whole TV hangs on the top rail, 94 cm between the posts, and pulls it slightly forward."),
        "shelf": e(shelf(20, 370), 10.0, "MPa", "mid-span", "20 kg in the middle of the board, 94 cm between the feet. Against a safe 10 MPa for the board."),
        "acc_shelf": e(shelf(5, 180), 10.0, "MPa", "mid-span", "5 kg in the middle of the board, 94 cm between the brackets. Against a safe 10 MPa for the board."),
        "acc_bracket": e((7.9 * g / 2) * 146 / 40 / (4 * 2), 1.5 * fy, "MPa", "the hooks in the slots", "5 kg on the shelf pulls the top hook forward: bearing of the 4 mm bracket on the 2 mm post wall, hooks 40 mm apart."),
        "caster": e(max(back, front), 50, "kg", "wheel and stem", "Load per back caster (the heavier pair) with everything fitted, vs a 50 kg rating."),
    }
STRESS = {"v22": _stress_v22(), "v25": _stress_v25()}
def _heights(base, sets):
    """One entry per TV height setting: the bar bolts and hanger lock screws move with the bars."""
    out = []
    for k, (label, dz) in enumerate(sets):
        sc = [{**x, "pos": [x["pos"][0], x["pos"][1], x["pos"][2] + dz]} if x["name"].startswith(("Crossbar", "Lower rail", "Hanger")) else x for x in base]
        out.append({"label": label, "dz": dz, "file": base_file if k == 0 else f"{base_file}_h{k}", "screws": sc})
    return out
base_file = "v22"
TOOLS = {"v22": "1 Allen key + 13 mm spanner", "v23": "2 Allen keys (5 + 6 mm)", "v24": "2 Allen keys (5 + 6 mm)", "v25": "2 Allen keys (5 + 6 mm)"}
# Drilling sheets (v22): each drilled part's holes and the measurements to mark them out, in model mm at the
# top TV height. The viewer draws them on the part in its detail view.
def _v22_drill():
    px, L, yb, yf = 400.0, 842.4, 50.0, 46.0          # post centre; bar length; bar centre y; just in front of the bar face
    def c(mm): return f"{mm / 10:g} cm"
    def bar(name, zc, what):
        e, top, bot = L / 2, zc + 20, zc - 20
        holes = [{"pos": [sx * px, yb, zc], "axis": [0, 1, 0], "d": 8.5, "label": f"Ø0.85 cm, {c(e - px)} from the {side} end, {c(20)} from the top edge"}
                 for sx, side in ((-1, "left"), (1, "right"))]
        holes += [{"pos": [sx * 250.0, yb, zc], "axis": [0, 1, 0], "d": 8.5, "label": f"Ø0.85 cm, {c(e - 250)} from the {side} end, on the centre line (for a standard TV wall plate)"}
                  for sx, side in ((-1, "left"), (1, "right"))]
        dims = [{"a": [-250.0, yf, top + 4], "b": [250.0, yf, top + 4], "text": f"{c(500)} (wall-plate holes)", "at": [0, yf, top + 4]},
                {"a": [e, yf, bot - 6], "b": [px, yf, bot - 6], "text": c(e - px), "at": [e + 45, yf, bot - 6]},
                {"a": [-e, yf, bot - 6], "b": [-px, yf, bot - 6], "text": c(e - px), "at": [-e - 45, yf, bot - 6]},
                {"a": [px, yf, top], "b": [px, yf, zc], "text": c(20), "at": [px - 50, yf, top + 2]},
                {"a": [-px, yf, bot - 22], "b": [px, yf, bot - 22], "text": f"{c(2 * px)} between holes"},
                {"a": [-e, yf, top + 14], "b": [e, yf, top + 14], "text": f"{c(L)} overall"},
                {"a": [e + 12, yf, bot], "b": [e + 12, yf, top], "text": f"{c(40)} tall", "at": [e + 55, yf, zc + 10]},
                {"a": [-e - 12, yf + 1, zc + 14], "b": [-e - 12, yf + 7, zc + 14], "text": f"{c(6)} thick", "at": [-e - 55, yf, zc + 12]}]
        return {"stock": f"40 × 6 mm 304 stainless flat bar, cut to {c(L)}. The crossbar and the lower rail are the same bar: make 2", "steps": [
            f"Cut 2 bars to {c(L)}; one becomes the crossbar, the other the lower rail (they swap freely).",
            f"Mark the centre line along the 40 mm face, {c(20)} from each edge.",
            f"Mark a hole on it {c(e - px)} in from each end ({c(2 * px)} apart, centre to centre).",
            f"Mark 2 more holes on the centre line, {c(e - 250)} in from each end ({c(500)} apart): for the standard TV wall-mount plate. Drill them on both bars so the bars stay the same.",
            "Drill Ø8.5 mm through the 6 mm face at each mark (the M8 × 110 through-bolts at the ends, M8 × 20 plate bolts in the middle).",
            "Deburr both sides."], "holes": holes, "dims": dims}
    jb, ftop = 525.0, 547.7
    e, fe = L / 2, 378.3                                  # bar end; flange end after the cut-back
    t_holes = [{"pos": [sx * px, yb, jb], "axis": [0, 1, 0], "d": 8.5, "label": f"Ø0.85 cm in the stem, {c(e - px)} from the {side} end, {c(ftop - jb)} below the flange top"}
               for sx, side in ((-1, "left"), (1, "right"))]
    t_holes += [{"pos": [sx * 300, 25 + fy, ftop - 3], "axis": [0, 0, -1], "d": 4.4, "label": f"Ø0.44 cm in the flange, {c(e - 300)} from the {side} end, {c(fy)} from the flange's front edge"}
                for sx, side in ((-1, "left"), (1, "right")) for fy in (12, 38)]
    t_dims = [{"a": [e, 20, ftop - 56], "b": [px, 20, ftop - 56], "text": c(e - px), "at": [e + 45, 20, ftop - 56]},
              {"a": [px, 20, ftop], "b": [px, 20, jb], "text": c(ftop - jb), "at": [px - 55, 20, jb + 8]},
              {"a": [e, 20, ftop + 6], "b": [fe, 20, ftop + 6], "text": f"cut back {c(e - fe)}", "at": [e + 10, 20, ftop + 22]},
              {"a": [e, 20, ftop - 72], "b": [300, 20, ftop - 72], "text": c(e - 300)},
              {"a": [-300, 25, ftop + 6], "b": [-300, 37, ftop + 6], "text": f"{c(12)} from front edge", "at": [-300, 25, ftop + 22]},
              {"a": [-e, 20, ftop + 40], "b": [e, 20, ftop + 40], "text": f"{c(L)} overall"},
              {"a": [-e - 12, 20, ftop - 50], "b": [-e - 12, 20, ftop], "text": f"{c(50)} tall", "at": [-e - 55, 20, ftop - 12]},
              {"a": [-e - 12, 20, ftop - 6], "b": [-e - 12, 20, ftop], "text": f"stem and flange {c(6)} thick, flange {c(50)} wide", "at": [-e + 120, 20, ftop - 90]}]
    # frames: the straight post part of each bent tube, measured down from its top end (1440 mm up)
    TOP, rt, gp, yp = 1440.0, 21.2, 3.5, 50.0
    def frame(sx, back):
        yt = yp + (rt + gp) * (1 if back else -1)                  # this tube's centre
        yfr = yt - rt - 1                                          # just in front of the tube
        side = "left" if sx < 0 else "right"
        xo, xi = sx * (px + rt + 14), sx * (px - rt - 14)          # dimension lines: outer / inner side of the post
        bar_z, rail_z, jb = [1410.0, 1370.0, 1330.0], [950.0, 910.0, 870.0], 525.0
        holes = [{"pos": [sx * px, yt, z], "axis": [0, 1, 0], "d": 8.5, "label": f"Ø0.85 cm through, {c(TOP - z)} from the top (crossbar, TV height {k + 1})"} for k, z in enumerate(bar_z)]
        holes += [{"pos": [sx * px, yt, z], "axis": [0, 1, 0], "d": 8.5, "label": f"Ø0.85 cm through, {c(TOP - z)} from the top (lower rail, TV height {k + 1})"} for k, z in enumerate(rail_z)]
        holes.append({"pos": [sx * px, yt, jb], "axis": [0, 1, 0], "d": 8.5 if not back else 11.0,
                      "label": f"{'Ø0.85 cm through' if not back else 'Ø0.85 cm front wall, Ø1.1 cm back wall (M8 rivet nut)'}, {c(TOP - jb)} from the top (frame joint)"})
        dims = [{"a": [xo, yfr, TOP], "b": [xo, yfr, bar_z[0]], "text": c(TOP - bar_z[0]), "at": [xo + sx * 40, yfr, TOP - 10]},
                {"a": [xo, yfr, bar_z[0]], "b": [xo, yfr, bar_z[-1]], "text": "3 holes, 4 cm apart", "at": [xo + sx * 80, yfr, 1370]},
                {"a": [xo + sx * 20, yfr, TOP], "b": [xo + sx * 20, yfr, rail_z[0]], "text": f"{c(TOP - rail_z[0])} from top", "at": [xo + sx * 75, yfr, 1150]},
                {"a": [xo, yfr, rail_z[0]], "b": [xo, yfr, rail_z[-1]], "text": "3 holes, 4 cm apart", "at": [xo + sx * 80, yfr, 910]},
                {"a": [xi, yfr, TOP], "b": [xi, yfr, jb], "text": f"{c(TOP - jb)} from top (joint)", "at": [xi - sx * 85, yfr, 700]}]
        steps = [f"Mark a centre line down the front of the post, from the top end of the tube.",
                 f"Crossbar holes: {c(TOP - 1410)}, {c(TOP - 1370)} and {c(TOP - 1330)} from the top (one per TV height).",
                 f"Lower rail holes: {c(TOP - 950)}, {c(TOP - 910)} and {c(TOP - 870)} from the top.",
                 f"Frame joint hole: {c(TOP - jb)} from the top, just above the bend.",
                 "Drill Ø8.5 mm straight through, front to back. Tip: clamp the front and back frame together with a 7 mm spacer between them and drill both at once, so the holes line up."]
        if back:
            pz = [1290.0, 1250.0, 1210.0, 1000.0, 960.0, 920.0]
            yi = yt
            holes += [{"pos": [sx * (px - rt), yi, z], "axis": [-sx, 0, 0], "d": 9.0, "label": f"Ø0.9 cm, inner side only (M6 rivet nut), {c(TOP - z)} from the top (device plate)"} for z in pz]
            dims += [{"a": [xi, yi - rt - 1, TOP], "b": [xi, yi - rt - 1, 1290], "text": c(TOP - 1290), "at": [xi - sx * 40, yi, 1365]},
                     {"a": [xi + sx * 0, yi - rt - 1, 1000], "b": [xi, yi - rt - 1, 920], "text": "3 holes, 4 cm apart", "at": [xi - sx * 85, yi, 960]}]
            steps[-1] = "Drill the through holes Ø8.5 mm front to back (clamp front and back frame together with a 7 mm spacer and drill both at once). Open the frame-joint hole's back wall to Ø11 mm and set an M8 rivet nut."
            steps.append(f"Device plate holes, inner side of the tube only: {', '.join(c(TOP - z) for z in pz[:3])} and {', '.join(c(TOP - z) for z in pz[3:])} from the top. Drill Ø9 mm and set an M6 rivet nut in each.")
        steps.append("Deburr inside and out.")
        return {"stock": "Ø42.4 × 2 mm 304 stainless tube, bent to the frame shape", "steps": steps, "holes": holes, "dims": dims}
    frames = {f"{'back' if b else 'front'}_frame_{'l' if sx < 0 else 'r'}": frame(sx, b) for sx in (-1, 1) for b in (False, True)}
    # hangers: VESA slots measured down from the hanger's top edge (1438.5 mm up at the top TV height)
    def hanger(sx):
        x, HT, yf, zc = sx * 150.0, 1438.5, -7.0, 1150.0
        u0, u1, l0, l1 = zc + 205, zc + 95, zc - 95, zc - 205
        holes = [{"pos": [x, -2, (u0 + u1) / 2], "axis": [0, -1, 0], "d": 12.0, "label": f"Upper VESA slot, 1.2 cm wide, {c(u0 - u1)} long (end centres), from {c(HT - u0)} to {c(HT - u1)} below the top edge, centred on the 4 cm width"},
                 {"pos": [x, -2, (l0 + l1) / 2], "axis": [0, -1, 0], "d": 12.0, "label": f"Lower VESA slot, 1.2 cm wide, {c(l0 - l1)} long, from {c(HT - l0)} to {c(HT - l1)} below the top edge"},
                 {"pos": [x, 66, 950 - 26.5], "axis": [0, 0, -1], "d": 8.4, "label": f"Lock-knob hole Ø0.84 cm in the lower J, {c(66 + 5)} behind the plate's front face, centred on the width"}]
        xd = x + sx * 35
        dims = [{"a": [xd, yf, HT], "b": [xd, yf, u0], "text": c(HT - u0), "at": [xd + sx * 40, yf, HT - 20]},
                {"a": [xd, yf, u0], "b": [xd, yf, u1], "text": f"slot {c(u0 - u1)}", "at": [xd + sx * 50, yf, (u0 + u1) / 2]},
                {"a": [xd, yf, u1], "b": [xd, yf, l0], "text": c(u1 - l0), "at": [xd + sx * 40, yf, zc]},
                {"a": [xd, yf, l0], "b": [xd, yf, l1], "text": f"slot {c(l0 - l1)}", "at": [xd + sx * 50, yf, (l0 + l1) / 2]},
                {"a": [x - 20, yf, HT + 12], "b": [x + 20, yf, HT + 12], "text": c(40)}]
        return {"stock": "40 × 6 mm 304 stainless flat bar, formed (top J-hook, bottom J)", "steps": [
            "Mark the centre line down the front of the plate, 2 cm from each edge.",
            f"Upper slot: mill or drill-and-file a 12 mm wide slot from {c(HT - u0)} to {c(HT - u1)} below the top edge (end centres).",
            f"Lower slot: the same, from {c(HT - l0)} to {c(HT - l1)} below the top edge. The slots take VESA 200, 300 or 400.",
            f"Lower J: drill Ø8.4 mm, {c(71)} behind the plate's front face, for the lock knob.",
            "Drill and slot before bending. Deburr."], "holes": holes, "dims": dims}
    # device plates: flat 2 mm plate on the inner side of each post, seen from inside; measured from its top
    # edge (1440 mm up) and its front edge (y 58)
    def plate(sx):
        xf, T, F = sx * 374.0, 1440.0, 58.0                     # just inside the plate face
        ky, kz = 74.7, (1290.0, 1000.0)
        holes = [{"pos": [xf, ky, z], "axis": [-sx, 0, 0], "d": 12.0, "label": f"Keyhole: Ø1.2 cm hole {c(T - (z - 10))} below the top edge, then a 0.65 cm slot up to {c(T - z)}; {c(ky - F)} from the front edge"} for z in kz]
        holes += [{"pos": [xf, y, (z0 + z1) / 2], "axis": [-sx, 0, 0], "d": 8.0, "label": f"Strap slot 0.8 × {c(z1 - z0 + 8)}, {c(y - F)} from the front edge, {c(T - z1 - 4)} to {c(T - z0 + 4)} below the top"}
                  for y in (160.0, 195.0) for z0, z1 in ((1250.0, 1410.0), (1030.0, 1190.0))]
        holes.append({"pos": [xf, 116.0, 1155.0], "axis": [-sx, 0, 0], "d": 14.0, "label": f"Cable pass-through, oval 3.2 × 1.4 cm, centre {c(116 - F)} from the front edge, {c(T - 1155)} below the top"})
        dims = [{"a": [xf, F, T + 12], "b": [xf, 206.0, T + 12], "text": f"{c(148)} wide"},
                {"a": [xf, F - 12, T], "b": [xf, F - 12, 975.0], "text": f"{c(465)} tall", "at": [xf, F - 45, 1200]},
                {"a": [xf, ky, T], "b": [xf, ky, kz[0]], "text": c(T - kz[0]), "at": [xf, ky - 30, 1370]},
                {"a": [xf, ky - 8, kz[0]], "b": [xf, ky - 8, kz[1]], "text": f"keyholes {c(kz[0] - kz[1])} apart", "at": [xf, ky - 35, 1145]},
                {"a": [xf, F, 1425.0], "b": [xf, 160.0, 1425.0], "text": c(160 - F)},
                {"a": [xf, 160.0, 1425.0], "b": [xf, 195.0, 1425.0], "text": c(35), "at": [xf, 190, 1428]}]
        return {"stock": "2 mm 304 stainless sheet, polished, 14.8 × 46.5 cm, corners rounded r 1.2 cm", "view": [-sx, 0, 0], "steps": [
            "Laser-cut or mark out the plate: 14.8 × 46.5 cm, corners rounded 1.2 cm.",
            f"Keyholes (2): {c(ky - F)} from the front edge. Each is a Ø12 mm hole with a 6.5 mm slot going 1 cm up from it; slot tops {c(T - 1290)} and {c(T - 1000)} below the top edge.",
            f"Strap slots (4): 8 mm wide, {c(160 - F)} and {c(195 - F)} from the front edge, {c(T - 1414)} to {c(T - 1246)} and {c(T - 1194)} to {c(T - 1026)} below the top.",
            f"Cable pass-through: oval 32 × 14 mm, centre {c(116 - F)} from the front edge and {c(T - 1155)} below the top.",
            "Deburr and polish the cut edges. The left plate is the same part, turned round."], "holes": holes, "dims": dims}
    # PC shelf: seen from above; measured from its left end and its front edge (y 53.5)
    zt, Fy, W = 950.0, 53.5, 734.6
    xe = -W / 2
    sh_holes = [{"pos": [sx * 150, 66.0, zt], "axis": [0, 0, 1], "d": 8.6, "label": f"Lock-knob slot 0.86 × 12.9 cm ({side} hanger), {c(66 - Fy)} from the front edge, from {c(min(sx * 90, sx * 210) - xe)} to {c(max(sx * 90, sx * 210) - xe)} from the left end"}
                for sx, side in ((-1, "left"), (1, "right"))]
    sh_holes.append({"pos": [353.6, 82.5, zt], "axis": [0, 0, 1], "d": 14.0, "label": f"Cord grommet Ø1.4 cm, {c(W / 2 + 353.6)} from the left end, {c(82.5 - Fy)} from the front edge"})
    sh_holes.append({"pos": [-330.0, 85.0, zt], "axis": [0, 0, 1], "d": 9.0, "label": f"Vents: 9 × 9 mm squares, 23 across × 7 deep on a 3 cm grid; the first at {c(W / 2 - 330)} from the left end, {c(85 - Fy)} from the front edge"})
    sh_dims = [{"a": [xe, Fy - 15, zt], "b": [-xe, Fy - 15, zt], "text": f"{c(W)} wide"},
               {"a": [-xe + 15, Fy, zt], "b": [-xe + 15, Fy + 260, zt], "text": f"{c(260)} deep", "at": [-xe + 60, Fy + 130, zt]},
               {"a": [xe, 66.0, zt], "b": [-210.0, 66.0, zt], "text": c(W / 2 - 210), "at": [xe + 60, 40, zt]},
               {"a": [-210.0, 40.0, zt], "b": [-90.0, 40.0, zt], "text": "slot 12 cm", "at": [-150, 25, zt]},
               {"a": [xe, 85.0, zt], "b": [-330.0, 85.0, zt], "text": c(W / 2 - 330), "at": [xe - 30, 100, zt]}]
    pc_sheet = {"stock": "2 mm 304 stainless sheet, folded: 73.5 × 26 cm floor, 1.7 cm lips, a 60 cm hook at the front", "view": [0, -0.35, 1], "steps": [
        f"Cut the flat blank, then punch the vents: 9 × 9 mm squares on a 3 cm grid, 23 across and 7 deep, the first {c(W / 2 - 330)} from the left end and {c(85 - Fy)} from the front edge.",
        f"Lock-knob slots (2): 8.6 mm wide, {c(66 - Fy)} from the front edge, running {c(W / 2 - 210)} to {c(W / 2 - 90)} from each end.",
        f"Cord grommet: Ø14 mm, {c(W / 2 + 353.6)} from the left end, {c(82.5 - Fy)} from the front edge; fit a rubber grommet.",
        "Fold the 1.7 cm lips up, and the front hook (60 cm wide, centred) up and over to hang on the lower rail.",
        "Deburr."], "holes": sh_holes, "dims": sh_dims}
    # walnut tray: blind pilot holes in its underside, seen from below; measured from its ends and back edge
    tb, bx, F, B = 547.7, 370.8, -210.0, 170.0                  # underside; half-width; front and back edges (y)
    zb = tb - 2
    t_rows, ch_y = (37.0, 63.0), 125.0
    w_holes = [{"pos": [x, y, tb], "axis": [0, 0, -1], "d": 3.0, "label": f"Pilot Ø0.3 cm, 1.2 cm deep (T-bar screw): {c(x + bx)} from the left end, {c(B - y)} from the back edge"}
               for y in t_rows for x in (-300.0, 300.0)]
    w_holes += [{"pos": [x, ch_y, tb], "axis": [0, 0, -1], "d": 2.5, "label": f"Pilot Ø0.25 cm, 0.8 cm deep (cable channel screw): {c(x + bx)} from the left end, {c(B - ch_y)} from the back edge"}
                for x in (-285.0, -95.0, 95.0, 285.0)]
    w_dims = [{"a": [-bx, F - 15, zb], "b": [bx, F - 15, zb], "text": f"{c(2 * bx)} wide"},
              {"a": [bx + 15, F, zb], "b": [bx + 15, B, zb], "text": f"{c(B - F)} deep, 2 cm thick", "at": [bx + 70, (F + B) / 2, zb]},
              {"a": [-bx, t_rows[0], zb], "b": [-300.0, t_rows[0], zb], "text": c(bx - 300), "at": [-bx - 40, t_rows[0], zb]},
              {"a": [-300.0, B, zb], "b": [-300.0, t_rows[0], zb], "text": c(B - t_rows[0]), "at": [-330, 110, zb]},
              {"a": [-320.0, t_rows[1], zb], "b": [-320.0, t_rows[0], zb], "text": f"rows {c(t_rows[1] - t_rows[0])} apart", "at": [-300, 10, zb]},
              {"a": [-300.0, 0.0, zb], "b": [300.0, 0.0, zb], "text": f"{c(600)} between"},
              {"a": [95.0, B, zb], "b": [95.0, ch_y, zb], "text": c(B - ch_y), "at": [125, 150, zb]},
              {"a": [-95.0, 140.0, zb], "b": [95.0, 140.0, zb], "text": f"{c(190)} apart", "at": [0, 155, zb]}]
    walnut = {"stock": f"Solid walnut board, 2 cm, {c(2 * bx)} × {c(B - F)}, corners rounded 1.2 cm, oiled", "view": [0, -0.35, -1], "steps": [
        "Work on the underside (the face that sits on the T-bar). Left and right are as the board sits on the stand.",
        f"T-bar screws: 4 pilot holes, {c(bx - 300)} in from each end, {c(B - t_rows[0])} and {c(B - t_rows[1])} from the back edge (60 cm apart across, 2.6 cm between rows). Easiest: set the board on the T-bar and mark through the flange holes.",
        "Drill them Ø3 mm, 12 mm deep (tape on the bit as a depth stop): not through the 20 mm board.",
        f"Cable channel screws: 4 pilot holes {c(B - ch_y)} from the back edge, {c(bx - 285)} and {c(bx - 95)} in from each end (19 cm apart). Easiest: hold the channel in place and mark through its flange. Drill Ø2.5 mm, 8 mm deep.",
        "Screws: 4 × No. 8 × 16 mm and 4 × No. 6 × 12 mm stainless pan heads."], "holes": w_holes, "dims": w_dims}
    # cable channel: 4 clearance holes in its top flange, matching the walnut board's pilot holes; seen from below
    cy0, zf, L = 115.0, 546.95, 640.0
    ch_holes = [{"pos": [x, cy0 + 10, zf], "axis": [0, 0, -1], "d": 3.8, "label": f"Ø0.38 cm through the top flange: {c(x + L / 2)} from the left end, {c(10)} from the front wall"}
                for x in (-285.0, -95.0, 95.0, 285.0)]
    ch_dims = [{"a": [-L / 2, cy0 - 12, zf], "b": [L / 2, cy0 - 12, zf], "text": f"{c(L)} long"},
               {"a": [-L / 2, cy0 + 10, zf - 6], "b": [-285.0, cy0 + 10, zf - 6], "text": c(35), "at": [-L / 2 - 30, cy0 + 10, zf]},
               {"a": [-285.0, cy0 + 26, zf], "b": [-95.0, cy0 + 26, zf], "text": c(190)},
               {"a": [-95.0, cy0 + 26, zf], "b": [95.0, cy0 + 26, zf], "text": c(190)},
               {"a": [L / 2 + 12, cy0, zf], "b": [L / 2 + 12, cy0 + 20, zf], "text": "flange 2 cm", "at": [L / 2 + 60, cy0 + 10, zf]}]
    channel = {"stock": "Stock steel U-channel (cable trunking), 1.5 mm, 8 cm wide, cut to 64 cm, with a 2 cm top flange on the front wall",
               "view": [0, -0.35, -1], "steps": [
        f"Mark a line along the top flange, {c(10)} from the front wall (the middle of the 2 cm flange).",
        f"Mark 4 holes on it: {c(35)} and {c(225)} in from each end (19 cm apart).",
        "Drill Ø3.8 mm through the flange (clearance for No. 6 wood screws). Deburr.",
        "Hold the channel under the walnut board's back edge and mark the board's pilot holes through these holes."],
               "holes": ch_holes, "dims": ch_dims}
    return {
        **frames, "tray": walnut, "cable_channel": channel, "hanger_l": hanger(-1), "hanger_r": hanger(1), "power_strip_bracket": plate(1), "modem_bracket": plate(-1), "pc_shelf": pc_sheet,
        "crossbar": bar("crossbar", 1410.0, "the crossbar through-bolts"),
        "lower_rail": bar("lower_rail", 950.0, "the lower rail through-bolts"),
        "tray_rail": {"stock": f"50 × 50 × 6 mm 304 stainless T-bar, cut to {c(L)}", "steps": [
            f"Cut the flange back {c(e - fe)} at each end, leaving only the stem (it goes into the post slot).",
            f"Stem: mark a hole {c(e - px)} in from each end and {c(ftop - jb)} below the flange top. Drill Ø8.5 mm (frame-joint bolts).",
            f"Flange: mark 4 holes {c(e - 300)} in from each end, {c(12)} and {c(38)} from the flange's front edge. Drill Ø4.4 mm (wood screws), countersink not needed (pan heads).",
            "Deburr everything."], "holes": t_holes, "dims": t_dims},
    }
def _v25_drill():
    """Back panel of the wall stand, drawn from behind. Same positions as gen_styles.py's v25()."""
    c = lambda mm: f"{mm / 10:g} cm"
    y, back, top = 38.5, (0, 1, 0), 890
    hole = lambda x, z, d, label: {"pos": (x, y, z), "axis": back, "d": d, "label": label}
    dim = lambda a, b, text: {"a": (a[0], y, a[1]), "b": (b[0], y, b[1]), "text": text}
    pairs = [("Modem", -320, -220, 600), ("Wi-Fi router", 230, 310, 590), ("Power strip", -95, 245, 760)]
    holes = [hole(x, z, 3, f"{n}: screw, Ø3 mm, 1.2 cm deep") for n, x1, x2, z in pairs for x in (x1, x2)]
    holes += [hole(x, z, 6.5, "Panel bolt (M6), Ø6.5 mm, right through") for x in (-470, 470) for z in (820, 200)]
    dims = [dim((x1, z), (x2, z), c(x2 - x1)) for _, x1, x2, z in pairs]
    dims += [dim((x, z), (x, top), c(top - z)) for x, z in ((-320, 600), (310, 590), (245, 760))]
    dims += [{**dim((-50, 320), (-50, top), c(top - 320)), "at": (-50, y, 450)}, {**dim((-50, 285), (50, 285), c(100)), "at": (0, y, 260)}, {**dim((-50, 285), (-50, 320), c(35)), "at": (-105, y, 302)}]
    dims += [{**dim((50, 620), (50, top), c(top - 620)), "at": (50, y, 690)}, {**dim((-50, 585), (50, 585), c(100)), "at": (0, y, 560)}, {**dim((-50, 585), (-50, 620), c(35)), "at": (-105, y, 602)}]
    dims += [dim((-490, 600), (-320, 600), c(170)), dim((310, 590), (490, 590), c(180))]
    dims += [{**dim((-50, 90), (50, 90), c(100)), "at": (0, y, 125)}, {**dim((-50, 55), (-50, 90), c(35)), "at": (-110, y, 75)}]
    dims += [{**dim((-50, 855), (50, 855), c(100)), "at": (0, y, 830)}, {**dim((-50, 855), (-50, 890), c(35)), "at": (-110, y, 868)}]
    dims += [{**dim((449, 95), (490, 95), c(41)), "at": (465, y, 130)}, {**dim((449, 55), (449, 95), c(40)), "at": (390, y, 75)}]
    return {"back_panel": {"stock": f"18 mm veneered board, cut to {c(980)} × {c(835)}", "view": back, "steps": [
        "Cut a 4.1 cm wide, 4 cm high corner out of both bottom corners, so the board sits on the feet.",
        "Check the gap between the wall-mount keyholes on the back of your own modem and router. The gaps drawn here (10 cm and 8 cm) are examples: use yours.",
        "Mark everything on the back of the board, measuring down from the top edge.",
        "Drill the 6 small holes Ø3 mm and only 1.2 cm deep (put tape on the bit), so they don't come out at the front.",
        "Drill the 4 panel bolt holes Ø6.5 mm right through, 2 cm in from the sides.",
        "Cut a 10 cm wide, 3.5 cm high notch in the middle of the top edge and the same in the bottom edge. Cut two 10 × 3.5 cm slots in line with them, their tops 27 cm and 57 cm below the board's top edge: drill a hole in each corner, then join them with a jigsaw.",
        "Drive the screws, leaving the modem, router and power strip ones about 3 mm proud. Hang each device on them."], "holes": holes, "dims": dims}}
DRILL = {"v22": _v22_drill(), "v25": _v25_drill()}
# what each cable joins: part names, or plain words (with a space) for something outside the model
WALL, LAN = "the wall socket", "the wall network socket"
LINKS = {"d1": {f"desk_{k}": v for k, v in {
    "hdmi_l": ["monitor_l", "desk_dock"], "hdmi_r": ["monitor_r", "desk_dock"], "usb_laptop": ["desk_laptop", "desk_dock"], "usb_lightbar": ["desk_lightbar", "desk_dock"], "aux_soundbar": ["monitor_r", "desk_soundbar"], "aux_sub": ["desk_soundbar", "desk_sub"],
    "hdmi_dell": ["desk_pc", "desk_dell"], "hdmi_tv": ["desk_pc", "desk_tv"], "hdmi_ps4": ["desk_ps4", "desk_tv"], "hdmi_soundbar": ["desk_tv", "desk_soundbar"],
    "usb_touch": ["desk_note10", "desk_touch"], "usb_led": ["desk_tv", "desk_tv_led"], "usb_phones": ["desk_phone_station", "desk_iphone", "desk_note20", "desk_pixel"], "power_station": ["desk_phone_station", "desk_strip_l"], "power_touch": ["desk_touch", "desk_charger"],
    "power_homepod": ["desk_homepod", "desk_charger"], "usb_watch": ["desk_watch_charger", "desk_pc"], "lan_wall": ["desk_switch", LAN], "lan_pc": ["desk_switch", "desk_pc"], "lan_dock": ["desk_switch", "desk_dock"], "lan_tv": ["desk_switch", "desk_tv"], "lan_ps4": ["desk_switch", "desk_ps4"], "power_switch": ["desk_switch", "desk_strip_l"], "usb_pad": ["desk_pad_dock", "desk_pc"], "power_tv": ["desk_tv", WALL], "power_main": ["desk_strip_l", WALL], "power_main_2": ["desk_strip_r", WALL],
    **{f"power_{a}": [b, "desk_strip_l" if a in ("l", "dell") else "desk_strip_r"] for a, b in {"l": "monitor_l", "r": "monitor_r", "dell": "desk_dell", "soundbar": "desk_soundbar", "dock": "desk_dock", "pc": "desk_pc", "ps4": "desk_ps4"}.items()}}.items()},
  "v25": {f"acc_{k}": v for k, v in {
    "lan_modem": ["acc_modem", "acc_router"], "lan_console": ["acc_router", "console"], "lan_pc": ["acc_router", "acc_pc"], "lan_tv": ["acc_router", "tv"],
    "hdmi_console": ["console", "tv"], "hdmi_pc": ["acc_pc", "tv"], "hdmi_soundbar": ["tv", "acc_soundbar"], "usb_led": ["tv", "acc_led"], "usb_shelf": ["acc_glow_lower", "acc_glow_upper", "acc_strip"],
    "usb_charge": ["acc_charger", "acc_macbook", "acc_magicpad", "acc_iphone", "acc_note10", "acc_note20", "acc_pixel"], "power_main": ["acc_strip", WALL],
    **{f"power_{a}": [b, "acc_strip"] for a, b in {"modem": "acc_modem", "router": "acc_router", "console": "console", "pc": "acc_pc", "tv": "tv", "soundbar": "acc_soundbar", "charger": "acc_charger"}.items()}}.items()}}
QTY = {"d1": {**{f"monitor_arm_{s}_{k}": 0 for s in "lr" for k in ("low", "high", "head")}, "desk_straps_arms": 4, "desk_straps_laptop": 2, "desk_straps_dell": 2, "desk_raceway": 2, "desk_remotes_set": 0, "desk_usb_phones": 3}, "v25": {"caster": 4, "mount_rails": 2, "tv_arms": 2, "acc_bracket_lower": 2, "acc_bracket_upper": 2, "acc_screws": 6, "acc_usb_charge": 6}, "v23": {"caster": 4, "tv_arms": 2}, "v24": {"caster": 4, "tv_arms": 2, "mount_rails": 2}, "v22": {"tray_screws": 4, "channel_screws": 4, "std_bolts": 2, "std_tv_bolts": 4, "std_arms": 2, "cable_ties": 5, "vesa_knobs": 4, "lock_knobs": 2, "bracket_screws": 4, "cable_straps": 4}}   # pieces per model part
def _v22_screws():
    out = []
    for sc in _v21_screws():
        n = sc["name"]
        if n.startswith(("Tilt pivot", "Tilt lock", "Top frame joint")):
            continue                                   # no tilt screws; no top frame joint (the bar bolts join the tubes)                                   # fixed TV: no tilt screws
        if n.startswith("Bottom frame joint"):
            sd = n[n.index("(") + 1]
            sc = {**sc, "pos": [sc["pos"][0], 0.1, sc["pos"][2]], "size": "M8 × 100", "into": "A rivet nut in the back tube's back wall",
                  "clamps": [f"front_frame_{sd}", f"back_frame_{sd}", "tray_rail"],
                  "job": "Joins the front and back frames just above the bend, and clamps the console tray rail's stem in the slot between them."}
        if n.startswith("Hanger lock tab"):
            sc = {**sc, "name": sc["name"].replace("Hanger lock tab", "Hanger lock knob"), "pos": [sc["pos"][0], 66.0, 950.0 - 29.5], "axis": [0, 0, 1],
                  "size": "M8 × 25 star knob", "into": "A square nut on the PC shelf floor, through a slot", "tool": "By hand",
                  "clamps": [c for c in sc["clamps"] if c != "lower_rail"] + ["pc_shelf"],
                  "job": "Goes up through the hanger's lower J and the slot in the shelf floor. Loosen it to slide the hanger sideways to the TV's VESA spacing (200, 300 or 400), then tighten: the hanger can't lift off the crossbar."}
        if n.startswith(("Crossbar through-bolt", "Lower rail through-bolt")):
            rail = n.startswith("Lower rail")
            cl = [c for c in sc["clamps"] if c not in ("power_strip_bracket", "modem_bracket", "pc_bracket")]
            sc = {**sc, "pos": [sc["pos"][0], 0.1, sc["pos"][2]], "size": "M8 × 110", "clamps": cl, "into": "An M8 serrated flange nut behind the back tube",
                  "job": ("Clamps the lower rail inside the post, between the front and back tube. The PC shelf hooks over the rail."
                          if rail else "Clamps the flat bar inside the post, between the front and back tube.")}   # bars in the post slot
        out.append(sc)
    # the hanger lock knobs last: the viewer drops them when the standard TV mount is chosen, and the rest keep their numbers
    return [sc for sc in out if not sc["name"].startswith("Hanger lock")] + [sc for sc in out if sc["name"].startswith("Hanger lock")]
def _sc(name, pos, axis, size, into, clamps, job, torque="about 6 N·m"):
    return {"name": name, "pos": list(pos), "axis": list(axis), "size": size, "into": into, "clamps": clamps, "job": job, "torque": torque}


def _v23_screws():
    """A-frame with cabinet. axis: the way the screw comes out (head side)."""
    out = []
    for sd, x in (("left", -470.0), ("right", 470.0)):
        s1 = 1 if x > 0 else -1
        f, b, fr = f"front_frame_{sd[0]}", f"back_leg_{sd[0]}", f"foot_{sd[0]}"
        for z in (775.0, 700.0):
            out.append(_sc(f"Leg joint bolt ({sd}, {'upper' if z > 740 else 'lower'})", (x, 51.6, z), (0, 1, 0), "M6 × 65", "A rivet nut in the post's front wall",
                           [b, f], "From behind, through the back leg's straight top and the post: joins the two halves of the side frame."))
        for end, y in (("front", -215.0), ("back", 215.0)):
            out.append(_sc(f"Foot bolt ({sd}, {end})", (x, y, 52.0), (0, 0, -1), "M6 × 50", "A rivet nut in the leg's welded end cap",
                           [fr, f if end == "front" else b], "Up through the walnut foot bar into the leg end: holds the frame down on its foot."))
        for z in (1140.0, 900.0):
            out.append(_sc(f"Back panel bolt ({sd}, {'upper' if z > 1000 else 'lower'})", (x, 37.0, z), (0, 1, 0), "M6 × 30", "A rivet nut in the post",
                           ["back_panel", f], "From behind, through the back panel into the post: the panel ties the two sides together and carries the TV."))
        for end, y in (("front", -127.8), ("back", 127.8)):
            out.append(_sc(f"Cabinet bolt ({sd}, {end})", (s1 * 433.0, y, 480.0), (-s1, 0, 0), "M6 × 40", "A rivet nut in the leg",
                           ["cabinet", f if end == "front" else b], "From inside the cabinet's top shelf, through its side wall into the leg."))
        out.append(_sc(f"Tie tube bolt ({sd})", (s1 * 489.0, 215.0, 150.0), (s1, 0, 0), "M6 × 45", "A rivet nut in the tie tube's end plug",
                       ["lower_bar", b], "From outside, through the back leg into the end of the lower tie tube."))
    for z in (1180.0, 950.0):
        for x in (-250.0, 250.0):
            out.append(_sc(f"Wall plate bolt ({'left' if x < 0 else 'right'}, {'upper' if z > 1000 else 'lower'})", (x, 11.0, z), (0, -1, 0), "M6 × 30",
                           "A tee nut in the back of the panel", ["tv_plate", "back_panel"], "Through the TV wall plate into the back panel."))
    for z in (1230.0, 930.0):
        for x in (-150.0, 150.0):
            out.append(_sc(f"TV arm bolt ({'left' if x < 0 else 'right'}, {'upper' if z > 1000 else 'lower'})", (x, 4.0, z), (0, 1, 0), "M8 × 40",
                           "The TV's VESA insert", ["tv_arms", "tv"], "Through the arm and its spacer into the back of the TV (VESA 300).", "snug, about 5 N·m"))
    return out


def _v24_screws():
    out = []
    for sd, x in (("left", -330.0), ("right", 330.0)):
        s1 = 1 if x > 0 else -1
        f, b = f"front_frame_{sd[0]}", f"back_leg_{sd[0]}"
        for z in (710.0, 650.0):
            out.append(_sc(f"Leg joint bolt ({sd}, {'upper' if z > 680 else 'lower'})", (x, 45.6, z), (0, 1, 0), "M6 × 55", "A rivet nut in the post's front wall",
                           [b, f], "From behind, through the back leg's straight top and the post: joins the two halves of the A."))
        out.append(_sc(f"Tie bolt ({sd})", (x, 182.0, 230.0), (0, 1, 0), "M6 × 45", "A rivet nut in the tie's end plug",
                       [b, f], "From behind, through the back leg into the end of the tie (the tie is welded to the front leg and saddles on the back leg)."))
        for z, which in ((1340.0, "top"), (960.0, "lower")):
            out.append(_sc(f"Rail bolt ({sd}, {which})", (x, -32.0, z), (0, -1, 0), "M6 × 45", "A rivet nut in the post's back wall",
                           ["mount_rails", f], f"Through the {which} mounting rail into the post."))
        for z in (880.0, 680.0):
            out.append(_sc(f"Pegboard screw ({sd}, {'upper' if z > 800 else 'lower'})", (x, -19.0, z), (0, -1, 0), "M6 × 12", "A rivet nut in the post",
                           ["pegboard", f], "Through the pegboard's folded side flange into the front of the post."))
        out.append(_sc(f"Hanging bar bolt ({sd})", (s1 * 347.0, -17.14, 560.0), (s1, 0, 0), "M6 × 30", "A rivet nut in the bar's end plug",
                       ["hang_bar", f], "From outside, through the front leg into the end of the hanging bar."))
        for y in (-100.0, 100.0):
            out.append(_sc(f"Shelf screw ({sd}, {'front' if y < 0 else 'back'})", (x, y, 217.0), (0, 0, -1), "M6 × 30", "A threaded insert in the shelf",
                           ["shelf", f], "Up through the side tie into the underside of the walnut shelf."))
    for z in (1300.0, 1000.0):
        for x in (-150.0, 150.0):
            out.append(_sc(f"TV arm bolt ({'left' if x < 0 else 'right'}, {'upper' if z > 1150 else 'lower'})", (x, -25.0, z), (0, 1, 0), "M8 × 35",
                           "The TV's VESA insert", ["tv_arms", "tv"], "Through the arm and its spacer into the back of the TV (VESA 300).", "snug, about 5 N·m"))
    return out


def _v25_screws():
    out = []
    for sd, x in (("left", -470.0), ("right", 470.0)):
        f = f"side_frame_{sd[0]}"
        for z in (1290.0, 910.0):
            out.append(_sc(f"Rail bolt ({sd}, {'top' if z > 1000 else 'lower'})", (x, -38.0, z), (0, -1, 0), "M6 × 30", "A rivet nut in the post",
                           ["mount_rails", f], "Through the mounting rail into the front of the post."))
        for y in (-80.0, -350.0):
            out.append(_sc(f"Base shelf bolt ({sd}, {'front' if y < -200 else 'back'})", (x, y, 116.0), (0, 0, 1), "M6 × 30", "A rivet nut in the top of the foot",
                           ["shelf", f], "Down through the shelf into the foot: ties the two sides together at the bottom."))
        for z in (820.0, 200.0):
            out.append(_sc(f"Back panel bolt ({sd}, {'upper' if z > 500 else 'lower'})", (x, 41.0, z), (0, 1, 0), "M6 × 30", "A rivet nut in the back of the post",
                           ["back_panel", f], "From behind, through the back panel into the post."))
    for z in (1250.0, 950.0):
        for x in (-150.0, 150.0):
            out.append(_sc(f"TV arm bolt ({'left' if x < 0 else 'right'}, {'upper' if z > 1000 else 'lower'})", (x, -31.0, z), (0, 1, 0), "M8 × 30",
                           "The TV's VESA insert", ["tv_arms", "tv"], "Through the arm and its spacer into the back of the TV (VESA 300).", "snug, about 5 N·m"))
    return out


SCREWS = {"v25": _v25_screws(), "v23": _v23_screws(), "v24": _v24_screws(), "v15": _v15_screws(), "v16": _v16_screws(), "v17": _v17_screws(), "v18": _v17_screws(400), "v19": _v19_screws(), "v20": _v20_screws(), "v21": _v21_screws(), "v22": _v22_screws()}
HEIGHTS = {"v22": _heights(SCREWS["v22"], [("TV centre 115 cm", 0), ("TV centre 111 cm", -40), ("TV centre 107 cm", -80)])}

# the desk's other layouts (gen_styles.d1): the same parts, with the texts that differ; mirrored ones swap left and right
def _swap(n):
    return re.sub(r"^((?:monitor|monitor_arm|desk_(?:frame|tray|sleeve|hdmi|power|strip))_)([lr])$", lambda m: m[1] + "rl"["lr".index(m[2])], n)
def _swap_text(t):
    return re.sub(r"\b(left|right)\b", lambda m: {"left": "right", "right": "left"}[m[1]], t)
_REAR = "Leaves the PC at the back, passes under the desk's tie bar and drops into the cable tray"
_CLEAN = {
    "desk_pc": ("ITX PC (mock)", "7 × 7 × 4 inches (17.8 × 17.8 × 10.2 cm), hung under the left side of the desk, so the top stays free. About 56 cm of leg room under it. Keep the back clear for its warm air. Runs the Dell and the wall TV, so it needs two video outputs."),
    "desk_pc_mount": ("PC under-desk mount", "Stock steel under-desk bracket for a small PC, about 19 cm wide inside, screwed into the desk top. Check that it carries your PC's weight."),
    "desk_hdmi_dell": ("HDMI cable", f"PC to the Dell, 2 m. {_REAR}, then goes up the back of the Dell's stand."),
    "desk_hdmi_tv": ("HDMI cable", f"PC to the wall TV, 3 m. {_REAR}, then along the raceway and up the wall channel."),
    "desk_lan_pc": ("Ethernet cable", f"Cat 6, switch to the PC, 2 m. {_REAR}."),
    "desk_usb_watch": ("USB cable (watch charger)", "The watch charger's own 1 m cable, to a USB port on the back of the PC. It is a tight fit, so have a short USB extension ready. Pick a port that stays on while the PC sleeps."),
    "desk_usb_pad": ("USB cable (controller charger)", "Controller charger to the USB-C dock, 1.5 m. The dock needs a spare USB port."),
    "desk_usb_touch": ("USB-C video cable (Note 10)", "The only lead between the Note 10 and the touch monitor: picture, touch and charging. 2 m USB-C to USB-C that carries video (USB 3.1 or better); a charge-only cable shows no picture."),
    "desk_remotes": ("Remote holder", "Stock holder for two remotes (TV and soundbar), stuck to the desk under the MacBook."),
    "desk_touch": ('15.6" touch monitor (mock)', "36 × 22.5 cm, leaning back on a small folding stand under the MacBook, out of the way of the keyboard."),
    "desk_laptop_arm": ("Laptop arm", "Stock monitor arm with a laptop tray, clamped to the back edge at the right end. Its foot must be 8 cm wide or less there, to miss the desk leg."),
}
_GAME = {
    "monitor_l": ("Redmi 27 NQS, black (mock)", "27-inch, 2560 × 1440, 61.3 × 36.2 cm, straight in front of the chair. About 5.2 kg. Connected to the MacBook Air through the dock."),
    "monitor_r": ("MSI MD272UPH, white (mock)", "27-inch, 4K, 61.3 × 36.2 cm, turned 30° towards the chair beside the main one. 6.6 kg by its data sheet, inside the arm's 9 kg. VESA 75 × 75. Connected to the MacBook Air through the dock; its headphone jack feeds the soundbar."),
    "desk_lightbar": ("Monitor light bar (mock)", "46 cm, on top of the middle monitor. The clip rests on its top edge and a weight behind holds it."),
    "desk_laptop_arm": ("Laptop arm", "Stock monitor arm with a laptop tray, clamped to the back edge between the Dell and the monitor arm. Its foot must be 8 cm wide or less."),
    "desk_pc": ("ITX PC (mock)", "7 × 7 × 4 inches (17.8 × 17.8 × 10.2 cm), on the desk behind the turned monitor. Runs the Dell and the wall TV, so it needs two video outputs."),
}
# the sockets on each screen, and the cable in each (None = free)
PORTS = {"d1": {
    "monitor_l": [["HDMI 1.4", "desk_hdmi_l"], ["DisplayPort 1.2", None], ["Headphone out", None], ["Power", "desk_power_l"]],
    "monitor_r": [["HDMI 2.0b (1)", "desk_hdmi_r"], ["HDMI 2.0b (2)", None], ["DisplayPort", None], ["USB-C (98 W)", None], ["Headphone out", "desk_aux_soundbar"], ["Power", "desk_power_r"]],
    "desk_dell": [["HDMI", "desk_hdmi_dell"], ["Power", "desk_power_dell"], ["Others", "?"]],
    "desk_touch": [["USB-C (picture)", "desk_usb_touch"], ["USB-C (power)", "desk_power_touch"], ["Others", "?"]]}}
_KEEP = ("desk_sleeve", "desk_power", "desk_lan_wall", "desk_keyboard", "desk_mouse")   # these stay on their side when the rest is mirrored
D1S = {}
for _k, _over, _flip in (("mirror", {}, True), ("clean", _CLEAN, False), ("gaming", _GAME, False), ("work", _GAME, True)):
    _s, _l, _e, _v = {**D1, **_over}, LINKS["d1"], EXPLODE["d1"], f"d1-{_k}"
    if _k == "clean":
        _l = {**_l, "desk_usb_pad": ["desk_pad_dock", "desk_dock"], "desk_power_pc": ["desk_pc", "desk_strip_l"], "desk_power_station": ["desk_phone_station", "desk_strip_r"]}; _e = {**_e, "desk_pc": (-200, -350, -150), "desk_pc_mount": (-200, -350, -50)}
    if _flip:
        _s = {_swap(n): (a if n in _KEEP else _swap_text(a), b if n in _KEEP else _swap_text(b)) for n, (a, b) in _s.items()}
        _l = {_swap(n): [_swap(x) for x in v] for n, v in _l.items()}
        _e = {_swap(n): v if n in ("desk_keyboard", "desk_mouse") else (-v[0], *v[1:]) for n, v in _e.items()}
    D1S[_v] = _s; LINKS[_v] = _l; PORTS[_v] = {_swap(n): [[p, c and _swap(c)] for p, c in v] for n, v in PORTS["d1"].items()} if _flip else PORTS["d1"]; EXPLODE[_v] = _e; QTY[_v] = QTY["d1"]

# the clothes rack (../clothes_rack)
RACK = {
    "rack_side_l": ("Side frame", "20 × 20 × 1.5 mm square steel tube, welded in an A shape: two sloping legs that reach the edges of the top shelf, a crossbar for each rail, a foot bar and an arm for the top shelf. Two small hooks on the top crossbar carry the mirror."),
    "rack_side_r": ("Side frame", "20 × 20 × 1.5 mm square steel tube, welded in an A shape: two sloping legs that reach the edges of the top shelf, a crossbar for each rail, a foot bar and an arm for the top shelf. Also a crossbar for the drawer slide, two ledges for the shoe shelves and two coat hooks."),
    "rack_mirror": ("Mirror", "Stock full-length glass mirror, about 300 × 1200 mm, thin black metal frame, safety film on the back. Hangs on two hooks like a picture; two magnets on its back stop it swinging. Lift it off by hand."),
    "rack_rail_top": ("Rail", "20 × 20 × 1.5 mm square steel tube, 1060 mm, an M8 nut welded inside each end. For shirts, 1610 mm up: about eye level at 170 cm tall."),
    "rack_rail_low": ("Rail", "20 × 20 × 1.5 mm square steel tube, 1060 mm, an M8 nut welded inside each end. For folded trousers, 780 mm up: at hand height. One screw goes down through it into the short post."),
    "rack_short_post": ("Short post", "20 × 20 × 1.5 mm square steel tube, welded: a 680 mm high version of the side frames, with the same slope, foot bar, slide crossbar and ledges. Carries the drawer and the shoe shelves."),
    "rack_shoe_shelf": ("Shoe shelf", "Plain walnut board, 261 × 320 × 12 mm, one pair each. Lies on two steel ledges; one small screw keeps it from sliding. The third pair stands on the bottom shelf."),
    "rack_screws_shelf": ("Wood screw 4 × 12 mm", "Up through a ledge into the shoe shelf, one per shelf."),
    "rack_base": ("Base frame", "20 × 20 × 1.5 mm square steel tube, a welded 1100 × 500 mm rectangle with mitred corners, so no tube end is open. An M8 nut is welded in over each caster."),
    "rack_shelf_bottom": ("Bottom shelf", "Walnut, 1100 × 500 × 18 mm, with four Ø9 mm holes. Clamped between the base and the side frames."),
    "rack_shelf_top": ("Top shelf", "Walnut, 1100 × 260 × 18 mm. For light things such as hats, up to about 5 kg."),
    "rack_drawer": ("Underwear drawer", "Walnut, 12 mm boards, 220 × 296 mm inside, with a finger notch. 20 pieces, folded and standing in two rows of 10. Runs on ball-bearing slides and pulls out about 300 mm."),
    "rack_drawer_slides": ("Drawer slide", "Stock 300 mm full-extension ball-bearing slide, 45 mm high, 13 mm thick, sold in pairs with screws. Screwed to a crossbar on the side frame or the short post."),
    "rack_underwear": ("20 underwear (mock)", "Folded to about 100 × 85 mm, 30 mm each."),
    "caster": ("Caster", "40 mm swivel wheel, 52 mm high, M8 × 20 stem, rated at least 40 kg. Screws straight into the base. The front two have a brake."),
    "rack_screws": ("Wood screw 4 × 20 mm", "Up through the side frames into the top shelf."),
    "rack_work": ("Work clothes (mock)", "7 white shirts, each over a white undershirt on the same hanger, 42 mm each, at the left end of the top rail. The 3 work trousers hang right below."),
    "rack_gym": ("Gym clothes (mock)", "8 T-shirts, 32 mm each, in the middle of the top rail, and 5 shorts below them on the low rail."),
    "rack_divider": ("Rail divider", "Stock clip-on clothes-rail divider, 76 mm, two per rail. Keeps the work, gym and other clothes apart; slide it to change the space."),
    "rack_shirts": ("13 other shirts (mock)", "36 mm each on the top rail."),
    "rack_trousers": ("7 other pairs of trousers (mock)", "Folded over hangers, 55 mm each on the low rail."),
    "rack_shoes": ("3 pairs of shoes (mock)", "One pair per shelf and one on the bottom board, toes to the front."),
}
EXPLODE["rack"] = {"caster": (0, 0, 0), "rack_base": (0, 0, 110), "rack_shelf_bottom": (0, 0, 240), "rack_side_l": (-300, 0, 380), "rack_mirror": (-380, -420, 200), "rack_side_r": (300, 0, 380), "rack_rail_top": (0, -200, 380), "rack_rail_low": (0, -200, 380),
                   "rack_screws_top": (0, 0, 440), "rack_shelf_top": (0, 0, 540), "rack_short_post": (0, -200, 380), "rack_shoe_shelf_low": (650, -500, 0), "rack_shoe_shelf_high": (650, -500, 0), "rack_screws_shelf": (650, -500, -60),
                   "rack_drawer": (650, -900, 0), "rack_drawer_slides": (300, -500, 200), "rack_shirts": (0, -750, 0), "rack_work": (0, -750, 0), "rack_gym": (0, -750, 0), "rack_divider": (0, -400, 380), "rack_trousers": (0, -750, 0), "rack_shoes": (0, -750, 0)}
_rack_sides = (("left", -1), ("right", 1))
SCREWS["rack"] = [_sc(f"Foot screw ({sd} {e})", (k * 540, y, 52), (0, 0, -1), "M8 × 45", "The side frame's 8 mm foot bar, tapped M8", ["rack_base", "rack_shelf_bottom", f"rack_side_{sd[0]}"],
                      "Up from below, through the base and the bottom shelf.", "about 8 N·m, with medium threadlocker")
                  for sd, k in _rack_sides for e, y in (("front", -180), ("back", 180))] \
    + [_sc(f"{n} rail screw ({sd})", (k * 550, 0, z), (k, 0, 0), "M8 × 30", "An M8 nut welded inside the rail", [f"rack_side_{sd[0]}", part],
           "Through the side frame's crossbar from the outside. A steel sleeve in it stops the tube being crushed.", "about 12 N·m, with medium threadlocker")
       for n, part, z in (("Top", "rack_rail_top", 1610), ("Low", "rack_rail_low", 780)) for sd, k in _rack_sides] \
    + [_sc(f"Short post screw ({n})", (250, y, z), (0, 0, k), "M8 × 30", into, [part, "rack_short_post"], job, "about 8 N·m, with medium threadlocker")
       for n, y, z, k, part, into, job in (("top", 0, 790, 1, "rack_rail_low", "The short post's 8 mm top bar, tapped M8", "Down through the low rail."),
                                           ("front", -180, 72, -1, "rack_shelf_bottom", "The short post's 8 mm foot bar, tapped M8", "Up through the bottom shelf, with a washer under its head."),
                                           ("back", 180, 72, -1, "rack_shelf_bottom", "The short post's 8 mm foot bar, tapped M8", "Up through the bottom shelf, with a washer under its head."))]
QTY["rack"] = {"rack_drawer_runners": 0, "rack_mirror_glass": 0, "rack_mirror_pads": 0, "rack_drawer_slides": 2, "rack_divider": 4, "rack_screws_top": 4, "rack_screws_shelf": 2}
# the headboard shelf (../bed_shelf)
BED = {
    "ledge_end": ("End frame", "20 × 20 × 1.5 mm steel tube, welded flat, 836 × 180 × 20 mm, matte black. Holds a side box below the lower deck. Its four bolt heads sink into the tube."),
    "ledge_bar_low": ("Lower bar", "40 × 20 × 1.5 mm steel tube, 1760 mm, with an M8 nut welded into each end. Stays screwed to the lower deck."),
    "ledge_bar_up": ("Upper bar", "20 × 20 × 1.5 mm steel tube, 1760 mm, with an M8 nut welded into each end. Stays screwed to the upper deck."),
    "ledge_top": ("Lower deck", "For the phones, chargers and small things. " + "Walnut, 1758 × 200 × 18 mm, flush with the wall. Lies between the two ends. Comes off together with its two bars. The notch is 266 × 47 mm: the 216 × 44.5 mm (8.5 × 1.75 in) house pillar stands in it, with a 25 mm slot on each side for the cables."),
    "ledge_feet": ("Foot", "Stock plastic insert for 20 × 20 mm tube."),
    "ledge_screws_top": ("Wood screw 4 × 50 mm", "Up through the lower bars into the lower deck."),
    "ledge_cord": ("Power cord", "The strip's own cord. Passes under the back bar and down the cable cover to the wall socket."),
    "ledge_raceway": ("Cable cover", "Stock stick-on cover, 20 × 16 mm, cut to 325 mm. Hides the power cord in the corner beside the pillar. Can be painted in the wall colour."),
    "ledge_strip": ("Power strip with USB", "Any strip up to about 500 × 80 × 38 mm. Hides under the lower deck, between the two bars."),
    "ledge_charger": ("Phone charging stand", "Stock wireless stand, one on each side of the pillar. The iPhone and both Galaxy Notes charge on it; the first Pixel XL needs a USB-C cable instead."),
    "ledge_phones": ("Phones (mock)", "One per side, on the charging stands."),
    "ledge_leads": ("Charging cable", "From the back of the stand straight down the slot beside the pillar, hidden by the phone, and under the back bar to the power strip. Comes with the stand."),
    "ledge_tray": ("Tray", "Stock tray, about 230 × 150 mm, for glasses, watch, keys and the like."),
    "ledge_arm": ("Tablet arm", "Stock clamp-on arm for a tablet or a phone, up to about 1 kg. Clamps to the upper deck in the middle, in front of the house pillar, so it swings to either side of the bed. The clamp must open to at least 45 mm and be no thicker than 15 mm behind the board. Fit it before the shelf goes against the wall. Not for a monitor."),
    "ledge_tablet": ("Tablet (mock)", "Held over the bed by the arm."),
    "ledge_upper_board": ("Upper deck", "Walnut, 1800 × 200 × 18 mm, 858 mm above the floor, for stuffed toys. Notched 220 × 62 mm for the house pillar and the arm's clamp. Light things only: it is above your heads."),
    "ledge_screws_upper": ("Wood screw 4 × 30 mm", "Up through the upper bars into the upper deck."),
    "ledge_box": ("Side box", "1 mm steel sheet, 138 × 436 × 200 mm deep, set into the end and flush with it. Stands on the frame's bottom bar and on its own foot bar at the inner end. A pocket at the bottom, steel walls for magnetic hooks, room to hang headphones, USB at the top. One M8 bolt holds it, so it comes out for packing, towards the inside."),
    "ledge_led": ("LED strip", "Stock warm white USB strip with a dimmer, 1700 mm, stuck under the upper deck behind the front bar. A soft light for the evening."),
    "ledge_pads": ("Rubber pad", "Stock stick-on pad, 4 mm, two under each side box's foot bar."),
    "ledge_usb": ("USB socket", "Stock flush-mount USB-A and USB-C socket with an extension lead. Low voltage only: no mains goes into the steel box."),
    "ledge_usb_leads": ("USB extension lead", "From the socket, between the two lower bars, to the power strip. Comes with the socket."),
    "ledge_hooks": ("Magnetic hook", "Two stock hooks per box: a small one on the back for keys, a cable or glasses, and one reaching out about 50 mm on the side wall for headphones."),
    "ledge_bottle": ("Bottle (mock)", "In the pocket, with room for a second one behind it."),
    "ledge_headphones": ("Headphones (mock)", "Up to about 185 mm wide, hung sideways."),
    "ledge_book": ("Book (mock)", "In the pocket."),
    "ledge_toys": ("Stuffed toys (mock)", "Six toys of 18 to 22 cm on the upper deck."),
}
EXPLODE["bed"] = {"ledge_end_l": (-350, 0, 0), "ledge_end_r": (350, 0, 0), "ledge_feet_l": (-350, 0, -60), "ledge_feet_r": (350, 0, -60), "ledge_bar_low_1": (0, 0, 0), "ledge_bar_low_2": (0, 0, 0), "ledge_screws_top": (0, 0, -90), "ledge_strip": (0, 0, -130), "ledge_cord": (0, 0, -130), "ledge_raceway": (0, 0, 0), "ledge_top": (0, 0, 70), "ledge_leads": (0, 0, 130), "ledge_charger": (0, 0, 130), "ledge_phones": (0, 0, 190), "ledge_tray": (0, 0, 130), "ledge_bar_up_1": (0, 0, 300), "ledge_bar_up_2": (0, 0, 300), "ledge_screws_upper": (0, 0, 230), "ledge_upper_board": (0, 0, 370), "ledge_box_l": (0, 0, 0), "ledge_box_r": (0, 0, 0), "ledge_led": (0, 0, 270), "ledge_pads": (0, 0, -40), "ledge_usb_l": (60, 0, 0), "ledge_usb_r": (-60, 0, 0), "ledge_hooks_l": (-230, 0, 0), "ledge_hooks_r": (230, 0, 0), "ledge_usb_leads": (0, 0, -90), "ledge_bottle": (0, -350, 0), "ledge_book": (0, -350, 0), "ledge_headphones": (0, -350, 0), "ledge_toys_brown": (0, 0, 470), "ledge_toys_cream": (0, 0, 470), "ledge_toys_pink": (0, 0, 470), "ledge_arm": (0, 0, 620), "ledge_tablet": (0, -120, 620)}
QTY["bed"] = {"ledge_usb_leads": 2, "ledge_pads": 4, "ledge_hooks_l": 2, "ledge_hooks_r": 2, "ledge_feet_l": 2, "ledge_feet_r": 2, "ledge_screws_top": 4, "ledge_screws_upper": 4, "ledge_charger": 2, "ledge_leads": 2, "ledge_tray": 2}
SCREWS["bed"] = [_sc(f"{n} bolt ({sd} {e})", (k * 881.5, y, z), (k, 0, 0), "M8 × 16", "An M8 nut welded into the end of the bar", [f"ledge_end_{sd[0]}", f"{part}_{i}"],
                     "From the outside. Its head sinks into the tube through a 14 mm hole and sits on the inner wall.", "about 12 N·m")
                 for n, part, z in (("Lower", "ledge_bar_low", 482), ("Upper", "ledge_bar_up", 830)) for sd, k in (("left", -1), ("right", 1)) for i, e, y in ((1, "front", -90), (2, "back", 25))] \
    + [_sc(f"Side box bolt ({sd})", (k * 890, -10, 459), (0, 0, -1), "M8 × 16", "An M8 nut welded inside the end frame's middle bar", [f"ledge_end_{sd[0]}", f"ledge_box_{sd[0]}"],
           "Up through the top of the box. Undo it to slide the box out.", "hand tight, about 8 N·m") for sd, k in (("left", -1), ("right", 1))]
TOOLS["bed"] = "6 mm Allen key"
# the drying rack (../drying_rack)
DRY = {
    "dry_side": ("Side frame", "20 × 20 × 1.5 mm steel tube, welded flat in the clothes rack's A shape, 500 mm deep: two sloping legs, a foot tube with an M8 nut over each caster and three crossbars. The top one lies across the leg ends and closes them. Both sides are the same."),
    "dry_rail": ("Hanger rail", "20 × 20 × 1.5 mm steel tube, 960 mm, an M8 nut welded inside each end. For shirts on hangers, 1610 mm up, the same height as on the clothes rack. Move them across on the same hanger when they are dry."),
    "dry_rods": ("Rod frame", "Five Ø16 × 1.5 mm steel tubes, 920 mm, 70 mm apart, welded between two 20 × 20 mm end bars. About 4.6 m of rod for towels, trousers and small things, 700 mm up."),
    "dry_low_bar": ("Low bar", "60 × 20 × 1.5 mm steel tube on edge, 960 mm. Two screws in each end stop the rack leaning sideways."),
    "caster": RACK["caster"],
    "dry_shirts": ("12 shirts (mock)", "On your own hangers, 75 mm apart so the air gets between them."),
    "dry_hangers": ("Hangers (mock)", "Your own hangers."),
    "dry_towels": ("Towels (mock)", "Folded over the outer rods."),
    "dry_trousers": ("Trousers (mock)", "Folded over the outer rods."),
    "dry_small": ("Small laundry (mock)", "Underwear and socks on the middle rod."),
}
EXPLODE["dry"] = {"caster": (0, 0, 0), "dry_side_l": (-300, 0, 120), "dry_side_r": (300, 0, 120), "dry_low_bar": (0, 0, 120), "dry_rods": (0, -250, 120), "dry_rail": (0, 0, 120),
                  "dry_shirts": (0, -850, 120), "dry_towels": (0, -850, 0), "dry_trousers": (0, -850, 0), "dry_small": (0, -850, 0)}
SCREWS["dry"] = [_sc(f"{n} screw ({sd})", (k * 500, y, z), (k, 0, 0), "M8 × 30", into, [f"dry_side_{sd[0]}", part], "Through the side frame's crossbar from the outside.", "about 12 N·m")
                 for n, part, y, z, into in (("Hanger rail", "dry_rail", 0, 1610, "An M8 nut welded inside the rail"), ("Rod frame front", "dry_rods", -100, 700, "An M8 nut welded inside the end bar"), ("Rod frame back", "dry_rods", 100, 700, "An M8 nut welded inside the end bar"),
                                             ("Low bar lower", "dry_low_bar", 0, 112, "An M8 nut welded behind the end plate"), ("Low bar upper", "dry_low_bar", 0, 148, "An M8 nut welded behind the end plate")) for sd, k in (("left", -1), ("right", 1))]
TOOLS["dry"] = "6 mm Allen key, 13 mm spanner"
# the makeup table (../makeup_table)
MAKEUP = {
    "van_side": ("Side frame", "20 × 20 × 1.5 mm steel tube, a welded flat rectangle, 420 × 728 mm. Both sides are the same."),
    "van_bar_back": ("Back bar", "60 × 20 × 1.5 mm steel tube on edge, 860 mm. Two screws in each end stop the table wobbling sideways."),
    "van_bar_front": ("Front bar", "20 × 20 × 1.5 mm steel tube, 860 mm, an M8 nut welded inside each end. Holds up the front edge of the top."),
    "van_feet": ("Foot", "Stock plastic pad, 4 mm."),
    "van_top": ("Table top", "Walnut, 900 × 420 × 18 mm, 750 mm high, varnished against spilled makeup. Fits under the window sill."),
    "van_screws": ("Wood screw 4 × 30 mm", "Up through the side frames into the top."),
    "van_cheeks": ("Drawer support", "Walnut, 376 × 110 × 18 mm. Hangs under the top and carries a drawer slide."),
    "van_brackets": ("Corner bracket", "Stock 20 × 20 × 40 mm steel bracket, two per drawer support, with 12 mm wood screws."),
    "van_slides": ("Drawer slide", "Stock 300 mm ball-bearing slide, 45 mm high, 13 mm thick, sold in pairs with screws. The same as in the clothes rack."),
    "van_drawer": ("Drawer", "Walnut, 12 mm boards, about 356 × 294 mm and 74 mm deep inside, with a finger notch. For makeup lying down."),
    "van_mirror": ("Lighted mirror", "Stock round table mirror, about 30 cm, tilting, with a dimmable light ring. Buy a rechargeable one: then no cable is needed at the window."),
    "van_tray": ("Tray", "Any small tray, about 230 × 150 mm, for bottles and brushes."),
    "van_things": ("Bottles and brushes (mock)", "The things used every day."),
    "van_makeup": ("Makeup (mock)", "In the drawer."),
    "van_stool": ("Stool", "Stock round stool, about 34 cm wide and 45 cm high, black legs and a linen seat. Slides half under the table."),
}
EXPLODE["makeup"] = {"van_side_l": (-300, 0, 0), "van_side_r": (300, 0, 0), "van_bar_back": (0, 0, 0), "van_bar_front": (0, -150, 0), "van_feet": (0, 0, -60), "van_top": (0, 0, 330), "van_screws": (0, 0, 180), "van_cheeks": (0, 0, 180), "van_brackets": (0, 0, 250), "van_slides": (0, -150, 100),
                     "van_drawer": (0, -480, 60), "van_mirror": (0, 0, 480), "van_tray": (0, 0, 480), "van_things": (0, 0, 560), "van_stool": (-250, -500, 0)}
QTY["makeup"] = {"van_feet": 4, "van_screws": 4, "van_cheeks": 2, "van_brackets": 4, "van_slides": 2, "van_drawer_runners": 0, "van_mirror_light": 0, "van_mirror_glass": 0, "van_stool_seat": 0}
SCREWS["makeup"] = [_sc(f"{n} screw ({sd})", (k * 450, y, z), (k, 0, 0), "M8 × 30", into, [f"van_side_{sd[0]}", part], "Through the leg from the outside.", "about 12 N·m")
                    for n, part, y, z, into in (("Back bar lower", "van_bar_back", 200, 672, "An M8 nut welded behind the end plate"), ("Back bar upper", "van_bar_back", 200, 708, "An M8 nut welded behind the end plate"),
                                                ("Front bar", "van_bar_front", -200, 722, "An M8 nut welded inside the bar")) for sd, k in (("left", -1), ("right", 1))]
TOOLS["makeup"] = "6 mm Allen key, screwdriver"
TOOLS["rack"] = "6 mm Allen key, 13 mm spanner, screwdriver"

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ver = args[0] if args else "v22"
SPECS = {**COMMON, **{"v5": V5, "v6": V6, "v7": V7, "v8": V8, "v9": V9, "v10": V10, "v11": V11, "v12": V12, "v13": V13, "v14": V14, "v15": V15, "v16": V16, "v17": V17, "v18": V18, "v19": V19, "v20": V20, "v21": V21, "v22": V22, "v23": V23, "v24": V24, "v25": V25, "d1": D1, "rack": RACK, "bed": BED, "dry": DRY, "makeup": MAKEUP, **D1S}[ver]}
if ver in TILT:
    SPECS["tv"] = ('55" TV (mock)', "VESA 300 × 300, about 15 kg. Click it to adjust the angle.")
if "--data" in sys.argv:
    src = here / f"tv_stand_{ver}.forma"
    arms = re.search(r"^# arms: (.*)$", src.read_text(), re.M) if src.exists() else None   # the monitor arms' joints, written by gen_styles.py
    d = here / "viewer" / "public" / "models"
    d.mkdir(parents=True, exist_ok=True)
    glb = here.parent / {"rack": "clothes_rack/clothes_rack_v3_preview.glb", "bed": "bed_shelf/headboard_shelf_v1_preview.glb", "dry": "drying_rack/drying_rack_v1_preview.glb", "makeup": "makeup_table/makeup_table_v1_preview.glb"}.get(ver, f"tv_stand/tv_stand_{ver}_preview.glb")
    (d / f"{ver}.glb").write_bytes(glb.read_bytes())
    (d / f"{ver}.json").write_text(json.dumps({"specs": SPECS, "tilt": TILT.get(ver), "explode": EXPLODE.get(ver), "screws": SCREWS.get(ver), "stress": STRESS.get(ver), "qty": QTY.get(ver), "links": LINKS.get(ver), "ports": PORTS.get(ver), "arms": json.loads(arms[1]) if arms else None, "tools": TOOLS.get(ver), "heights": HEIGHTS.get(ver), "drill": DRILL.get(ver)}, ensure_ascii=False))
    print("wrote", d / f"{ver}.json")
    sys.exit()
glb = base64.b64encode((here / f"tv_stand_{ver}_preview.glb").read_bytes()).decode()

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TV stand __VER__ preview</title>
<style>
html,body{margin:0;height:100%;background:#eef1f5;font:14px/1.4 system-ui,sans-serif;color:#1d2228;overflow:hidden}
#tip{position:fixed;pointer-events:none;display:none;max-width:300px;padding:10px 12px;background:#fff;
  border:1px solid #c9cfd8;border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.12)}
#tip b{display:block;font-size:15px;margin-bottom:2px}
#tip .size{font-variant-numeric:tabular-nums;margin-top:6px;color:#3a4350}
#hint{position:fixed;left:12px;bottom:12px;color:#4a5361}
#anim{position:fixed;right:12px;bottom:12px;font:inherit;padding:6px 12px;border:1px solid #9aa3b0;border-radius:6px;
  background:#fff;color:#1d2228;cursor:pointer}
#anim:focus-visible,#explode:focus-visible{outline:2px solid #2a5db0;outline-offset:2px}
#explode{position:fixed;right:12px;bottom:52px;font:inherit;font-weight:600;padding:8px 14px;border:1px solid #2a5db0;
  border-radius:6px;background:#2a5db0;color:#fff;cursor:pointer}
#tilt{position:fixed;top:12px;right:12px;width:300px;padding:14px 16px;background:#fff;display:none;
  border:1px solid #c9cfd8;border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.14)}
#tilt h2{font-size:16px;margin:0 0 8px}
#tilt ol{margin:8px 0 0;padding-left:20px}
#tilt li{margin-bottom:4px}
#tilt .row{display:flex;align-items:center;gap:10px}
#tilt input[type=range]{flex:1}
#tilt output{min-width:84px;font-variant-numeric:tabular-nums;font-weight:600}
#tilt button{font:inherit;padding:6px 12px;border:1px solid #9aa3b0;border-radius:6px;background:#f6f7f9;cursor:pointer}
#tilt button:focus-visible,#tilt input:focus-visible{outline:2px solid #2a5db0;outline-offset:2px}
#tilt .close{position:absolute;top:8px;right:8px;padding:2px 8px}
</style></head><body>
<div id="tip" role="status" aria-live="polite"></div>
<button id="explode" type="button" aria-pressed="false">Take apart</button>
<button id="anim" type="button" aria-pressed="true">Animations: on</button>
<div id="hint">Hover or tap a part for its name and size. Drag to rotate, scroll to zoom.__TILTHINT__</div>
<section id="tilt" aria-labelledby="tilt-h" hidden>
  <button class="close" type="button" aria-label="Close">×</button>
  <h2 id="tilt-h">Adjust the TV angle</h2>
  <div class="row">
    <label for="tilt-r" class="visually-hidden" style="position:absolute;left:-9999px">TV tilt</label>
    <input id="tilt-r" type="range" step="1" value="0">
    <output id="tilt-o" for="tilt-r">0°</output>
  </div>
  <div class="row" style="margin-top:8px"><button id="tilt-demo" type="button">Show me</button>
    <button id="tilt-zero" type="button">Straight</button></div>
  <ol>
    <li>On each TV arm, loosen the <b>lock screw</b> (the lower screw, in the curved slot) about one turn with the 6 mm Allen key. Leave the pivot screw above it alone.</li>
    <li>Hold the TV by its sides and tilt it. It pivots at its centre, so it stays balanced.</li>
    <li>Set both sides to the same angle, from 5° up to 12° down.</li>
    <li>Tighten both lock screws.</li>
  </ol>
</section>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const SPECS = __SPECS__;
const TILT = __TILT__;
const EXPLODE = __EXPLODE__;
const GLB = '__GLB__';

const renderer = new THREE.WebGLRenderer({antialias: true});
renderer.setPixelRatio(devicePixelRatio);
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xeef1f5);
// metal needs something to reflect, or it renders near-black
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8f99, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 2.5);
sun.position.set(2, 4, 3);
scene.add(sun);

const camera = new THREE.PerspectiveCamera(35, innerWidth / innerHeight, 0.01, 50);
const controls = new OrbitControls(camera, renderer.domElement);

// animation toggle: off = no camera glide and no tilt animation. Remembered; defaults to the system's reduce-motion setting.
const animBtn = document.getElementById('anim');
let animOn = localStorage.getItem('tvstand-anim') !== null
  ? localStorage.getItem('tvstand-anim') === 'on'
  : !matchMedia('(prefers-reduced-motion: reduce)').matches;
function applyAnim() {
  controls.enableDamping = animOn;
  animBtn.textContent = 'Animations: ' + (animOn ? 'on' : 'off');
  animBtn.setAttribute('aria-pressed', String(animOn));
}
animBtn.addEventListener('click', () => {
  animOn = !animOn;
  localStorage.setItem('tvstand-anim', animOn ? 'on' : 'off');
  if (!animOn && typeof stopDemo === 'function') stopDemo();
  applyAnim();
});
applyAnim();

const pickable = [];
const parts = [];
let ex = 0, exTarget = 0, exLast = performance.now(), exK = 0, floorObj = null;
let tiltGroup = null;
const tvParts = new Set();
const bytes = Uint8Array.from(atob(GLB), c => c.charCodeAt(0));
new GLTFLoader().parse(bytes.buffer, '', gltf => {
  const root = gltf.scene;
  scene.add(root);
  root.updateMatrixWorld(true);
  root.traverse(o => {
    if (!o.isMesh) return;
    const name = o.name || o.parent.name;
    if (name === 'floor') return;
    o.material = o.material.clone();   // own material, so only the hovered part lights up
    const size = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()).multiplyScalar(1000);
    const key = Object.keys(SPECS).filter(k => name.startsWith(k)).sort((a, b) => b.length - a.length)[0];  // most specific
    const [label, spec] = SPECS[key] || [name, ''];
    const side = name.endsWith('_l') ? ' (left)' : name.endsWith('_r') ? ' (right)' : '';
    const pos = name.includes('caster_front') ? ', front' : name.includes('caster_back') ? ', back' : '';
    o.userData.info = {label: label + pos + side, spec, size};
    pickable.push(o);
  });
  if (TILT) {
    // a group at the pivot axis, so rotating it tilts the TV and its arms together
    tiltGroup = new THREE.Group();
    tiltGroup.position.fromArray(TILT.pivot);
    scene.add(tiltGroup);
    tiltGroup.updateMatrixWorld(true);
    TILT.parts.forEach(n => { const o = root.getObjectByName(n); if (o) { tiltGroup.attach(o); tvParts.add(o); } });
  }
  // take-apart: remember each part's assembled position and where it goes when apart
  const all = new THREE.Box3().setFromObject(root), mid = all.getCenter(new THREE.Vector3());
  const addPart = o => {
    if (!o.isMesh || o.name === 'floor') return;
    let off;
    if (EXPLODE) {
      const m = EXPLODE[o.name];
      if (!m && o.name !== 'bolts') return;
      off = m ? new THREE.Vector3(m[0], m[2], -m[1]).multiplyScalar(0.001) : new THREE.Vector3();  // model mm -> viewer m
    } else {
      off = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).sub(mid).multiplyScalar(0.6);
      off.y = Math.max(off.y, 0) * 1.5;
    }
    parts.push({o, base: o.position.clone(), off});
  };
  root.traverse(addPart);
  if (tiltGroup) tiltGroup.traverse(addPart);   // the TV and its arms live in the tilt group
  floorObj = root.getObjectByName('floor');
  const box = new THREE.Box3().setFromObject(root);
  const c = box.getCenter(new THREE.Vector3());
  controls.target.copy(c);
  camera.position.set(c.x - 1.6, c.y + 0.9, c.z + 2.4);
  controls.update();
});

const tip = document.getElementById('tip');
const ray = new THREE.Raycaster();
const ptr = new THREE.Vector2();
let hovered = null;
const fmt = n => Math.round(n).toLocaleString();

function pick(e) {
  ptr.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ptr, camera);
  const hit = ray.intersectObjects(pickable, false)[0];
  const obj = hit ? hit.object : null;
  if (obj !== hovered) {
    if (hovered) hovered.material.emissive.setHex(0x000000);
    hovered = obj;
    if (obj) obj.material.emissive.setHex(0x2a5db0);
  }
  if (!obj) { tip.style.display = 'none'; return; }
  const {label, spec, size} = obj.userData.info;
  tip.innerHTML = `<b>${label}</b>${spec}<div class="size">Size: ${fmt(size.x)} W × ${fmt(size.z)} D × ${fmt(size.y)} H mm</div>`;
  tip.style.display = 'block';
  const x = Math.min(e.clientX + 16, innerWidth - tip.offsetWidth - 8);
  const y = Math.min(e.clientY + 16, innerHeight - tip.offsetHeight - 8);
  tip.style.left = x + 'px';
  tip.style.top = y + 'px';
}
renderer.domElement.addEventListener('pointermove', pick);
let down = null;
renderer.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; pick(e); });
renderer.domElement.addEventListener('pointerup', e => {
  // a click (not a drag) on the TV or its arms opens the angle panel
  if (!TILT || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
  if (hovered && (tvParts.has(hovered) || tvParts.has(hovered.parent))) openTilt();
});

const panel = document.getElementById('tilt');
const range = document.getElementById('tilt-r');
const outEl = document.getElementById('tilt-o');
let demo = null;
let stepTimers = [];
function stopDemo() { if (demo !== null) { demo = null; setTilt(0); } }
function setTilt(deg) {
  if (!tiltGroup) return;
  tiltGroup.rotation.x = deg * Math.PI / 180;
  range.value = Math.round(deg);
  const d = Math.round(deg);
  outEl.textContent = d > 0 ? d + '° down' : d < 0 ? -d + '° up' : '0° straight';
}
function openTilt() {
  panel.hidden = false; panel.style.display = 'block';
  range.focus();
}
if (TILT) {
  range.min = TILT.min; range.max = TILT.max;
  range.addEventListener('input', () => { demo = null; setTilt(+range.value); });
  document.getElementById('tilt-zero').addEventListener('click', () => { demo = null; setTilt(0); });
  document.getElementById('tilt-demo').addEventListener('click', () => {
    if (animOn) { demo = performance.now(); return; }
    // animations off: step through the positions without motion
    stepTimers.forEach(clearTimeout);
    stepTimers = [TILT.max, TILT.min, 0].map((d, i) => setTimeout(() => setTilt(d), i * 1500));
  });
  panel.querySelector('.close').addEventListener('click', () => { panel.hidden = true; panel.style.display = 'none'; });
  addEventListener('keydown', e => { if (e.key === 'Escape') panel.querySelector('.close').click(); });
}
function runDemo(now) {
  // 0 -> max down -> max up -> 0 over 6 s
  const t = (now - demo) / 6000;
  if (t >= 1) { demo = null; setTilt(0); return; }
  const k = [0, TILT.max, TILT.min, 0], seg = Math.min(2, Math.floor(t * 3)), f = t * 3 - seg;
  const ease = (1 - Math.cos(Math.PI * f)) / 2;
  setTilt(k[seg] + (k[seg + 1] - k[seg]) * ease);
}
renderer.domElement.addEventListener('pointerleave', () => {
  tip.style.display = 'none';
  if (hovered) { hovered.material.emissive.setHex(0x000000); hovered = null; }
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
const exBtn = document.getElementById('explode');
exBtn.addEventListener('click', () => {
  exTarget = exTarget ? 0 : 1;
  exBtn.textContent = exTarget ? 'Put together' : 'Take apart';
  exBtn.setAttribute('aria-pressed', String(!!exTarget));
});
function stepExplode(now) {
  const dt = Math.min(0.1, (now - exLast) / 1000); exLast = now;
  if (ex === exTarget) return;
  ex = animOn ? (exTarget > ex ? Math.min(exTarget, ex + dt / 0.9) : Math.max(exTarget, ex - dt / 0.9)) : exTarget;
  const k = (1 - Math.cos(Math.PI * ex)) / 2;   // ease in/out
  // pull the camera back as the parts spread, so they stay in view
  const r = (1 + 0.45 * k) / (1 + 0.45 * exK); exK = k;
  camera.position.sub(controls.target).multiplyScalar(r).add(controls.target);
  if (floorObj) floorObj.visible = ex < 0.05;   // floor hides while apart, so the casters stay visible
  for (const p of parts) {
    p.o.position.copy(p.base).addScaledVector(p.off, k);
    if (p.o.name === 'bolts') p.o.visible = ex < 0.05;   // screws hide while apart
  }
}
renderer.setAnimationLoop(() => { const now = performance.now(); stepExplode(now); if (demo !== null) runDemo(now); controls.update(); renderer.render(scene, camera); });
</script></body></html>
"""

out = here / f"tv_stand_{ver}_preview.html"
tilt = TILT.get(ver)
out.write_text(html.replace("__SPECS__", json.dumps(SPECS, ensure_ascii=False)).replace("__TILT__", json.dumps(tilt))
               .replace("__EXPLODE__", json.dumps(EXPLODE.get(ver)))
               .replace("__TILTHINT__", " Click the TV to adjust its angle." if tilt else "")
               .replace("__GLB__", glb).replace("__VER__", ver))
print("wrote", out)
