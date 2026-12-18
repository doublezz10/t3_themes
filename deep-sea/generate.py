"""Generate the Deep Sea T3 Code theme (and Deep Sea Calm).

An open column of water: shafts of light fall from the surface, the blue fades
to near-black with depth, and a seabed of rocks, kelp and coral (with a crab
keeping watch) runs along the bottom. Marine snow sinks, a few bubbles rise.
Fifteen animals take turns passing through, one or two on screen at a time:
big and small swimmers, rays and turtles seen from above, and drifters.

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
from themekit import (Ambient, Route, Sprite, Stage, build_css, crossings, dotted, halftone,  # noqa: E402
                      halftone_defs, lin, place, rad, scene_svg, specks, tile, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(7)

# Mid-tone blues, so the same drawings read on the dark and the light background.
B, M, L, W = "#2f5fe0", "#4a7bf0", "#8fb0ff", "#dfe8ff"
INK = "#070b14"   # eyes
DEEP = "#1c3c9c"  # lines drawn over a body

# Shading: every fill is a top-lit gradient, bright and opaque (big dots) on
# top, darker and fainter (small dots) underneath.
GRADS = {
    "d": lin("d", [(0, L), (.45, M, .92), (1, B, .5)]),     # blue body
    "n": lin("n", [(0, M, .9), (.5, B, .8), (1, B, .4)]),   # darker parts
    "w": lin("w", [(0, W), (.6, L, .9), (1, M, .5)]),       # pale bellies and patches
}


def flat(h):
    """Gradients for animals seen from above: lit along the spine, fading to
    the fin tips h units either side of it."""
    return {
        "d": lin("d", [(0, B, .46), (.5, L), (1, B, .46)], 0, -h, 0, h, units=True),
        "n": lin("n", [(0, B, .5), (.5, M, .92), (1, B, .5)], 0, -h, 0, h, units=True),
    }



def sprite(name, art, box, size=1, plain="", grads=GRADS, defs="", **kw):
    used = "".join(g for key, g in grads.items() if f"url(#{key})" in art + defs)
    return Sprite(name, art, box, size, defs=used + defs, plain=plain, **kw)


def eye(x, y, r=2.6):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{INK}'/>"


def bright_eye(x, y, r=4.2):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{W}'/><circle cx='{x + 1}' cy='{y}' r='{r * .5:g}' fill='{INK}'/>"


def both(d, fill):
    """A shape and its mirror image across the body axis (top views)."""
    return f"<path fill='{fill}' d='{d}'/><path fill='{fill}' d='{d}' transform='scale(1,-1)'/>"


# ---------- Swimmers: side views, facing +x ----------

whale = sprite("whale", (
    "<path fill='url(#d)' d='M230,6C232,-16 200,-40 140,-48C60,-58-40,-52-120,-34C-160,-25-196,-12-220,-4L-262,-40"
    "C-268,-24-262,-10-250,0C-262,12-268,26-262,42L-220,8C-180,22-120,44-40,52C40,60 130,56 190,36C216,28 230,18 230,6Z'/>"
    "<path fill='url(#d)' d='M-110,-37C-118,-50-130,-56-140,-56C-134,-48-134,-40-136,-31Z'/>"
    "<path fill='url(#n)' d='M90,40C70,74 30,104-20,112C0,90 20,66 40,44Z'/>"
    "<path fill='url(#w)' d='M226,14C190,40 120,58 30,56C100,46 170,34 226,14Z'/>"),
    (-270, -62, 236, 116), 1.0,
    plain=eye(186, -6, 3) + f"<path d='M229,4C210,12 190,14 168,12' fill='none' stroke='{INK}' stroke-width='1.6'/>")

shark = sprite("shark", (
    "<path fill='url(#d)' d='M150,2C140,-12 110,-24 60,-28L34,-30C28,-52 14,-74-4,-84C-2,-64-6,-44-14,-30C-60,-26-100,-16-128,-8"
    "L-164,-52C-160,-34-156,-16-146,-2C-152,10-158,24-166,36L-128,8C-100,14-80,18-60,20C-10,28 60,30 100,22C126,16 144,10 150,2Z'/>"
    "<path fill='url(#n)' d='M56,24C44,48 26,64 6,68C12,52 20,36 32,26ZM-56,20L-76,36L-70,18Z'/>"
    "<path fill='url(#w)' d='M146,6C110,22 50,28-10,24C40,20 100,14 146,6Z'/>"),
    (-172, -90, 156, 74), 1.3,
    plain=eye(120, -9) + f"<path d='M82,-12L78,8M91,-11L87,8M73,-13L69,8' stroke='{B}' stroke-width='1.6' stroke-linecap='round'/>")

dolphin = sprite("dolphin", (
    "<path fill='url(#d)' d='M150,6L122,-2C112,-18 80,-30 40,-32L20,-33C12,-52 0,-66-16,-70C-12,-56-14,-44-20,-32C-60,-28-100,-16-124,-6"
    "L-158,-28C-160,-16-156,-6-148,0C-156,8-160,18-158,30L-124,8C-90,18-40,26 10,24C60,22 100,16 122,10Z'/>"
    "<path fill='url(#n)' d='M50,20C42,38 28,48 12,50C18,38 24,28 32,20Z'/>"
    "<path fill='url(#w)' d='M122,9C80,20 20,24-30,20C20,16 80,12 122,6Z'/>"),
    (-164, -74, 154, 54), 1.2, plain=eye(102, -9))

swordfish = sprite("swordfish", (
    "<path fill='url(#d)' d='M40,0C30,-12 0,-22-40,-24L-50,-24C-52,-44-60,-62-74,-72C-74,-54-80,-38-90,-24C-120,-20-150,-12-170,-6"
    "L-206,-44C-200,-26-196,-12-190,0C-196,12-200,26-206,44L-170,6C-140,14-100,22-60,22C-20,22 20,14 40,0Z'/>"
    "<path fill='url(#d)' d='M34,-5L152,-2L34,4Z'/>"
    "<path fill='url(#n)' d='M-20,16C-30,34-44,44-58,46C-52,34-46,24-38,16Z'/>"
    "<path fill='url(#w)' d='M30,6C0,16-50,20-100,16C-50,14 0,10 30,6Z'/>"),
    (-212, -78, 156, 50), 1.2, plain=eye(14, -7))

# a school: one small fish, used fourteen times; a finer dot screen keeps them fish-shaped
FISH = "<g id='fi'><ellipse rx='13' ry='6.2' fill='url(#d)'/><path d='M-11,0L-22,-6.5L-22,6.5Z' fill='url(#d)'/></g>"
school_art = ""
for i in range(14):
    x = rng.uniform(-108, 110)
    y = rng.uniform(-44, 44) + x * .16
    school_art += f"<use href='#fi' x='{x:.0f}' y='{y:.0f}'/>"
school = sprite("school", school_art, (-140, -72, 132, 72), 1.35, defs=FISH, pitch=3.6)

angler = sprite("anglerfish", (
    "<path fill='url(#d)' d='M60,-4C56,-34 20,-52-20,-48C-56,-44-80,-24-92,-6L-122,-28C-126,-10-124,8-120,26L-92,8"
    "C-80,26-50,44-10,44C24,44 50,30 58,14L20,6Z'/>"
    "<path fill='url(#n)' d='M-30,10C-44,22-56,24-66,20C-58,12-48,6-36,4ZM-34,-46L-44,-62L-22,-50L-28,-66L-10,-49Z'/>"),
    (-130, -100, 92, 50), 1.2, defs=rad("g", [(0, W, .6), (1, W, 0)]),
    plain=(f"<path d='M52,-3l-3,7l-3,-7M42,-1l-3,6l-3,-6M32,1l-3,5l-3,-5M50,13l-3,-6l-3,6M40,11l-3,-5l-3,5' fill='{W}'/>"
           f"<path d='M-4,-48C4,-86 46,-92 64,-70' {dotted(L, 2.6, 5)}/>"
           f"<circle cx='65' cy='-66' r='22' fill='url(#g)'/><circle cx='65' cy='-66' r='6.5' fill='{W}'/>"
           + bright_eye(30, -24)))

SPIKES = "".join(f"M{35 * math.cos(a):.0f},{35 * math.sin(a):.0f}L{45 * math.cos(a):.0f},{45 * math.sin(a):.0f}"
                 for a in (math.radians(d) for d in range(-150, 151, 25)))
puffer = sprite("pufferfish", (
    "<path fill='url(#n)' d='M-30,0L-56,-15L-51,0L-56,15Z'/><circle r='34' fill='url(#d)'/>"
    "<path fill='url(#w)' d='M-29,10C-12,36 12,36 29,10C12,22-12,22-29,10Z'/>"),
    (-60, -48, 48, 48), 1.3,
    plain=(f"<path d='{SPIKES}' stroke='{L}' stroke-width='2.2' stroke-linecap='round'/>" + bright_eye(15, -10, 4.6)
           + f"<circle cx='32' cy='3' r='2.6' fill='none' stroke='{INK}' stroke-width='1.4'/>"))


def eel_body():
    top, bot = [], []
    for x in range(0, 337, 14):
        cy = 15 * min(1, x / 90) * math.sin(x / 40)
        h = 12 - 9 * x / 336
        top.append((-x, cy - h))
        bot.append((-x, cy + h))
    return "M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in top + bot[::-1]) + "Z"


eel = sprite("eel", (
    f"<path fill='url(#d)' d='{eel_body()}'/><ellipse fill='url(#d)' cx='6' cy='0' rx='21' ry='13'/>"),
    (-344, -34, 30, 34), 1.15,
    plain=eye(12, -5) + f"<path d='M27,2L10,5' stroke='{INK}' stroke-width='1.6' stroke-linecap='round'/>")

# ---------- Seen from above: lit along the spine, facing +x ----------
RAY_W = "M72,-14C62,-12 54,-16 46,-22C30,-52 2,-92-30,-114C-32,-72-48,-36-70,-9L-70,0L58,0L58,-6Z"
ray = sprite("manta ray", both(RAY_W, "url(#d)"), (-196, -118, 78, 118), 1.1, grads=flat(116),
             plain=f"<path d='M-70,0L-190,0' {dotted(M, 3, 6)}/>" + eye(52, -15, 2.2) + eye(52, 15, 2.2))

TURTLE_F = "M22,-28C40,-60 30,-88 0,-96C6,-72 0,-50-4,-32ZM-34,-22L-62,-40L-52,-12Z"
turtle = sprite("sea turtle", (
    both(TURTLE_F, "url(#n)") + "<ellipse fill='url(#n)' cx='60' rx='16' ry='12'/><path fill='url(#n)' d='M-44,-5L-62,0L-44,5Z'/>"
    "<ellipse rx='46' ry='36' fill='url(#s)'/>"),
    (-66, -100, 80, 100), 1.15, grads=flat(98), defs=rad("s", [(0, W), (.6, L, .95), (1, M, .6)]),
    plain=(f"<path d='M-20,-17L0,-25L20,-17L26,0L20,17L0,25L-20,17L-26,0ZM-26,0L-44,0M26,0L44,0M0,-25L0,-35M0,25L0,35"
           f"M20,-17L32,-25M20,17L32,25M-20,-17L-32,-25M-20,17L-32,25' fill='none' stroke='{DEEP}' stroke-width='2.2'/>"
           + eye(66, -7, 2) + eye(66, 7, 2)))

HAMMER = ("M46,0C46,-16 44,-34 38,-44C32,-46 24,-44 22,-38C20,-26 16,-14 6,-11L-8,-12C-18,-26-30,-40-44,-48"
          "C-40,-34-40,-22-42,-12C-80,-10-120,-6-150,-3L-206,0Z")
hammer = sprite("hammerhead", both(HAMMER, "url(#d)"), (-210, -52, 52, 52), 1.25, grads=flat(50),
                plain=(eye(35, -41, 2.2) + eye(35, 41, 2.2)
                       + f"<path d='M-14,0L-66,0' stroke='{DEEP}' stroke-width='3' stroke-linecap='round'/>"))

ARMS = "".join(f"M-62,{y}C-90,{y - 9} -118,{y + 9} -{168 + abs(y) * 2},{y * 1.7:g}" for y in (-10, -5, 0, 5, 10))
squid = sprite("squid", (
    "<path fill='url(#d)' d='M72,0C56,-11 30,-18-42,-16L-42,16C30,18 56,11 72,0Z'/>"
    + both("M68,0L38,-31L28,-10Z", "url(#n)") + "<ellipse fill='url(#n)' cx='-52' rx='14' ry='13'/>"),
    (-222, -38, 78, 38), 1.15, grads=flat(34),
    plain=(f"<path d='{ARMS}M-62,-7C-110,-22-160,-2-212,-16M-62,7C-110,22-160,2-212,16' {dotted(M, 3, 5)}/>"
           + eye(-52, -9, 2.4) + eye(-52, 9, 2.4)))

# ---------- Drifters: upright ----------
TENT = "".join(f"M{x},6C{x + 10},44 {x - 10},84 {x},{h}" for x, h in ((-30, 118), (-15, 142), (0, 128), (15, 146), (30, 120)))
jelly = sprite("jellyfish", (
    "<path fill='url(#j)' d='M-44,0C-46,-58 46,-58 44,0C36,8 28,0 20,6C12,0 4,8-4,4C-12,8-20,0-28,6C-34,2-40,6-44,0Z'/>"
    "<path fill='url(#n)' d='M-13,5C-22,42-2,60-12,100C4,70-6,40 0,5ZM4,5C14,40-2,64 10,96C20,66 8,38 15,5Z'/>"),
    (-50, -48, 50, 152), 1.2, defs=lin("j", [(0, W), (.5, L, .95), (1, M, .55)]), glow=1.2,
    plain=f"<path d='{TENT}' {dotted(L, 2.4, 5)}/>")

seahorse = sprite("seahorse", (
    "<path fill='url(#d)' d='M44,-55L44,-48L22,-45C22,-36 18,-30 12,-26C22,-14 26,4 20,22C17,32 13,40 12,46L2,44"
    "C4,34 2,26-4,16C-12,2-16,-14-12,-30C-10,-38-8,-46-8,-52C-10,-60-4,-66 0,-76C4,-70 8,-70 12,-68C20,-66 24,-60 24,-56Z'/>"
    "<path fill='none' stroke='url(#d)' stroke-width='9' stroke-linecap='round' d='M7,42C8,60 4,76-8,80C-20,84-28,72-22,64C-18,58-10,60-10,66'/>"
    "<path fill='url(#n)' d='M-11,-8L-30,-3L-27,15L-6,10Z'/>"),
    (-38, -82, 50, 92), 1.4,
    plain=eye(11, -55, 2.6) + f"<path d='M8,-14L18,-12M6,-2L20,0M4,10L18,12M2,22L15,24' stroke='{B}' stroke-width='1.5' stroke-linecap='round'/>")

OCTO_ARMS = ("M-26,6C-50,30-70,50-62,80C-58,92-44,90-46,78M-14,10C-24,40-40,70-26,104C-20,116-8,110-12,98"
             "M-3,12C-6,50-4,90 6,120M26,6C50,30 70,50 62,80C58,92 44,90 46,78M14,10C24,40 40,70 26,104C20,116 8,110 12,98")
octopus = sprite("octopus", (
    f"<path fill='none' stroke='url(#n)' stroke-width='8.5' stroke-linecap='round' d='{OCTO_ARMS}'/>"
    "<path fill='url(#d)' d='M-34,-10C-40,-70 40,-70 34,-10C34,6 20,14 0,14C-20,14-34,6-34,-10Z'/>"),
    (-76, -64, 76, 128), 1.15, plain=bright_eye(-13, -6, 4.4) + bright_eye(11, -6, 4.4))

SWIMMERS = [whale, shark, dolphin, swordfish, school, angler, puffer, eel]
GLIDERS = [ray, turtle, hammer, squid]
DRIFTERS = [jelly, seahorse, octopus]

# ---------- Scenery: light from above, the seabed below ----------
# Shafts of light hang from the top edge of the window and fade with depth.
beams = scene_svg(
    halftone_defs(5) + lin("b", [(0, M, .6), (.6, B, .44), (1, B, .3)], 0, 0, 0, 560, units=True)
    + "<filter id='s'><feGaussianBlur stdDeviation='14'/></filter>",  # soft edges: the dots shrink towards them
    halftone(
        "<path filter='url(#s)' fill='url(#b)' d='M210,0L300,0L180,560L90,560ZM560,0L620,0L500,560L440,560Z"
        "M880,0L1010,0L890,560L760,560ZM1250,0L1310,0L1190,560L1130,560ZM1480,0L1590,0L1470,560L1360,560Z'/>",
        (0, 0, 1600, 560)),
    h=560)


def blade(x, height, w=13, sway=18, ph=0):
    """One kelp frond rising from the bottom of the seabed picture."""
    left, right = [], []
    for i in range(8):
        t = i / 7
        cx = x + sway * math.sin(t * 4.2 + ph) * (.3 + .7 * t)
        y = 320 - height * t
        hw = w * (1 - t) ** .55 + .8
        left.append((cx - hw, y))
        right.append((cx + hw, y))
    return "M" + "L".join(f"{a:.0f},{b:.0f}" for a, b in left + right[::-1]) + "Z"


kelp = "".join(blade(x, h, w, sw, ph) for x, h, w, sw, ph in (
    (302, 236, 13, 18, 0), (340, 168, 11, 14, 2), (376, 282, 14, 20, 4), (414, 196, 12, 15, 1), (448, 138, 10, 12, 3),
    (1196, 190, 12, 15, 2), (1232, 140, 10, 12, 5), (1502, 258, 13, 18, 0), (1540, 204, 12, 16, 3), (1578, 286, 14, 20, 1)))
CORAL = ("M0,0L0,-40M0,-22L-18,-48M0,-22L16,-50M-18,-48L-28,-66M-18,-48L-9,-68M16,-50L8,-72M16,-50L29,-66")
CRAB = ("<path fill='none' stroke='url(#w)' stroke-width='5' stroke-linecap='round' d='M-20,6L-40,14M-22,0L-44,2M-16,11L-32,24"
        "M20,6L40,14M22,0L44,2M16,11L32,24M-20,-8L-36,-22M20,-8L36,-22'/>"
        "<circle fill='url(#w)' cx='-41' cy='-29' r='10'/><circle fill='url(#w)' cx='41' cy='-29' r='10'/>"
        "<ellipse fill='url(#w)' rx='27' ry='17'/>")
AT = "translate(1392,172)"  # the crab's rock
seabed = scene_svg(
    halftone_defs(5)
    + lin("f", [(0, M, .56), (1, B, .34)])                    # far ridge
    + lin("r", [(0, L, .85), (.35, M, .58), (1, B, .34)])     # rocks
    + lin("k", [(0, L, .8), (.5, M, .62), (1, B, .42)])       # kelp
    + lin("w", [(0, L), (1, M, .62)]),                        # coral, crab
    halftone(
        "<path fill='url(#f)' d='M0,320L0,236C120,206 220,246 340,228C460,210 560,256 700,250C840,244 940,220 1080,238"
        "C1200,254 1320,212 1440,226C1520,236 1570,220 1600,228L1600,320Z'/>"
        "<path fill='url(#r)' d='M-10,320L-10,226C40,176 120,166 180,196C230,156 300,156 340,206C380,236 420,276 470,320Z"
        "M1130,320C1170,266 1230,226 1290,220C1340,176 1420,166 1470,202C1530,186 1580,206 1610,236L1610,320Z"
        "M690,320C722,294 790,288 832,306C862,298 902,306 924,320ZM486,320C504,300 548,298 570,320Z'/>"
        f"<path fill='url(#k)' d='{kelp}'/>"
        f"<path fill='none' stroke='url(#w)' stroke-width='7' stroke-linecap='round' transform='translate(526,304)' d='{CORAL}'/>"
        f"<path fill='none' stroke='url(#w)' stroke-width='6' stroke-linecap='round' transform='translate(1092,312) scale(-.8,.8)' d='{CORAL}'/>"
        f"<g transform='{AT}'>{CRAB}</g>",
        (0, 0, 1600, 320)),
    f"<g transform='{AT}'><path d='M-8,-15L-9,-25M8,-15L9,-25' stroke='{L}' stroke-width='2'/>"
    f"<circle cx='-9' cy='-27' r='3.4' fill='{W}'/><circle cx='9' cy='-27' r='3.4' fill='{W}'/>"
    f"<circle cx='-9' cy='-27' r='1.5' fill='{INK}'/><circle cx='9' cy='-27' r='1.5' fill='{INK}'/></g>",
    h=320)

SCENE = [(seabed, place(1600, 320, y="100%")), (beams, place(1600, 560))]


# ---------- Drifting particles ----------
def snow(color, seed=7):
    return tile(specks(30, color, seed=seed, radii=(.9, 1.2, 1.6), opacities=(.25, .4, .55), w=460, h=460), 460, 460)


def bubbles(color, seed=3, w=700, h=760):
    """Three loose trails of bubbles; the tile scrolls upward."""
    r = random.Random(seed)
    rings = ""
    for cx in (110, 370, 590):
        for i in range(4):
            rings += (f"<circle cx='{cx + r.randint(-26, 26)}' cy='{r.randint(10, h - 10)}' r='{r.choice((1.8, 2.4, 3.2, 4.2)):g}' "
                      f"opacity='{r.choice((.3, .42, .55)):g}'/>")
    return tile(f"<g fill='none' stroke='{color}' stroke-width='1.2'>{rings}</g>", w, h)


marine_snow = Ambient(snow(L), 460, 460, dur=72, slant=5, light=snow(B))
rising = Ambient(bubbles(L), 700, 760, dur=40, move="up", light=bubbles(B))

# ---------- Cast: three stages that take turns ----------
SLOT = 56
swimmers = Stage(SWIMMERS, crossings(5, rng, dur=(18, 26), y=(170, 700), reach=340, bend=140), SLOT, offset=0, seed=11)
gliders = Stage(GLIDERS, [
    Route("M300,1300C380,900 520,500 420,-300", 20, 2.2),          # rising
    Route("M-300,900C400,700 900,500 1900,150", 22, 1.4),          # climbing to the right
    Route("M1900,300C1300,380 700,640-300,760", 22, 3.1),          # sinking to the left
    Route("M1250,-300C1150,200 1350,650 1200,1300", 20, 1.8),      # diving
    Route("M-300,420C300,520 1000,330 1900,470", 20, 2.6),
], SLOT, offset=19, seed=5, mirror=False, pulse=("scale", "1 1", "1 .9", 1.4))
drifters = Stage(DRIFTERS, [
    Route("M1150,1200C1050,900 1250,500 1100,-200", 30, 1.5),
    Route("M-150,520C250,420 450,640 800,520S1400,420 1750,560", 28, 2.4),
    Route("M500,1200C600,900 900,600 1300,-200", 28, 1.2),
    Route("M1750,640C1300,560 900,700 500,600S0,520-150,600", 28, 3.3),
], SLOT, kind="upright", offset=37, seed=9, pulse=("rotate", "-5deg", "5deg", 2.6))

DARK = {"bg": "#0d1016", "veil": "#0d101600", "veil_chat": "#0d101628",
        "under": ["radial-gradient(90vw 46vh at 50% -6vh,#2f5fe033,#0000)",
                  "linear-gradient(#0f1a33,#0d1322 28vh,#0d1016 56vh,#080a0f)"]}
LIGHT = {"bg": "#eef4fa", "veil": "#eef4fa40", "veil_chat": "#eef4fa60",
         "under": ["radial-gradient(90vw 46vh at 50% -6vh,#ffffffb0,#0000)",
                   "linear-gradient(#d6e6fb,#e4effb 30vh,#eef4fa 60vh,#dfe9f6)"]}
DARK.update(accent="#3b6cf6", sidebar="#0a0b0d", sheen=["#2f5fe0", "#4a7bf0", "#8fb0ff"])
LIGHT.update(accent="#3b6cf6", sidebar="#e3eaf3")

# back to front: marine snow, swimmers, drifters, bubbles, gliders
LAYERS = [marine_snow, swimmers, drifters, rising, gliders]
CALM = [marine_snow, rising]
css = build_css(DARK, LIGHT, scene=SCENE, layers=LAYERS, critter=critters.FISH)
# Calm version: the same scene with nothing crossing it
calm_css = build_css(DARK, LIGHT, scene=SCENE, layers=CALM, critter=critters.FISH)

write_theme(OUT, "deep-sea", "Deep Sea", css, accent="#3b6cf6",
            dark_chrome={"canvas": DARK["bg"], "sidebar": "#0a0b0d", "chrome": "#0a0b0d", "toolbar": "#0a0b0d"},
            light_chrome={"canvas": LIGHT["bg"], "sidebar": "#e3eaf3", "chrome": "#e3eaf3", "toolbar": "#e3eaf3"},
            layers=LAYERS, sprites=SWIMMERS + GLIDERS + DRIFTERS, gallery_bg=DARK["bg"], calm=(calm_css, CALM))
