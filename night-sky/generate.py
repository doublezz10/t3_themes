"""Generate the Night Sky T3 Code theme (and Night Sky Calm).

A clear night over wooded hills: a still starfield with the Milky Way's dust
across it, a thin crescent moon, and stars that twinkle in two slow rhythms.
Constellations take turns fading in somewhere in the sky, holding for a while
and fading out again. Now and then a shooting star burns out, a satellite
slides over, or a comet drifts by.

    python3 generate.py

The output is deterministic (fixed seeds). See ../common/themekit.py for how
the scene is put together.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import critters  # noqa: E402
from themekit import (REST, Ambient, Route, Sprite, Stage, build_css, halftone, halftone_defs, lin, rad,  # noqa: E402
                      scene_svg, specks, squeeze, tile, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(5)

BG = "#0a0d18"
W, C, P, V = "#e8f0ff", "#8fe3ff", "#9db8ff", "#c9b8ff"  # white, cyan, pale blue, pale violet
LINE = "#8fb8ff"

# ---------------------------------------------------------------------------
# Constellations: stars (x, y) and the strokes that connect them (index lists)
# ---------------------------------------------------------------------------
CONSTELLATIONS = {
    "big dipper": ([(0, 0), (55, -18), (100, -22), (145, -15), (155, 30), (225, 40), (230, -12)],
                   [[0, 1, 2, 3, 4, 5, 6, 3]]),
    "cassiopeia": ([(0, 0), (40, 45), (85, 15), (125, 55), (165, 5)], [[0, 1, 2, 3, 4]]),
    "orion": ([(0, 0), (95, 12), (50, -30), (30, 92), (52, 86), (75, 80), (25, 170), (110, 160)],
              [[0, 2, 1], [0, 3, 4, 5, 1], [3, 6], [5, 7]]),
    "cygnus": ([(0, 0), (60, 55), (140, 125), (15, 110), (110, 10), (-15, 150), (150, -25)],
               [[0, 1, 2], [5, 3, 1, 4, 6]]),
    "lyra": ([(0, 0), (22, 18), (40, 22), (34, 60), (16, 56)], [[0, 1, 2, 3, 4, 1]]),
    "leo": ([(0, 110), (8, 72), (22, 45), (40, 20), (68, 18), (80, 40), (140, 40), (205, 80), (138, 82)],
            [[5, 4, 3, 2, 1, 0, 8, 7, 6, 2]]),
    "scorpius": ([(0, 0), (6, -35), (10, 32), (45, 5), (70, 20), (85, 50), (90, 85), (100, 115), (125, 135),
                  (155, 135), (172, 115), (160, 95)],
                 [[1, 0, 2], [0, 3, 4, 5, 6, 7, 8, 9, 10, 11]]),
}
SIZE = {"lyra": 2.6, "cassiopeia": 1.9}  # small ones drawn bigger; others fit ~320 wide
# the brightest star(s) of each figure, drawn a little larger
BRIGHT = {"big dipper": (0, 6), "cassiopeia": (2,), "orion": (2, 6, 7), "cygnus": (4,), "lyra": (0,), "leo": (0, 7),
          "scorpius": (4,)}


class Plain(Sprite):
    """A sprite drawn as it is, without the dot screen: thin lines and tiny
    stars would be lost in it."""

    def svg(self):
        x0, y0, x1, y1 = self.box
        return squeeze(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}'>"
                       + (f"<defs>{self.defs}</defs>" if self.defs else "") + f"{self.plain}</svg>")


def sparkle(sid, core, arm, far):
    """A dot-matrix star: a core, four dots around it and four fainter ones further out."""
    dots = "".join(f"<circle cx='{x}' cy='{y}' r='{arm}'/>" for x, y in ((5, 0), (-5, 0), (0, 5), (0, -5)))
    outer = "".join(f"<circle cx='{x}' cy='{y}' r='{far}'/>" for x, y in ((10, 0), (-10, 0), (0, 10), (0, -10))) if far else ""
    return (f"<g id='{sid}'><circle r='11' fill='{C}' opacity='.1'/><g fill='{C}' opacity='.8'>{dots}</g>"
            + (f"<g fill='{P}' opacity='.5'>{outer}</g>" if outer else "") + f"<circle r='{core}' fill='{W}'/></g>")


def constellation(name):
    """A sprite: the joining lines (dotted, faint) with a sparkle on every star."""
    pts, strokes = CONSTELLATIONS[name]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    k = SIZE.get(name, min(1.6, 320 / max(w, h)))  # scale on screen; the art below is drawn at screen size
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    pts = [(round((x - cx) * k), round((y - cy) * k)) for x, y in pts]
    box = (round(-w * k / 2 - 16), round(-h * k / 2 - 16), round(w * k / 2 + 16), round(h * k / 2 + 16))
    big = BRIGHT.get(name, ())
    d = "".join("M" + "L".join(f"{pts[i][0]},{pts[i][1]}" for i in st) for st in strokes)
    lines = (f"<path d='{d}' fill='none' stroke='{LINE}' stroke-width='1.9' stroke-linecap='round' "
             f"stroke-dasharray='0 5.5' opacity='.66'/>")
    stars = "".join(f"<use href='#{'b' if i in big else 's'}' x='{x}' y='{y}'/>" for i, (x, y) in enumerate(pts))
    return Plain(name, "", box, defs=sparkle("s", 2.4, 1.1, 0) + sparkle("b", 3.3, 1.4, .9), plain=lines + stars)


FIGURES = [constellation(n) for n in CONSTELLATIONS]

# ---------------------------------------------------------------------------
# Things that cross the sky: shooting stars, a satellite, a comet
# (drawn facing +x; their dots sit on the row y = 2.5 of the halftone screen)
# ---------------------------------------------------------------------------


def streak(name, length, size, bright=1.0):
    art = f"<path fill='url(#t)' d='M{-length},2.5L0,-.6L0,5.6Z'/>"
    return Sprite(name, art, (-length - 6, -9.5, 12, 14.5), size, glow=1.2,
                  defs=lin("t", [(0, C, 0), (.55, C, .5 * bright), (1, W, bright)], -length, 0, 0, 0, units=True),
                  plain=f"<circle cy='2.5' r='6' fill='{C}' opacity='.22'/><circle cy='2.5' r='2.7' fill='{W}'/>")


shooting_star = streak("shooting star", 180, 1)
faint_meteor = streak("faint meteor", 110, .8, .8)

comet = Sprite("comet", (
    "<path fill='url(#t)' d='M2,-4L-150,-22C-230,-30-285,-22-300,-10C-250,-8-200,-4-150,2.5C-200,9-250,14-300,18"
    "C-285,28-230,36-150,27L2,9Z'/>"),
    (-306, -40, 22, 45), .9, glow=1.6,
    defs=lin("t", [(0, C, 0), (.5, P, .42), (.86, C, .8), (1, W, 1)], -300, 0, 0, 0, units=True),
    plain=(f"<circle cy='2.5' r='15' fill='{C}' opacity='.1'/><circle cy='2.5' r='8.5' fill='{C}' opacity='.26'/>"
           f"<circle cy='2.5' r='3.8' fill='{W}'/>"))

satellite = Plain("satellite", "", (-8, -8, 8, 8),
                  plain=f"<circle r='6' fill='{C}' opacity='.16'/><circle r='2' fill='{W}'/>")

# ---------------------------------------------------------------------------
# Scenery: one still picture. Faint stars, the Milky Way, a crescent moon and
# two ridges of hills with a treeline, lit along their tops.
# ---------------------------------------------------------------------------


def star_pattern(pid, w, h, n, seed):
    """A tile of faint stars; two tiles of unrelated sizes never visibly repeat."""
    r = random.Random(seed)
    s = f"<pattern id='{pid}' width='{w}' height='{h}' patternUnits='userSpaceOnUse'>"
    for _ in range(n):
        s += (f"<circle cx='{r.randint(0, w)}' cy='{r.randint(0, h)}' r='{r.choice((.7, .9, 1.1, 1.3)):g}' "
              f"fill='{r.choice((W, P, P, C, V))}' opacity='{r.choice((.25, .35, .45, .6)):g}'/>")
    return s + "</pattern>"


# One pine, standing on the origin, 100 tall; the wood below is this shape many times over.
PINE = "M0,-100L14,-70L7,-70L22,-40L12,-40L30,-8L4,-8L4,0L-4,0L-4,-8L-30,-8L-12,-40L-22,-40L-7,-70L-14,-70Z"
FAR_RIDGE = ("M0,1000L0,846C120,806 220,796 330,818C430,838 520,806 640,792C760,778 850,806 960,824"
             "C1080,844 1180,796 1300,782C1420,770 1520,806 1600,818L1600,1000Z")
NEAR_RIDGE = ("M0,1000L0,926C160,902 300,898 420,914C560,934 700,950 820,946C960,940 1080,924 1220,904"
              "C1360,888 1480,896 1600,914L1600,1000Z")


def ridge_y(x):
    """Height of the near ridge at x (close enough to stand a tree on)."""
    pts = [(0, 926), (150, 905), (300, 900), (420, 914), (620, 940), (820, 946), (1020, 934), (1220, 904), (1400, 892), (1600, 914)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def wood(seed):
    """Pines in two stands, left and right, thinning out toward the middle."""
    r, out = random.Random(seed), ""
    for lo, hi, n in ((10, 560, 10), (1060, 1590, 10), (600, 1040, 2)):
        for x in sorted(r.randint(lo, hi) for _ in range(n)):
            k = r.choice((.46, .58, .7, .84, 1))
            out += f"<use href='#t' transform='translate({x},{ridge_y(x) + 5:.0f}) scale({k:g})'/>"
    return out


MOON = "M1440,264A36,36 0 1,1 1440,336A21,36 0 1,0 1440,264Z"
# the Milky Way: one long faint band of fine dust, with a few denser clouds in it
CLOUDS = ((420, 486, 250, 52), (760, 452, 300, 70), (1090, 492, 280, 76), (1420, 462, 230, 50))

scene = scene_svg(
    star_pattern("p1", 331, 277, 16, 1) + star_pattern("p2", 523, 419, 14, 2)
    + halftone_defs(5) + halftone_defs(4, angle=27, s="b")
    + rad("m", [(0, "#6870b6", .45), (.7, "#5c64aa", .39), (1, "#5c64aa", .22)])  # Milky Way: fine dust
    + rad("c", [(0, "#8a92da", .2), (1, "#8a92da", 0)])                            # denser clouds in it
    + lin("f", [(0, "#7f93dc", .8), (.3, "#4a5aa6", .42), (1, "#2c3a70", .14)], 0, 776, 0, 930, units=True)  # far ridge
    + lin("n", [(0, "#93a8ee", .9), (.3, "#5567b4", .48), (1, "#2c3a70", .16)], 0, 884, 0, 1000, units=True)  # near ridge
    + lin("p", [(0, "#a9bcf6", .95), (.45, "#5d70bc", .6), (1, "#33427c", .26)])                               # pines
    + f"<path id='t' d='{PINE}'/><path id='r1' d='{FAR_RIDGE}'/><path id='r2' d='{NEAR_RIDGE}'/><g id='w'>{wood(8)}</g>",
    "<rect width='1600' height='900' fill='url(#p1)'/><rect width='1600' height='900' fill='url(#p2)'/>",
    specks(12, W, seed=3, radii=(1.2, 1.5, 1.9), opacities=(.45, .6, .85), h=780),
    specks(6, C, seed=4, radii=(1.1, 1.4), opacities=(.4, .55, .75), h=780),
    halftone("<g transform='rotate(-24 800 470)'><ellipse cx='870' cy='470' rx='1120' ry='104' fill='url(#m)'/><g fill='url(#c)'>"
             + "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}'/>" for x, y, rx, ry in CLOUDS) + "</g></g>",
             (0, 0, 1600, 1000), s="b"),
    # the hills hide the stars behind them, then catch a little light along their tops
    "<use href='#r1' fill='#0a0e1c'/><g fill='#070a13'><use href='#r2'/><use href='#w'/></g>",
    halftone(
        f"<circle cx='1440' cy='300' r='35' fill='{P}' opacity='.4'/><path d='{MOON}' fill='{W}' transform='rotate(-28 1440 300)'/>"
        "<use href='#r1' fill='url(#f)'/><use href='#r2' fill='url(#n)'/><use href='#w' fill='url(#p)'/>",
        (0, 0, 1600, 1000)))

# ---------------------------------------------------------------------------
# Twinkling: two tiles of brighter stars, each fading on its own slow rhythm
# ---------------------------------------------------------------------------


def twinkle_tile(n, seed, w, h, colors):
    r = random.Random(seed)
    dots = "".join(f"<circle cx='{r.randint(8, w - 8)}' cy='{r.randint(8, h - 8)}' r='{r.choice((1.2, 1.5, 1.8, 2.2)):g}' "
                   f"fill='{r.choice(colors)}' opacity='{r.choice((.6, .75, .95)):g}'/>" for _ in range(n))
    return tile(dots, w, h)


twinkle_a = Ambient(twinkle_tile(16, 21, 797, 613, (W, W, C)), 797, 613, move=None, twinkle=(.12, 4.3))
twinkle_b = Ambient(twinkle_tile(14, 22, 1031, 877, (W, P, V)), 1031, 877, move=None, twinkle=(.18, 6.7))

# ---------------------------------------------------------------------------
# Stages
# ---------------------------------------------------------------------------
# Constellations: each one fades in at one of these spots, holds and fades out.
# Seven figures and seven spots; the order of figures is 15 long, so every
# figure visits every spot before the loop repeats.
SPOTS = [(190, 240), (1140, 255), (660, 175), (200, 610), (1130, 650), (430, 715), (880, 700)]
figures = Stage(FIGURES, [Route(f"M{x},{y}", 26, at=round(rng.uniform(1, 3), 1), fade=(3, 4)) for x, y in SPOTS],
                31, kind="upright", mirror=False, seed=4, seg=40)

# Shooting stars: one to two seconds each, a few per couple of minutes, with turns skipped in between.
METEOR_SLOT = 13
meteor_routes = []
for go in (1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1):
    if not go:
        meteor_routes.append(REST)
        continue
    left = rng.random() < .5
    x, y = (rng.randint(620, 1260), rng.randint(40, 330)) if left else (rng.randint(60, 760), rng.randint(40, 330))
    dx, dy = rng.randint(380, 500) * (-1 if left else 1), rng.randint(170, 260)
    meteor_routes.append(Route(f"M{x},{y}L{x + dx},{y + dy}", round(rng.uniform(1.1, 1.5), 1),
                               at=round(rng.uniform(.5, METEOR_SLOT - 2.5), 1), fade=(.15, .5)))
meteors = Stage([shooting_star, faint_meteor], meteor_routes, METEOR_SLOT, mirror=False, offset=6, seed=2)

# A satellite and a comet: slow, straight, well apart.
drifters = Stage([satellite, comet],
                 # above the new-thread heading, or between the composer and the hills
                 [Route("M-60,150L1660,300", 76, at=2), REST, Route("M1900,80L-400,380", 62, at=6),
                  Route("M-380,700L1900,520", 70, at=4), REST],
                 84, mirror=False, offset=40, seed=6, seg=90, pulse=("opacity", "1", ".72", 1.1))

DARK = {"bg": BG, "veil": "#0a0d1800", "veil_chat": "#0a0d1830",
        "under": ["radial-gradient(ellipse at 50% 0%,#6e82ff12,#0000 60%)",
                  "linear-gradient(#0000 52%,#14224a55 84%,#1c2f6070)"]}
DARK.update(accent="#7aa8ff", sidebar="#080a12", sheen=["#7aa8ff", "#8fe3ff", "#c9b8ff"])

# back to front: twinkling stars, constellations, the slow drifters, shooting stars
LAYERS = [twinkle_a, twinkle_b, figures, drifters, meteors]
css = build_css(DARK, scene=scene, layers=LAYERS, critter=critters.OWL)
# Calm version: the same sky with nothing crossing it
CALM = [twinkle_a, twinkle_b, figures]
calm_css = build_css(DARK, scene=scene, layers=CALM, critter=critters.OWL)

write_theme(OUT, "night-sky", "Night Sky", css, accent="#7aa8ff",
            dark_chrome={"canvas": BG, "sidebar": "#080a12", "chrome": "#080a12", "toolbar": "#080a12"},
            layers=LAYERS, sprites=FIGURES + [shooting_star, faint_meteor, comet, satellite], gallery_bg=BG,
            calm=(calm_css, CALM))
