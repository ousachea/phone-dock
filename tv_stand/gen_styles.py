"""Writes tv_stand_v23.forma (A-frame with a walnut cabinet), tv_stand_v24.forma (A-frame with a pegboard)
tv_stand_v25.forma (wall stand with slot-in add-ons) and tv_stand_d1.forma (the desk room).

The A-frames are black powder-coated round-tube frames on casters, built from common parts: Ø32 / Ø28 steel tube,
walnut board, a store-bought universal flat TV wall-mount kit, M6 bolts. The tube bends are rounded here
(fillet) because the forma language has no bend primitive.
Run: python3 gen_styles.py
"""
import json, math
import re
from pathlib import Path

here = Path(__file__).parent


def fillet(pts, r, n=8):
    """Round each inner corner of a 2D polyline (y, z) with radius r."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u = [a[0] - b[0], a[1] - b[1]]; lu = math.hypot(*u); u = [u[0] / lu, u[1] / lu]
        v = [c[0] - b[0], c[1] - b[1]]; lv = math.hypot(*v); v = [v[0] / lv, v[1] / lv]
        ang = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))
        t = r / math.tan(ang / 2)                       # distance from the corner to the tangent points
        p0 = (b[0] + u[0] * t, b[1] + u[1] * t); p1 = (b[0] + v[0] * t, b[1] + v[1] * t)
        bis = [u[0] + v[0], u[1] + v[1]]; lb = math.hypot(*bis); bis = [bis[0] / lb, bis[1] / lb]
        cen = (b[0] + bis[0] * r / math.sin(ang / 2), b[1] + bis[1] * r / math.sin(ang / 2))
        a0 = math.atan2(p0[1] - cen[1], p0[0] - cen[0]); a1 = math.atan2(p1[1] - cen[1], p1[0] - cen[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(cen[0] + r * math.cos(a0 + da * i / n), cen[1] + r * math.sin(a0 + da * i / n)) for i in range(n + 1)]
    out.append(pts[-1])
    # sweep segments must be at least 2 mm
    clean = [out[0]]
    for p in out[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) >= 2.5:
            clean.append(p)
    return clean


def path3(x, pts):
    return "[" + ", ".join(f"({x}, {y:.2f}, {z:.2f})" for y, z in pts) + "]"


COMMON = '''units("mm")
def paint(m) = m | mat("frame_paint", color=(0.09, 0.09, 0.10), metallic=0.35, roughness=0.55)
def black(m) = m | mat("black_steel", color=(0.08, 0.08, 0.09), metallic=0.3, roughness=0.6)
def walnut(m) = m | mat("walnut", color=(0.25, 0.15, 0.09), roughness=0.5)
def ring(r) = [(r * cos(2 * pi * i / 32), r * sin(2 * pi * i / 32)) for i in range(32)]
# a 2-inch swivel caster with a brake: top plate at height zt
def caster1(x, y, zt) = cyl(22, 4, segs=32, at=(x, y, zt - 2))
  | add(cyl(15, 8, segs=32, at=(x, y, zt - 8)))
  | add(box(34, 30, (zt - 12) / 2 + 4, at=(x, y + 8, zt - 12 - ((zt - 12) / 2 + 4) / 2 + 2)) | cut(box(24, 40, zt, at=(x, y + 8, (zt - 12) / 2 - 6))))
  | add(cyl((zt - 12) / 2 - 1, 20, axis="x", segs=40, at=(x, y + 8, (zt - 12) / 2 - 1)))
# a store-bought universal flat TV wall-mount kit: wall plate (zt: top lip, zb: bottom edge, web front at y0)
# and two arms on the TV's VESA 300 holes (TV centre zc), on spacers down to the TV back at ytv
def plate(y0, zt, zb, w) = box(w, 2, zt - zb, at=(0, y0 + 1, (zt + zb) / 2))
  | add(box(w, 12.5, 2, at=(0, y0 - 5.75, zt - 1)))
  | add(box(w, 2, 6, at=(0, y0 - 11, zt + 2)))
  | add(box(w, 12.5, 2, at=(0, y0 - 5.75, zb + 1)))
def arm(x, y0, zt, zb) = box(25, 8, zt + 6 - zb, at=(x, y0 - 18, (zt + 6 + zb) / 2))
  | add(box(25, 16, 4, at=(x, y0 - 14, zt + 8)))
  | add(box(25, 3, 10, at=(x, y0 - 7.5, zt + 5)))
def arms(y0, zt, zb, zc, ytv) = arm(-150, y0, zt, zb) | add(arm(150, y0, zt, zb))
  | add(cyl(7, y0 - 22 - ytv, axis="y", segs=20, at=[(-150, (y0 - 22 + ytv) / 2, zc + 150), (150, (y0 - 22 + ytv) / 2, zc + 150), (-150, (y0 - 22 + ytv) / 2, zc - 150), (150, (y0 - 22 + ytv) / 2, zc - 150)]))
'''


def v23():
    """A-frame with a walnut cabinet: W 102 x D 53.5 x H 117.5 cm (frame), TV centre 108 cm."""
    X, R, top, split = 470, 16, 1175, 700
    front = fillet([(0, top), (0, split), (-215, 330), (-215, 95)], 110)
    # back leg: its top runs straight up behind the post (bolted to it), then follows the old leg line
    yb = 2 * R + 0.3
    zk = split - 370 * yb / 215
    back = fillet([(yb, split + 100), (yb, zk), (215, 330), (215, 95)], 110)
    zc, ytv = 1080, -42.5
    s = COMMON + f'''
# ---- v23: A-frame TV stand with a walnut cabinet ----
# Each side is two bent Ø32 x 2 mm steel tubes: a front frame (post + front leg) and a back leg whose straight top
# sits behind the post and bolts to it (2 x M6), making an inverted Y, standing on a walnut foot bar with two casters. Between the sides: a
# lower tube, a walnut back panel that carries a store-bought TV wall-mount kit, and an open walnut cabinet
# with a glass-fronted lower shelf and a power strip set into its top.
'''
    for side, x in (("l", -X), ("r", X)):
        s += f'''front_frame_{side} = paint(sweep(ring({R}), {path3(x, front)}))
back_leg_{side} = paint(sweep(ring({R}), {path3(x, back)}))
foot_{side} = walnut(box(60, 540, 40, at=({x}, 0, 75)) | bevel(vertical, 8, segs=3))
'''
    s += f'''caster = caster1(-{X}, -245, 55) | add(caster1({X}, -245, 55)) | add(caster1(-{X}, 245, 55)) | add(caster1({X}, 245, 55))
  | mat("caster", color=(0.12, 0.12, 0.13), roughness=0.6)
lower_bar = paint(cyl(12, {2 * (X - R)}, axis="x", segs=32, at=(0, 215, 150)))
back_panel = walnut(box({2 * X}, 18, 440, at=(0, {R + 9}, 1040)))
tv_plate = black(plate({R - 2}, 1250, 880, 600))
tv_arms = black(arms({R - 2}, 1250, 890, {zc}, {ytv + 12.5}))
_cab = box({2 * (X - R)}, 400, 260, at=(0, 0, 430)) | bevel(vertical, 4, segs=2)
cabinet = walnut(_cab | cut(box({2 * (X - R) - 36}, 400, 224, at=(0, -19, 430)))
  | add(box({2 * (X - R) - 36}, 382, 18, at=(0, -9, 430)))
  | cut(box(304, 54, 40, at=(150, 160, 550))))
cabinet_glass = box({2 * (X - R) - 36}, 5, 103, at=(0, -190, 369.5)) | mat("glass", color=(0.55, 0.62, 0.66), alpha=0.35, roughness=0.05)
power_strip = box(300, 50, 22, at=(150, 160, 549)) | add(box(40, 30, 2, at=[(70, 160, 561), (150, 160, 561), (230, 160, 561)]))
  | mat("power_strip", color=(0.1, 0.1, 0.11), roughness=0.5)
console = box(390, 260, 104, at=(-180, -40, 612)) | bevel(vertical, 12, segs=4) | mat("console", color=(0.92, 0.92, 0.93), roughness=0.4)
tv = box(1232, 25, 714, at=(0, {ytv}, {zc})) | mat("tv", color=(0.06, 0.06, 0.07), metallic=0.2, roughness=0.3)
'''
    return s


def v24():
    """A-frame with a pegboard: W 72.5 x D 50.5 x H 136.5 cm (frame), TV centre 115 cm."""
    X, R, top, apex = 330, 14, 1365, 600
    front = fillet([(-225, 90), (0, apex), (0, top)], 90)
    # back leg: same line as before, but its top runs straight up behind the post (bolted to it)
    yb = 2 * R + 0.3
    zk = 90 + (apex - 90) * (225 - yb) / 225
    back = fillet([(225, 90), (yb, zk), (yb, apex + 120)], 90)
    zc, ytv = 1150, -66
    tie = 225 - 225 * (230 - 90) / (apex - 90)            # leg y at the tie height
    s = COMMON + f'''
# ---- v24: A-frame TV stand with a pegboard ----
# Each side is two bent Ø28 x 2 mm steel tubes: a front frame (front leg + post, with a tie welded across near the
# bottom) and a back leg whose straight top sits behind the post and bolts to it (2 x M6), making an A. Between the sides: two flat mounting rails for a store-bought
# TV wall-mount kit, a black pegboard under the TV, a round bar at the apex with a fabric storage bag hanging
# from it, and a walnut shelf resting on the ties. Four casters.
'''
    for side, x in (("l", -X), ("r", X)):
        s += f'''back_leg_{side} = paint(sweep(ring({R}), {path3(x, back)})
  | add(cyl(18, 12, segs=32, at=({x}, 225, 81))))
front_frame_{side} = paint(sweep(ring({R}), {path3(x, front)})
  | add(cyl(10, {tie + 3 + tie - 5:.2f}, axis="y", segs=24, at=({x}, {(-tie - 3 + tie - 5) / 2:.2f}, 230))
    | cut(sweep(ring({R + 0.3}), {path3(x, back)})))
  | add(cyl(18, 12, segs=32, at=({x}, -225, 81))))
'''
    s += f'''caster = caster1(-{X}, -225, 75) | add(caster1({X}, -225, 75)) | add(caster1(-{X}, 225, 75)) | add(caster1({X}, 225, 75))
  | mat("caster", color=(0.12, 0.12, 0.13), roughness=0.6)
mount_rails = black(box({2 * (X + R)}, 15, 40, at=[(0, {-R - 7.5}, 1340), (0, {-R - 7.5}, 960)]))
tv_arms = black(box(25, 8, 436, at=[(-150, {-R - 15 - 4.3}, 1148.3), (150, {-R - 15 - 4.3}, 1148.3)])
  | add(box(25, 23, 4, at=[(-150, {-R - 15 - 8 + 11.5}, 1362.3), (150, {-R - 15 - 8 + 11.5}, 1362.3)]))
  | add(box(25, 4, 20, at=[(-150, {-R + 2.3}, 1350.3), (150, {-R + 2.3}, 1350.3)]))
  | add(cyl(7, {-R - 23 - ytv - 12.5:.1f}, axis="y", segs=20, at=[(-150, {(-R - 23 + ytv + 12.5) / 2:.2f}, {zc + 150}), (150, {(-R - 23 + ytv + 12.5) / 2:.2f}, {zc + 150}), (-150, {(-R - 23 + ytv + 12.5) / 2:.2f}, {zc - 150}), (150, {(-R - 23 + ytv + 12.5) / 2:.2f}, {zc - 150})])))
pegboard = black(box({2 * (X - R)}, 2, 300, at=(0, 0, 800))
  | cut(cyl(3, 10, axis="y", segs=12, at=[(-300 + 25 * i, 0, 670) for i in range(25)]) | pattern_linear(11, step=(0, 0, 25)))
  | add(box(2, 16, 80, at=[(-{X - R - 1}, -8, 680), ({X - R - 1}, -8, 680), (-{X - R - 1}, -8, 880), ({X - R - 1}, -8, 880)]))
  | add(box(31, 2, 80, at=[(-{X - R + 13.5}, -{R + 1}, 680), ({X - R + 13.5}, -{R + 1}, 680), (-{X - R + 13.5}, -{R + 1}, 880), ({X - R + 13.5}, -{R + 1}, 880)])))   # folded side tabs, screwed to the posts' fronts
hang_bar = paint(cyl(12, {2 * (X - R)}, axis="x", segs=32, at=(0, {-225 + 225 * (560 - 90) / (apex - 90):.2f}, 560)))
storage_bag = box(520, 110, 220, at=(0, {-225 + 225 * (560 - 90) / (apex - 90):.2f}, 438)) | bevel(vertical, 15, segs=3)
  | mat("fabric", color=(0.16, 0.16, 0.17), roughness=0.95)
shelf = walnut(box(680, 260, 18, at=(0, 0, 249)) | bevel(vertical, 6, segs=2))
tv = box(1232, 25, 714, at=(0, {ytv}, {zc})) | mat("tv", color=(0.06, 0.06, 0.07), metallic=0.2, roughness=0.3)
'''
    return s


def wire(pts, r=18, n=5):
    """A cable path: 3D corner points with each corner rounded (cut back by r)."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        toward = lambda q: [bi + (qi - bi) * min(0.45, r / math.dist(b, q)) for bi, qi in zip(b, q)]
        p, q = toward(a), toward(c)
        out += [[(1 - t) ** 2 * pi + 2 * t * (1 - t) * bi + t * t * qi for pi, bi, qi in zip(p, b, q)] for t in (i / n for i in range(n + 1))]
    out.append(pts[-1])
    return "[" + ", ".join("({:.2f}, {:.2f}, {:.2f})".format(*p) for p in out) + "]"


def v25():
    """Wall stand with add-ons: W 98 x D 55 x H 131.5 cm (frame), 90 cm clear between the legs, TV centre 110 cm, TV back 18 cm from the wall."""
    X, heel, toe = 470, 120, -430                          # posts at y = 0; heel and back wheels reach 12.5 cm behind
    gear = [(-320, 600), (-220, 600), (230, 590), (310, 590), (-95, 760), (245, 760)]   # screws in the back of the panel: modem, router, power strip
    pts = lambda y: "[" + ", ".join(f"({x}, {y}, {z})" for x, z in gear) + "]"
    zt, H, top, zc = 55, 40, 1315, 1100                    # caster height, tube size, post top, TV centre
    ytv, W = -68.5, 2 * X + H                              # TV middle, outside width
    base = zt + H + 18                                     # top of the base shelf
    # charging leads: (slot x, slot z, lane behind the panel, lane in the gap behind the shelf, then the way to the device's port)
    runs = [(22, 310, 56, 15, [(-400, 340), (-400, 360)], [(-400, -180, 360), (-400, -180, 379)]),
            (30, 310, 50, 9, [(-301, 340), (-301, 394)], [(-301, -64, 394)]),
            (22, 296, 56, -3, [(-275, 340), (-275, 396)], [(-275, -58, 396)]),
            (30, 296, 50, -9, [(-249, 340), (-249, 396)], [(-249, -62, 396)]),
            (38, 310, 44, 3, [(92, 340), (92, 362)], [(92, -119, 362), (92, -119, 450), (78, -119, 450)]),
            (38, 296, 44, -15, [(120, 340), (120, 357)], [(120, -60, 357), (134, -60, 357)])]
    plugs = "box(9, 9, 12, at=(-400, -180, 373)) | add(box(5, 16, 9, at=[(-301, -55, 394), (-275, -50, 396), (-249, -53, 396)])) | add(box(16, 5, 9, at=(86, -119, 450))) | add(box(14, 9, 5, at=(127, -60, 357)))"
    charge = plugs + "".join(f" | add(tube({wire([(82, back, z), (x, back, z), (x, gap, z), (x, gap, 340), *[(a, gap, b) for a, b in up], *end], 7, 3)}, r=1.8))"
                             for x, z, back, gap, up, end in runs)
    s = COMMON + f"""
# ---- v25: wall stand with add-ons ----
# Two welded side frames: a slotted 40 x 40 x 2 mm shop-fitting upright on a 40 x 40 foot. The post stands near the
# back of the foot, so the TV sits close to the wall and the feet run forward under it. Two rails for a store-bought TV mount,
# a walnut back panel and a walnut base shelf join the two sides. Everything named acc_ is an optional add-on:
# shelves and hooks drop into the post slots, network gear hides behind the panel.
def side(x) = box({H}, {heel - toe}, {H}, at=(x, {(heel + toe) / 2}, {zt + H / 2})) | bevel(vertical, 6, segs=3)
  | add(box({H}, {H}, {top - zt - H + 1}, at=(x, 0, {(top + zt + H - 1) / 2})) | bevel(vertical, 4, segs=3))
  | cut(box(5, 6, 25, at=[(x, -20, 150 + 50 * i) for i in range(15)]))
side_frame_l = paint(side(-{X}))
side_frame_r = paint(side({X}))
caster = caster1(-{X}, -400, {zt}) | add(caster1({X}, -400, {zt})) | add(caster1(-{X}, 95, {zt})) | add(caster1({X}, 95, {zt}))
  | mat("caster", color=(0.12, 0.12, 0.13), roughness=0.6)
mount_rails = black(box({W}, 15, 40, at=[(0, -27.5, {zc + 190}), (0, -27.5, {zc - 190})]))
tv_arms = black(box(25, 8, 436, at=[(-150, -39.3, {zc - 1.7}), (150, -39.3, {zc - 1.7})])
  | add(box(25, 23, 4, at=[(-150, -31.5, {zc + 212.3}), (150, -31.5, {zc + 212.3})]))
  | add(box(25, 4, 20, at=[(-150, -17.7, {zc + 200.3}), (150, -17.7, {zc + 200.3})]))
  | add(cyl(7, 13, axis="y", segs=20, at=[(-150, -49.5, {zc + 150}), (150, -49.5, {zc + 150}), (-150, -49.5, {zc - 150}), (150, -49.5, {zc - 150})])))
# the panel rests on both feet and its middle drops between them to the bottom of the frame; the bottom cable notch is lower than the base shelf, the top one is behind the TV
back_panel = walnut(box({W}, 18, {890 - zt}, at=(0, 29, {(890 + zt) / 2})) | bevel(outer_rim, 2) | cut(box(82, 40, 80, at=[(-{W / 2}, 29, {zt}), ({W / 2}, 29, {zt})])) | cut(box(100, 40, 35, at=[(0, 29, 602.5), (0, 29, 302.5)])) | cut(box(100, 40, 70, at=[(0, 29, {zt}), (0, 29, 890)]))
  | cut(cyl(1.5, 14, axis="y", segs=12, at={pts(33)})))   # pilot holes, 12 mm deep: they don't show at the front
shelf = walnut(box({W}, 370, 18, at=(0, -215, {base - 9})) | bevel(vertical, 14, segs=4))
# the devices, to see how real gear looks: a PS5-size console lying flat and a small ITX PC, side by side
def slab(z) = box(390, 260, 20, at=(-235, -215, z)) | bevel(vertical, 45, segs=8) | bevel(top_rim, 5) | bevel(bottom_rim, 5)
console = slab({base + 10}) | add(slab({base + 94})) | add(box(300, 200, 66, at=(-235, -205, {base + 52}))) | mat("console", color=(0.92, 0.92, 0.93), roughness=0.4)
console_core = box(374, 242, 63.6, at=(-235, -215, {base + 52})) | bevel(vertical, 40, segs=8) | cut(box(130, 4, 3, at=(-300, -336, {base + 44}))) | mat("gloss_black", color=(0.05, 0.05, 0.06), roughness=0.18)
console_glow = box(270, 1.5, 3, at=[(-235, -336.5, {base + 81}), (-235, -336.5, {base + 23})]) | mat("glow_blue", color=(0.35, 0.65, 1.0), emissive=(0.25, 0.55, 1.0))
acc_pc = box(330, 230, 172, at=(225, -215, {base + 94})) | bevel(vertical, 8, segs=3) | cut(cyl(68, 24, axis="y", segs=48, at=[(148, -330, {base + 94}), (302, -330, {base + 94})]))
  | add(cyl(12, 8, segs=20, at=[(85, -120, {base + 4}), (365, -120, {base + 4}), (85, -310, {base + 4}), (365, -310, {base + 4})]))
  | mat("itx_pc", color=(0.12, 0.12, 0.13), metallic=0.4, roughness=0.4)
def blade(x, a) = box(16, 3, 44, at=(0, 0, 34)) | rot(0, 0, 24) | rot(0, a, 0) | move(x, -322, {base + 94})
def fan(x) = cyl(17, 8, axis="y", segs=32, at=(x, -322, {base + 94})) | add(blade(x, 0)) | add(blade(x, 51)) | add(blade(x, 103)) | add(blade(x, 154)) | add(blade(x, 206)) | add(blade(x, 257)) | add(blade(x, 309))
acc_pc_fans = fan(148) | add(fan(302)) | mat("fan", color=(0.32, 0.33, 0.36), roughness=0.5)
acc_pc_rgb = cyl(67, 5, axis="y", segs=48, at=[(148, -327, {base + 94}), (302, -327, {base + 94})]) | cut(cyl(60, 9, axis="y", segs=48, at=[(148, -327, {base + 94}), (302, -327, {base + 94})])) | mat("led", color=(1.0, 0.93, 0.80), roughness=0.4)
tv = box(1232, 25, 714, at=(0, {ytv}, {zc})) | mat("tv", color=(0.06, 0.06, 0.07), metallic=0.2, roughness=0.3)

# add-on: slot-in shelves. A bracket is a 4 mm steel gusset, deep at the post and thin at the tip
def bracket(x, d, z) = extrude2d([(-20, z - 50), (-20, z), ({{-20}} - d, z), (-20 - d, z - 10)], -2, 2) | rot(90, 0, 90) | move(x, 0, 0)
""".replace("{-20}", "-20")
    for name, z, d, w in (("lower", 350, 250, W), ("upper", 600, 180, 1000)):   # lower: deep enough for a 15" laptop; upper: as wide as a 1 m soundbar
        s += f"""acc_bracket_{name} = black(bracket(-{X}, {d - 15}, {z - 18}) | add(bracket({X}, {d - 15}, {z - 18})))
acc_shelf_{name} = walnut(box({w}, {d}, 18, at=(0, {-21 - d / 2}, {z - 9})) | bevel(vertical, 12, segs=4))
"""
    s += f"""acc_soundbar = box(964, 85, 58, at=(0, -115, 631)) | bevel(top_rim, 8) | mat("speaker_cloth", color=(0.17, 0.17, 0.18), roughness=1.0)
acc_soundbar_ends = box(18, 87, 60, at=[(-491, -115, 630), (491, -115, 630)]) | add(box(300, 30, 1.5, at=(0, -108, 660.7))) | mat("gloss_black", color=(0.05, 0.05, 0.06), roughness=0.18)
acc_soundbar_led = box(5, 1.5, 5, at=[(-16, -158, 628), (0, -158, 628), (16, -158, 628)]) | mat("glow_white", color=(1.0, 1.0, 1.0), emissive=(0.9, 0.95, 1.0))

# the owner's devices on the lower shelf, left to right: iPhone 16 Pro Max on a stand, three phones in a slotted rack (ports at the back),
# Honor MagicPad 2 (274.5 x 180.5 x 5.8) on a stand, closed MacBook Air 15 (340.4 x 237.6 x 11.5). Kept clear of the controller and headset
def leaf(t, z) = box(340.4, 237.6, t, at=(305, -144, z)) | bevel(vertical, 12, segs=6)
acc_macbook = leaf(6.4, 354.2) | add(leaf(3.6, 359.7)) | mat("aluminium", color=(0.50, 0.52, 0.55), metallic=0.5, roughness=0.5)
acc_macbook_gap = box(334, 231, 0.8, at=(305, -144, 357.6)) | add(cyl(5, 1.4, segs=20, at=[(160, -50, 350.7), (450, -50, 350.7), (160, -238, 350.7), (450, -238, 350.7)])) | mat("gloss_black", color=(0.05, 0.05, 0.06), roughness=0.18)
def lean(m) = m | rot(-15, 0, 0) | move(-400, -180, 381)
acc_phone_stand = lean(box(56, 4, 136, at=(0, 6.4, 38)) | add(box(56, 21, 4, at=(0, -2.1, -2.2))) | add(box(56, 3, 12, at=(0, -11, 1.8))) | cut(box(14, 40, 40, at=(0, 0, -12)))) | add(box(78, 96, 5, at=(-400, -180, 352.5)) | bevel(vertical, 10, segs=4))
  | mat("stand_grey", color=(0.45, 0.46, 0.48), metallic=0.5, roughness=0.4)
def plate(w, h, t, r, y) = box(w, h, t) | bevel(vertical, r, segs=8) | rot(90, 0, 0) | move(0, y, h / 2)
acc_iphone = lean(plate(77.6, 163, 8.25, 13, 0)) | mat("titanium", color=(0.62, 0.58, 0.53), metallic=0.6, roughness=0.35)
acc_iphone_screen = lean(plate(74.4, 159.8, 0.6, 11.5, -4.3) | move(0, 0, 1.6)) | mat("phone_screen", color=(0.03, 0.05, 0.12), emissive=(0.05, 0.10, 0.30), roughness=0.75)
def prop(m) = m | rot(-20, 0, 0) | move(-60, -150, 366)
acc_tablet_stand = prop(box(110, 4, 118, at=(0, 5.2, 43)) | add(box(110, 19, 4, at=(0, -2.3, -2.2))) | add(box(110, 3, 10, at=(0, -10.3, 0.8)))) | add(box(130, 110, 5, at=(-60, -145, 352.5)) | bevel(vertical, 10, segs=4))
  | mat("stand_grey", color=(0.45, 0.46, 0.48), metallic=0.5, roughness=0.4)
acc_magicpad = prop(plate(274.5, 180.5, 5.8, 14, 0)) | mat("pad_grey", color=(0.30, 0.32, 0.35), metallic=0.5, roughness=0.45)
acc_magicpad_screen = prop(plate(268, 174, 0.6, 10, -3.1) | move(0, 0, 3.2)) | mat("pad_screen", color=(0.03, 0.08, 0.10), emissive=(0.03, 0.17, 0.22), roughness=0.75)
acc_phone_rack = box(90, 116, 8, at=(-275, -140, 354)) | bevel(vertical, 8, segs=4) | add(box(4, 104, 46, at=[(-314, -140, 380), (-288, -140, 380), (-262, -140, 380), (-236, -140, 380)]))
  | mat("rack_wood", color=(0.62, 0.45, 0.28), roughness=0.6)
def side_on(m, x) = m | rot(0, 0, -90) | move(x, -140, 358)
acc_note10 = side_on(plate(151, 71.8, 7.9, 6, 0), -301) | mat("note10", color=(0.55, 0.58, 0.64), metallic=0.6, roughness=0.3)
acc_note10_screen = side_on(plate(148, 68.8, 0.6, 5, -4.1) | move(0, 0, 1.5), -301) | mat("phone_screen", color=(0.03, 0.05, 0.12), emissive=(0.05, 0.10, 0.30), roughness=0.75)
acc_note20 = side_on(plate(161.6, 75.2, 8.3, 6, 0), -275) | mat("note20", color=(0.60, 0.42, 0.34), metallic=0.5, roughness=0.4)
acc_note20_screen = side_on(plate(158.6, 72.2, 0.6, 5, -4.3) | move(0, 0, 1.5), -275) | mat("phone_screen", color=(0.03, 0.05, 0.12), emissive=(0.05, 0.10, 0.30), roughness=0.75)
acc_pixel = side_on(plate(154.7, 75.7, 8.5, 9, 0), -249) | mat("pixel", color=(0.75, 0.76, 0.78), metallic=0.3, roughness=0.5)
acc_pixel_screen = side_on(plate(122, 68.5, 0.6, 2, -4.4) | move(0, 0, 3.6), -249) | mat("phone_screen", color=(0.03, 0.05, 0.12), emissive=(0.05, 0.10, 0.30), roughness=0.75)
# one 6-port USB-C charger behind the panel, beside the lower slot. Its leads go through the slot and along the gap behind the shelf
acc_charger = box(100, 28, 60, at=(130, 52.5, 303)) | bevel(outer_rim, 4) | mat("charger", color=(0.13, 0.13, 0.14), roughness=0.5)
acc_usb_charge = {charge}
  | mat("charge_green", color=(0.13, 0.62, 0.36), roughness=0.5)

# add-on: gaming hooks in the post slots, a controller on the left and a headset on the right
def hook(x, z) = box(18, 3, 60, at=(x, -21.5, z)) | add(cyl(4, 72, axis="y", segs=16, at=(x, -57, z))) | add(box(12, 4, 20, at=(x, -92, z + 6)))
acc_hook_pad = black(hook(-{X}, 500))
acc_hook_set = black(hook({X}, 500))
acc_pad = sphere(50) | scale(1.45, 0.42, 0.72) | move(-{X}, -58, 462)
  | add(sphere(50) | scale(0.46, 0.38, 0.95) | rot(0, 18, 0) | move(-{X + 54}, -58, 438))
  | add(sphere(50) | scale(0.46, 0.38, 0.95) | rot(0, -18, 0) | move(-{X - 54}, -58, 438))
  | add(cyl(10, 12, axis="y", segs=20, at=[(-{X + 24}, -80, 458), (-{X - 24}, -80, 458)]))
  | mat("device_light", color=(0.88, 0.88, 0.90), roughness=0.45)
acc_headset = arc_tube(center=({X}, -60, 423), rx=70, rz=73, start=0, end=180, r=6)
  | add(cyl(34, 26, axis="x", segs=32, at=[({X - 66}, -60, 412), ({X + 66}, -60, 412)]))
  | mat("device_dark", color=(0.10, 0.10, 0.11), roughness=0.8)

# add-on: network gear behind the panel: the modem, router and power strip hang
# on screws by their own keyholes, as on a wall. Two wood screws each
acc_modem = box(140, 34, 190, at=(-270, 58, 560)) | bevel(vertical, 8, segs=3) | mat("device_light", color=(0.88, 0.88, 0.90), roughness=0.45)
acc_router = box(150, 32, 130, at=(270, 57, 560)) | bevel(vertical, 8, segs=3) | add(cyl(4, 120, segs=16, at=[(215, 57, 670), (325, 57, 670)]))
  | mat("device_dark", color=(0.10, 0.10, 0.11), roughness=0.8)
acc_strip = box(450, 30, 50, at=(75, 53, 760)) | bevel(vertical, 6, segs=3) | cut(cyl(18, 10, axis="y", segs=32, at=[(-110, 68, 760), (-60, 68, 760), (-10, 68, 760), (40, 68, 760), (90, 68, 760), (140, 68, 760), (190, 68, 760), (240, 68, 760)]))
  | add(box(14, 4, 22, at=(282, 69, 760))) | mat("device_light", color=(0.88, 0.88, 0.90), roughness=0.45)
acc_sockets = cyl(17.5, 1, axis="y", segs=32, at=[(-110, 63.7, 760), (-60, 63.7, 760), (-10, 63.7, 760), (40, 63.7, 760), (90, 63.7, 760), (140, 63.7, 760), (190, 63.7, 760), (240, 63.7, 760)]) | add(box(6, 1, 13, at=(-138, 68.3, 760)))
  | mat("socket_face", color=(0.30, 0.31, 0.33), roughness=0.6)
acc_screws = cyl(2, 16, axis="y", segs=12, at={pts(33)}) | add(cyl(4, 2.5, axis="y", segs=16, at={pts(42)}))
  | mat("black_steel", color=(0.08, 0.08, 0.09), metallic=0.3, roughness=0.6)

# add-on: Ethernet cables (patch leads). Modem to router, then router to console, PC (through the bottom notch) and TV
# (through the top notch). Lanes are spaced so no two cables touch
""" + "".join(f"""acc_lan_{name} = tube({wire(pts)}, r=2.8) | add(box(12, 9, 16, at={plug})) | mat("lan_blue", color=(0.10, 0.36, 0.80), roughness=0.5)
""" for name, plug, pts in (
        ("modem", (215, 58, 490), [(-270, 58, 470), (-270, 58, 440), (215, 58, 440), (215, 58, 494)]),
        ("console", (240, 58, 490), [(240, 58, 494), (240, 58, 420), (-12, 58, 420), (-12, 58, 72), (-12, -14, 72), (-235, -14, 72), (-235, -14, 155), (-235, -93, 155)]),
        ("pc", (290, 58, 490), [(290, 58, 494), (290, 58, 400), (12, 58, 400), (12, 58, 72), (12, -14, 72), (225, -14, 72), (225, -14, 150), (225, -101, 150)]),
        ("tv", (265, 66, 490), [(265, 66, 494), (265, 66, 460), (375, 66, 460), (375, 66, 872), (30, 66, 872), (30, -46, 872), (30, -46, 1000), (30, -56, 1000)]))) + f"""
# add-on: HDMI leads to the TV. Console and PC: bottom notch, up behind the board round the power strip, out of the top
# notch. Soundbar: back through its own hole, up over the power strip, out of the top notch
""" + "".join(f"""acc_hdmi_{name} = tube({wire(pts, 14)}, r=3.2) | add(box(16, 9, 24, at={plug})) | mat("hdmi_orange", color=(0.90, 0.42, 0.10), roughness=0.5)
""" for name, plug, pts in (
        ("console", (-40, -50, 1020), [(-180, -93, 166), (-180, -2, 166), (-180, -2, 72), (-26, -2, 72), (-26, 68, 72), (-26, 68, 200), (-190, 68, 200), (-190, 68, 872), (-40, 68, 872), (-40, -46, 872), (-40, -46, 1020)]),
        ("pc", (-24, -50, 980), [(170, -101, 166), (170, -2, 166), (170, -2, 72), (26, -2, 72), (26, 68, 72), (26, 68, 215), (-175, 68, 215), (-175, 68, 845), (-24, 68, 845), (-24, 68, 872), (-24, -46, 872), (-24, -46, 980)]),
        ("soundbar", (10, -50, 1000), [(10, -73, 612), (10, 94, 612), (10, 94, 872), (10, -46, 872), (10, -46, 1000)]))) + f"""
# add-on: power leads, one flat plug in each socket of the strip, in their own lane nearer the wall than the other
# cables. TV through the top notch, soundbar through the hole behind it, console and PC through the notch; the strip's own lead goes to the wall socket
""" + "".join(f"""acc_power_{name} = tube({wire(pts, 14)}, r=3) | add(box(32, 22, 34, at={plug})) | mat("power_grey", color=(0.74, 0.75, 0.77), roughness=0.5)
""" for name, plug, pts in (
        ("modem", (-110, 75, 760), [(-110, 80, 745), (-110, 80, 705), (-160, 80, 705), (-160, 80, 452), (-230, 80, 452), (-230, 58, 452), (-230, 58, 468)]),
        ("console", (-60, 75, 760), [(-60, 80, 745), (-60, 80, 230), (-40, 80, 230), (-40, 80, 72), (-40, 10, 72), (-300, 10, 72), (-300, 10, 140), (-300, -93, 140)]),
        ("tv", (-10, 75, 760), [(-10, 80, 775), (-10, 80, 872), (-10, -46, 872), (-10, -46, 960), (-10, -56, 960)]),
        ("pc", (40, 75, 760), [(40, 80, 745), (40, 80, 72), (40, 10, 72), (330, 10, 72), (330, 10, 140), (330, -101, 140)]),
        ("router", (90, 75, 760), [(90, 80, 745), (90, 80, 705), (180, 80, 705), (180, 80, 478), (318, 80, 478), (318, 60, 478), (318, 60, 497)]),
        ("soundbar", (140, 75, 760), [(140, 80, 745), (140, 80, 728), (140, 94, 716), (140, 94, 612), (25, 94, 612), (25, -73, 612)]),
        ("charger", (240, 75, 760), [(240, 80, 745), (240, 80, 728), (240, 94, 716), (240, 94, 303), (240, 52, 303), (178, 52, 303)]),
        ("main", (345, 113, 90), [(298, 56, 760), (345, 56, 760), (345, 92, 760), (345, 92, 90), (345, 106, 90)]))) + f"""
# add-on: light
acc_led = box(1080, 3, 10, at=[(0, -54.5, {zc + 280}), (0, -54.5, {zc - 280})]) | add(box(10, 3, 570, at=[(-535, -54.5, {zc}), (535, -54.5, {zc})]))
  | mat("led", color=(1.0, 0.93, 0.80), roughness=0.4)
# one short strip under the back edge of each slot-in shelf, lighting the board below it. Their leads meet at a control box
# behind the panel (each straight back through the slot behind its shelf), then one USB plug in the power strip
acc_glow_lower = box(880, 10, 3, at=(0, -27, 330.5)) | mat("led", color=(1.0, 0.93, 0.80), roughness=0.4)
acc_glow_upper = box(880, 10, 3, at=(0, -27, 580.5)) | mat("led", color=(1.0, 0.93, 0.80), roughness=0.4)
acc_usb_shelf = tube({wire([(-30, -24, 578), (-30, 0, 578), (-30, 0, 603), (-30, 46, 603), (-30, 46, 652), (-80, 46, 652)], 10)}, r=2) | add(tube({wire([(0, -24, 328), (0, -4, 328), (0, -4, 306), (0, 46, 306), (0, 46, 668), (-80, 46, 668)], 10)}, r=2)) | add(tube({wire([(-120, 46, 660), (-138, 46, 660), (-138, 46, 715), (-138, 80, 715), (-138, 80, 757)], 10)}, r=2))
  | add(box(50, 14, 26, at=(-100, 45.5, 660))) | add(box(13, 20, 9, at=(-138, 78, 760)))
  | mat("usb_purple", color=(0.56, 0.30, 0.85), roughness=0.5)
# the TV strip's USB lead: from the bottom run of the strip, through the inline control box, under the TV arm to the TV's USB port
acc_usb_led = tube({wire([(300, -51, 822), (300, -51, 985), (90, -51, 985)], 14)}, r=2) | add(box(44, 10, 22, at=(230, -51, 985))) | add(box(26, 9, 14, at=(80, -51, 985)))
  | mat("usb_purple", color=(0.56, 0.30, 0.85), roughness=0.5)
"""
    return s


def watch_stand():
    """The user's own 3-watch podium stand (../watch_holder_v5.forma), its names prefixed so they can't clash; the cushions tilt back 30 degrees."""
    src = (Path(__file__).resolve().parent.parent / "watch_holder_v5.forma").read_text()
    src = src[src.index("g = 56"):src.index("# ---- preview-only parts")] + src[src.index("stand = wall("):]
    src = re.sub(r"\s*#.*", "", src).replace("tl = 0", "tl = 30").replace("tc = 0", "tc = 30").replace("tr = 0", "tr = 30")
    names = set(re.findall(r"^(?:def )?_?(\w+?)(?= =|\()", src, re.M))
    return re.sub(r"\b_?(" + "|".join(sorted(names, key=len, reverse=True)) + r")\b(?!=)", r"_wh_\1", src)


def d1(layout=""):
    """The desk room, in one of five layouts: "" as it stands, "mirror", "clean", "gaming" or "work" (gaming's screens, mirrored).
    Mirrored layouts are written unmirrored and flipped at the end; only the wall sockets keep their real sides.

     a basic 190 x 60 cm store desk, two 27" monitors on an arm each, an upright 21.5" Dell, a 15.6" touch monitor, ITX PC, soundbar, laptop, chair, cables in a tray under the top."""
    clean, game, flip = layout == "clean", layout in ("gaming", "work"), layout in ("mirror", "work")
    turned = lambda cx, cy, deg: lambda u, v: (round(cx + u * math.cos(math.radians(deg)) - v * math.sin(math.radians(deg)), 1), round(cy + u * math.sin(math.radians(deg)) + v * math.cos(math.radians(deg)), 1))
    own = " | scale(-1, 1, 1)" if flip else ""             # things with a left and a right side are flipped twice, so they stay readable
    # where things stand: monitors (x, y, turn) and the head of each spring arm, then the smaller things
    mon = {"l": (0, 100, 0), "r": (592, -31, -30)} if game else {"l": (-308, 100, 10), "r": (308, 100, -10)}
    heads = {"l": (-62, 166), "r": (640, 60)} if game else {"l": (-350, 166), "r": (350, 166)}
    posts = {"l": -466 if game else -462, "r": 462}        # the F80 clamps, tight against the two ends of the soundbar (Tribit S1, 81 cm)
    bar = 260                                              # middle of the soundbar, front to back
    mac_post, mac_head, mac = (-655, (-460, -25), (-450, -60, 20)) if game else (910, (828, 95), (815, 60, -20))
    dell = (-785, 50, 35) if game else (-780, 90, 20)      # turned further in, so the MacBook hides less of it from the chair
    pc = (-1388, -291, -133) if clean else (0, 0, 0)       # shift from its place on the desk; clean hangs it under the left side
    tx = 590 if clean else 0                               # touch monitor
    dock = -404 if clean else -262                         # the phones' charging station
    watch = (-760, -170, 20) if clean else (770, -130, -20)
    pad = (770, -190) if clean else (440, -150) if layout == "gaming" else (470, 34)
    mug = (560, -190) if clean else (-430, -190) if game else (480, -150)
    rem = (169, 50, -20) if clean else (0, 0, 0)
    bar_y = -88 if game else -30
    top = 700                                              # the working surface: the mouse pad on the board; everything on and under the desk follows it
    up = lambda z: z if z < 100 else z + top - 740         # the cable paths below are written for a 74 cm desk
    # Lofree Flow Lite84: key widths per row (1 = 19.05 mm), back row first; the letters are drawn in the viewer (screens.ts)
    rows = [[1] * 16, [1] * 13 + [2, 1], [1.5] + [1] * 12 + [1.5, 1], [1.75] + [1] * 11 + [2.25, 1], [2.25] + [1] * 10 + [1.75, 1, 1], [1.25] * 3 + [6.25] + [1] * 6]
    spots = {}   # key width -> its places
    for r, row in enumerate(rows):
        for i, w in enumerate(row):
            spots.setdefault(w, []).append((round((sum(row[:i]) + w / 2 - 8) * 19.05, 2), round(-150 - 19.05 * r, 2), top + 17.5))
    keys = " | add(".join(f"box({w * 19.05 - 1.6:.2f}, 17.45, 7, at={at}) | bevel(vertical, 2)" + (")" if k else "") for k, (w, at) in enumerate(spots.items()))
    caps = ", ".join(f"({-133 + 19.5 * c}, {-1 + 18.5 * r}, 7.9)" for r in range(6) for c in range(14) if not (r == 0 and 4 <= c <= 8))
    # x and y are 0 at the desk's middle; the wall is at y = 340
    # North Bayou F80: a lower link that slopes up at a fixed angle to the elbow, and a gas-spring link from there to the head.
    # Reach 538 mm is from its manual; the two link lengths (200, 250) are estimates. The elbow goes to the side where it clears the wall
    def elbow(sd):
        (hx, hy), px, py = heads[sd], posts[sd], 256
        a2, b2, n = 200 ** 2, 250 ** 2 - 30 ** 2, math.hypot(hx - px, hy - py)
        ux, uy, a = (hx - px) / n, (hy - py) / n, (a2 - b2 + n * n) / (2 * n)
        q = math.sqrt(a2 - a * a)
        return max(((px + a * ux - k * q * uy, py + a * uy + k * q * ux) for k in (1, -1)), key=lambda e: e[1] if e[1] < 310 else -1e9)
    # a cable strapped behind both links, k = -1, 0, 1, 2 from the inside of the bend to the outside; then down behind the post and,
    # with x, over the clamp and along behind the desk's edge to x
    def on_arm(sd, k, x=None):
        sx, (hx, hy), (ex, ey), px = (-1 if sd == "l" else 1), heads[sd], elbow(sd), posts[sd]
        def lane(p, q, t, k):
            d = [c - b for b, c in zip(p, q)]; n = math.hypot(*d); d = [c / n for c in d]
            m = math.hypot(d[0], d[1]); side = (-d[1] / m, d[0] / m, 0)
            if side[1] < 0: side = tuple(-c for c in side)
            v = [d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0]]
            if v[2] < 0: v = [-c for c in v]
            a, t = math.radians(22 * (k - 0.5)), t if t > 0 else n + t
            return tuple(round(b + t * c + 29 * (math.cos(a) * u + math.sin(a) * w), 1) for b, c, u, w in zip(p, d, side, v))
        ahead = (ex - hx) * (px - ex) > 0   # stretched out; folded, the inside of the bend becomes the outside
        h, e, low, post = (hx, hy, 1045), (ex, ey, 1075), (ex, ey, 1005), (px, 256, 815)
        a = round(sx * (abs(px) - 4.5 + 9 * k), 1)
        j = k if ahead else 1 - k
        run = [lane(h, e, 45, k), lane(h, e, -60 if ahead else 11 * k - 75, k), *([(round(ex, 1), round(ey + 30, 1), 1034.5 + 11 * k)] if ahead else [(ex - sx * 55, 327, 1010)] if ey > 300 and k > 0 else []), lane(low, post, 70, j), lane(low, post, -70, j)]
        drop = 830 + 8 * k * (1 if ahead else -1)
        if ey < 200: run += [(round(sx * (abs(px) + 42 + 9 * k), 1), y, drop) for y in (250, 289)]   # the link comes in from the front: pass the post on its outer side
        run += [(a, 289, drop)]
        if x is None:   # the soundbar's lead: over the clamp, then along the back of the soundbar
            z = 757 if clean else 743
            return run + [(a, 289, 757), (px - 62, 296, 757)] + ([] if clean else [(px - 62, 296, z)]) + [(188, 296, z), (188, 302, 766), (180, 302, 766)]
        y, turn = 326 if sd == "l" else 324, 712 + 12 * k if abs(a) < abs(x) else 732 - 16 * k   # so that they never cross
        return run + [(a, 289, 780), (a, y, 780), (a, y, turn), *([(x, y, turn)] if turn > 700 else []), (x, y if sd == "l" else 312, 700)]
    MR, ML, WA = turned(*mon["r"]), turned(*mon["l"]), turned(*watch)
    cables = [  # name, colour, radius, plugs, path. Lanes in the tray differ in y or z so no two touch
        ("hdmi_l", "hdmi_orange", 3.2, [((16, 12, 24), (-250, 136, 940)), ((22, 14, 10), (280, 205, 648))],
         [(-250, 136, 940), (-250, 202, 940), (-316, 202, 940), *on_arm("l", 0, -388), (-388, 212, 700), (-388, 212, 686), (280, 212, 686), (280, 212, 648)]),
        ("hdmi_r", "hdmi_orange", 3.2, [((16, 12, 24), (250, 136, 940)), ((22, 14, 10), (320, 205, 648))],
         [(250, 136, 940), (250, 202, 940), (316, 202, 940), *on_arm("r", 0, 388), (388, 204, 700), (320, 204, 700), (320, 204, 648)]),
        ("power_l", "power_grey", 3, [((22, 14, 16), (-360, 116, 960)), ((30, 30, 22), (-300, 165, 684))],
         [(-360, 116, 960), (-360, 216, 960), (-352, 216, 1030), (-362, 212, 1058), *on_arm("l", 1, -397), (-397, 165, 700), (-300, 165, 700), (-300, 165, 688)]),
        ("power_r", "power_grey", 3, [((22, 14, 16), (360, 116, 960)), ((30, 30, 22), (-25, 165, 684))],
         [(360, 116, 960), (360, 216, 960), (352, 216, 1030), (362, 212, 1058), *on_arm("r", 1, 397), (397, 165, 700), (-25, 165, 700), (-25, 165, 688)]),
        ("power_soundbar", "power_grey", 3, [((20, 8, 12), (-168, 298, 775)), ((30, 30, 22), (-150, 165, 684))],
         [(-168, 299, 775), (-168, 317, 775), (-168, 317, 700), (-168, 178, 700), (-150, 165, 700), (-150, 165, 688)]),
        ("aux_soundbar", "aux_purple", 1.8, [((10, 12, 14), (215, 116, 920)), ((14, 8, 8), (175, 298, 766))],
         [(215, 116, 920), (215, 202, 920), (330, 202, 922), *on_arm("r", -1)]),
        # subwoofer: along the raceway to its left end and down beside the leg
        ("aux_sub", "aux_purple", 2, [((12, 12, 12), (-225, 298, 772)), ((14, 12, 14), (-640, 291, 240))],
         [(-225, 299, 772), (-225, 309, 760), (-225, 309, 664), (-812, 309, 664), (-812, 309, 240), (-640, 309, 240), (-640, 294, 240)]),
        # charging station: one mains lead, back under the soundbar and into the tray to the left strip
        ("power_station", "power_grey", 2.4, [((12, 10, 10), (-304, 80.5, 753)), ((30, 30, 22), (-575, 165, 684))],
         [(-304, 80, 753), (-304, 100, 753), (-304, 100, 743), (-304, 317, 743), (-304, 317, 708), (-304, 128, 708), (-575, 128, 708), (-575, 128, 684), (-575, 152, 684)]),
        # Note 10: out of the station's front, between it and the touch monitor, then behind that into its right side
        ("usb_touch", "charge_green", 1.8, [((7, 16, 11), (dock + 40.5, -80, 766 + 71.8 / 2)), ((14, 12, 8), (187 + tx, 84.6, 828))],
         [(dock + 40.5, -86, 766 + 71.8 / 2), (dock + 40.5, -100, 766 + 71.8 / 2), (dock + 40.5, -100, 744), (dock + 70, -100, 744), (dock + 70, 98, 744), (tx - 132, 98, 744), (tx - 132, 98, 752), (205 + tx, 98, 752), (205 + tx, 84.6, 762), (205 + tx, 84.6, 828), (188 + tx, 84.6, 828)]),
        ("usb_watch", "power_grey", 1.8, [((9, 14, 7), (780, 285, 770))],
         [(786.4, -131.7, 800), (789.8, -122.3, 790), (789.8, -122.3, 743), (800.4, -93.2, 743), (834, -60, 743), (834, 306, 743), (780, 306, 743), (780, 306, 770), (780, 288, 770)]),
        ("power_homepod", "power_grey", 1.8, [],
         [(-612, 157, 743), (-632, 157, 743), (-632, 317, 743), (-632, 317, 708), (-632, 135, 708), (-355, 135, 708), (-355, 135, 684), (-355, 152, 684)]),
        # wall TV: its four leads share one stick-on channel down the wall, then run along the wall behind the desk (y 331, behind all the rest)
        ("power_tv", "power_grey", 3, [((22, 14, 16), (-40, 277.5, 1427)), ((34, 26, 34), (-822, 326, 90))],
         [(-40, 282.5, 1427), (-40, 331, 1427), (-40, 331, 1350), (-11, 331, 1350), (-11, 331, 655), (-848, 331, 655), (-848, 278, 655), (-848, 278, 125), (-822, 278, 125), (-822, 331, 125), (-822, 331, 106)]),
        ("hdmi_soundbar", "hdmi_orange", 3.2, [((20, 8, 10), (-60, 298, 775)), ((22, 14, 10), (-80, 277.5, 1427))],
         [(-60, 299, 775), (-60, 312, 775), (-60, 312, 713), (-60, 331, 713), (-22, 331, 713), (-22, 331, 1334), (-80, 331, 1334), (-80, 331, 1427), (-80, 282.5, 1427)]),
        ("usb_led", "charge_green", 1.8, [((14, 14, 7), (90, 277.5, 1427))],
         [(90, 282.5, 1427), (90, 304.5, 1427), (90, 304.5, 1368), (90, 290.6, 1368)]),
        ("hdmi_tv", "hdmi_orange", 3.2, [((22, 14, 10), (0, 277.5, 1427)), ((14, 14, 9), (757, 285, 760))],
         [(0, 282.5, 1427), (0, 331, 1427), (0, 331, 676), (757, 331, 676), (757, 331, 760), (757, 288, 760)]),
        # PS4 hung under the right side: both leads dip under the tie bar; HDMI on to the TV, power along the tray
        ("hdmi_ps4", "hdmi_orange", 3.2, [((22, 14, 10), (40, 277.5, 1427)), ((22, 14, 10), (700, 19, 680))],
         [(40, 282.5, 1427), (40, 331, 1427), (40, 331, 1350), (11, 331, 1350), (11, 331, 690), (700, 331, 690), (700, 331, 704), (700, 91, 704), (700, 91, 665), (700, 35, 665), (700, 35, 680), (700, 24, 680)]),
        ("power_ps4", "power_grey", 3, [((20, 14, 10), (640, 19, 680)), ((30, 30, 22), (30, 165, 684))],
         [(640, 24, 680), (640, 35, 680), (640, 35, 664), (640, 91, 664), (640, 91, 700), (640, 182, 700), (640, 182, 664), (110, 182, 664), (110, 182, 686), (110, 168, 686), (45, 168, 686)]),
        ("power_dock", "power_grey", 3, [((30, 30, 22), (-190, 165, 684))],
         [(-190, 165, 690), (-190, 165, 702), (-190, 128, 702), (230, 128, 702), (230, 128, 645), (230, 170, 645), (251, 170, 645)]),
        ("power_main", "power_grey", 3, [((34, 26, 34), (-860, 326, 90))],
         [(-603, 165, 650), (-825, 165, 650), (-825, 268, 650), (-860, 268, 650), (-860, 268, 90), (-860, 322, 90)]),
        # the right strip has its own lead to the wall (never one strip into the other): over the tray's edge and along the raceway
        ("power_main_2", "power_grey", 3, [((34, 26, 34), (-898, 326, 90))],
         [(56, 150, 650), (80, 150, 650), (80, 150, 709), (80, 300, 709), (80, 300, 668), (-868, 300, 668), (-868, 278, 668), (-868, 278, 125), (-898, 278, 125), (-898, 331, 125), (-898, 331, 106)]),
        # light bar: along the tops of the monitor backs, then with the left monitor's leads down its arm and to the dock
        ("usb_lightbar", "charge_green", 1.8, [((12, 10, 6), (300, 175, 645))],
         [(0, 165, 1182), (0, 200, 1150), (-366, 200, 1150), *on_arm("l", 2, -404), (-404, 204, 700), (-404, 204, 672), (300, 204, 672), (300, 204, 648)]),
        ("usb_laptop", "charge_green", 2.4, [((12, 9, 6) , (683, 208, 931)), ((18, 12, 8), (388, 170, 645))],
         [(683, 208, 931), (670, 208, 931), (670, 289, 931), (900, 289, 931), (900, 289, 780), (900, 317, 780), (900, 317, 680), (800, 317, 680), (800, 170, 680), (410, 170, 680), (410, 170, 645), (380, 170, 645)]),
        # the ITX PC's own two screens; it stands on the desk between the right arm and the laptop
        # Dell: both leads go together down the back of its stand column; HDMI then runs the length of the tray, behind its front wall
        ("hdmi_dell", "hdmi_orange", 3.2, [((16, 12, 24), (-746.6, 129.8, 970)), ((16, 14, 9), (690, 285, 760))],
         [(-746.6, 129.8, 970), (-761.7, 171.2, 970), (-796.4, 158.5, 970), (-796.4, 158.5, 757), (-796.4, 317, 757), (-796.4, 317, 690), (-796.4, 120, 690), (-796.4, 120, 672),
          (690, 120, 672), (690, 120, 704), (690, 306, 704), (690, 306, 760), (690, 288, 760)]),
        ("power_dell", "power_grey", 3, [((22, 14, 16), (-831.2, 99, 970)), ((30, 30, 22), (-465, 165, 684))],
         [(-831.2, 99, 970), (-846.2, 140.4, 970), (-807.7, 154.4, 970), (-807.7, 154.4, 757), (-807.7, 317, 757), (-807.7, 317, 700), (-807.7, 150, 700), (-465, 150, 700), (-465, 150, 688)]),
        # touch monitor's power (it passes on to the phone): behind the panel, back under the soundbar (it stands on 10 mm feet), then along the front of the tray to the charger
        ("power_touch", "power_grey", 1.8, [((14, 12, 8), (187 + tx, 124, 850))],
         [(188 + tx, 124, 847), (188 + tx, 124, 815), (24 + tx, 106, 815), (24 + tx, 106, 744), (24 + tx, 317, 744), (24 + tx, 317, 710), (24 + tx, 119, 710), (-345, 119, 710), (-345, 119, 684), (-345, 152, 684)]),
        ("power_pc", "power_grey", 3, [((12, 14, 10), (712, 285, 758)), ((30, 30, 22), (-80, 165, 684))],
         [(712, 288, 758), (712, 312, 758), (712, 312, 688), (712, 195, 688), (-80, 195, 688), (-80, 175, 688)]),
        # network: one lead from the wall to the switch in the right tray, then one each to the PC, TV, PS4 and dock
        ("lan_wall", "lan_blue", 2.8, [((14, 12, 10), (562, 192, 644)), ((14, 16, 12), (860, 326, 90)), ((70, 6, 70), (860, 337, 90))],
         [(566, 192, 644), (815, 192, 644), (815, 268, 644), (860, 268, 644), (860, 268, 90), (860, 322, 90)]),
        ("lan_pc", "lan_blue", 2.8, [((14, 14, 13), (740, 285, 758)), ((14, 12, 10), (562, 179, 644))],
         [(740, 288, 758), (740, 312, 758), (740, 312, 698), (740, 179, 698), (740, 179, 644), (566, 179, 644)]),
        ("lan_dock", "lan_blue", 2.8, [((14, 12, 10), (562, 166, 644)), ((16, 12, 10), (387, 150, 645))],
         [(566, 166, 644), (584, 166, 644), (584, 166, 668), (584, 150, 668), (404, 150, 668), (404, 150, 645), (390, 150, 645)]),
        ("lan_tv", "lan_blue", 2.8, [((14, 12, 10), (562, 153, 644)), ((14, 14, 10), (130, 277.5, 1427))],
         [(130, 282.5, 1427), (130, 331, 1427), (130, 331, 1338), (22, 331, 1338), (22, 331, 704), (625, 331, 704), (625, 153, 704), (625, 153, 644), (566, 153, 644)]),
        ("lan_ps4", "lan_blue", 2.8, [((14, 12, 10), (562, 140, 644)), ((14, 14, 10), (670, 19, 680))],
         [(670, 24, 680), (670, 35, 680), (670, 35, 664), (670, 91, 664), (670, 91, 700), (670, 140, 700), (670, 140, 644), (566, 140, 644)]),
        ("power_switch", "power_grey", 1.8, [((30, 30, 22), (-410, 165, 684)), ((8, 8, 8), (442, 165, 645))],
         [(-410, 152, 684), (-410, 135, 684), (-410, 135, 655), (-410, 118, 655), (432, 118, 655), (432, 165, 655), (432, 165, 645), (440, 165, 645)]),
        ("usb_pad", "power_grey", 1.8, [((9, 14, 7), (673, 285, 760))],
         [(470, 66, 746), (470, 84, 743), (598, 84, 743), (598, 180, 743), (628, 198, 743), (628, 306, 743), (628, 306, 760), (673, 306, 760), (673, 288, 760)]),
    ]
    new = {}   # name -> (plugs, path) where a layout runs a cable differently
    if clean:   # the PC hangs under the left side: its leads pass under the tie bar and over the tray's front wall
        rear = lambda x: [(x, 91, 704), (x, 91, 625), (x, -3, 625)]
        port = lambda x: (x, -6, 625)
        new["hdmi_dell"] = ([((16, 12, 24), (-746.6, 129.8, 970)), ((16, 14, 9), port(-698))],
                            [(-746.6, 129.8, 970), (-761.7, 171.2, 970), (-796.4, 158.5, 970), (-796.4, 158.5, 757), (-796.4, 317, 757), (-796.4, 317, 690), (-796.4, 128, 690), (-698, 128, 690), (-698, 128, 704), *rear(-698)])
        new["hdmi_tv"] = ([((22, 14, 10), (0, 277.5, 1427)), ((14, 14, 9), port(-676))],
                          [(0, 282.5, 1427), (0, 331, 1427), (0, 331, 676), (0, 318, 676), (-676, 318, 676), (-676, 318, 686), (-676, 126, 686), (-676, 126, 704), *rear(-676)])
        new["usb_watch"] = ([((9, 14, 7), port(-648))],
                            [(*WA(16, 4), 800), (*WA(16, 14), 790), (*WA(16, 14), 743), (*WA(16, 62), 743), (-648, WA(16, 62)[1] + 20, 743), (-648, 317, 743), (-648, 317, 690), (-648, 126, 690), (-648, 126, 704), *rear(-648)])
        new["lan_pc"] = ([((14, 14, 13), port(-631)), ((14, 12, 10), (562, 179, 644))],
                         [*rear(-631)[::-1], (-631, 120, 704), (-631, 120, 672), (655, 120, 672), (655, 179, 672), (655, 179, 644), (566, 179, 644)])
        new["power_pc"] = ([((12, 14, 10), port(-608)), ((30, 30, 22), (-520, 165, 684))],
                           [(-608, -3, 625), (-608, 91, 625), (-608, 91, 700), (-608, 126, 700), (-520, 126, 700), (-520, 126, 684), (-520, 152, 684)])
        new["power_station"] = ([((12, 10, 10), (-362, 80.5, 753)), ((30, 30, 22), (-80, 165, 684))],
                                [(-362, 80, 753), (-362, 104, 753), (-362, 104, 743), (-330, 120, 743), (-330, 317, 743), (-330, 317, 708), (-330, 136, 708), (-80, 136, 708), (-80, 136, 688), (-80, 152, 688)])
        new["power_homepod"] = ([], [(-612, 157, 743), (-632, 157, 743), (-632, 317, 743), (-632, 317, 708), (-632, 135, 708), (-367, 135, 708), (-367, 135, 684), (-367, 152, 684)])
        new["usb_pad"] = ([((9, 14, 7), (352, 205, 645))],   # the PC is at the other end, so it charges from the dock
                          [(770, -158, 746), (770, -140, 743), (770, 317, 743), (770, 317, 690), (770, 208, 690), (352, 208, 690), (352, 208, 648)])
    if game:    # the left arm reaches in to the middle, the right one forward; the laptop's arm stands at the left
        new["hdmi_l"] = ([((16, 12, 24), (-20, 126, 940)), ((22, 14, 10), (280, 205, 648))],
                         [(-20, 126, 940), (-20, 204, 940), (-84, 208, 962), *on_arm("l", 0, -388), (-388, 212, 700), (-388, 212, 686), (280, 212, 686), (280, 212, 648)])
        new["power_l"] = ([((22, 14, 16), (50, 116, 960)), ((30, 30, 22), (-300, 165, 684))],
                          [(50, 116, 960), (50, 216, 960), (50, 216, 1066), (-60, 212, 1066), *on_arm("l", 1, -397), (-397, 165, 700), (-300, 165, 700), (-300, 165, 688)])
        new["usb_lightbar"] = ([((12, 10, 6), (300, 175, 645))],
                               [(0, 107, 1182), (0, 175, 1150), (-40, 196, 1100), *on_arm("l", 2, -404), (-404, 204, 700), (-404, 204, 672), (300, 204, 672), (300, 204, 648)])
        new["hdmi_r"] = ([((16, 12, 24), (*MR(60, 24), 940)), ((22, 14, 10), (320, 205, 648))],
                         [(*MR(60, 24), 940), (*MR(60, 50), 940), (*MR(-28, 50), 940), *on_arm("r", 0, 388), (388, 204, 700), (320, 204, 700), (320, 204, 648)])
        new["power_r"] = ([((22, 14, 16), (*MR(110, 16), 960)), ((30, 30, 22), (-25, 165, 684))],
                          [(*MR(110, 16), 960), (*MR(110, 64), 960), (*MR(0, 64), 960), (596, 60, 1000), *on_arm("r", 1, 397), (397, 165, 700), (-25, 165, 700), (-25, 165, 688)])
        new["aux_soundbar"] = ([((10, 12, 14), (*MR(25, 24), 920)), ((14, 8, 8), (175, 298, 766))],
                               [(*MR(25, 24), 920), (*MR(25, 40), 920), (*MR(-20, 40), 920), *on_arm("r", -1)])

        DE = turned(*dell)
        new["hdmi_dell"] = ([((16, 12, 24), (*DE(45, 26), 970)), ((16, 14, 9), (690, 285, 760))],
                            [(*DE(45, 26), 970), (*DE(45, 70), 970), (*DE(8, 70), 970), (*DE(8, 70), 770), (DE(8, 70)[0], 317, 770), (-796.4, 317, 770), (-796.4, 317, 690), (-796.4, 120, 690), (-796.4, 120, 672),
                             (690, 120, 672), (690, 120, 704), (690, 306, 704), (690, 306, 760), (690, 288, 760)])
        new["power_dell"] = ([((22, 14, 16), (*DE(-45, 26), 970)), ((30, 30, 22), (-465, 165, 684))],
                             [(*DE(-45, 26), 970), (*DE(-45, 70), 970), (*DE(-4, 70), 970), (*DE(-4, 70), 757), (DE(-4, 70)[0], 317, 757), (-807.7, 317, 757), (-807.7, 317, 700), (-807.7, 150, 700), (-465, 150, 700), (-465, 150, 688)])
        MC, ry = turned(*mac), 272 if flip else 292
        new["usb_laptop"] = ([((12, 9, 6), (*MC(-175, 94), 931)), ((18, 12, 8), (388, 173.5, 645))],
                             [(*MC(-175, 94), 931), (*MC(-188, 94), 931), (*MC(-188, 94), 909), (-494, 24, 909), (-617, 201, 909), (-617, 289, 909), (-655, 289, 909), (-655, 289, 780), (-655, 317, 780), (-655, 317, 680), (-655, ry, 680), (-655, ry, 660),
                              (405, ry, 660), (405, ry, 709), (405, 173.5, 709), (405, 173.5, 645), (380, 173.5, 645)])
        new["power_homepod"] = ([], [(-578, 195, 743), (-578, 317, 743), (-578, 317, 708), (-578, 135, 708), (-355, 135, 708), (-355, 135, 684), (-355, 152, 684)])
    if layout == "gaming":
        new["usb_pad"] = ([((9, 14, 7), (673, 285, 760))],
                          [(440, -118, 746), (440, -100, 743), (598, -100, 743), (598, 180, 743), (628, 198, 743), (628, 306, 743), (628, 306, 760), (673, 306, 760), (673, 288, 760)])
    if flip:    # swap the legs these go down, so after the flip the power still ends at the left socket and the network at the right one
        new["power_tv"] = ([((22, 14, 16), (-40, 277.5, 1427)), ((34, 26, 34), (822, 326, 90))],
                           [(-40, 282.5, 1427), (-40, 331, 1427), (-40, 331, 1350), (-11, 331, 1350), (-11, 331, 655), (852, 331, 655), (852, 331, 646), (852, 278, 646), (852, 278, 125), (822, 278, 125), (822, 331, 125), (822, 331, 106)])
        new["power_main"] = ([((34, 26, 34), (898, 326, 90))],
                             [(-287, 150, 650), (-273.5, 150, 650), (-273.5, 150, 709), (-273.5, 292.5, 709), (-273.5, 292.5, 654), (874, 292.5, 654), (874, 279, 654), (874, 279, 125), (898, 279, 125), (898, 331, 125), (898, 331, 106)])
        new["power_main_2"] = ([((34, 26, 34), (860, 326, 90))],
                             [(56, 150, 650), (80, 150, 650), (80, 150, 709), (80, 300, 709), (80, 300, 664), (866, 300, 664), (866, 268, 664), (866, 268, 90), (866, 322, 90)])
        new["lan_wall"] = ([((14, 12, 10), (562, 192, 644)), ((14, 16, 12), (-860, 326, 90)), ((70, 6, 70), (-860, 337, 90))],
                           [(566, 192, 644), (612, 192, 644), (612, 212, 644), (612, 212, 706), (612, 286, 706), (612, 286, 660), (-855, 286, 660), (-855, 274, 660), (-855, 274, 90), (-860, 322, 90)])
    cables = [(n, m, r, *new.get(n, (plugs, path))) for n, m, r, plugs, path in cables]
    rgb = {"hdmi_orange": (0.90, 0.42, 0.10), "power_grey": (0.74, 0.75, 0.77), "charge_green": (0.13, 0.62, 0.36), "lan_blue": (0.10, 0.35, 0.80), "aux_purple": (0.50, 0.22, 0.72)}
    leads = "".join(f"desk_{n} = tube({wire([(x, y, up(z)) for x, y, z in path], 10)}, r={r})" + "".join(f" | add(box({w}, {d}, {h}, at={(x, y, up(z))}))" for (w, d, h), (x, y, z) in plugs)
                    + f' | mat("{m}", color={rgb[m]}, roughness=0.5)\n' for n, m, r, plugs, path in cables)
    # the phones on edge in the station, left to right: name, width, length, thickness, corner radius, colour. The Note 10 is nearest the touch monitor
    phones = [("iphone", 77.6, 163, 8.25, 13, '"titanium", color=(0.62, 0.58, 0.53), metallic=0.6, roughness=0.35'), ("note20", 75.2, 161.6, 8.3, 6, '"note20", color=(0.60, 0.42, 0.34), metallic=0.5, roughness=0.4'),
              ("pixel", 75.7, 154.7, 8.5, 9, '"pixel", color=(0.75, 0.76, 0.78), metallic=0.3, roughness=0.5'), ("note10", 71.8, 151, 7.9, 6, '"note10", color=(0.55, 0.58, 0.64), metallic=0.6, roughness=0.3')]
    station, short = "", []
    for k, (n, w, l, d, r, paint) in enumerate(phones):
        x = dock - 40.5 + 27 * k
        put = f"rot(0, 90, 0) | move({x}, {-71.5 + l / 2}, {top + 26 + w / 2})"
        station += f"""desk_{n} = box({w}, {l}, {d}) | bevel(vertical, {r}, segs=8) | {put} | mat({paint})
desk_{n}_screen = box({w - 3.2}, {l - 3.2}, 0.6, at=(0, 0, {-d / 2})) | bevel(vertical, {r - 1.5}, segs=8) | {put} | mat("phone_off", color=(0.02, 0.02, 0.03), roughness=0.2)
"""
        z = top + 26 + w / 2
        if n != "note10":   # that one's lead is usb_touch
            short.append(f"tube({wire([(x, -86, z), (x, -100, z), (x, -100, top + 13), (x, -60, top + 13)], 10)}, r=1.8) | add(box(7, 16, 11, at=({x}, -80, {z}))) | add(box(11, 12, 7, at=({x}, -61.5, {top + 13})))")
    station += "desk_usb_phones = " + " | add(".join(short[:1] + [q + ")" for q in short[1:]]) + ' | mat("power_grey", color=(0.74, 0.75, 0.77), roughness=0.5)\n'
    screens = ""
    # 27" monitors (61.3 x 36.2 cm), turned towards the chair: a black Redmi 27 NQS on the left, a white MSI Modern MD272UPHW on the right
    for sd, sx, shell in (("l", -1, '"monitor_black", color=(0.07, 0.07, 0.08)'), ("r", 1, '"monitor_white", color=(0.86, 0.86, 0.87)')):
        put = f"rot(0, 0, {mon[sd][2]}) | move({mon[sd][0]}, {mon[sd][1]}, {top + 312})"
        screens += f"""monitor_{sd} = box(613.4, 362.3, 14) | bevel(vertical, 7, segs=4) | rot(90, 0, 0) | move(0, -13, 0) | add(box(300, 26, 220, at=(0, 5, 0))) | {put} | mat({shell}, roughness=0.5)
monitor_{sd}_screen = box(597, 0.8, 336, at=(0, -20.3, 5)) | {put} | mat("desktop_blue", color=(0.03, 0.07, 0.14), emissive=(0.05, 0.16, 0.34), roughness=0.75)
"""
    arms = straps = ""
    joints = {}
    for sd, paint in (("l", '"arm_black", color=(0.07, 0.07, 0.08)'), ("r", '"arm_white", color=(0.84, 0.84, 0.85)')):   # each matches its monitor
        (hx, hy), M, ma, px, (ex, ey) = heads[sd], turned(*mon[sd]), mon[sd][2], posts[sd], (round(c, 1) for c in elbow(sd))
        along = lambda p, q, t: tuple(round(a + (b - a) * t, 1) for a, b in zip(p, q))
        low, high = ((px, 256, top + 75), (ex, ey, top + 265)), ((ex, ey, top + 335), (hx, hy, top + 305))
        arms += f"""monitor_arm_{sd} = post({px}) | mat({paint}, metallic=0.2, roughness=0.5)
monitor_arm_{sd}_low = tube([{low[0]}, {low[1]}], r=18) | add(cyl(22, 54, segs=40, at=({ex}, {ey}, {top + 275}))) | mat({paint}, metallic=0.2, roughness=0.5)
monitor_arm_{sd}_high = cyl(22, 54, segs=40, at=({ex}, {ey}, {top + 331})) | add(tube([{high[0]}, {high[1]}], r=17)) | add(tube([{along(*high, 0.1)}, {along(*high, 0.8)}], r=22)) | mat({paint}, metallic=0.2, roughness=0.5)
monitor_arm_{sd}_head = cyl(24, 50, segs=40, at=({hx}, {hy}, {top + 305})) | add(tube([({hx}, {hy - 2}, {top + 312}), ({M(0, 40)[0]}, {M(0, 40)[1]}, {top + 312})], r=13)) | add(cyl(17, 54, segs=32, at=({M(0, 42)[0]}, {M(0, 42)[1]}, {top + 312}))) | add(box(100, 5, 100) | rot(0, 0, {ma}) | move({M(0, 20)[0]}, {M(0, 20)[1]}, {top + 312})) | mat({paint}, metallic=0.2, roughness=0.5)
"""
        f, o = (-1, "rl"["lr".index(sd)]) if flip else (1, sd)   # the joints, for the viewer to swing the arm about: as they end up
        joints[f"monitor_{o}"] = {"arm": f"monitor_arm_{o}", "post": [f * px, 256], "elbow": [f * ex, ey], "head": [f * hx, hy], "z": [low[0][2], low[1][2], high[0][2], high[1][2]],
                                  "cables": [f"desk_hdmi_{o}", f"desk_power_{o}", "desk_usb_lightbar" if sd == "l" else "desk_aux_soundbar"], "rides": ["desk_lightbar"] if sd == "l" else []}
        for link in (high, low):
            straps += f"{' | add(' if straps else ''}tube([{along(*link, 0.48)}, {along(*link, 0.54)}], r=33){')' if straps else ''}"
    pc_mount = "" if not clean else f"""desk_pc_mount = black(at_pc(box(186, 25, 2, at=[(734, 131, {top - 1.2}), (734, 251, {top - 1.2})]) | add(box(2, 25, 106.2, at=[(642, 131, {top + 50.9}), (826, 131, {top + 50.9}), (642, 251, {top + 50.9}), (826, 251, {top + 50.9})])) | add(box(30, 25, 2, at=[(628, 131, {top + 103}), (840, 131, {top + 103}), (628, 251, {top + 103}), (840, 251, {top + 103})]))))
"""
    src = COMMON + f"""
# ---- d1: the desk room ----
desk_top = walnut(box(1900, 600, 25, at=(0, 0, {top - 15.5})) | bevel(vertical, 8, segs=4))
def metal(m) = m | mat("frame_paint", color=(0.56, 0.57, 0.59), metallic=0.85, roughness=0.35)
# two closed 40 x 40 mm steel end frames and one tie bar, as sold with a basic long desk
def end(x) = box(40, 520, 40, at=(x, 0, {top - 45})) | add(box(40, 520, 40, at=(x, 0, 28))) | add(box(40, 40, {top - 40}, at=[(x, -240, {top / 2 - 5}), (x, 240, {top / 2 - 5})])) | add(cyl(18, 9, segs=24, at=[(x, -225, 4.5), (x, 225, 4.5)]))
desk_frame_l = metal(end(-860))
desk_frame_r = metal(end(860))
desk_beam = metal(box(1680, 20, 40, at=(0, 60, {top - 45})))
# cable trays: two bent steel channels end to end, hung under the back of the top; the back wall is low, so cables drop in from behind
def tray(x, w, s1, s2) = box(w, 112, 2, at=(x, 168, {top - 109})) | add(box(w, 2, 60, at=(x, 113, {top - 80}))) | add(box(w, 2, 50, at=(x, 223, {top - 85})))
  | add(box(30, 2, 84, at=[(s1, 113, {top - 67}), (s2, 113, {top - 67}), (s1, 223, {top - 67}), (s2, 223, {top - 67})])) | mat("tray_white", color=(0.86, 0.86, 0.85), roughness=0.55)
desk_tray_l = tray(-401, 798, -720, -80)
desk_tray_r = tray(396, 788, 100, 590)
# sleeves that hold the leads to the wall sockets against the back of the two back legs
def sleeve(x) = box(40, 24, {top - 235}, at=(x, 274, {top / 2 + 17})) | cut(box(37, 21, {top}, at=(x, 274, {top / 2 + 17}))) | mat("sleeve_grey", color=(0.40, 0.41, 0.43), roughness=0.9)
desk_sleeve_l = sleeve(-855)
desk_sleeve_r = sleeve(860)
# stock J-shaped raceway along the back edge: every run between the desk and the wall lies in it, out of sight
desk_raceway = box(799, 2, 80, at=[(-400, 336.5, {top - 52}), (400, 336.5, {top - 52})]) | add(box(799, 111, 2, at=[(-400, 282, {top - 92}), (400, 282, {top - 92})])) | mat("tray_white", color=(0.86, 0.86, 0.85), roughness=0.55)
desk_switch = box(110, 72, 25, at=(500, 166, {top - 95.5})) | bevel(vertical, 5, segs=3) | mat("dock_grey", color=(0.35, 0.36, 0.39), metallic=0.5, roughness=0.4)
desk_strip_l = box(320, 50, 40, at=(-445, 165, {top - 88})) | bevel(vertical, 6, segs=3) | mat("strip_white", color=(0.88, 0.88, 0.89), roughness=0.5)
desk_strip_r = box(320, 50, 40, at=(-102, 165, {top - 88})) | bevel(vertical, 6, segs=3) | mat("strip_white", color=(0.88, 0.88, 0.89), roughness=0.5)
desk_dock = box(130, 62, 26, at=(315, 169, {top - 95})) | bevel(vertical, 8, segs=4) | mat("dock_grey", color=(0.35, 0.36, 0.39), metallic=0.5, roughness=0.4)
# each 27" monitor hangs on its own North Bayou F80, clamped to the back edge against each end of the soundbar and folded out behind its screen
def post(x) = box(100, 92, 10, at=(x, 256, {top + 5})) | bevel(vertical, 10, segs=4) | add(box(100, 8, 60, at=(x, 304, {top - 20}))) | add(box(60, 60, 6, at=(x, 272, {top - 47}))) | add(cyl(20, 90, segs=32, at=(x, 256, {top + 50}))) | add(cyl(26, 44, segs=40, at=(x, 256, {top + 75})))
{arms}{screens}desk_soundbar = box(813, 65, 58, at=(0, {bar}, {top + 41})) | bevel(vertical, 9, segs=5) | bevel(top_rim, 4, segs=3) | cut(box(795, 6, 45, at=(0, {bar - 32.5}, {top + 38.5}))) | cut(box(780, 1.2, 2, at=(0, {bar + 6}, {top + 70})))
  | add(cyl(9, 13, segs=24, at=[(-365, {bar - 20}, {top + 6}), (365, {bar - 20}, {top + 6}), (-365, {bar + 20}, {top + 6}), (365, {bar + 20}, {top + 6})])) | mat("speaker_metal", color=(0.13, 0.135, 0.145), metallic=0.45, roughness=0.42)
desk_soundbar_grille = box(794, 3, 44, at=(0, {bar - 30.8}, {top + 38.5})) | mat("speaker_grille", color=(0.15, 0.155, 0.165), metallic=0.3, roughness=0.6)
# its display: "AU", the AUX input
desk_soundbar_led = box(4, 1, 1, at=[(-5, {bar - 32.6}, {top + 60}), (-5, {bar - 32.6}, {top + 55}), (5, {bar - 32.6}, {top + 50})]) | add(box(1, 1, 4, at=[(-2.4, {bar - 32.6}, {top + 57.5}), (-2.4, {bar - 32.6}, {top + 52.5}), (-7.6, {bar - 32.6}, {top + 52.5}), (-7.6, {bar - 32.6}, {top + 57.5}), (7.6, {bar - 32.6}, {top + 57.5}), (7.6, {bar - 32.6}, {top + 52.5}), (2.4, {bar - 32.6}, {top + 52.5}), (2.4, {bar - 32.6}, {top + 57.5})])) | mat("glow_white", color=(1.0, 1.0, 1.0), emissive=(0.9, 0.95, 1.0))
# its wired subwoofer, on the floor under the left end of the desk: an open port above a 6.5" driver
desk_sub = box(205, 280, 320, at=(-640, 145, 170)) | bevel(vertical, 3) | cut(box(189, 10, 304, at=(-640, 5, 170))) | cut(cyl(33, 90, segs=48, axis="y", at=(-640, 50, 263))) | cut(cyl(72, 60, segs=64, axis="y", at=(-640, 30, 120)))
  | add(cyl(14, 11, segs=24, at=[(-720, 30, 5), (-560, 30, 5), (-720, 260, 5), (-560, 260, 5)])) | mat("speaker_black", color=(0.07, 0.07, 0.08), roughness=0.7)
desk_sub_front = cyl(84, 5, segs=64, axis="y", at=(-640, 8, 120)) | cut(cyl(72, 9, segs=64, axis="y", at=(-640, 8, 120))) | add(cyl(40, 5, segs=48, axis="y", at=(-640, 8, 263)) | cut(cyl(33, 9, segs=48, axis="y", at=(-640, 8, 263)))) | mat("gloss_black", color=(0.05, 0.05, 0.06), roughness=0.18)
desk_sub_cone = revolve([(0, -4), (71.5, -4), (71.5, 33), (68, 36), (62, 32), (25, 6), (22, 11), (12, 15), (0, 16)], segs=64) | rot(90, 0, 0) | move(-640, 48, 120) | mat("speaker_cone", color=(0.16, 0.16, 0.17), roughness=0.55)
# 21.5" Dell turned upright on its own rotating stand, angled in to carry on the curve of the 27" pair
def at_dell(m) = m | rot(0, 0, {dell[2]}) | move({dell[0]}, {dell[1]}, {top})
# one light bar over the seam of the two 27" monitors: its clip sits on both inner edges, the weight hangs behind
desk_lightbar = cyl(11, 460, segs=32, axis="x", at=(0, {98 + bar_y}, {top + 512})) | add(box(54, 96, 8, at=(0, {152 + bar_y}, {top + 501}))) | add(box(54, 20, 58, at=(0, {195 + bar_y}, {top + 473})) | bevel(vertical, 5, segs=4)) | mat("bar_black", color=(0.09, 0.09, 0.10), roughness=0.45)
desk_lightbar_led = box(430, 9, 1.5, at=(0, {98 + bar_y}, {top + 501})) | mat("glow_white", color=(1.0, 1.0, 1.0), emissive=(1.0, 0.9, 0.74), roughness=0.5)
desk_dell = at_dell(box(288, 14, 488, at=(0, -13, 290)) | add(box(180, 24, 260, at=(0, 6, 290))) | add(box(56, 36, 330, at=(0, 45, 175))) | add(box(90, 16, 90, at=(0, 23, 290))) | add(box(220, 180, 10, at=(0, 40, 5)) | bevel(vertical, 12, segs=4)))
  | mat("monitor_black", color=(0.07, 0.07, 0.08), roughness=0.5)
desk_dell_screen = at_dell(box(268, 0.8, 476, at=(0, -20.3, 292))) | mat("desktop_blue", color=(0.03, 0.07, 0.14), emissive=(0.05, 0.16, 0.34), roughness=0.75)
# 15.6" touch monitor lying back 30 degrees off the desk, so its top edge stays just under the 27" screens
def at_touch(m) = m | rot(30, 0, 0) | move({tx}, 50, {top + 68})
desk_touch = at_touch(box(360, 225, 10) | bevel(vertical, 8, segs=4)) | add(box(240, 100, 8, at=({tx}, 50, {top + 4}))) | add(box(160, 8, 80, at=({tx}, 90, {top + 46}))) | add(box(160, 8, 40, at=({tx}, 20, {top + 27})))
  | mat("touch_grey", color=(0.16, 0.16, 0.18), metallic=0.4, roughness=0.45)
desk_touch_screen = at_touch(box(345, 195, 0.8, at=(0, 5, 5.3))) | mat("desktop_blue", color=(0.03, 0.07, 0.14), emissive=(0.05, 0.16, 0.34), roughness=0.75)
# the 7 x 7 x 4 inch ITX PC
def at_pc(m) = m | move({pc[0]}, {pc[1]}, {pc[2]})
desk_pc = at_pc(box(178, 178, 99, at=(734, 191, {top + 52.5})) | bevel(vertical, 10, segs=5) | add(box(150, 150, 3, at=(734, 191, {top + 1.5})))) | mat("pc_black", color=(0.08, 0.08, 0.09), roughness=0.5)
desk_pc_front = at_pc(box(150, 1, 74, at=(734, 101.8, {top + 48}))) | mat("pc_mesh", color=(0.20, 0.21, 0.23), roughness=0.9)
desk_pc_led = at_pc(box(5, 1, 5, at=(806, 101.8, {top + 93})) | add(box(13, 1, 5, at=[(672, 101.8, {top + 93}), (692, 101.8, {top + 93})]))) | mat("glow_white", color=(1.0, 1.0, 1.0), emissive=(0.9, 0.95, 1.0))
{pc_mount}desk_homepod = sphere(49) | scale(1, 1, 0.98) | move(-565, 157, {top + 41}) | cut(box(200, 200, 40, at=[(-565, 157, {top - 20}), (-565, 157, {top + 104})])) | mat("homepod_grey", color=(0.22, 0.22, 0.24), roughness=1.0)
desk_homepod_top = cyl(22, 1, segs=40, at=(-565, 157, {top + 84.4})) | mat("glow_white", color=(1.0, 1.0, 1.0), emissive=(0.5, 0.6, 0.9))
# the PS4 hangs in two steel straps under the top, its front level with the desk's front edge
def at_ps4(m) = m | move(655, -140.5, {top - 86})
desk_ps4 = at_ps4(box(275, 290, 20, at=(0, 0, 10)) | add(box(255, 280, 6, at=(0, 0, 23))) | add(box(275, 305, 27, at=(0, 0, 39.5)))) | mat("ps4_black", color=(0.06, 0.06, 0.07), roughness=0.4)
desk_ps4_led = at_ps4(box(120, 0.8, 2, at=(-50, -152.7, 28.5))) | mat("ps4_blue", color=(0.3, 0.55, 1.0), emissive=(0.2, 0.45, 1.0))
desk_ps4_mount = black(at_ps4(box(284, 25, 2, at=[(0, -80, -1.2), (0, 90, -1.2)]) | add(box(2, 25, 62.2, at=[(-141, -80, 28.9), (141, -80, 28.9), (-141, 90, 28.9), (141, 90, 28.9)])) | add(box(30, 25, 2, at=[(-155, -80, 59), (155, -80, 59), (-155, 90, 59), (155, 90, 59)]))))
desk_charger = box(42, 30, 22, at=(-355, 165, {top - 56})) | mat("charger_white", color=(0.86, 0.86, 0.87), roughness=0.4)
# stock 4-slot charging station with its charger in the base, left of the touch monitor; the phones' ports and its own face the chair
desk_phone_station = box(116, 130, 26, at=({dock}, 10, {top + 13})) | bevel(vertical, 10, segs=5) | add(box(3, 110, 46, at=[({dock - 54}, 10, {top + 48}), ({dock - 27}, 10, {top + 48}), ({dock}, 10, {top + 48}), ({dock + 27}, 10, {top + 48}), ({dock + 54}, 10, {top + 48})])) | mat("station_black", color=(0.10, 0.10, 0.11), roughness=0.6)
{station}# Huawei Watch GT 4 on the 3-watch podium stand, its charger in the middle cushion
{watch_stand()}
def at_watch(m) = m | rot(0, 0, {watch[2]}) | move({watch[0]}, {watch[1]}, {top})
def on_mid(m) = at_watch(_wh_tilt(m{own}, 1, _wh_zh, _wh_tc))
desk_watch_stand = at_watch(_wh_stand)
desk_watch_cushions = at_watch(_wh_cushion_l | add(_wh_cushion_c) | add(_wh_cushion_r)) | mat("cushion_black", color=(0.13, 0.13, 0.14), roughness=1.0)
desk_watch_charger = on_mid(cyl(19, 8.8, segs=48, axis="y", at=(0, -18.5, 78))) | mat("charger_white", color=(0.86, 0.86, 0.87), roughness=0.4)
desk_watch = on_mid(cyl(23, 10, segs=64, axis="y", at=(0, -28.2, 78)) | add(cyl(3.2, 5, segs=24, axis="x", at=(24, -28.2, 86))) | add(cyl(2.4, 4, segs=24, axis="x", at=(23.5, -28.2, 70)))) | mat("watch_steel", color=(0.62, 0.63, 0.66), metallic=0.85, roughness=0.3)
desk_watch_bezel = on_mid(cyl(21.6, 1.2, segs=64, axis="y", at=(0, -33.6, 78))) | mat("gloss_black", color=(0.05, 0.05, 0.06), roughness=0.18)
desk_watch_screen = on_mid(cyl(18.2, 0.5, segs=64, axis="y", at=(0, -34.4, 78))) | mat("phone_screen", color=(0.03, 0.05, 0.12), roughness=0.75)
def loop(a, b, f) = [(-(a * sin(2 * pi * k / 64)), _wh_mn(b * cos(2 * pi * k / 64), f)) for k in range(64)]
desk_watch_strap = on_mid(extrude2d(loop(33.8, 24.8, 16.8), 0, 22) | cut(extrude2d(loop(31.3, 22.3, 14.3), -1, 23)) | rot(0, 90, 0) | move(-11, 0, 78)) | mat("strap_brown", color=(0.30, 0.18, 0.11), roughness=0.8)
# two more watches on the side cushions: plain 41 mm analog mocks, models not known yet
def on_side(m, i) = at_watch(_wh_tilt(m{own} | move(_wh_bx(i), 0, _wh_zl), i, _wh_zl, 30))
def analog(i) = on_side(cyl(20.5, 9, segs=64, axis="y", at=(0, -26.6, 0)) | bevel(outer_rim, 1.2) | add(cyl(2.6, 4, segs=24, axis="x", at=(22, -26.6, 0))), i)
def dial(i) = on_side(cyl(18, 0.5, segs=64, axis="y", at=(0, -31.3, 0)), i)
def band(i) = on_side(extrude2d(loop(33.8, 24.8, 16.8), 0, 20) | cut(extrude2d(loop(31.3, 22.3, 14.3), -1, 21)) | rot(0, 90, 0) | move(-10, 0, 0), i)
desk_watch_2 = analog(0) | mat("watch_steel", color=(0.62, 0.63, 0.66), metallic=0.85, roughness=0.3)
desk_watch_2_dial = dial(0) | mat("dial", color=(0.9, 0.9, 0.88), roughness=0.6)
desk_watch_2_strap = band(0) | mat("strap_black", color=(0.09, 0.09, 0.10), roughness=0.8)
desk_watch_3 = analog(2) | mat("watch_steel", color=(0.62, 0.63, 0.66), metallic=0.85, roughness=0.3)
desk_watch_3_dial = dial(2) | mat("dial", color=(0.9, 0.9, 0.88), roughness=0.6)
desk_watch_3_strap = band(2) | mat("strap_navy", color=(0.10, 0.15, 0.27), roughness=0.8)
# 55" TV on the wall over the monitors, on a tilting mount, leaning 8 degrees down to the chair
# set for the chair (eyes about 1.17 m up, 86 cm away): as low as the light bar lets you see all of it, leaning 15 degrees
def at_tv(m) = m | rot(15, 0, 0) | move(0, 202, {top + 895})
desk_tv = at_tv(box(1232, 25, 714)) | mat("tv", color=(0.06, 0.06, 0.07), metallic=0.2, roughness=0.3)
desk_tv_screen = at_tv(box(1212, 0.8, 690, at=(0, -12.9, 4))) | mat("desktop_blue", color=(0.03, 0.07, 0.14), emissive=(0.05, 0.16, 0.34), roughness=0.75)
desk_tv_led = at_tv(box(1080, 3, 10, at=[(0, 14, 280), (0, 14, -280)]) | add(box(10, 3, 570, at=[(-535, 14, 0), (535, 14, 0)]))) | mat("led", color=(1.0, 0.93, 0.80), roughness=0.4)
desk_tv_mount = black(at_tv(box(28, 10, 400, at=[(-150, 17.5, 0), (150, 17.5, 0)])) | add(box(460, 4, 200, at=(0, 338, {top + 895}))) | add(box(8, 126, 60, at=[(-150, 274, {top + 925}), (150, 274, {top + 925})])))
desk_tv_channel = box(60, 18, 590, at=(0, 331, {top + 285})) | cut(box(54, 14, 600, at=(0, 331, {top + 285}))) | mat("channel_white", color=(0.86, 0.86, 0.85), roughness=0.6)
# Velcro straps: two round each monitor arm with its cables, two round the Dell's column
desk_straps_arms = {straps} | mat("velcro_black", color=(0.10, 0.10, 0.11), roughness=1.0)
desk_straps_laptop = box(50, 58, 12, at=[({mac_post}, 259, {top + 60}), ({mac_post}, 259, {top + 125})]) | mat("velcro_black", color=(0.10, 0.10, 0.11), roughness=1.0)
desk_straps_dell = at_dell(box(60, 52, 12, at=[(0, 51, 80), (0, 51, 180)])) | mat("velcro_black", color=(0.10, 0.10, 0.11), roughness=1.0)
desk_mat = box(1898, 598, 3, at=(0, 0, {top - 1.5})) | bevel(vertical, 8, segs=4) | mat("pad_grey", color=(0.25, 0.25, 0.26), roughness=1.0)
# Lofree Flow Lite84, white: 316.8 x 138 x 23.5 mm, volume roller at the top right
desk_keyboard = box(316.8, 138, 13, at=(0, -190, {top + 6.5})) | bevel(vertical, 9, segs=5) | add(cyl(5, 26, segs=32, axis="x", at=(134, -130.5, {top + 13}))) | mat("keyboard_white", color=(0.80, 0.80, 0.80), roughness=0.55)
desk_keyboard_keys = {keys} | mat("keycap", color=(0.86, 0.87, 0.89), roughness=0.7)
# Logitech MX Master 3, 125 x 84 x 51 mm: high back, thumb rest on the left, steel wheels
def at_mouse(m) = m | move(262, -180, {top})
desk_mouse = at_mouse(sphere(50) | scale(0.62, 1.25, 0.88) | move(11, 0, 7) | add(sphere(50) | scale(0.62, 0.86, 0.44) | move(-11, -4, 5)) | cut(box(200, 200, 60, at=(0, 0, -30))) | cut(box(9, 34, 40, at=(11, 43, 40)))) | mat("mouse_graphite", color=(0.13, 0.13, 0.14), roughness=0.6)
desk_mouse_wheel = at_mouse(cyl(12, 7, axis="x", segs=48, at=(11, 38, 34)) | add(cyl(7.5, 9, axis="z", segs=40, at=(-15, 14, 25)))) | mat("wheel_steel", color=(0.60, 0.61, 0.64), metallic=0.85, roughness=0.3)
desk_mouse_keys = at_mouse(box(4, 15, 5, at=[(-17, -6, 29), (-17, -23, 28)]) | bevel(vertical, 1.5)) | mat("mouse_dark", color=(0.05, 0.05, 0.06), roughness=0.5)
# the MacBook, open on the tray of its own arm: clamped at the right end (narrow foot, so it misses the leg frame), swung in over the PC
desk_laptop_arm = black(box(80, 92, 10, at=({mac_post}, 256, {top + 5})) | bevel(vertical, 10, segs=4) | add(box(80, 8, 60, at=({mac_post}, 304, {top - 20}))) | add(box(56, 60, 6, at=({mac_post}, 272, {top - 47}))) | add(cyl(20, 160, segs=32, at=({mac_post}, 256, {top + 85})))
  | add(cyl(27, 50, segs=40, at=({mac_post}, 256, {top + 145}))) | add(tube([({mac_post}, 256, {top + 145}), ({mac_head[0]}, {mac_head[1]}, {top + 145})], r=17)) | add(cyl(24, 40, segs=40, at=({mac_head[0]}, {mac_head[1]}, {top + 145}))) | add(cyl(16, 30, segs=32, at=({mac_head[0]}, {mac_head[1]}, {top + 170})))
  | add(box(300, 230, 4, at=(0, 0, -2)) | add(box(300, 4, 14, at=(0, -117, 3))) | rot(0, 0, {mac[2]}) | move({mac[0]}, {mac[1]}, {top + 187})))
def at_mac(m) = m{own} | rot(0, 0, {mac[2]}) | move({mac[0]}, {mac[1]}, {top + 187.2})
def lid(m) = m | rot(-15, 0, 0) | move(0, 116, 7)
desk_laptop = at_mac(box(340.4, 230, 7, at=(0, 2, 3.5)) | bevel(vertical, 12, segs=6) | add(lid(box(340.4, 4.5, 232, at=(0, 0, 116))))) | mat("aluminium", color=(0.50, 0.52, 0.55), metallic=0.5, roughness=0.5)
desk_laptop_keys = at_mac(box(280, 104, 0.6, at=(0, 42, 7.3))) | mat("keycap_black", color=(0.06, 0.06, 0.07), roughness=0.7)
desk_laptop_caps = at_mac(box(17, 16, 0.8, at=[{caps}]) | add(box(95, 16, 0.8, at=(-16, -1, 7.9)))) | mat("cap_black", color=(0.13, 0.13, 0.14), roughness=0.6)
desk_laptop_pad = at_mac(box(130, 76, 0.3, at=(0, -64, 7.1)) | bevel(vertical, 6, segs=3)) | mat("aluminium", color=(0.42, 0.44, 0.47), metallic=0.5, roughness=0.35)
desk_laptop_screen = at_mac(lid(box(328, 0.8, 214, at=(0, -2.7, 119)))) | mat("desktop_blue", color=(0.03, 0.07, 0.14), emissive=(0.05, 0.16, 0.34), roughness=0.75)
{leads}# a plain office chair, turned a little
def spoke(a) = box(300, 42, 26, at=(150, 0, 82)) | add(cyl(28, 44, axis="y", segs=24, at=(290, 0, 28))) | add(cyl(9, 40, segs=16, at=(290, 0, 62))) | rot(0, 0, a)
# PS4 controller resting on its charger, right of the mouse pad's middle
def at_pad(m) = m{own} | rot(35, 0, 0) | move({pad[0]}, {pad[1]}, {top + 46})
desk_pad = at_pad(box(136, 62, 32) | bevel(vertical, 24, segs=8) | bevel(top_rim, 6) | add(sphere(23) | scale(0.85, 1.9, 0.66) | rot(0, 0, -12) | move(-54, -28, -2)) | add(sphere(23) | scale(0.85, 1.9, 0.66) | rot(0, 0, 12) | move(54, -28, -2))) | mat("pad_black", color=(0.07, 0.07, 0.08), roughness=0.55)
desk_pad_keys = at_pad(cyl(9, 12, segs=32, at=[(-27, -14, 19), (27, -14, 19)]) | add(box(50, 24, 2, at=(0, 13, 16.6))) | add(box(20, 6, 3, at=(-46, 8, 16.5))) | add(box(6, 20, 3, at=(-46, 8, 16.5))) | add(cyl(3.6, 3, segs=20, at=[(46, 16, 16.5), (46, 0, 16.5), (38, 8, 16.5), (54, 8, 16.5)]))) | mat("pad_keys", color=(0.24, 0.25, 0.27), roughness=0.6)
desk_pad_dock = box(84, 60, 14, at=({pad[0]}, {pad[1] + 4}, {top + 7})) | bevel(vertical, 14, segs=6) | add(box(60, 16, 40, at=({pad[0]}, {pad[1] + 24}, {top + 30})) | bevel(vertical, 5, segs=3)) | mat("dock_black", color=(0.12, 0.12, 0.13), roughness=0.5)
# TV and soundbar remotes in a holder against the PC's left side
desk_remotes = box(26, 74, 62, at=(631, 141, {top + 51})) | cut(box(19, 30, 62, at=[(631, 123, {top + 54}), (631, 159, {top + 54})])) | move({rem[0]}, {rem[1]}, {rem[2]}) | mat("tray_white", color=(0.86, 0.86, 0.85), roughness=0.55)
desk_remotes_set = box(15, 27, 130, at=(631, 123, {top + 89})) | add(box(14, 25, 105, at=(631, 159, {top + 76}))) | bevel(vertical, 4) | move({rem[0]}, {rem[1]}, {rem[2]}) | mat("remote_black", color=(0.06, 0.06, 0.07), roughness=0.5)
desk_mug = cyl(40, 92, segs=64, at=({mug[0]}, {mug[1]}, {top + 51})) | cut(cyl(36, 92, segs=64, at=({mug[0]}, {mug[1]}, {top + 57}))) | add(torus(24, 5) | rot(90, 0, 0) | move({mug[0] + 42}, {mug[1]}, {top + 52}) | cut(cyl(38, 120, segs=64, at=({mug[0]}, {mug[1]}, {top + 52})))) | mat("mug_blue", color=(0.20, 0.31, 0.38), roughness=0.4)
desk_mug_coffee = cyl(36.5, 2, segs=64, at=({mug[0]}, {mug[1]}, {top + 80})) | mat("coffee", color=(0.10, 0.05, 0.03), roughness=0.25)
desk_coaster = cyl(50, 5, segs=64, at=({mug[0]}, {mug[1]}, {top + 2.5})) | mat("cork", color=(0.52, 0.36, 0.22), roughness=1.0)
desk_footrest = box(450, 320, 16) | bevel(vertical, 24, segs=6) | rot(12, 0, 0) | move(0, -60, 78) | add(box(400, 20, 44, at=(0, -180, 22))) | add(box(400, 20, 94, at=(0, 60, 47))) | mat("rest_black", color=(0.10, 0.10, 0.11), roughness=0.8)
def sit(m) = m | rot(0, 0, 28) | move(150, -700, 1.5)
chair = sit(spoke(18) | add(spoke(90)) | add(spoke(162)) | add(spoke(234)) | add(spoke(306)) | add(cyl(28, 300, segs=32, at=(0, 0, 240))) | add(box(260, 300, 30, at=(0, 0, 402)))
  | add(box(60, 24, 330, at=(0, -262, 540))) | add(box(60, 130, 20, at=(0, -205, 400)))
  | add(box(24, 40, 230, at=[(-268, -20, 520), (268, -20, 520)])) | add(box(120, 40, 14, at=[(-215, -20, 408), (215, -20, 408)])) | add(box(76, 260, 26, at=[(-268, 0, 645), (268, 0, 645)]) | bevel(vertical, 22)))
  | mat("chair_black", color=(0.09, 0.09, 0.10), roughness=0.6)
chair_seat = sit(box(500, 480, 70, at=(0, 0, 452)) | bevel(vertical, 90, segs=8) | bevel(top_rim, 16) | add(box(450, 560, 46) | bevel(vertical, 90, segs=8) | bevel(top_rim, 14) | rot(90, 0, 0) | rot(8, 0, 0) | move(0, -262, 850)) | add(box(380, 150, 26) | bevel(vertical, 50, segs=8) | bevel(bottom_rim, 9) | rot(98, 0, 0) | move(0, -226, 745)))
  | mat("chair_fabric", color=(0.24, 0.26, 0.30), roughness=1.0)
"""
    if flip:   # everything but the keyboard, mouse and floor things; the names then follow the side things end up on
        src = re.sub(r"^((?:desk|monitor)_(?!keyboard|mouse|mat\b)\w+ = .*(?:\n  \|.*)*)", r"\1 | scale(-1, 1, 1)", src, flags=re.M)
        src = re.sub(r"^((?:monitor|monitor_arm|desk_(?:frame|tray|sleeve|hdmi|power|strip))_)([lr])(?=_(?:screen|low|high|head) =| =)", lambda m: m[1] + "rl"["lr".index(m[2])], src, flags=re.M)
    return f"# arms: {json.dumps(joints)}\n" + src


for name, fn in (("v23", v23), ("v24", v24), ("v25", v25), ("d1", d1), *((f"d1-{k}", lambda k=k: d1(k)) for k in ("mirror", "clean", "gaming", "work"))):
    (here / f"tv_stand_{name}.forma").write_text(fn())
    print("wrote", f"tv_stand_{name}.forma")
