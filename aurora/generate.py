"""Generate the Aurora T3 Code theme (and Aurora Calm).

Curtains of northern lights hang over snow-capped mountain ranges and a pine
forest, under a starfield. The mountains, the stars and a soft glow on the
horizon are one still picture. The curtains are two more still pictures, each a
pair of dotted ribbons shading from bright green at the hem to violet at the
top; they drift sideways, stretch and brighten on separate clocks of different
lengths, so the sky ripples and breathes and almost never repeats. Now and
then one of them flares. A handful of stars shimmer. Shooting stars, a
fireball, a satellite and flocks of birds cross at uneven intervals.

    python3 generate.py

The output is deterministic. Dark mode only. See ../common/themekit.py for how
the scene is put together.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import critters  # noqa: E402
from themekit import (REST, Custom, Route, Sprite, Stage, U, build_css, crossings, data_url, dotted,  # noqa: E402
                      halftone_defs, lin, rad, scene_svg, specks, squeeze, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(11)

BG = "#070b12"
GREEN_HI, GREEN, GREEN_LO = "#8ff5d2", "#3fe0b0", "#2fc79a"
BLUE, VIOLET = "#5a7cf0", "#7b6cf0"
STAR = "#cfe0ff"

# ---------------------------------------------------------------------------
# Scenery: snow-capped far range, darker near range, pine forest (one still picture)
# ---------------------------------------------------------------------------


def range_(peak_y, drop, spacing, rough, x_start):
    """An irregular mountain ridge: peaks of uneven height and spacing, valleys
    of uneven depth, and two jittered kinks on every slope.
    Returns (outline points, list of (left slope, right slope) for snowcaps)."""
    peaks = []
    x = x_start
    while x < 1700:
        peaks.append((x, rng.randint(*peak_y)))
        x += rng.randint(*spacing)
    pts, sides = [], []
    valleys = []
    for (xa, ya), (xb, yb) in zip(peaks, peaks[1:]):
        f = rng.uniform(.3, .7)
        valleys.append((xa + (xb - xa) * f, max(ya, yb) + rng.randint(*drop)))
    valleys = [(peaks[0][0] - 200, peaks[0][1] + drop[1])] + valleys + [(peaks[-1][0] + 200, peaks[-1][1] + drop[1])]

    def slope(p, v):  # from peak p down to valley v, with two kinks
        out = [p]
        for t in (rng.uniform(.25, .4), rng.uniform(.55, .75)):
            y = p[1] + (v[1] - p[1]) * t + rng.randint(-rough, rough)
            x = p[0] + (v[0] - p[0]) * t + rng.randint(-rough, rough) // 2
            out.append((x, max(y, out[-1][1] + .45 * abs(x - out[-1][0]))))  # steep enough: no flat-topped mesas
        return out + [(v[0], max(v[1], out[-1][1] + 10))]

    for i, p in enumerate(peaks):
        left, right = slope(p, valleys[i]), slope(p, valleys[i + 1])
        pts += left[::-1][:-1] + right[:-1]
        sides.append((left, right))
    pts.append(valleys[-1])
    return pts, sides


def outline(pts):
    return "M-60,1000" + "".join(f"L{x:.0f},{y:.0f}" for x, y in pts) + "L1660,1000Z"


def cut(side, ycut):
    """Walk down a slope until y reaches ycut."""
    out = [side[0]]
    for a, b in zip(side, side[1:]):
        if b[1] >= ycut:
            t = (ycut - a[1]) / (b[1] - a[1])
            return out + [(a[0] + (b[0] - a[0]) * t, ycut)]
        out.append(b)
    return out


def caps(sides, depth):
    """A jagged snowcap on each peak, `depth` units down its slopes."""
    d = ""
    for left, right in sides:
        px, py = left[0]
        dd = depth * rng.uniform(.7, 1.3)
        r, l = cut(right, py + dd), cut(left, py + dd * rng.uniform(.75, 1.1))
        teeth = ""
        for i in range(1, 4):  # ragged lower edge, right to left
            t = i / 4
            x = r[-1][0] + (l[-1][0] - r[-1][0]) * t
            y = r[-1][1] + (l[-1][1] - r[-1][1]) * t + (dd * .35 if i % 2 else -dd * .1) * rng.uniform(.5, 1.2)
            teeth += f"L{x:.0f},{y:.0f}"
        d += ("M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in r) + teeth
              + "".join(f"L{x:.0f},{y:.0f}" for x, y in l[::-1][:-1]) + "Z")
    return d


def lit(sides, depth):
    """The right-hand face of each peak, down to `depth` units: the side the
    brightest curtain shines on."""
    d = ""
    for left, right in sides:
        px, py = right[0]
        r = cut(right, py + depth * rng.uniform(.8, 1.2))
        d += ("M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in r)
              + f"L{px + (r[-1][0] - px) * .25:.0f},{r[-1][1]:.0f}Z")
    return d


far_pts, far_peaks = range_((585, 675), (70, 140), (230, 430), 30, -120)
mid_pts, mid_peaks = range_((705, 768), (50, 90), (260, 480), 20, -40)
near_pts = []
x = -20
while x < 1640:
    near_pts.append((x, rng.randint(862, 904)))
    x += rng.randint(60, 110)


def near_y(x):
    for (xa, ya), (xb, yb) in zip(near_pts, near_pts[1:]):
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return 874


trees = ""
x = -10
while x < 1620:
    h = rng.randint(26, 58)
    w = h * .3
    y = near_y(x) + 6
    trees += f"M{x - w:.0f},{y:.0f}l{w:.0f}-{h}l{w:.0f},{h}z"
    x += rng.randint(24, 70)

FAR, MID, NEAR = outline(far_pts), outline(mid_pts), outline(near_pts) + trees


def dots(art):
    """Draw art through the scene's dot screen (one shared mask, see `scenery`)."""
    return f"<g filter='url(#hf)'><g mask='url(#hm)'>{art}</g></g>"


# Each range is a solid silhouette (so the glow on the horizon stops behind it)
# with halftone shading on top: brighter and denser towards the ridge, where the
# sky lights it, fading to nothing in the valleys.
scenery = scene_svg(
    halftone_defs(5)
    + "<mask id='hm'><rect width='1600' height='1000' fill='url(#hp)'/></mask>"
    + lin("f", [(0, "#56789f", .8), (.35, "#33496b", .5), (1, "#22324d", .12)], 0, 585, 0, 860, units=True)   # far range
    + lin("c", [(0, "#eef4ff"), (.5, "#bfeede", .9), (1, GREEN_HI, .5)], 0, 585, 0, 740, units=True)          # snowcaps
    + lin("l", [(0, GREEN, .55), (1, GREEN_LO, .1)], 0, 600, 0, 800, units=True)                               # lit faces
    + lin("m", [(0, "#3b5478", .62), (.4, "#22324d", .34), (1, "#1a2840", .1)], 0, 705, 0, 900, units=True)   # mid range
    + lin("n", [(0, "#4f7396", .8), (.22, "#2f4666", .45), (1, "#1a2840", .16)], 0, 806, 0, 1000, units=True),  # forest
    specks(60, STAR, seed=9, radii=(.8, 1.1, 1.5), opacities=(.2, .35, .5, .75), h=700),
    f"<path d='{FAR}' fill='#0a111e'/>",
    dots(f"<path d='{FAR}' fill='url(#f)'/><path d='{lit(far_peaks, 120)}' fill='url(#l)'/>"
         f"<path d='{caps(far_peaks, 44)}' fill='url(#c)'/>"),
    f"<path d='{MID}' fill='#060a13'/>",
    dots(f"<path d='{MID}' fill='url(#m)'/>"),
    f"<path d='{NEAR}' fill='#020408'/>",
    dots(f"<path d='{NEAR}' fill='url(#n)'/>"))

# ---------------------------------------------------------------------------
# Curtains: still pictures that drift, stretch and brighten
# ---------------------------------------------------------------------------
# A curtain picture is 2000 x 520 units, wider than the chat area so it can
# slide sideways. Each ribbon has a rippling lower edge (the hem) and a ragged
# top that fades out, and tapers to a point at both ends. It is drawn twice:
# once blurred, as a soft glow, and once through a dot screen whose dots carry
# a halo. Vertical rays (a striped mask) vary the brightness along it.
PW, PH = 2000, 520
HEM = "37vh"  # how far down the window the lowest hem hangs: just above the new-thread heading


def ribbon(i, x0, x1, base, amp, height, phase, k, strength=1, step=56):
    """Curtain number i of a picture, as a row of upright slices. Every slice is
    filled with the same hem-to-top gradient stretched over its own height, so the
    light fades out at the top of each fold however tall that fold is. A mask
    dims the curtain smoothly towards both ends. Returns (defs, drawing)."""
    def low(x):  # the hem
        return base + amp * math.sin(x / 210 + phase + k) + amp * .45 * math.sin(x / 95 - phase * .7 + k)

    def env(x):  # taper to points at both ends
        return max(0, math.sin(math.pi * (x - x0) / (x1 - x0))) ** .6

    def top(x):
        return low(x) - env(x) * height * (.5 + .5 * (.5 + .5 * math.sin(x / 130 + phase * 1.3 + k)) + .16 * math.sin(x / 61 + phase * 2 + k))

    out = ""
    for xa in range(x0, x1, step):
        xb = min(x1, xa + step)
        ya, yb, ta, tb = round(low(xa)), round(low(xb)), round(top(xa)), round(top(xb))
        if max(ya - ta, yb - tb) < 16:
            continue
        out += f"<path d='M{xa},{ya}L{xb},{yb}V{tb}L{xa},{ta}z'/>"
    op = f" opacity='{strength:g}'" if strength != 1 else ""
    defs = (f"<linearGradient id='x{i}' gradientUnits='userSpaceOnUse' x1='{x0}' x2='{x1}'><stop stop-color='#000'/>"
            "<stop offset='.24' stop-color='#fff'/><stop offset='.76' stop-color='#fff'/><stop offset='1' stop-color='#000'/></linearGradient>"
            f"<mask id='e{i}'><rect width='{PW}' height='{PH}' fill='url(#x{i})'/></mask>")
    return defs, f"<g mask='url(#e{i})'{op}>{out}</g>"


RAYS = [(0, .5), (.06, 1), (.11, .5), (.27, 1), (.32, .6), (.37, .95), (.44, .5), (.6, .95), (.66, .52), (.8, 1), (.87, .5), (1, .5)]


def curtain_svg(ribbons, shift, glow=.5):
    """ribbons: [(x0, x1, base, amp, height, phase, k, strength)]. shift: where the rays start."""
    stops = ""
    for off, a in RAYS:
        g = round(255 * a)  # a mask reads brightness
        stops += f"<stop offset='{off:g}' stop-color='#{g:02x}{g:02x}{g:02x}'/>"
    defs = (halftone_defs(6, tau=.2, glow=2.4)
            # bright green along the hem, through blue, fading out in violet at the top
            + lin("g", [(0, GREEN_HI, .22), (.05, GREEN_HI), (.1, GREEN), (.25, GREEN_LO, .62), (.46, BLUE, .32), (.68, VIOLET, .14), (.9, VIOLET, 0)],
                  0, 1, 0, 0)
            + f"<linearGradient id='ray' gradientUnits='userSpaceOnUse' x1='{shift}' x2='{shift + 340}' spreadMethod='repeat'>{stops}</linearGradient>"
            f"<mask id='rm'><rect width='{PW}' height='{PH}' fill='url(#ray)'/></mask>"
            "<filter id='bl' x='-10%' y='-40%' width='120%' height='180%'><feGaussianBlur stdDeviation='30'/></filter>")
    parts = [ribbon(i, *r) for i, r in enumerate(ribbons)]
    defs += "".join(d for d, _ in parts) + "<g id='r' fill='url(#g)'>" + "".join(g for _, g in parts) + "</g>"
    return squeeze(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {PW} {PH}'><defs>{defs}"
                   f"<mask id='hm'><rect width='{PW}' height='{PH}' fill='url(#hp)'/></mask></defs>"
                   f"<g mask='url(#rm)'><use href='#r' filter='url(#bl)' opacity='{glow:g}'/>"
                   f"<g filter='url(#hf)'><g mask='url(#hm)'><use href='#r'/></g></g></g></svg>")


TICK = 10  # every curtain and the shimmering stars step on the same 1/10 s clock, so they share frames


def stepped(name, seconds, values, prop="opacity"):
    """@keyframes that visit `values` at the given `seconds` (whole tenths), in 1/10 s steps."""
    total = seconds[-1]
    out = ""
    for i, (t, v) in enumerate(zip(seconds, values)):
        fn = f";animation-timing-function:steps({round((seconds[i + 1] - t) * TICK)})" if i < len(seconds) - 1 else ""
        out += f"{t / total * 100:g}%{{{prop}:{v}{fn}}}"
    return f"@keyframes {name}{{{out}}}", total


def curtain(svg, sway, stretch, glow_times, glow_levels, drift=110, grow="1.07 1.16"):
    """A curtain layer: slides `drift` units each way every `sway` seconds, stretches
    (taller, a little wider; the hem stays put) every `stretch` seconds, and its
    brightness follows `glow_levels` at `glow_times`."""
    frames, total = stepped("zo{k}", glow_times, glow_levels)
    return Custom(
        f"left:calc(50% - {U(PW / 2)});width:{U(PW)};height:{U(PH)};"
        f"top:calc({HEM} - var(--workspace-topbar-height,52px) - {U(500)});"
        f'background:url("{data_url(svg)}") 0 0/100% 100% no-repeat;transform-origin:50% 100%;'
        f"animation:zx{{k}} {sway}s steps({sway * TICK}) 0s infinite alternate,"
        f"zy{{k}} {stretch}s steps({stretch * TICK}) 0s infinite alternate,zo{{k}} {total}s linear 0s infinite",
        f"@keyframes zx{{k}}{{from{{translate:{U(-drift)} 0}}to{{translate:{U(drift)} 0}}}}"
        f"@keyframes zy{{k}}{{from{{scale:1 1}}to{{scale:{grow}}}}}" + frames)


# The higher, fainter pair hangs behind; every so often it flares.
back = curtain(curtain_svg([(640, 1900, 352, 34, 250, 1.9, 2, .85), (90, 1130, 396, 44, 300, 4.4, 4, 1)], 120, glow=.45),
               sway=59, stretch=41, drift=140, grow="1.05 1.2",
               glow_times=[0, 12, 26, 41, 47, 53, 66, 80], glow_levels=[.3, .62, .34, .7, 1, .5, .68, .3])
# The main pair, bright and low.
front = curtain(curtain_svg([(130, 1500, 440, 40, 300, .6, 1, 1), (930, 1890, 468, 22, 170, 3.1, 3, .9)], 0),
                sway=47, stretch=31,
                glow_times=[0, 7, 16, 22, 31, 39, 50], glow_levels=[.62, 1, .72, .95, .58, .9, .62])

# ---------- A few stars that shimmer ----------
srng = random.Random(4)
glints = ""
for _ in range(12):
    sx, sy, r = srng.randint(30, 1570), srng.randint(14, 560), srng.choice((1.3, 1.6, 2))
    glints += (f"<circle cx='{sx}' cy='{sy}' r='{r * 3.2:g}' opacity='.16'/><circle cx='{sx}' cy='{sy}' r='{r:g}'/>"
               + (f"<path d='M{sx - 6},{sy}h12M{sx},{sy - 6}v12' stroke='{STAR}' stroke-width='.7' opacity='.7'/>" if r == 2 else ""))
glint_svg = squeeze(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 600'><g fill='{STAR}'>{glints}</g></svg>")
tw_frames, tw_total = stepped("zw{k}", [0, 2.4, 4.1, 7, 8.6, 11.5, 13, 16.2, 18, 20], [.9, .25, 1, .4, .95, .2, .8, .35, 1, .9])
shimmer = Custom(
    f"left:calc(50% - {U(800)});width:{U(1600)};top:0;height:{U(600)};"
    f'background:url("{data_url(glint_svg)}") 0 0/100% 100% no-repeat;'
    f"animation:zw{{k}} {tw_total}s linear 0s infinite", tw_frames)

# ---------------------------------------------------------------------------
# Occasional events
# ---------------------------------------------------------------------------


class Plain(Sprite):
    """A sprite that is drawn as it is, without the halftone screen (thin lines
    and single dots would not survive it)."""

    def svg(self):
        x0, y0, x1, y1 = self.box
        return squeeze(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}'>"
                       f"<defs>{self.defs}</defs>{self.plain}</svg>")


def streak(name, length, color, head, width, size=1):
    """A meteor: a dotted tail that fades out behind a bright head with a halo. Faces +x."""
    defs = (lin("t", [(0, color), (1, color, 0)], 1, 0, 0, 0)
            + rad("h", [(0, "#ffffff", .9), (.35, color, .45), (1, color, 0)]))
    plain = (f"<circle r='{head * 4:g}' fill='url(#h)'/>"
             f"<path d='M0,.01L{-length},0' fill='none' stroke='url(#t)' stroke-linecap='round' stroke-dasharray='0 {width * 2:g}' stroke-width='{width:g}'/>"
             f"<circle r='{head:g}' fill='#ffffff'/>")
    m = head * 4
    return Plain(name, "", (-length - 4, -m, m, m), size, defs=defs, plain=plain)


shooting_star = streak("shooting star", 170, STAR, 3, 2.4)
small_star = streak("faint shooting star", 130, STAR, 2.4, 2, size=.8)
fireball = streak("fireball", 260, GREEN_HI, 4.5, 4)

BIRD = "M-7,-4L0,0L7,-4"  # a bird far off: a small v of dots


def flock(name, places, size):
    birds = "".join(f"<path d='{BIRD}' transform='translate({dx},{dy})'/>" for dx, dy in places)
    xs, ys = [p[0] for p in places], [p[1] for p in places]
    return Plain(name, "", (min(xs) - 10, min(ys) - 8, max(xs) + 10, max(ys) + 4), size,
                 plain=f"<g {dotted('#9fb4d8', 2.1, 3.9)}>{birds}</g>")


birds = flock("birds", [(0, 0), (-18, -9), (-18, 9), (-36, -17), (-36, 18), (-55, -25), (-54, 27)], 1.25)
three = flock("three birds", [(0, 0), (-20, -8), (-38, 6)], 1.15)
satellite = Plain("satellite", "", (-9, -9, 9, 9), 1, defs=rad("h", [(0, STAR, .55), (1, STAR, 0)]),
                  plain=f"<circle r='9' fill='url(#h)'/><circle r='2.4' fill='{STAR}'/>")


def meteor(x0, y0, x1, y1, dur, at, tail=.45):
    return Route(f"M{x0},{y0}L{x1},{y1}", dur, at, fade=(.15, round(dur * tail, 2)))


# Meteors burn in out of nowhere, streak across part of the sky and burn out.
# Three of every seven turns are skipped and each sets off at its own moment,
# so they come at uneven intervals.
meteors = Stage(
    [shooting_star, fireball, small_star],
    [meteor(220, 60, 1010, 372, 1.5, 9), REST, meteor(1380, 40, 620, 318, 1.4, 21.5), meteor(120, 150, 1250, 388, 2.6, 4.5),
     REST, meteor(760, 30, 1420, 300, 1.2, 15), REST],
    27, offset=6, seed=2, mirror=False)

# Birds and the satellite take their time. They stay upright (a far-off bird is
# a v whichever way it flies) and are mirrored when they head left.
travellers = Stage(
    [birds, satellite, three],
    crossings(2, rng, dur=(28, 36), y=(70, 310), reach=110, bend=70, tilt=80) + [REST]
    + crossings(2, rng, dur=(30, 40), y=(60, 290), reach=110, bend=60, tilt=70),
    61, kind="upright", offset=24, seed=6, opacity=.85)

# ---------------------------------------------------------------------------
DARK = {
    "bg": BG, "veil": "#070b1200", "veil_chat": "#070b1238",
    "under": [
        # the glow the aurora throws on the horizon; the mountains stand in front of it
        f"linear-gradient(#0000 calc(100% - {U(600)}),#2fc79a2b calc(100% - {U(420)}),#3fe0b014 calc(100% - {U(270)}),#0000 calc(100% - {U(130)}))",
        # a still, faint aurora, so the sky is not empty before the curtains load (or with reduced motion)
        f"radial-gradient(80vw 30vh at 44% 20vh,#3fe0b01c,#5a7cf00d 62%,#0000)",
        "linear-gradient(#04060b,#070b12 46%,#0a1320)",
    ],
}
DARK.update(accent="#2fc79a", sidebar="#05080d", sheen=[GREEN_LO, GREEN, BLUE, VIOLET])

# back to front: shimmering stars, far curtain, near curtain, meteors, birds and satellite
SKY = [shimmer, back, front]
LAYERS = SKY + [meteors, travellers]
css = build_css(DARK, scene=scenery, layers=LAYERS, critter=critters.FOX)
# Calm version: the same sky with nothing crossing it
calm_css = build_css(DARK, scene=scenery, layers=SKY, critter=critters.FOX)

write_theme(OUT, "aurora", "Aurora", css, accent="#2fc79a",
            dark_chrome={"canvas": BG, "sidebar": "#05080d", "chrome": "#05080d", "toolbar": "#05080d"},
            layers=LAYERS, sprites=[shooting_star, small_star, fireball, birds, three, satellite], gallery_bg=BG,
            calm=(calm_css, SKY))
