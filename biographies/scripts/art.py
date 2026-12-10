"""写意花枝、印章、页边小画。输出 SVG 字符串，颜色全部走 class，由页面 CSS 着色。"""
import math, random, re

def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])

def sample(segs, n=40):
    pts = []
    for k, (p0, p1, p2, p3) in enumerate(segs):
        for i in range(n + (1 if k == len(segs) - 1 else 0)):
            pts.append(bez(p0, p1, p2, p3, i / n))
    return pts

def brush(segs, w0, w1, rnd, wobble=.16, n=36):
    """把一条三次曲线画成两头粗细不同的毛笔笔触（填充多边形）。"""
    pts = sample(segs, n)
    N = len(pts)
    L, R = [], []
    ph = rnd.uniform(0, 6)
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, N - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        t = i / (N - 1)
        w = (w0 + (w1 - w0) * t ** .75) * (1 + wobble * math.sin(ph + t * 17) * (1 - t * .5))
        if i == 0: w *= .82
        if i == N - 1: w *= .35
        L.append((x + nx * w / 2, y + ny * w / 2)); R.append((x - nx * w / 2, y - ny * w / 2))
    poly = L + R[::-1]
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in poly) + "Z"

def petal_path(cx, cy, ang, r, rnd):
    """一片梅花瓣：圆润的扇形，边缘略不规则。"""
    pts = []
    k = 14
    for i in range(k + 1):
        a = ang - 1.05 + 2.1 * i / k
        rr = r * (.92 + .1 * math.sin(i * 1.3 + rnd.uniform(0, 3)))
        pts.append((cx + math.cos(a) * rr * .2, cy + math.sin(a) * rr * .2))
    # 外缘
    out = []
    ox, oy = cx + math.cos(ang) * r * .62, cy + math.sin(ang) * r * .62
    for i in range(k + 1):
        a = ang - 1.7 + 3.4 * i / k
        rr = r * .5 * (.94 + .08 * math.sin(i * 2.1 + rnd.uniform(0, 3)))
        out.append((ox + math.cos(a) * rr, oy + math.sin(a) * rr))
    p0 = (cx + math.cos(ang - .55) * r * .12, cy + math.sin(ang - .55) * r * .12)
    p1 = (cx + math.cos(ang + .55) * r * .12, cy + math.sin(ang + .55) * r * .12)
    d = f"M{f(p0[0])} {f(p0[1])} L" + " L".join(f"{f(x)} {f(y)}" for x, y in out) + f" L{f(p1[0])} {f(p1[1])}Z"
    return d

def blossom(x, y, r, rnd, kind="full", rot=None, cls="bloom"):
    rot = rnd.uniform(0, 6.28) if rot is None else rot
    g = [f'<g transform="translate({f(x)} {f(y)})"><g class="{cls}">']
    if kind == "full":
        for i in range(5):
            a = rot + i * 2 * math.pi / 5 + rnd.uniform(-.12, .12)
            g.append(f'<path class="petal" d="{petal_path(0, 0, a, r * rnd.uniform(.92, 1.06), rnd)}"/>')
        for i in range(5):
            a = rot + (i + .5) * 2 * math.pi / 5
            g.append(f'<path class="petal-vein" d="M0 0 L{f(math.cos(a)*r*.22)} {f(math.sin(a)*r*.22)}"/>')
        n = 11
        for i in range(n):
            a = rot + i * 2 * math.pi / n + rnd.uniform(-.15, .15)
            l = r * rnd.uniform(.42, .62)
            ex, ey = math.cos(a) * l, math.sin(a) * l
            g.append(f'<path class="stamen" d="M0 0 Q{f(ex*.5+rnd.uniform(-1,1))} {f(ey*.5+rnd.uniform(-1,1))} {f(ex)} {f(ey)}"/><circle class="anther" cx="{f(ex)}" cy="{f(ey)}" r="{f(r*.04+.45)}"/>')
        g.append(f'<circle class="pistil" r="{f(r*.15)}"/>')
    elif kind == "side":
        for i, a in enumerate((-1.0, 0, 1.0)):
            g.append(f'<path class="petal" d="{petal_path(0, 0, rot + a * .62, r * (1 if a == 0 else .88), rnd)}"/>')
        for i in range(5):
            a = rot + rnd.uniform(-.7, .7)
            l = r * rnd.uniform(.7, .95)
            ex, ey = math.cos(a) * l, math.sin(a) * l
            g.append(f'<path class="stamen" d="M0 0 L{f(ex)} {f(ey)}"/><circle class="anther" cx="{f(ex)}" cy="{f(ey)}" r="{f(r*.04+.45)}"/>')
        for a in (-.5, .5):
            ca = rot + math.pi + a
            g.append(f'<ellipse class="sepal" cx="{f(math.cos(ca)*r*.18)}" cy="{f(math.sin(ca)*r*.18)}" rx="{f(r*.22)}" ry="{f(r*.12)}" transform="rotate({f(math.degrees(ca))} {f(math.cos(ca)*r*.18)} {f(math.sin(ca)*r*.18)})"/>')
    else:  # bud
        g.append(f'<ellipse class="bud" rx="{f(r*.42)}" ry="{f(r*.5)}" transform="rotate({f(math.degrees(rot)+90)})"/>')
        ca = rot + math.pi
        for a in (-.6, 0, .6):
            sx, sy = math.cos(ca + a) * r * .35, math.sin(ca + a) * r * .35
            g.append(f'<circle class="sepal" cx="{f(sx)}" cy="{f(sy)}" r="{f(r*.14)}"/>')
    g.append("</g></g>")
    return "".join(g)

def defs(px):
    return f'''<defs>
<radialGradient id="{px}-pg" cx=".5" cy=".5" r=".7"><stop offset="0" class="pg0"/><stop offset=".55" class="pg1"/><stop offset="1" class="pg2"/></radialGradient>
<filter id="{px}-dry" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".7 .035" numOctaves="2" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -6 0 0 0 4.5" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in" result="c"/><feTurbulence type="fractalNoise" baseFrequency=".06" numOctaves="2" seed="9" result="w"/><feDisplacementMap in="c" in2="w" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="{px}-wash" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".08" numOctaves="2" seed="2" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/><feGaussianBlur in="d" stdDeviation=".35"/></filter>
</defs>'''

# ---------------------------------------------------------------- 封面花枝
def cover_branch():
    rnd = random.Random(21)
    px = "cb"
    trunk = [((168, 640), (150, 545), (206, 470), (178, 388)), ((178, 388), (152, 306), (116, 262), (134, 176)), ((134, 176), (146, 116), (128, 70), (116, 26))]
    branches = [
        ([((176, 432), (138, 404), (96, 376), (72, 316)), ((72, 316), (62, 290), (54, 268), (40, 250))], 6.5, 1.1),
        ([((150, 306), (198, 286), (238, 254), (256, 200)), ((256, 200), (264, 176), (276, 160), (294, 148))], 5.5, 1),
        ([((137, 210), (108, 190), (88, 160), (80, 114))], 4, 1),
        ([((100, 370), (106, 356), (112, 346), (122, 336))], 2.4, .8),
        ([((236, 250), (240, 240), (240, 232), (238, 222))], 2.2, .8),
        ([((131, 128), (140, 114), (148, 104), (156, 92))], 2.2, .8),
        ([((121, 64), (112, 56), (104, 50), (96, 44))], 2, .7),
        ([((188, 540), (210, 526), (226, 510), (232, 488))], 3.2, .8),
    ]
    strokes = [f'<path d="{brush(trunk, 21, 2, rnd, n=34)}"/>']
    for segs, w0, w1 in branches:
        strokes.append(f'<path d="{brush(segs, w0 * 1.45, w1 * 1.2, rnd, n=26)}"/>')
    dots = []
    for x, y, s in [(176, 470, 2.6), (186, 452, 1.8), (160, 330, 2.2), (147, 318, 1.6), (132, 236, 2), (82, 330, 1.6), (232, 268, 1.6), (130, 150, 1.4), (172, 560, 2.2), (162, 590, 1.6)]:
        dots.append(f'<ellipse class="moss" cx="{x}" cy="{y}" rx="{f(s*1.3)}" ry="{f(s*.8)}" transform="rotate({rnd.randint(-40,40)} {x} {y})"/>')
    flowers = [
        (116, 30, 15, "full", "bloom b1"), (156, 90, 9, "bud", "bloom"), (96, 44, 9, "side", "bloom"),
        (128, 112, 10, "side", "bloom"), (80, 112, 8, "bud", "bloom"), (72, 316, 14, "full", "bloom b2"),
        (40, 250, 8, "bud", "bloom"), (122, 336, 10, "side", "bloom"), (256, 200, 13, "full", "bloom b3"),
        (294, 148, 8, "bud", "bloom"), (238, 222, 9, "side", "bloom"), (178, 388, 9, "full", "bloom"),
        (232, 488, 11, "full", "bloom b2"), (210, 524, 7, "bud", "bloom"), (60, 290, 6, "bud", "bloom"),
    ]
    fl = [blossom(x, y, r * 1.35, rnd, k, cls=c) for x, y, r, k, c in flowers]
    fall = (f'<g class="petal-fall"><path class="petal" d="{petal_path(0, 0, 1.2, 11, rnd)}"/></g>'
            f'<g class="petal-fall pf2"><path class="petal" d="{petal_path(0, 0, 2.6, 9, rnd)}"/></g>')
    return (f'<svg viewBox="0 0 320 640" role="img" class="ink-art" style="--pg:url(#{px}-pg)">{defs(px)}'
            f'<g class="branch" filter="url(#{px}-dry)">{"".join(strokes)}</g>'
            f'<g class="moss-dots">{"".join(dots)}</g>'
            f'<g class="blooms" filter="url(#{px}-wash)">{"".join(fl)}</g>'
            f'<g class="falling">{fall}</g></svg>')

# ---------------------------------------------------------------- 小花（入口）
def small_flower(px="gf"):
    rnd = random.Random(5)
    return (f'<svg class="gate-flower ink-art" viewBox="0 0 120 120" aria-hidden="true" style="--pg:url(#{px}-pg)">{defs(px)}'
            f'<g class="branch" filter="url(#{px}-dry)"><path d="{brush([((118, 112), (100, 104), (84, 92), (70, 74))], 5, 1, rnd)}"/><path d="{brush([((96, 100), (100, 88), (98, 80), (92, 72))], 2.2, .7, rnd)}"/></g>'
            f'<g class="blooms" filter="url(#{px}-wash)">{blossom(58, 58, 26, rnd, "full", rot=-.4, cls="bloom b1")}{blossom(92, 70, 6, rnd, "bud")}</g></svg>')

# ---------------------------------------------------------------- 日记页题图：一枝斜出
def diary_sprig(px="ds", buds_only=False):
    rnd = random.Random(8 if not buds_only else 13)
    main = [((300, 8), (250, 40), (200, 70), (150, 120)), ((150, 120), (118, 152), (90, 170), (40, 182))]
    s = [f'<path d="{brush(main, 9, 1.2, rnd)}"/>',
         f'<path d="{brush([((214, 62), (206, 88), (196, 102), (182, 118))], 3, .8, rnd)}"/>',
         f'<path d="{brush([((128, 140), (130, 160), (126, 178), (118, 192))], 2.6, .7, rnd)}"/>',
         f'<path d="{brush([((96, 166), (86, 150), (80, 140), (70, 136))], 2.2, .7, rnd)}"/>']
    if buds_only:
        fl = [blossom(40, 182, 9, rnd, "bud"), blossom(182, 118, 8, rnd, "bud"), blossom(118, 192, 8, rnd, "bud"),
              blossom(70, 136, 7, rnd, "bud"), blossom(150, 120, 6, rnd, "bud"), blossom(250, 40, 7, rnd, "bud"),
              blossom(96, 166, 10, rnd, "side", cls="bloom b1")]
    else:
        fl = [blossom(40, 182, 15, rnd, "full", cls="bloom b1"), blossom(182, 118, 12, rnd, "full", cls="bloom b2"),
              blossom(118, 192, 9, rnd, "side"), blossom(70, 136, 7, rnd, "bud"), blossom(150, 120, 6, rnd, "bud"),
              blossom(250, 40, 10, rnd, "side"), blossom(226, 56, 6, rnd, "bud")]
    fl = [re.sub(r'<g transform="translate\(([\d.]+) ([\d.]+)\)">', lambda m: f'<g transform="translate({m.group(1)} {m.group(2)}) scale(1.45)">', x) for x in fl]
    return (f'<svg class="sprig ink-art" viewBox="0 0 320 220" aria-hidden="true" style="--pg:url(#{px}-pg)">{defs(px)}'
            f'<g class="branch" filter="url(#{px}-dry)">{"".join(s)}</g>'
            f'<g class="blooms" filter="url(#{px}-wash)">{"".join(fl)}</g></svg>')

# ---------------------------------------------------------------- 印章
def seal(text, px):
    a, b = text[0], text[1]
    return (f'<svg class="seal" viewBox="0 0 44 76" role="img" aria-label="印：{text}"><defs><filter id="{px}-stone" x="-5%" y="-5%" width="110%" height="110%">'
            f'<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="11" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -3 2.6" result="m"/>'
            f'<feComposite in="SourceGraphic" in2="m" operator="in" result="c"/>'
            f'<feTurbulence type="fractalNoise" baseFrequency=".12" seed="3" result="w"/><feDisplacementMap in="c" in2="w" scale="2" xChannelSelector="R" yChannelSelector="G"/></filter></defs>'
            f'<g filter="url(#{px}-stone)"><rect class="seal-bg" x="2" y="2" width="40" height="72" rx="4"/><rect class="seal-in" x="5.5" y="5.5" width="33" height="65" rx="2.5"/>'
            f'<text class="seal-tx" x="22" y="34" text-anchor="middle">{a}</text><text class="seal-tx" x="22" y="63" text-anchor="middle">{b}</text></g></svg>')

# ---------------------------------------------------------------- 页边小画（48×48，线描，朱红点染）
ICONS = {
 "pen": '<path d="M34 8 L40 14 L20 34 L12 36 L14 28 Z"/><path d="M30 12 L36 18"/><path d="M14 28 L20 34"/><path class="o-dot" d="M12 36 L9 39"/><path d="M8 41 Q16 38 22 41 T36 40"/>',
 "ring": '<ellipse cx="24" cy="31" rx="13" ry="10"/><ellipse cx="24" cy="31.5" rx="9.5" ry="6.8"/><path class="o-fill" d="M19 18 L24 11 L29 18 L24 23 Z"/><path d="M19 18 L29 18"/><path d="M33 9 L35 6 M36 12 L39 11 M14 10 L12 7"/>',
 "letter": '<path d="M7 15 H41 V37 H7 Z"/><path d="M7 15 L24 28 L41 15"/><path d="M7 37 L19 26 M41 37 L29 26"/><circle class="o-fill" cx="24" cy="28" r="3.2"/>',
 "printer": '<path d="M14 9 H34 V20 H14 Z"/><path d="M8 20 H40 Q42 20 42 22 V33 H6 V22 Q6 20 8 20 Z"/><path d="M14 30 H34 V42 H14 Z"/><path d="M18 35 H30 M18 38.5 H26"/><circle class="o-fill" cx="36" cy="25" r="1.6"/>',
 "cake": '<path d="M9 27 H39 V40 H9 Z"/><path d="M9 27 Q12.5 32 16 27 Q19.5 32 23 27 Q26.5 32 30 27 Q33.5 32 39 27"/><path d="M24 26 V17"/><path class="o-fill" d="M24 9 Q27.5 13 24 16 Q20.5 13 24 9 Z"/><path d="M6 40 H42"/>',
 "bagel": '<ellipse cx="24" cy="27" rx="17" ry="12"/><ellipse cx="24" cy="25" rx="5.5" ry="3.2"/><path d="M11 22 Q24 14 37 22"/><path class="o-dot" d="M15 27 l1 .6 M30 29 l1 -.6 M22 33 l1 .4 M33 24 l.8 .8 M18 31 l.6 .9"/>',
 "powerbank": '<rect x="15" y="7" width="18" height="32" rx="4"/><path class="o-fill" d="M25 14 L19 24 H24 L22 32 L29 21 H24 Z"/><path d="M24 39 Q24 44 30 44 H40"/>',
 "flag": '<path d="M13 6 V43"/><path d="M13 8 H37 L33 15 L37 22 H13"/><path class="o-fill" d="M13 8 H19 V15 H13 Z M25 8 H31 V15 H25 Z M19 15 H25 V22 H19 Z"/><path d="M6 43 H42" stroke-dasharray="3 3"/>',
 "moon": '<path class="o-fill" d="M30 8 A11 11 0 1 0 38 26 A9 9 0 1 1 30 8 Z"/><path d="M6 34 Q12 31 18 34 T30 34 T42 34"/><path d="M10 40 Q16 37 22 40 T34 40"/>',
 "calendar": '<rect x="8" y="11" width="32" height="29" rx="2"/><path d="M8 19 H40 M16 7 V14 M32 7 V14"/><path d="M14 25 H18 M22 25 H26 M30 25 H34 M14 31 H18 M22 31 H26 M14 36 H18"/><rect class="o-fill" x="29.5" y="29.5" width="5" height="4"/>',
 "ticket": '<path d="M6 14 H42 V20 A4 4 0 0 0 42 28 V34 H6 V28 A4 4 0 0 0 6 20 Z"/><path d="M30 14 V34" stroke-dasharray="2.5 2.5"/><path class="o-fill" d="M17 19 L18.6 22.4 L22 22.8 L19.4 25.2 L20.2 28.6 L17 26.8 L13.8 28.6 L14.6 25.2 L12 22.8 L15.4 22.4 Z"/>',
 "sofa": '<path d="M11 24 V15 Q11 12 14 12 H34 Q37 12 37 15 V24"/><path d="M6 22 Q6 20 8 20 Q11 20 11 23 V30 H37 V23 Q37 20 40 20 Q42 20 42 22 V35 H6 Z"/><path d="M10 35 V40 M38 35 V40"/><path class="o-fill" d="M17 23 Q20 19 24 23 Q20 27 17 23 Z"/>',
 "tube": '<path d="M12 12 H36 L32 38 H16 Z"/><path d="M12 12 V9 H36 V12"/><path d="M14.5 9 V12 M18 9 V12 M21.5 9 V12 M25 9 V12 M28.5 9 V12 M32 9 V12"/><path d="M20 38 V43 H28 V38"/><path class="o-fill" d="M24 30 Q19 24 22 17 Q25 24 24 30 Z"/><path d="M24 30 Q28 25 29 20"/>',
 "flower": '<path d="M24 26 Q22 36 25 44"/><path d="M24 36 Q30 33 32 36 Q28 39 24 36"/><g class="o-fill"><circle cx="24" cy="12" r="5"/><circle cx="31.5" cy="17.5" r="5"/><circle cx="28.6" cy="26" r="5"/><circle cx="19.4" cy="26" r="5"/><circle cx="16.5" cy="17.5" r="5"/></g><circle cx="24" cy="20" r="2.4"/>',
 "wish": '<path d="M12 16 L13.4 19 L16.6 19.4 L14.2 21.6 L14.8 24.8 L12 23.2 L9.2 24.8 L9.8 21.6 L7.4 19.4 L10.6 19 Z"/><path d="M24 10 L25.4 13 L28.6 13.4 L26.2 15.6 L26.8 18.8 L24 17.2 L21.2 18.8 L21.8 15.6 L19.4 13.4 L22.6 13 Z"/><path class="o-fill" d="M36 16 L37.6 19.4 L41.4 19.8 L38.6 22.4 L39.4 26.2 L36 24.3 L32.6 26.2 L33.4 22.4 L30.6 19.8 L34.4 19.4 Z"/><path d="M8 36 Q24 28 40 36" stroke-dasharray="2 3"/>',
 "yogurt": '<path d="M13 16 H35 L32 42 H16 Z"/><path d="M11 12 H37 V16 H11 Z"/><path d="M28 12 L33 3"/><path class="o-fill" d="M15.5 26 H32.5 L31.6 34 H16.4 Z"/>',
 "laptop": '<rect x="10" y="10" width="28" height="20" rx="2"/><path d="M5 36 H43 L40 32 H8 Z"/><path d="M15 16 L19 19 L15 22 M22 23 H29"/><circle class="o-fill" cx="33" cy="15" r="1.6"/>',
 "bubble": '<path d="M8 12 H40 Q42 12 42 14 V30 Q42 32 40 32 H20 L12 39 L13 32 H8 Q6 32 6 30 V14 Q6 12 8 12 Z"/><circle class="o-fill" cx="17" cy="22" r="1.8"/><circle class="o-fill" cx="24" cy="22" r="1.8"/><circle class="o-fill" cx="31" cy="22" r="1.8"/>',
 "necklace": '<path d="M8 8 Q8 32 24 34 Q40 32 40 8" stroke-dasharray=".1 3.6"/><path d="M24 34 V36"/><path class="o-fill" d="M24 36 Q29 40 24 46 Q19 40 24 36 Z"/>',
 "drip": '<path d="M24 4 V8"/><path d="M16 8 H32 V24 Q32 28 28 28 H20 Q16 28 16 24 Z"/><path d="M19 13 H29"/><path class="o-fill" d="M17 18 H31 V24 Q31 27 28 27 H20 Q17 27 17 24 Z"/><path d="M24 28 V34 Q24 38 28 40 Q34 42 38 40"/><path class="o-fill" d="M24 36 Q26 39 24 41 Q22 39 24 36 Z" transform="translate(-6 0)"/>',
 "tally": '<path d="M8 10 H26"/><path d="M17 10 V38"/><path d="M17 23 H24"/><path d="M10 22 V38"/><path d="M6 38 H28"/><path class="o-stroke" d="M32 14 H44"/><path class="o-stroke" d="M38 14 V36"/>',
}
ICON_FOR = {"d0000": "pen", "d0921": "ring", "d1007": "letter", "d1008": "printer", "d1025": "cake", "d1028": "bagel",
            "d1029": "powerbank", "d1031": "flag", "d1101": "moon", "d1103": "calendar", "d1106": "ticket", "d1108": "sofa",
            "d1111": "tube", "d1112": "flower", "d1117": "wish", "d1118": "yogurt", "d1122": "laptop", "d1124": "bubble",
            "d1126": "necklace", "d1127": "drip", "dlast": "tally"}

def paper_filters():
    """纸边：大尺度起伏 + 细纤维毛边 + 洇开的光晕 + 不规则投影。三个种子，让每张纸的边都不一样。"""
    out = []
    for name, seed, freq, amp in (("a", 3, ".022 .03", 13), ("b", 8, ".028 .02", 11), ("c", 14, ".02 .026", 15)):
        out.append(
            f'<filter id="deckle-{name}" x="-8%" y="-8%" width="116%" height="120%" color-interpolation-filters="sRGB">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="4" seed="{seed}" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{amp}" xChannelSelector="R" yChannelSelector="G" result="d"/>'
            f'<feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="1" seed="{seed + 1}" result="fine"/>'
            f'<feDisplacementMap in="d" in2="fine" scale="4" xChannelSelector="R" yChannelSelector="G" result="e"/>'
            f'<feGaussianBlur in="e" stdDeviation="6" result="halo"/>'
            f'<feComponentTransfer in="halo" result="haloA"><feFuncA type="linear" slope=".5"/></feComponentTransfer>'
            f'<feGaussianBlur in="e" stdDeviation="10" result="sb"/><feOffset in="sb" dy="12" result="so"/>'
            f'<feFlood flood-color="#0b1420" flood-opacity=".13"/><feComposite in2="so" operator="in" result="shadow"/>'
            f'<feMerge><feMergeNode in="shadow"/><feMergeNode in="haloA"/><feMergeNode in="e"/></feMerge></filter>')
    out.append('<filter id="stampy" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="21" result="n"/>'
               '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.4 2.1" result="m"/>'
               '<feComposite in="SourceGraphic" in2="m" operator="in" result="c"/><feTurbulence type="fractalNoise" baseFrequency=".2" seed="4" result="w"/>'
               '<feDisplacementMap in="c" in2="w" scale="1.8" xChannelSelector="R" yChannelSelector="G"/></filter>')
    out.append('<filter id="hand" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="6" result="w"/>'
               '<feDisplacementMap in="SourceGraphic" in2="w" scale="1.6" xChannelSelector="R" yChannelSelector="G"/></filter>')
    return "".join(out)

def sprite():
    sym = "".join(f'<symbol id="o-{k}" viewBox="0 0 48 48">{v}</symbol>' for k, v in ICONS.items())
    curl = ('<symbol id="curl" viewBox="0 0 100 100"><linearGradient id="curlg" x1=".75" y1=".75" x2=".1" y2=".1"><stop offset="0" class="cg0"/><stop offset="1" class="cg1"/></linearGradient>'
            '<path class="curl-desk" d="M100 0 V100 H0 Z"/><path class="curl-shadow" d="M0 100 L100 0 L100 16 L16 100 Z"/>'
            '<path d="M0 100 L100 0 Q22 22 0 100 Z" fill="url(#curlg)"/><path class="curl-edge" d="M0 100 Q22 22 100 0"/></symbol>')
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + paper_filters() + '</defs>' + sym + curl + '</svg>')

TALLY = ["M6 6 H34", "M20 6 V34", "M20 19 H30", "M10 20 V34", "M4 34 H36"]

def tally_svg(n):
    cells = (n + 4) // 5
    paths = []
    for k in range(n):
        c, s = divmod(k, 5)
        paths.append(f'<path d="{TALLY[s]}" transform="translate({c * 44} 0)"/>')
    return f'<svg class="tally-svg" viewBox="0 0 {cells * 44} 40" aria-hidden="true">{"".join(paths)}</svg>'

def icon(name, cls="doodle", label=None):
    a = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 48 48"{a}><use href="#o-{name}"/></svg>'
