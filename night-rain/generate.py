"""Generate the Night Rain T3 Code theme (and Night Rain Calm).

A rainy city at night: two depths of dot-matrix skyline along the bottom of
the window, a few lit windows, street lamps glowing amber over a wet street.
Rain falls at a slant in two layers and, about once a minute, distant
lightning flickers. Now and then someone passes: a walker under an umbrella,
a child in a yellow raincoat, a cat, a paper boat in the gutter; a gull, a
lost umbrella or a leaf blows across the sky. Stretches of plain rain sit
between them.

    python3 generate.py

The output is deterministic (fixed seeds). See ../common/themekit.py for how
the scene is put together.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import critters  # noqa: E402
from themekit import (REST, Ambient, Custom, Sprite, Stage, U, build_css, crossings, dotted, halftone,  # noqa: E402
                      halftone_defs, lin, place, rad, scene_svg, tile, walks, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))

# Rain blues, far to near, and one warm colour for lamps, windows and raincoats.
# Mid-tones, so the same drawings read on both the dark and the light background.
FAR, MID, NEAR, PALE = "#4f6b8a", "#6489b0", "#86aad0", "#b9d4ee"
AMBER, GOLD, RUST = "#f2d36b", "#f0b45a", "#d08a48"
INK = "#0b1622"

# Shading: fills are top-lit gradients, bright and opaque (big dots) on top,
# darker and fainter (small dots) underneath.
GRADS = {
    "d": lin("d", [(0, PALE), (.35, NEAR, .97), (1, MID, .85)]),       # rain blue
    "n": lin("n", [(0, NEAR, .97), (.5, MID, .92), (1, FAR, .88)]),    # figures
    "w": lin("w", [(0, "#e3eef9"), (.3, PALE, .97), (1, NEAR, .85)]),  # paper, feathers
    "y": lin("y", [(0, "#f8e39a"), (.5, AMBER, .95), (1, RUST, .7)]),  # raincoat, leaf
}


def union(shapes, box, fill, cid):
    """Several shapes filled as one silhouette, with one gradient across the
    whole sprite (overlapping see-through shapes would otherwise show seams)."""
    x0, y0, x1, y1 = box
    return (f"<clipPath id='{cid}'>{shapes}</clipPath><rect x='{x0}' y='{y0}' width='{x1 - x0}' height='{y1 - y0}' "
            f"fill='url(#{fill})' clip-path='url(#{cid})'/>")


def sprite(name, art, box, size=1, plain="", **kw):
    defs = "".join(g for key, g in GRADS.items() if f"url(#{key})" in art)
    return Sprite(name, art, box, size, defs=defs, plain=plain, **kw)


# ---------- Passers-by on the street: side views, facing +x, feet on y = 0 ----------
CANOPY = ("M-52,-140C-52,-184 60,-184 60,-140C54,-147 50,-147 44,-140C38,-147 34,-147 28,-140C22,-147 18,-147 12,-140"
          "C6,-147 2,-147-4,-140C-10,-147-14,-147-20,-140C-26,-147-30,-147-36,-140C-42,-147-46,-147-52,-140Z")
B = (-60, -190, 68, 4)
walker = sprite("umbrella", (
    union(f"<path d='{CANOPY}'/>", B, "d", "a")
    + union("<circle cx='3' cy='-113' r='11'/><path d='M-10,-100L15,-100C21,-80 23,-56 23,-36L-20,-36C-20,-58-16,-80-10,-100Z'/>"
            "<path d='M-13,-38L-24,0L-12,0L0,-38ZM5,-38L17,0L29,0L16,-38Z'/><path d='M20,-62L36,-62L36,-46L20,-46Z'/>",
            B, "n", "b")),
    B, .74, pitch=4, plain=f"<path d='M4,-178L4,-96' stroke='{PALE}' stroke-width='2.2' stroke-linecap='round'/>")

B = (-28, -82, 30, 4)
kid = sprite("raincoat kid", (
    union("<circle cx='5' cy='-52' r='8.5'/>", B, "w", "a")
    + union("<path d='M-15,-60C-13,-79 15,-79 17,-60L25,-56L-22,-54Z'/>"
            "<path d='M-10,-46L12,-46C18,-34 21,-22 21,-13L-18,-13C-18,-24-14,-36-10,-46Z'/>", B, "y", "b")
    + union("<path d='M-11,-13L-12,0L1,0L-1,-13ZM6,-13L6,0L21,0L19,-5L14,-6L14,-13Z'/>", B, "n", "c")),
    B, .9, pitch=4, plain=f"<circle cx='9' cy='-52' r='1.6' fill='{INK}'/>")

B = (-58, -58, 58, 8)
boat = sprite("paper boat", (
    "<path fill='url(#w)' d='M-50,-22L-18,-22L0,-54L18,-22L50,-22L30,0L-30,0Z'/>"),
    B, .7, pitch=4,
    plain=(f"<path d='M-50,-22L-18,-22L0,-54L18,-22L50,-22L30,0L-30,0ZM0,-52L0,-22M-18,-22L18,-22' fill='none' "
           f"stroke='{MID}' stroke-width='1.5' stroke-linejoin='round' opacity='.85'/>"
           f"<path d='M-56,4L56,4' {dotted(NEAR, 2.4, 5)}/>"))

B = (-64, -88, 46, 4)
cat = sprite("cat", union(
    "<ellipse cx='-8' cy='-36' rx='34' ry='15'/><circle cx='30' cy='-48' r='12'/>"
    "<path d='M20,-55L21,-71L30,-60ZM31,-60L39,-71L40,-54Z'/>"
    "<path d='M-38,-30L-45,0L-35,0L-26,-28ZM-25,-28L-23,0L-13,0L-12,-26ZM7,-28L5,0L15,0L19,-28ZM19,-30L26,0L36,0L29,-33Z'/>"
    "<path d='M-38,-40C-54,-44-61,-62-55,-80C-51,-86-45,-81-48,-74C-52,-62-46,-50-33,-46Z'/>", B, "n", "a"),
    B, .8, pitch=4, plain=f"<circle cx='35' cy='-50' r='2' fill='{AMBER}'/>")

# ---------- Things the wind carries: drawn upright, they sway as they go ----------
GULL = "M-60,-6C-44,-30-22,-30-4,-6L0,-2L4,-6C22,-30 44,-30 60,-6C44,-18 24,-16 8,4L0,12L-8,4C-24,-16-44,-18-60,-6Z"
gull = sprite("gull", f"<path fill='url(#w)' d='{GULL}'/>", (-66, -34, 66, 16), 1.1,
              plain=f"<path d='{GULL}' fill='none' stroke='{MID}' stroke-width='1.3' stroke-linejoin='round' opacity='.7'/>")

lost = sprite("lost umbrella", (
    "<g transform='rotate(-28)'><path fill='url(#d)' d='M-52,0C-52,-36 52,-36 52,0C44,-7 35,-7 26,0C18,-7 8,-7 0,0"
    "C-8,-7-18,-7-26,0C-35,-7-44,-7-52,0Z'/></g>"),
    (-66, -62, 66, 66), .85,
    plain=f"<g transform='rotate(-28)'><path d='M0,-30L0,42C0,52 12,52 12,44' {dotted(PALE, 3, 5)}/></g>")

leaf = sprite("leaf", (
    "<g transform='rotate(35)'><path fill='url(#y)' d='M0,-26C22,-16 24,10 0,28C-24,10-22,-16 0,-26Z'/></g>"),
    (-36, -36, 36, 40), .9,
    plain=f"<path d='M0,-22L0,38' transform='rotate(35)' fill='none' stroke='{RUST}' stroke-width='1.6' stroke-linecap='round'/>")

WALKERS = [walker, kid, boat, cat]
DRIFTERS = [gull, lost, leaf]

# ---------- Scenery: one still strip along the bottom of the window ----------
SH, CURB = 540, 390  # strip height; the kerb the passers-by walk on (150 units above the window's bottom edge)
rng = random.Random(5)


def skyline(lo, hi, wmin, wmax, crowns=.3, gaps=0):
    """A row of buildings as one outline. Returns (path, [(x, top, width)])."""
    d, x, boxes = f"M-10,{CURB}", -10, []
    while x < 1610:
        w, top = rng.randint(wmin, wmax), CURB - rng.randint(lo, hi)
        d += f"L{x},{top}"
        if rng.random() < crowns and w > 60:  # a stepped crown
            s = rng.randint(10, 18)
            d += f"L{x + s},{top}L{x + s},{top - s}L{x + w - s},{top - s}L{x + w - s},{top}"
        d += f"L{x + w},{top}"
        boxes.append((x, top, w))
        x += w
        if rng.random() < gaps:  # a low wall or a shopfront between two buildings
            low, g = CURB - rng.randint(24, 56), rng.randint(22, 56)
            d += f"L{x},{low}L{x + g},{low}"
            x += g
    return d + f"L{x},{CURB}Z", boxes


FAR_H, NEAR_H = 380, 250
far_d, far_boxes = skyline(210, FAR_H, 46, 104)
near_d, near_boxes = skyline(110, NEAR_H, 84, 160, crowns=.2, gaps=.45)

# lit windows: one amber dot each, on a grid inside the near buildings
lit = ""
for x, top, w in near_boxes:
    for wx in range(x + 12, x + w - 8, 14):
        for wy in range(top + 14, CURB - 16, 18):
            if rng.random() < .15:
                lit += f"M{wx} {wy}h0"
# a few dimmer ones far away
dim = ""
for x, top, w in far_boxes:
    for wx in range(x + 10, x + w - 6, 12):
        for wy in range(top + 12, CURB - NEAR_H + 30, 16):
            if rng.random() < .07:
                dim += f"M{wx} {wy}h0"

# a water tower on one roof, antennas with a warning light on two towers
tx, ttop, _ = min(near_boxes, key=lambda b: abs(b[0] - 300))
tx += 44
tower = (f"M{tx - 15},{ttop - 16}L{tx - 15},{ttop - 40}L{tx},{ttop - 52}L{tx + 15},{ttop - 40}L{tx + 15},{ttop - 16}Z"
         f"M{tx - 13},{ttop - 16}L{tx - 15},{ttop}L{tx - 10},{ttop}L{tx - 8},{ttop - 16}Z"
         f"M{tx + 8},{ttop - 16}L{tx + 10},{ttop}L{tx + 15},{ttop}L{tx + 13},{ttop - 16}Z")
masts = ""
for ax, atop, aw in sorted(far_boxes, key=lambda b: b[1])[:2]:
    cx = ax + aw // 2
    masts += (f"<path d='M{cx},{atop - 4}L{cx},{atop - 34}' {dotted(FAR, 2.6, 5)}/>"
              f"<circle cx='{cx}' cy='{atop - 40}' r='2.4' fill='#e0705a' opacity='.9'/>")

LAMPS, POST = (170, 560, 1040, 1430), 190
lamp_glow = "".join(f"<circle cx='{x + 24}' cy='{CURB - POST + 6}' r='92' fill='url(#g)'/>"
                    f"<path d='M{x + 14},{CURB + 8}L{x + 34},{CURB + 8}L{x + 28},{CURB + 128}L{x + 20},{CURB + 128}Z' fill='url(#r)'/>"
                    for x in LAMPS)
lamp_posts = "".join(
    f"<path d='M{x},{CURB}L{x},{CURB - POST + 12}Q{x},{CURB - POST} {x + 12},{CURB - POST}L{x + 20},{CURB - POST}' fill='none' "
    f"stroke='{FAR}' stroke-width='3' stroke-linecap='round'/><circle cx='{x + 24}' cy='{CURB - POST + 5}' r='5.5' fill='{AMBER}'/>"
    for x in LAMPS)

# rings where drops land on the wet street
rings = ""
for _ in range(9):
    x, y = rng.randint(60, 1540), rng.randint(CURB + 26, SH - 16)
    k = (y - CURB) / (SH - CURB)
    rings += f"<ellipse cx='{x}' cy='{y}' rx='{16 + 26 * k:.0f}' ry='{3 + 6 * k:.0f}'/>"

city = scene_svg(
    halftone_defs(5)
    # (a dot only appears where the art is more than 30% opaque, so "faint" starts there)
    + lin("f", [(0, FAR, .34), (1, FAR, .45)], 0, CURB - FAR_H, 0, CURB, units=True)  # far towers, lost in the rain
    + lin("m", [(0, FAR, .38), (.55, FAR, .5), (1, MID, .66)], 0, CURB - NEAR_H, 0, CURB, units=True)  # near, lamp-lit from below
    + lin("s", [(0, NEAR, .8), (.06, FAR, .5), (1, FAR, .32)], 0, CURB, 0, SH, units=True)  # kerb and wet street
    + rad("g", [(0, GOLD, .9), (.3, GOLD, .5), (1, GOLD, 0)])                         # lamp glow
    + lin("r", [(0, GOLD, .62), (1, GOLD, .3)])                                       # its reflection
    # the far towers show only where no near building stands in front of them
    + f"<clipPath id='x'><path clip-rule='evenodd' d='M0,0H1600V{SH}H0Z{near_d}'/></clipPath>",
    halftone(
        f"<path fill='url(#f)' stroke='{FAR}' stroke-opacity='.5' stroke-width='4' clip-path='url(#x)' d='{far_d}'/>"
        f"<path fill='url(#m)' stroke='{MID}' stroke-opacity='.62' stroke-width='5' d='{near_d}{tower}'/>"
        f"<rect y='{CURB}' width='1600' height='{SH - CURB}' fill='url(#s)'/>" + lamp_glow,
        (0, 0, 1600, SH)),
    masts,
    f"<path fill='none' stroke='{NEAR}' stroke-width='3.4' stroke-linecap='round' opacity='.55' d='{dim}'/>"
    f"<path fill='none' stroke='{AMBER}' stroke-width='4.2' stroke-linecap='round' d='{lit}'/>",
    lamp_posts,
    f"<g {dotted(NEAR, 2.2, 5)} opacity='.5'>{rings}</g>",
    h=SH)

# a low cloud ceiling along the top: dense under the header, thinning into scallops
CH = 170
clouds = scene_svg(
    halftone_defs(5) + lin("c", [(0, FAR, .6), (.45, FAR, .44), (1, FAR, .3)], 0, 0, 0, CH - 10, units=True),
    halftone("<path fill='url(#c)' d='M0,0L1600,0L1600,84C1510,132 1430,70 1330,112C1240,150 1150,92 1060,122"
             "C960,154 890,80 800,108C700,140 610,74 520,116C420,158 330,88 240,120C150,148 70,96 0,126Z'/>",
             (0, 0, 1600, CH)),
    h=CH)

SCENE = [(city, place(1600, SH, y="100%")), (clouds, place(1600, CH, y="0"))]


# ---------- Rain: two tiles of dotted streaks, slid along their slant ----------
def rain(n, tw, th, length, color, width, gap, seed):
    r = random.Random(seed)
    d = ""
    for _ in range(n):
        ln = r.randint(*length)
        d += f"M{r.randint(4, tw - 4)},{r.randint(2, th - ln - 2)}v{ln}"
    return tile(f"<path {dotted(color, width, gap)} d='{d}'/>", tw, th)


far_rain = Ambient(rain(30, 320, 380, (14, 24), FAR, 1.8, 5, 3), 320, 380, dur=1.15, slant=-13, opacity=.7,
                   light=rain(30, 320, 380, (14, 24), FAR, 1.8, 5, 3))
near_rain = Ambient(rain(15, 460, 540, (30, 48), NEAR, 2.6, 7, 8), 460, 540, dur=.85, slant=-15, opacity=.6,
                    light=rain(15, 460, 540, (30, 48), "#3f5b7c", 2.6, 7, 8))

# ---------- Distant lightning: a double flicker, twice in a 97 s loop ----------
FLASH = (30.0, 75.6)  # seconds into the loop


def flicker(t):
    p = lambda dt: f"{(t + dt) / 97 * 100:.2f}%"  # noqa: E731
    return f"{p(0)}{{opacity:.9}}{p(.12)}{{opacity:.2}}{p(.3)}{{opacity:.7}}{p(.46)}{{opacity:.3}}{p(.9)}{{opacity:0}}"


lightning = Custom(
    "inset:0;opacity:0;background:radial-gradient(90% 70% at 68% 0,#b9d4ee5c,#0000 75%),linear-gradient(#9fb8d624,#0000 80%);"
    "animation:zl{k} 97s step-end 0s infinite",
    "@keyframes zl{k}{0%{opacity:0}" + "".join(flicker(t) for t in FLASH) + "}",
    reduced="gone")  # (to see a flash in a preview still: --still 30.05)

# ---------- Cast: someone on the street, something in the sky, then half a minute of plain rain ----------
rng = random.Random(3)
SLOT = 64
walkers = Stage(WALKERS, walks(4, rng, dur=(26, 32), reach=110, lift=(0, 0)) + [REST], SLOT, kind="ground",
                ground=f"calc(100% - {U(SH - CURB)})", offset=0, seed=4, pulse=("rotate", "-2.5deg", "2.5deg", .5))
drifters = Stage(DRIFTERS, crossings(4, rng, dur=(14, 20), y=(70, 420), reach=110, bend=110, tilt=180) + [REST],
                 SLOT, kind="upright", offset=12, seed=6, opacity=.92, pulse=("rotate", "-13deg", "13deg", 1.7))

DARK = {"bg": "#0b0f14", "veil": "#0b0f1400", "veil_chat": "#0b0f1430",
        "under": ["radial-gradient(62vw 24vh at 28% -5vh,#6489b021,#0000 70%)",
                  "radial-gradient(54vw 20vh at 80% -2vh,#6489b01a,#0000 70%)",
                  "linear-gradient(#090d12,#0b0f14 38%,#111b27 76%,#0c1219)"]}
LIGHT = {"bg": "#e6ecf2", "veil": "#e6ecf21a", "veil_chat": "#e6ecf250",
         "under": ["radial-gradient(62vw 24vh at 28% -5vh,#4f6b8a2b,#0000 70%)",
                   "radial-gradient(54vw 20vh at 80% -2vh,#4f6b8a22,#0000 70%)",
                   "linear-gradient(#dde5ed,#e6ecf2 38%,#d2dde8 76%,#dce5ee)"]}
DARK.update(accent="#5b8cc4", sidebar="#080b0f", sheen=["#5b8cc4", "#86aad0", "#b9d4ee"])
LIGHT.update(accent="#5b8cc4", sidebar="#dae2ea")

# back to front: far rain, things in the sky, the street, near rain, lightning
LAYERS = [far_rain, drifters, walkers, near_rain, lightning]
CALM = [far_rain, near_rain, lightning]
css = build_css(DARK, LIGHT, scene=SCENE, layers=LAYERS, critter=critters.DUCK)
# Calm version: the same scene with nobody passing
calm_css = build_css(DARK, LIGHT, scene=SCENE, layers=CALM, critter=critters.DUCK)

write_theme(OUT, "night-rain", "Night Rain", css, accent="#5b8cc4",
            dark_chrome={"canvas": DARK["bg"], "sidebar": "#080b0f", "chrome": "#080b0f", "toolbar": "#080b0f"},
            light_chrome={"canvas": LIGHT["bg"], "sidebar": "#dae2ea", "chrome": "#dae2ea", "toolbar": "#dae2ea"},
            layers=LAYERS, sprites=WALKERS + DRIFTERS, gallery_bg=DARK["bg"], calm=(calm_css, CALM))
