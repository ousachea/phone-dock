"""Writes tv_stand_v23.forma (A-frame with a walnut cabinet), tv_stand_v24.forma (A-frame with a pegboard)
and tv_stand_v25.forma (wall stand with slot-in add-ons).

The A-frames are black powder-coated round-tube frames on casters, built from common parts: Ø32 / Ø28 steel tube,
walnut board, a store-bought universal flat TV wall-mount kit, M6 bolts. The tube bends are rounded here
(fillet) because the forma language has no bend primitive.
Run: python3 gen_styles.py
"""
import math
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


for name, fn in (("v23", v23), ("v24", v24), ("v25", v25)):
    (here / f"tv_stand_{name}.forma").write_text(fn())
    print("wrote", f"tv_stand_{name}.forma")
