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
    "power_strip_bracket": ("Power-strip bracket", "Stock 304 stainless equal angle, 40 × 40 × 2 mm, polished to match the frame, cut to 590 mm, with one neat row of Ø8.5 mm holes every 20 mm down each leg and its two free corners rounded. Its back leg lies on the back of the post's tube pair and the two bar through-bolts pass through its holes and clamp it, with an M8 flange nut behind. Its inner leg faces in; devices screw or velcro to its holes, every 20 mm. Right post: carries the 6-outlet power strip."),
    "modem_bracket": ("Modem and Wi-Fi bracket", "Stock 304 stainless equal angle, 40 × 40 × 2 mm, polished to match the frame, cut to 590 mm, with one neat row of Ø8.5 mm holes every 20 mm down each leg and its two free corners rounded. Its back leg lies on the back of the post's tube pair and the two bar through-bolts pass through its holes and clamp it, with an M8 flange nut behind. Its inner leg faces in; devices screw or velcro to its holes, every 20 mm. Left post: carries the modem, with the Wi-Fi router above it."),
    "pc_bracket": ("PC shelf", "2 mm folded stainless tray, 734 × 200 × 17 mm (as wide as the console tray), vented, spanning post to post behind the lower rail and hidden behind the TV. No screws of its own: an ear at each end, behind the post, has an open slot that hooks over the lower-rail through-bolt (the 3rd screw up the post). Loosen that bolt, hook the shelf on, tighten. A grommet hole lets the strip's cord through."),
    "itx_pc": ("Small ITX PC (mock)", "Not supplied. Shown 330 × 180 × 230 mm (about 13 litres), on the PC shelf behind the TV."),
    "crossbar": ("Crossbar", "40 × 6 mm 304 stainless flat bar on edge (the same stock as the hangers), 1000 mm. It lies flat against the front tubes of both posts; one M8 × 110 through-bolt per end goes through the bar, both frame tubes and the stainless angle. The hangers hook over it."),
    "lower_rail": ("Lower rail", "40 × 6 mm 304 stainless flat bar on edge, 869 mm, the same as the crossbar. It lies flat against the front tubes; one M8 × 110 through-bolt per end (bar, both frame tubes, stainless angle, PC shelf ear). Each hanger's tab tucks under it, and an M8 × 16 lock screw goes through the hanger into it from the front."),
    "front_frame": ("Front frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The front half of the post, bending down to the front caster. Three pairs of bolt holes, 40 mm apart, set the TV height: move the crossbar and lower rail bolts to another pair and the TV, hangers and PC shelf drop with them (TV centre 115, 111 or 107 cm)."),
    "back_frame": ("Back frame", "One bent tube, Ø42.4 × 2 mm 304 stainless, polished. The back half of the post, bending down to the back caster. Joined to the front frame by three screws: the frame joint just above the bend and the two bar through-bolts."),
    "tray": ("Console tray (walnut)", "Solid walnut board, 723 × 380 × 20 mm (stock 20 mm board, rounded corners, oiled). It 'floats' between the posts on the two tray rails, held to them by four pipe-saddle clips screwed into its underside."),
    "tray_rails": ("Tray rail", "Round 304 stainless tube, Ø25.4 × 1.5 mm (the frame's look), 730 mm. Two of them run straight between the posts under the walnut shelf, and each end drops into an open cradle on the collar."),
    "cable_channel": ("Cable channel", "Stock steel U-channel (cable trunking), 1.5 mm, 640 mm long, 80 mm wide. It is screwed under the back edge of the walnut shelf by its front flange (4 short wood screws), and its back wall comes up flush with the shelf top. The PS5's power and HDMI cables drop over the back of the shelf into it, out of sight, and leave from the open right end up the post."),
    "tray_clips": ("Pipe-saddle clip", "Stock Ø25 mm stainless pipe-saddle clip, two small wood screws each into the walnut's underside. Four of them hold the shelf to the rails so it can't tip or slide."),
    "tray_holder": ("Tray holder (collar)", "Rounded stainless collar that follows the post's two round tubes just above the leg bend, the same shape as the frame. It hides the bottom frame-joint screw and is open at the back: slide it on from behind and its lips snap round the back tube. Two open cradles on its inner side take the tray rails. No screws into the frame."),
    "hanger": ("Hanger", "Formed 40 × 6 mm stainless flat bar: hooks over the crossbar, and a lock tab screws up into the lower rail. The TV bolts straight to it through the VESA 300 slots, on 12 mm spacers. Fixed angle (no tilt)."),
    "tv": ('55" TV (mock)', "VESA 300 × 300, about 15 kg, 25 mm thick. Bolted to the two hangers with its own VESA screws; fixed angle."),
    "cable_straps": ("Velcro cable strap", "Stock 12 mm hook-and-loop strap (reusable). Four of them hold the cables flat against the power-strip bracket plate, each in its own lane up to its outlet."),
    "tv_cable": ("TV power cable (mock)", "From the TV's back to the right post, then up the bracket plate to its outlet on the strip. Comes off with the TV."),
    "console_cable": ("PS5 cables (mock)", "Power and HDMI, side by side along the tray floor, then up the inner side of the right post (held by the post's cable ties): power up the bracket plate to the strip, HDMI forward to the TV. Comes off with the PS5."),
    "itx_pc_cable": ("PC cables (mock)", "Power across to the right post's bracket plate and up to the strip; HDMI over the PC and forward to the TV. Comes off with the PC."),
    "modem_cable": ("Modem power cable (mock)", "Up beside the router, along the underside of the crossbar, then down the bracket plate to the strip. Comes off with the modem."),
    "router_cable": ("Wi-Fi router power cable (mock)", "Along the underside of the crossbar, then down the bracket plate to the strip. Comes off with the router."),
    "bolts": ("M8 socket cap screws", "8 in total, each clamping two or more parts: 2 × M8 × 90 frame joints (one per post, just above the bend), 4 × M8 × 110 bar through-bolts (flat bar + both frames + stainless angle, M8 flange nut behind), 2 × M8 × 16 hanger lock screws. One 6 mm Allen key and a 13 mm spanner."),
    "cable_ties": ("Cable tie", "Stock nylon cable tie (about 4.8 × 300 mm), 2 round the right post's tube pair, holding the power cord to the frame. Use more along the crossbar for the modem and router cables."),
    "cable_clips": ("Snap-on cable clip", "Stock snap-on tube cable clip for Ø42 mm tube (nylon), 3 along the right back leg. Holds the power strip's cord against the frame."),
    "power_cord": ("Power strip cord (mock)", "The strip's own cord: out of its bottom end to the back of the right back tube, down the post in two cable ties, round the bend and along the top of the right back leg in three snap-on clips, off the leg behind the caster and along the floor to the wall plug."),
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
         "router": (0, -420, 300), "pc_bracket": (0, 300, 560), "itx_pc": (0, 520, 300)}
_ex19 = {k: v for k, v in _ex17.items() if not k.startswith(("sleeve", "pull_pin"))}
_ex20 = {**{k: v for k, v in _ex19.items() if not k.startswith("cable_spine")},
         "power_strip_bracket": (240, 0, 0), "modem_bracket": (-240, 0, 0), "power_strip": (420, 0, 0), "modem": (-420, 0, 0),
         "cable_channel_r": (0, 220, 0), "cable_channel_l": (0, 220, 0), "cable_channel_tray": (0, 300, 0), "leg_conduit_r": (160, 160, 0)}
_ex21 = {**{k: v for k, v in _ex20.items() if k != "cable_channel_tray"},
         "power_strip_bracket": (0, 260, 0), "modem_bracket": (0, 260, 0), "power_strip": (-200, 260, 0), "modem": (200, 260, 0),
         "router": (200, 260, 300), "cable_channel_top": (0, 200, 300), "power_cord": (0, 380, 0)}
_ex22 = {**{k: v for k, v in _ex21.items() if not k.startswith(("leg_conduit", "cable_channel", "tv_arm"))},
         "cable_clips": (160, 160, 0), "cable_ties": (160, 160, 0), "tray": (0, 250, 420), "tray_clips": (0, 250, 300), "cable_channel": (0, 420, 300), "tray_rails": (0, 250, 180), "tray_holder": (0, 420, 0),
         "cable_straps": (200, 0, 700),
         **{k + "_cable": _ex21[k] for k in ("tv", "console", "itx_pc", "modem", "router")}}
EXPLODE = {"v22": _ex22, "v21": _ex21, "v20": _ex20, "v19": _ex19, "v18": _ex17, "v17": _ex17, "v16": _ex16, "v15": _ex14, "v14": _ex14, "v13": _ex11, "v12": _ex11, "v11": _ex11, "v10": _ex, "v9": _ex9}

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
    put("pc_bracket", P2 * 30 / flat(60, 2), "the ear at the bolt", "2 mm ear bending, half the PC each, 30 mm below the bolt it hooks on.")
    tray_Z = 2 * (2 * 40**2 / 6)
    put("tray_holder", (ps5 + 2.5) * g / 4 * 14 / flat(28, 6), "a rail cradle", "Cradle on the collar, a quarter of the shelf + PS5 each, 14 mm out from the collar.")
    put("tray_rails", (ps5 + 2.5) * g * 1.6 * 730 / 4 / tube(25.4, 1.5), "mid-span", "Ø25.4 x 1.5 tube, 730 mm span; the front rail takes most of the load (PS5 sits forward of it).")
    put("tray", (ps5 + 2.5) * g * 150 / (380 * 20 * 20 / 6), "at the front rail", "Walnut board 20 mm, the PS5 overhanging the front rail by about 150 mm. Against 10 MPa (a safe working stress for walnut, well below its ~100 MPa strength).", lim=10.0)
    put("power_strip_bracket", gear / 2 * g * 40 / flat(40, 2), "the angle's corner", "Light: the strip (1 kg) 40 mm off a 40 x 2 mm stainless angle leg.")
    put("modem_bracket", gear / 2 * g * 45 / flat(40, 2), "the angle's corner", "Light: modem and router (1.5 kg) 45 mm off a 40 x 2 mm stainless angle leg.")
    for k in ("cable_ties", "cable_clips"):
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
STRESS = {"v22": _stress_v22()}
def _heights(base, sets):
    """One entry per TV height setting: the bar bolts and hanger lock screws move with the bars."""
    out = []
    for k, (label, dz) in enumerate(sets):
        sc = [{**x, "pos": [x["pos"][0], x["pos"][1], x["pos"][2] + dz]} if x["name"].startswith(("Crossbar", "Lower rail", "Hanger")) else x for x in base]
        out.append({"label": label, "file": base_file if k == 0 else f"{base_file}_h{k}", "screws": sc})
    return out
base_file = "v22"
TOOLS = {"v22": "1 Allen key + 13 mm spanner"}
QTY = {"v22": {"cable_clips": 3, "cable_ties": 2, "cable_straps": 4}}   # pieces per model part
def _v22_screws():
    out = []
    for sc in _v21_screws():
        n = sc["name"]
        if n.startswith(("Tilt pivot", "Tilt lock", "Top frame joint")):
            continue                                   # no tilt screws; no top frame joint (the bar bolts join the tubes)                                   # fixed TV: no tilt screws
        if n.startswith("Bottom frame joint"):
            sd = n[n.index("(") + 1]
            sc = {**sc, "pos": [sc["pos"][0], sc["pos"][1] + 2.2, sc["pos"][2]], "into": "A rivet nut in the back tube's back wall",
                  "clamps": [f"front_frame_{sd}", f"back_frame_{sd}"],
                  "job": "Joins the front and back frames just above the bend. Hidden behind the tray collar's front wall once the tray is on."}
        if n.startswith("Lower rail through-bolt"):
            sc = {**sc, "clamps": sc["clamps"] + ["pc_bracket"], "into": "An M8 serrated flange nut behind the PC shelf's ear",
                  "job": sc["job"] + " It also holds the PC shelf: the shelf's ear hooks over it from above, behind the stainless angle."}
        if n.startswith("Hanger lock tab"):
            sc = {**sc, "pos": [sc["pos"][0], -9.0, 950.0], "axis": [0, -1, 0], "into": "A clinch nut in the flat lower rail",
                  "job": "Goes through the hanger into the flat lower rail from the front: stops the hanger swinging out or lifting off the crossbar."}
        if n.startswith(("Crossbar through-bolt", "Lower rail through-bolt")):
            sc = {**sc, "pos": [sc["pos"][0], -2.5, sc["pos"][2]], "size": "M8 × 110"}   # flat bar right on the posts
        out.append(sc)
    return out
import json as _json; print(_json.dumps({k: (v["util"], v["value"], v["unit"]) for k, v in STRESS["v22"].items() if k != "_screws"}), {k: v["util"] for k, v in STRESS["v22"]["_screws"].items()}) if "--stress" in sys.argv else None
SCREWS = {"v15": _v15_screws(), "v16": _v16_screws(), "v17": _v17_screws(), "v18": _v17_screws(400), "v19": _v19_screws(), "v20": _v20_screws(), "v21": _v21_screws(), "v22": _v22_screws()}
HEIGHTS = {"v22": _heights(SCREWS["v22"], [("TV centre 115 cm", 0), ("TV centre 111 cm", -40), ("TV centre 107 cm", -80)])}

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ver = args[0] if args else "v22"
SPECS = {**COMMON, **{"v5": V5, "v6": V6, "v7": V7, "v8": V8, "v9": V9, "v10": V10, "v11": V11, "v12": V12, "v13": V13, "v14": V14, "v15": V15, "v16": V16, "v17": V17, "v18": V18, "v19": V19, "v20": V20, "v21": V21, "v22": V22}[ver]}
if ver in TILT:
    SPECS["tv"] = ('55" TV (mock)', "VESA 300 × 300, about 15 kg. Click it to adjust the angle.")
if "--data" in sys.argv:
    d = here / "viewer" / "public" / "models"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{ver}.glb").write_bytes((here / f"tv_stand_{ver}_preview.glb").read_bytes())
    for h in (HEIGHTS.get(ver) or [])[1:]:                    # extra height settings, exported as tv_stand_<ver>_<h>.glb
        (d / f"{h['file']}.glb").write_bytes((here / f"tv_stand_{h['file']}.glb").read_bytes())
    (d / f"{ver}.json").write_text(json.dumps({"specs": SPECS, "tilt": TILT.get(ver), "explode": EXPLODE.get(ver), "screws": SCREWS.get(ver), "stress": STRESS.get(ver), "qty": QTY.get(ver), "tools": TOOLS.get(ver), "heights": HEIGHTS.get(ver)}, ensure_ascii=False))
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
