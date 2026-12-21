"""Writes tv_stand_v23.forma (A-frame with a walnut cabinet) and tv_stand_v24.forma (A-frame with a pegboard).

Both are black powder-coated round-tube frames on casters, built from common parts: Ø32 / Ø28 steel tube,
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


for name, fn in (("v23", v23), ("v24", v24)):
    (here / f"tv_stand_{name}.forma").write_text(fn())
    print("wrote", f"tv_stand_{name}.forma")
