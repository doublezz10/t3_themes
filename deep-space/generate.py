"""Generate the Deep Space T3 Code theme (and Deep Space Calm).

A quiet corner of space: a faint nebula, a band of dust, a ringed giant
rising out of the lower right corner, a small crescent moon and a field of
stars that twinkle and drift. Moons, a station and asteroids float past far
away, an astronaut, a satellite and a UFO bob by closer in, and a rocket, a
comet and a space whale fly through, one or two on screen at a time.

    python3 generate.py

The output is deterministic (fixed seeds). Dark mode only. See
../common/themekit.py for how the scene is put together.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import critters  # noqa: E402
from themekit import (Ambient, Route, Sprite, Stage, build_css, crossings, dotted, halftone,  # noqa: E402
                      halftone_defs, lin, rad, scene_svg, specks, tile, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))
BG = "#0b0a14"
V0, V1, V2, V3, C, W = "#3d348f", "#5b4fd6", "#7b6cf0", "#9d8cff", "#5ad1e6", "#e6e9ff"
INK = "#12102b"  # windows, visors, panel seams


# Shading: every fill is a gradient, bright and opaque (big dots) on the lit
# side, darker and fainter (small dots) in shadow. Things that float upright
# are lit from the upper left, like the scenery; things that fly nose first
# turn with their route, so they are lit from above.
def grads(diag):
    x2 = 1 if diag else 0
    return {
        "d": lin("d", [(0, V3), (.45, V2, .9), (1, V1, .45)], 0, 0, x2, 1),   # violet body
        "c": lin("c", [(0, W), (.45, C, .95), (1, C, .5)], 0, 0, x2, 1),      # cyan accent
        "w": lin("w", [(0, W), (.55, V3, .92), (1, V2, .5)], 0, 0, x2, 1),    # pale hull
    }


def sprite(name, art, box, size=1, plain="", diag=True, defs="", **kw):
    g = "".join(v for key, v in grads(diag).items() if f"url(#{key})" in art)
    return Sprite(name, art, box, size, defs=g + defs, plain=plain, **kw)


def disc(x, y, r):
    """A circle as path data, so several can share one evenodd path (holes)."""
    return f"M{x - r:g},{y:g}a{r:g},{r:g} 0 1 0 {2 * r:g},0a{r:g},{r:g} 0 1 0 {-2 * r:g},0"


def ball(gid, lit, mid, dark):
    """Gradient for a sphere lit from the upper left."""
    return rad(gid, [(0, lit), (.5, mid, .93), (1, dark, .42)], .34, .3, .8)


def ring(rx, ry, body, color, width, gap):
    """A dotted ring around a round body of radius `body`: the far half is cut
    where it passes behind the body, the near half runs in front."""
    x = math.sqrt((body * body - ry * ry) / (1 - (ry / rx) ** 2))
    y = ry * math.sqrt(1 - (x / rx) ** 2)
    return (f"<path d='M{-rx},0A{rx},{ry} 0 0 1 {-x:.1f},{-y:.1f}M{x:.1f},{-y:.1f}A{rx},{ry} 0 0 1 {rx},0"
            f"M{rx},0A{rx},{ry} 0 0 1 {-rx},0' {dotted(color, width, gap)}/>")


# ---------- Far bodies: float upright, lit from the upper left ----------

CRATERS = ((-14, -16, 13), (19, 7, 10), (-8, 24, 7), (22, -22, 6))
moon = sprite("moon", (
    f"<path fill-rule='evenodd' fill='url(#s)' d='{disc(0, 0, 46)}{''.join(disc(*c) for c in CRATERS)}'/>"
    + "".join(f"<circle cx='{x}' cy='{y}' r='{r}' fill='{V1}' fill-opacity='.44'/>" for x, y, r in CRATERS)),
    (-50, -50, 50, 50), 1.3, defs=ball("s", W, V3, V1))

# an ice world, so it does not look like a small copy of the giant in the scenery
planet = sprite("ringed planet", (
    "<g transform='rotate(-16)'><circle r='56' fill='url(#s)'/>"
    f"<g clip-path='url(#k)' fill='{V2}' fill-opacity='.75'><rect x='-60' y='-26' width='120' height='9'/>"
    "<rect x='-60' y='2' width='120' height='13'/><rect x='-60' y='29' width='120' height='6'/></g></g>"),
    (-110, -64, 110, 64), 1.2, defs=ball("s", W, C, "#2f7fc4") + "<clipPath id='k'><circle r='56'/></clipPath>",
    plain=f"<g transform='rotate(-16)'>{ring(104, 25, 56, V3, 3.2, 7)}{ring(84, 20, 56, W, 2.6, 6)}</g>")

station = sprite("space station", (
    "<rect x='-152' y='-18' width='70' height='36' fill='url(#d)'/><rect x='82' y='-18' width='70' height='36' fill='url(#d)'/>"
    "<circle r='50' fill='none' stroke='url(#c)' stroke-width='13'/><circle r='17' fill='url(#w)'/>"),
    (-156, -60, 156, 60), 1.1,
    plain=(f"<path d='M-82,0L-58,0M58,0L82,0M-42,0L-18,0M18,0L42,0M0,-42L0,-18M0,18L0,42' {dotted(V3, 3, 6)}/>"
           f"<path d='M-129,-18V18M-105,-18V18M105,-18V18M129,-18V18M-152,0H-82M82,0H152' stroke='{INK}' stroke-width='2'/>"))

ROCK = "M31,-8L22,-26L4,-33L-16,-28L-30,-12L-28,10L-14,27L8,30L26,18Z"
FACET = "M22,-26L4,-33L-16,-28L-30,-12L-6,-10L10,-18Z"


def rock(x, y, s):
    return (f"<g transform='translate({x},{y}) scale({s})'><path fill='url(#d)' d='{ROCK}'/>"
            f"<path fill='{W}' fill-opacity='.8' d='{FACET}'/></g>")


asteroids = sprite("asteroids", rock(0, 0, 1.35) + rock(-80, -40, .72) + rock(-66, 46, .56), (-108, -70, 50, 70), 1.2,
                   plain=(f"<circle cx='8' cy='14' r='6' fill='{INK}' opacity='.7'/><circle cx='-20' cy='2' r='3.4' fill='{INK}' opacity='.7'/>"
                          f"<circle cx='-78' cy='-34' r='3' fill='{INK}' opacity='.7'/>"))

# ---------- Floaters: closer in, they rock as they drift ----------

astronaut = sprite("astronaut", (
    "<rect x='-27' y='-31' width='54' height='46' rx='7' fill='url(#d)'/>"                       # backpack
    "<path fill='url(#w)' d='M-19,-25C-19,-29 19,-29 19,-25L21,16C21,22-21,22-21,16Z'/>"          # torso
    "<path fill='url(#w)' d='M-17,-25L-46,-43L-53,-30L-21,-9ZM17,-25L47,-9L41,5L19,-7Z'/>"        # arms
    "<path fill='url(#w)' d='M-21,13L-30,56L-11,59L-2,18ZM2,18L11,59L30,55L21,13Z'/>"            # legs
    "<circle cx='-50' cy='-37' r='8' fill='url(#d)'/><circle cx='45' cy='-1' r='8' fill='url(#d)'/>"  # gloves
    "<circle cy='-47' r='22' fill='url(#w)'/>"),                                                  # helmet
    (-62, -72, 58, 64), 1.25,
    plain=(f"<ellipse cx='5' cy='-46' rx='13' ry='10' fill='{INK}'/>"
           f"<path d='M-3,-51Q5,-56 13,-51' fill='none' stroke='{C}' stroke-width='2.2' stroke-linecap='round'/>"
           f"<circle cx='-8' cy='-6' r='3' fill='{C}'/><circle cx='1' cy='-6' r='3' fill='#f07b8a'/>"))

satellite = sprite("satellite", (
    "<rect x='-78' y='-16' width='56' height='32' fill='url(#d)'/><rect x='22' y='-16' width='56' height='32' fill='url(#d)'/>"
    "<rect x='-16' y='-18' width='32' height='36' rx='4' fill='url(#c)'/><path fill='url(#w)' d='M-13,20Q0,40 13,20Z'/>"),
    (-82, -54, 82, 40), 1.3,
    plain=(f"<path d='M-22,0L-16,0M16,0L22,0M0,-20L0,-44' {dotted(V3, 3, 5)}/><circle cy='-47' r='4.5' fill='{W}'/>"
           f"<path d='M-59,-16V16M-41,-16V16M41,-16V16M59,-16V16M-78,0H-22M22,0H78' stroke='{INK}' stroke-width='2'/>"))

ufo = sprite("ufo", (
    "<path fill='url(#b)' d='M-16,14L-58,130L58,130L16,14Z'/>"                                    # beam, fading out
    "<path fill='url(#c)' d='M-30,-6C-30,-44 30,-44 30,-6Z'/><ellipse rx='76' ry='18' fill='url(#d)'/>"),
    (-80, -40, 80, 134), 1.15, defs=lin("b", [(0, C, .62), (.6, C, .42), (1, V2, .3)]),
    plain="".join(f"<circle cx='{x}' cy='4' r='4' fill='{W}'/>" for x in (-50, -25, 0, 25, 50)))

# ---------- Flyers: side views that face +x and turn with their route ----------

rocket = sprite("rocket", (
    "<path fill='url(#x)' d='M-50,-12C-86,-15-120,-7-152,0C-120,7-86,15-50,12Z'/>"               # exhaust
    "<path fill='url(#c)' d='M-22,-16L-62,-46L-50,-16ZM-22,16L-62,46L-50,16Z'/>"                 # fins
    "<path fill='url(#w)' d='M62,0C42,-17 0,-19-52,-16L-52,16C0,19 42,17 62,0Z'/>"               # hull
    "<path fill='url(#d)' d='M62,0C54,-8 44,-12 34,-14.5L34,14.5C44,12 54,8 62,0Z'/>"),          # nose cone
    (-156, -50, 66, 50), 1.3, diag=False, defs=lin("x", [(0, W), (.3, C, .85), (1, V2, .3)], -50, 0, -152, 0, units=True),
    plain=f"<circle cx='12' r='9' fill='{INK}'/><circle cx='12' r='5.5' fill='{C}'/>")

comet = sprite("comet", (
    "<path fill='url(#x)' d='M0,-15C-80,-20-190,-30-300,-44L-300,44C-190,30-80,20 0,15Z'/>"      # tail, fading out
    "<circle r='18' fill='url(#o)'/>"),
    (-306, -50, 26, 50), 1.2, diag=False, glow=2.2,
    defs=(lin("x", [(0, W), (.22, C, .8), (.65, V2, .5), (1, V1, .3)], 0, 0, -300, 0, units=True)
          + rad("o", [(0, W), (.6, W), (1, C, .9)])))

STARS_ON_WHALE = ((-70, -22), (-128, -31), (-190, -24), (-250, -30), (-318, -18))
whale = sprite("space whale", (
    "<path fill='url(#d)' d='M0,0C-10,-35-110,-55-250,-42C-350,-32-420,-14-470,-4L-470,4C-400,24-300,44-180,46C-90,46-20,30 0,0Z'/>"
    "<path fill='url(#d)' d='M-130,36C-150,76-196,116-246,124C-210,94-186,64-166,38Z'/>"
    "<path fill='url(#d)' d='M-462,-4L-524,-48L-504,0L-524,48L-462,4Z'/>"
    "<path fill='url(#w)' d='M-8,8C-60,34-140,44-220,42C-150,36-70,26-8,8Z'/>"),
    (-566, -58, 4, 128), 1.0, diag=False,
    plain=(f"<circle cx='-40' cy='-10' r='3' fill='{INK}'/>"
           f"<path d='M{'L'.join(f'{x},{y}' for x, y in STARS_ON_WHALE)}' fill='none' stroke='{W}' stroke-width='.9' opacity='.55'/>"
           + "".join(f"<circle cx='{x}' cy='{y}' r='2.4' fill='{W}'/>" for x, y in STARS_ON_WHALE)
           + f"<circle cx='-546' cy='-22' r='3' fill='{C}'/><circle cx='-558' cy='16' r='2.2' fill='{C}' opacity='.7'/>"))

FAR = [moon, planet, station, asteroids]
FLOATERS = [astronaut, satellite, ufo]
FLYERS = [rocket, comet, whale]

# ---------- Scenery: one still picture, anchored to the bottom of the window ----------
SPARK = "M0,-8L1.5,-1.5L8,0L1.5,1.5L0,8L-1.5,1.5L-8,0L-1.5,-1.5Z"  # a four-point star
PX, PY, PR, TILT = 1500, 950, 300, 24  # the giant: centre, radius, tilt of its rings
RINGS = ((480, 88, 36), (545, 100, 13))  # rx, ry, width


def rings(sweep_from):
    """Half of each ring: +1 the far half (over the top), -1 the near half."""
    return (f"<g transform='rotate({TILT} {PX} {PY})' fill='none' stroke='url(#r)'>"
            + "".join(f"<path d='M{PX - sweep_from * rx},{PY}A{rx},{ry} 0 0 1 {PX + sweep_from * rx},{PY}' stroke-width='{w}'/>"
                      for rx, ry, w in RINGS) + "</g>")


scene = scene_svg(
    halftone_defs(5)
    + rad("g", [(0, V2, .86), (.4, V1, .62), (.75, V0, .46), (1, "#2a2468", .34)], PX - 180, PY - 230, PR * 1.5, units=True)  # the giant, lit from the upper left
    + lin("r", [(0, C, .31), (.5, C, .6), (1, V2, .46)], PX - 545, 0, PX, 0, units=True)                 # its rings, fading at the tip
    + rad("u", [(0, V1, .5), (.6, V0, .42), (1, V0, .3)])                                                # dust band
    + rad("n", [(0, W), (.4, V3, .9), (.75, V1, .36), (1, V1, .3)], .3, .28, .8)                         # crescent moon
    + f"<clipPath id='k'><circle cx='{PX}' cy='{PY}' r='{PR}'/></clipPath>",
    specks(110, W, seed=3, radii=(.8, 1.1, 1.5), opacities=(.25, .4, .6, .85)),
    specks(16, C, seed=9, radii=(1.2, 1.7), opacities=(.4, .6, .8)),
    specks(12, V3, seed=14, radii=(1.4, 2), opacities=(.5, .7)),
    "".join(f"<path d='{SPARK}' transform='translate({x},{y}) scale({s})' fill='{W}' opacity='{o}'/>"
            for x, y, s, o in ((412, 148, 1, .9), (1012, 236, .8, .7), (1388, 432, 1.1, .85), (226, 612, .7, .6), (742, 868, .8, .6))),
    halftone(
        "<ellipse cx='720' cy='430' rx='860' ry='120' transform='rotate(-22 720 430)' fill='url(#u)'/>"
        "<circle cx='452' cy='236' r='24' fill='url(#n)'/>"
        # far half of the rings, the giant with its cloud bands and bright limb, then the near half
        + rings(1)
        + f"<circle cx='{PX}' cy='{PY}' r='{PR}' fill='url(#g)'/>"
        f"<g clip-path='url(#k)' transform='rotate({TILT} {PX} {PY})' fill='{C}' fill-opacity='.3'>"
        f"<rect x='{PX - 320}' y='{PY - 236}' width='640' height='26'/><rect x='{PX - 320}' y='{PY - 176}' width='640' height='46'/>"
        f"<rect x='{PX - 320}' y='{PY - 96}' width='640' height='18'/></g>"
        f"<circle cx='{PX}' cy='{PY}' r='{PR - 3}' fill='none' stroke='{V3}' stroke-opacity='.9' stroke-width='5' "
        f"stroke-dasharray='430 3000' transform='rotate(198 {PX} {PY})'/>"
        + rings(-1),
        (0, 0, 1600, 1000)))

# ---------- Stars: two tiles that twinkle on different beats; the far one drifts ----------
far_stars = Ambient(tile(specks(30, W, seed=5, radii=(1, 1.3, 1.7), opacities=(.35, .5, .7, .9), w=520, h=520, margin=3), 520, 520),
                    520, 520, dur=320, move="left", twinkle=(.3, 4.3), fps=10)
near_stars = Ambient(tile(specks(7, C, seed=21, radii=(1.6, 2.2), opacities=(.6, .8), w=760, h=760, margin=4)
                          + specks(6, V3, seed=22, radii=(1.8, 2.6), opacities=(.6, .85), w=760, h=760, margin=4)
                          + "".join(f"<path d='{SPARK}' transform='translate({x},{y}) scale({s})' fill='{W}'/>"
                                    for x, y, s in ((140, 210, 1), (560, 96, .8), (402, 590, 1.2), (668, 448, .7))), 760, 760),
                     760, 760, move=None, twinkle=(.12, 6.7))

# ---------- Cast: three stages that take turns ----------
rng = random.Random(17)
SLOT = 60
far = Stage(FAR, crossings(3, rng, dur=(30, 38), y=(150, 800), reach=210, bend=110, tilt=180)
            + [Route("M300,1200C380,800 560,400 520,-200", 36, 2.4),            # rising on the left
               Route("M1260,-200C1150,220 1360,640 1180,1200", 34, 1.6)],        # sinking on the right
            SLOT, kind="upright", offset=0, seed=3, mirror=False, opacity=.9, pulse=("rotate", "-5deg", "5deg", 7))
floaters = Stage(FLOATERS, crossings(4, rng, dur=(20, 26), y=(170, 780), reach=140, bend=170, tilt=240),
                 SLOT, kind="upright", offset=22, seed=5, mirror=False, pulse=("rotate", "-10deg", "10deg", 3.2))
flyers = Stage(FLYERS, crossings(3, rng, dur=(16, 22), y=(160, 840), reach=310, bend=150)
               + [Route("M-310,900C300,720 900,420 1910,-140", 18, 2.2),         # climbing away
                  Route("M1910,120C1300,300 700,520-310,870", 20, 3)],           # diving in from the right
               SLOT, offset=42, seed=7)

DARK = {"bg": BG, "veil": "#0b0a1400", "veil_chat": "#0b0a1428",
        "under": ["radial-gradient(60vw 52vh at 16% 20%,#5b4fd62b,#0000 72%)",       # the nebula
                  "radial-gradient(52vw 46vh at 84% 24%,#2f7fc422,#0000 70%)",
                  "radial-gradient(46vw 38vh at 46% 64%,#9d3fd012,#0000 70%)",
                  "radial-gradient(56vw 40vh at 94% 100%,#7b6cf026,#0000 70%)",       # light off the giant
                  "linear-gradient(#07060e,#0b0a14 45%,#0e0c1d)"]}
DARK.update(accent="#7b6cf0", sidebar="#08070f", sheen=["#6a5ce0", "#7b6cf0", "#b4a8ff"])

# back to front: drifting stars, far bodies, twinkling stars, floaters, flyers
LAYERS = [far_stars, far, near_stars, floaters, flyers]
CALM = [far_stars, near_stars]
css = build_css(DARK, scene=scene, layers=LAYERS, critter=critters.ASTRONAUT)
# Calm version: the same scene with nothing crossing it
calm_css = build_css(DARK, scene=scene, layers=CALM, critter=critters.ASTRONAUT)

write_theme(OUT, "deep-space", "Deep Space", css, accent="#7b6cf0",
            dark_chrome={"canvas": BG, "sidebar": "#08070f", "chrome": "#08070f", "toolbar": "#08070f"},
            layers=LAYERS, sprites=FAR + FLOATERS + FLYERS, gallery_bg=BG, calm=(calm_css, CALM))
