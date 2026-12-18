"""Generate the Bioluminescence T3 Code theme (and Bioluminescence Calm).

The deep abyss, darker than Deep Sea, where every creature makes its own
light. A rim-lit seabed with hydrothermal vents and sea whips lies along the
bottom, glowing plankton shimmers in the black water, and luminous animals
take turns drifting past: jellyfish, a comb jelly and sea fireflies float by,
squid and a siphonophore jet across, a dragonfish and a school of lanternfish
hunt, one or two on screen at a time.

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
from themekit import (Ambient, Route, Sprite, Stage, U, build_css, crossings, dotted, halftone,  # noqa: E402
                      halftone_defs, lin, mix, place, rad, scene_svg, tile, wander_path, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))

ABYSS = "#05080d"
C1, C2, C3, W = "#3ff0e0", "#2bc4c4", "#8ffcff", "#e8ffff"  # aqua, teal, pale cyan, white-cyan core
V, E, V2 = "#7a6cff", "#3f8cff", "#a99bff"  # violet, electric blue, lilac
DIM = "#1b7a82"  # unlit body tissue


def light(x, y, r=3, color=C1, core=W):
    """A photophore: a bright core inside two soft discs of glow."""
    return (f"<circle cx='{x:g}' cy='{y:g}' r='{r * 3.4:g}' fill='{color}' opacity='.13'/>"
            f"<circle cx='{x:g}' cy='{y:g}' r='{r * 1.9:g}' fill='{color}' opacity='.26'/>"
            f"<circle cx='{x:g}' cy='{y:g}' r='{r:g}' fill='{core}'/>")


def beads(d, color, width=2.2, gap=5, opacity=1):
    op = f" opacity='{opacity:g}'" if opacity != 1 else ""
    return f"<path d='{d}' {dotted(color, width, gap)}{op}/>"


# ---------------------------------------------------------------------------
# Drifters: upright, they float where the current takes them
# ---------------------------------------------------------------------------

# Jellyfish swarm: five bells of different sizes, each with a lit core.
JELLY = (rad("b", [(0, W), (.45, C1, .9), (1, C2, .3)], cy=.35, r=.7)
         + "<g id='j'><path fill='url(#b)' d='M-30,0C-32,-42 32,-42 30,0C22,6 12,2 0,6C-12,2-22,6-30,0Z'/>"
         f"<path fill='{C1}' fill-opacity='.42' d='M-12,4C-16,30-6,50-10,70C-2,52 4,40 0,24C6,40 10,56 12,66C14,44 16,24 12,4Z'/></g>"
         "<g id='k'>"
         + beads("M-22,3C-28,26-16,48-24,74M-8,5C-4,30-14,52-6,80M8,5C14,28 2,50 10,78M22,3C28,24 16,50 24,72", C1, 2, 5, .75)
         + light(0, -20, 2.6) + "</g>")
SWARM = [(0, 0, 1), (-76, 60, .7), (68, 82, .78), (-42, -90, .58), (54, -66, .5)]


def swarm(ref):
    return "".join(f"<use href='#{ref}' transform='translate({x},{y}) scale({s:g})'/>" for x, y, s in SWARM)


jellies = Sprite("jellyfish swarm", swarm("j"), (-106, -124, 102, 152), 1.25, defs=JELLY, plain=swarm("k"), glow=3)

# Comb jelly: a glassy egg whose comb rows shimmer through the theme's colors.
comb_rows = "".join(beads(f"M0,-44C{x * 1.35:g},-20 {x * 1.35:g},20 0,44", c, 2.6, 5.2)
                    for x, c in ((-25, C1), (-12, V2), (0, C3), (12, E), (25, C1)))
comb = Sprite("comb jelly",
              "<ellipse rx='31' ry='45' fill='url(#c)'/>",
              (-44, -58, 44, 182), 1.3,
              defs=rad("c", [(0, C3, .5), (.6, C2, .3), (.86, C2, .42), (1, C1, .85)]),
              plain=comb_rows + beads("M-9,42C-30,82 0,120-24,170M9,42C32,86 4,118 22,160", C2, 1.9, 5, .7) + light(0, -45, 2.4),
              glow=3)

# Sea fireflies (ostracods): a trail of little clusters, the leading one brightest.
ff_rng = random.Random(4)
ff_art, ff_plain = "", ""
for k, (cx, cy, op) in enumerate(((0, 0, 1), (-74, 20, .75), (-146, -10, .5))):
    ff_art += f"<circle cx='{cx}' cy='{cy}' r='{14 + 18 * op:g}' fill='url(#f)'/>"
    ff_plain += f"<g fill='{C3}' opacity='{op:g}'>" + "".join(
        f"<circle cx='{cx + ff_rng.randint(-14, 14)}' cy='{cy + ff_rng.randint(-12, 12)}' r='{ff_rng.choice((1.7, 2.1, 2.6)):g}'/>"
        for _ in range(6)) + "</g>"
fireflies = Sprite("sea fireflies", ff_art, (-182, -46, 36, 56), 1.25, defs=rad("f", [(0, C1, .95), (.55, C2, .6), (1, C2, .1)]),
                   plain=ff_plain, glow=3.5)

# ---------------------------------------------------------------------------
# Jetters: seen from above, mantle first, arms trailing
# ---------------------------------------------------------------------------
BODY = lin("m", [(0, C2, .4), (.5, C3, 1), (1, C2, .4)])  # lit along the body axis

squid_arms = "".join(beads(f"M-64,{y:g}C-100,{y * 2.4:g}-130,{y * 1.1:g}-166,{y * 2.9:g}", C2, 2.4, 5, .85)
                     for y in (-6, -3.5, -1.2, 1.2, 3.5, 6))
squid = Sprite("glowing squid",
               "<path fill='url(#m)' d='M74,0C58,-8 30,-17-10,-18C-26,-18-38,-16-44,-12L-44,12C-38,16-26,18-10,18C30,17 58,8 74,0Z'/>"
               "<path fill='url(#m)' d='M70,-2C62,-30 30,-40 12,-20C22,-18 32,-16 44,-12ZM70,2C62,30 30,40 12,20C22,18 32,16 44,12Z'/>"
               "<path fill='url(#m)' d='M-44,-10C-54,-11-62,-8-66,0C-62,8-54,11-44,10Z'/>",
               (-214, -44, 78, 44), 1.3, defs=BODY,
               plain=(squid_arms + beads("M-66,-2C-110,-18-160,-6-200,-14M-66,2C-110,18-160,6-200,14", C1, 1.8, 5.5, .8)
                      + light(-202, -14, 2.2) + light(-202, 14, 2.2)
                      + "".join(light(x, y, 1.7, C1) for x, y in ((40, 0), (14, -8), (14, 8), (-14, -9), (-14, 9), (-34, 0)))
                      + f"<circle cx='-55' cy='-7' r='3' fill='{W}'/><circle cx='-55' cy='7' r='3' fill='{W}'/>"),
               glow=2.6)

# Vampire squid: a dome mantle with ear-like fins, trailing a webbed cloak whose
# arm spokes end in blue lights.
TIPS = ((-70, -55), (-116, -40), (-128, 0), (-116, 40), (-70, 55))
vampire = Sprite("vampire squid",
                 "<path fill='url(#w)' d='M-4,-16C-25,-40-50,-52-70,-55Q-90,-40-116,-40Q-112,-18-128,0Q-112,18-116,40Q-90,40-70,55"
                 "C-50,52-25,40-4,16Z'/>"
                 "<path fill='url(#v)' d='M30,-18C34,-38 16,-42 10,-22ZM30,18C34,38 16,42 10,22Z'/>"
                 "<path fill='url(#v)' d='M48,0C48,-22 20,-24-6,-16L-6,16C20,24 48,22 48,0Z'/>",
                 (-144, -70, 58, 70), 1.4,
                 defs=(rad("v", [(0, V2), (.6, V, .85), (1, E, .5)])
                       + rad("w", [(0, V, .8), (.7, V, .42), (1, V2, .7)], cx=.95, cy=.5, r=1)),
                 plain=(beads("".join(f"M-4,{k * 4 - 8}L{x},{y}" for k, (x, y) in enumerate(TIPS)), V2, 2, 6, .8)
                        + "".join(light(x, y, 2.6, E) for x, y in TIPS)
                        + "".join(f"<circle cx='14' cy='{y}' r='5' fill='{E}'/><circle cx='15' cy='{y}' r='2.2' fill='{W}'/>"
                                  for y in (-11, 11))),
                 glow=2.6)


# Siphonophore: a long colonial string of beads with a float at the front.
def stem(x0=0, x1=420, step=14):
    return "M" + "L".join(f"{-x},{14 * min(1, x / 80) * math.sin(x / 45):.1f}" for x in range(x0, x1 + 1, step))


drops = "".join(f"M{-x},{14 * min(1, x / 80) * math.sin(x / 45):.0f}l-7,{22 + (x // 42) % 3 * 7}" for x in range(42, 400, 42))
siphonophore = Sprite("siphonophore",
                      f"<path d='{stem()}' fill='none' stroke='{C1}' stroke-opacity='.5' stroke-width='22' stroke-linecap='round'/>",
                      (-436, -34, 24, 56), 1.25,
                      plain=(beads(stem(), C3, 2.6, 7) + beads(stem(), C1, 6.4, 21) + beads(drops, C2, 1.7, 4.6, .75)
                             + f"<ellipse cx='6' cy='0' rx='11' ry='7' fill='{C1}' opacity='.3'/>" + light(6, 0, 3.4)),
                      glow=3)

# ---------------------------------------------------------------------------
# Hunters: side views, facing +x
# ---------------------------------------------------------------------------

# Dragonfish: a dark, slender hunter with fangs, a row of flank lights and a glowing chin lure.
dragonfish = Sprite("dragonfish",
                    "<path fill='url(#d)' d='M52,-4C46,-12 30,-16 10,-15C-40,-14-100,-9-150,-5L-176,-20C-178,-8-176,6-172,18L-150,5"
                    "C-100,10-40,14 4,13C14,13 22,12 28,10L50,8C44,5 36,4 30,3Z'/>"
                    "<path fill='url(#d)' d='M-112,-8L-138,-18L-144,-6ZM-108,9L-136,20L-144,6Z'/>",
                    (-184, -26, 60, 100), 1.4,
                    defs=lin("d", [(0, C2, .9), (.5, DIM, .8), (1, DIM, .5)]),
                    plain=(f"<path d='M34,2L36,7L38,2ZM41,0L43,6L45,-1ZM47,-2L48,3L50,-3ZM33,7L35,3L37,8ZM42,8L44,4L46,8Z' fill='{W}'/>"
                           f"<circle cx='33' cy='-8' r='3.4' fill='{C3}'/><circle cx='34' cy='-8' r='1.4' fill='{ABYSS}'/>"
                           f"<g fill='{C1}'>" + "".join(f"<circle cx='{x}' cy='{8 - x * .012:.1f}' r='1.8'/>" for x in range(-8, -146, -13))
                           + "</g>" + beads("M22,12C30,34 14,56 26,80", C2, 1.9, 5, .8) + light(26, 84, 3.6)),
                    glow=2.2)

# Lanternfish school: small dim fish with bright belly lights.
FISH = (lin("s", [(0, C2, .9), (1, DIM, .6)])
        + "<path id='a' fill='url(#s)' d='M16,0C10,-7-6,-8-14,-2L-24,-8L-22,0L-24,8L-14,2C-6,8 10,7 16,0Z'/>"
        f"<g id='o'><circle cx='9' cy='-1.6' r='2.3' fill='{C3}'/><g fill='{W}'><circle cx='6' cy='4' r='1.5'/>"
        f"<circle cy='4.6' r='1.5'/><circle cx='-6' cy='4' r='1.5'/></g><ellipse cy='5' rx='12' ry='4' fill='{C1}' opacity='.16'/></g>")
SCHOOL = [(104, -8), (64, 26), (40, -36), (6, 4), (-30, 40), (-48, -20), (-86, 12), (-112, -42), (-124, 46)]


def school(ref):
    return "".join(f"<use href='#{ref}' x='{x}' y='{y}'/>" for x, y in SCHOOL)


lanternfish = Sprite("lanternfish", school("a"), (-156, -58, 128, 62), 1.45, defs=FISH, plain=school("o"), glow=2, pitch=4.2)

DRIFTERS = [jellies, comb, fireflies]
JETTERS = [squid, vampire, siphonophore]
HUNTERS = [dragonfish, lanternfish]

# ---------------------------------------------------------------------------
# Scenery: the seabed, a still picture along the bottom of the window
# ---------------------------------------------------------------------------
FLOOR_H = 420
whips = ""
for x, h, lean in ((1392, 150, -16), (1420, 196, 10), (1452, 128, 22), (1486, 170, -8), (1520, 110, 14),
                   (640, 62, -8), (668, 84, 6), (1010, 70, 10), (1036, 52, -6), (236, 96, 12), (262, 70, -10)):
    y0 = FLOOR_H - 62
    tip = (x + lean, y0 - h)
    whips += (beads(f"M{x},{y0}C{x - lean * .6:g},{y0 - h * .4:g} {x + lean * 1.4:g},{y0 - h * .7:g} {tip[0]},{tip[1]}", C2, 2.3, 5.6, .7)
              + light(tip[0], tip[1], 2.2))

floor = scene_svg(
    halftone_defs(5, glow=2.4)
    + lin("r", [(0, mix(ABYSS, E, .42), .8), (.35, mix(ABYSS, V, .32), .58), (1, mix(ABYSS, V, .22), .42)],
          0, 160, 0, 420, units=True)                                                              # far ridge
    + lin("n", [(0, C1, 1), (.08, C2, .8), (.3, mix(ABYSS, C2, .5), .58), (1, mix(ABYSS, C2, .3), .44)],
          0, 326, 0, 420, units=True)                                                              # near floor, rim-lit
    + lin("t", [(0, C1, .95), (.3, mix(ABYSS, C2, .7), .7), (1, mix(ABYSS, C2, .4), .5)])          # vent chimneys
    + rad("p", [(0, C1, .66), (.55, C2, .44), (1, C2, .1)])                                        # plumes
    + rad("g", [(0, C3, .9), (.45, C1, .4), (1, C2, 0)]),
    halftone(
        "<path fill='url(#r)' d='M0,420L0,250C80,236 150,262 230,244C320,224 380,180 450,196C520,212 560,256 650,262"
        "C760,270 820,232 900,222C980,212 1040,250 1130,244C1220,238 1270,176 1340,168C1420,160 1480,220 1600,236L1600,420Z'/>"
        "<ellipse cx='392' cy='150' rx='46' ry='96' fill='url(#p)'/><ellipse cx='452' cy='214' rx='30' ry='60' fill='url(#p)'/>"
        "<path fill='url(#t)' d='M352,420L364,324C366,290 372,252 380,232L394,228L404,246C410,286 414,326 426,420Z"
        "M420,420L432,340C434,316 440,296 446,284L456,282L464,296C468,318 472,344 482,420Z"
        "M296,420L306,356C308,344 312,334 318,328L326,330L332,342C336,360 340,380 346,420Z'/>"
        "<path fill='url(#n)' d='M0,420L0,352C70,340 120,360 200,350C260,342 290,372 380,366C470,360 520,330 610,338"
        "C700,346 740,378 840,374C940,370 980,340 1060,336C1150,332 1190,364 1280,360C1370,356 1420,326 1500,330"
        "C1550,332 1580,346 1600,350L1600,420Z'/>"
        + "".join(f"<circle cx='{x}' cy='{y}' r='{r}' fill='url(#g)'/>"
                  for x, y, r in ((150, 372, 16), (548, 356, 22), (770, 392, 14), (1130, 356, 18), (1246, 384, 13), (1560, 362, 20),
                                  (930, 366, 11))),
        (0, 0, 1600, FLOOR_H)),
    whips, h=FLOOR_H)

SCENE = [(floor, place(1600, FLOOR_H, y="100%"))]


# ---------------------------------------------------------------------------
# Plankton: two tiles of glowing specks that fade in and out of step
# ---------------------------------------------------------------------------
def plankton(n, seed, size, colors, radii, ops, halo_every=3):
    rng = random.Random(seed)
    cols = sorted(set(colors))
    defs = "".join(rad(f"p{i}", [(0, c, .5), (1, c, 0)]) for i, c in enumerate(cols))
    out = ""
    for i in range(n):
        x, y = rng.randint(14, size - 14), rng.randint(14, size - 14)
        r, o, c = rng.choice(radii), rng.choice(ops), rng.choice(colors)
        if i % halo_every == 0:
            out += f"<circle cx='{x}' cy='{y}' r='{r * 4.5:.1f}' fill='url(#p{cols.index(c)})' opacity='{o:g}'/>"
        out += f"<circle cx='{x}' cy='{y}' r='{r:g}' fill='{c}' opacity='{o:g}'/>"
    return tile(out, size, size, defs)


far_plankton = Ambient(plankton(22, 9, 470, (C2, C2, C1), (.9, 1.2, 1.5), (.3, .45, .6), halo_every=4), 470, 470, dur=96,
                       move="up", twinkle=(.4, 4.6))
near_plankton = Ambient(plankton(15, 21, 730, (C3, C1, C1, V2), (1.5, 1.9, 2.4), (.45, .65, .85), halo_every=2), 730, 730,
                        move=None, twinkle=(.12, 7))

# ---------------------------------------------------------------------------
# Cast: three stages that take turns
# ---------------------------------------------------------------------------
rng = random.Random(3)
SLOT = 58
rise = [Route(wander_path("M1180,1230C1080,900 1280,480 1120,-250", 90, rng), 30, 1.5),
        Route(wander_path("M440,1230C580,880 320,500 500,-250", 80, rng), 28, 3)]
drift = crossings(2, rng, dur=(28, 32), y=(240, 700), reach=260, bend=110, at=(1, 3))
drifters = Stage(DRIFTERS, [rise[0], drift[0], rise[1], drift[1]], SLOT, kind="upright", offset=0, seed=5, seg=3,
                 pulse=("rotate", "-5deg", "5deg", 3.2))
hunters = Stage(HUNTERS, crossings(4, rng, dur=(20, 26), y=(190, 800), reach=330, bend=120), SLOT, offset=21, seed=7)
jetters = Stage(JETTERS, crossings(5, rng, dur=(20, 26), y=(170, 840), reach=350, bend=120), SLOT, offset=39, seed=9, seg=2.5)

VENT = f"calc(50% - {U(402)[5:-1]}) calc(100% - {U(250)[5:-1]})"  # above the left chimneys, wherever the window puts them
DARK = {"bg": ABYSS, "veil": "#05080d00", "veil_chat": "#05080d28",
        "under": [f"radial-gradient({U(300)} {U(400)} at {VENT},#2bc4c420,#0000 72%)",
                  "radial-gradient(70vh 52vh at 84% 16%,#7a6cff14,#0000 70%)",
                  "radial-gradient(64vh 46vh at 30% 34%,#3f8cff0f,#0000 70%)",
                  "linear-gradient(#0000 52%,#0a2c3542)",
                  "linear-gradient(#03050a,#05080d 45%,#061019)"]}
DARK.update(accent="#2bc4c4", sidebar="#04060a", sheen=["#1fa3b8", "#2bc4c4", "#7ef0e0"])

# back to front: far plankton, drifters, jetters, near plankton, hunters
LAYERS = [far_plankton, drifters, jetters, near_plankton, hunters]
CALM = [far_plankton, near_plankton]
css = build_css(DARK, scene=SCENE, layers=LAYERS, critter=critters.JELLY)
# Calm version: the same scene with nothing crossing it
calm_css = build_css(DARK, scene=SCENE, layers=CALM, critter=critters.JELLY)

write_theme(OUT, "bioluminescence", "Bioluminescence", css, accent="#2bc4c4",
            dark_chrome={"canvas": ABYSS, "sidebar": "#04060a", "chrome": "#04060a", "toolbar": "#04060a"},
            layers=LAYERS, sprites=DRIFTERS + JETTERS + HUNTERS, gallery_bg=ABYSS, calm=(calm_css, CALM))
