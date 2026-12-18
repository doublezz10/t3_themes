"""Generate the Arctic T3 Code theme (and Arctic Calm).

A cross-section of the polar sea at night: moonlit peaks and a strip of sky
above an ice shelf, cold water below it with the keels of the ice hanging
down. Snow falls over everything. Birds cross the sky, penguins, a bear, a
fox, a hare and a walrus walk the ice, and whales and a seal pass underneath,
one or two on screen at a time.

    python3 generate.py

The output is deterministic (fixed seeds). See ../common/themekit.py for how
the scene is put together.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import critters  # noqa: E402
from themekit import (Ambient, Route, Sprite, Stage, U, build_css, crossings, dotted, halftone,  # noqa: E402
                      halftone_defs, lin, place, rad, scene_svg, specks, tile, walks, write_theme)

OUT = os.path.dirname(os.path.abspath(__file__))

# Navy for dark markings, ice blues for bodies, near-white for snowy fur and feathers.
# Mid-tone blues so the same drawings read on both the dark and the light background.
N1, N2 = "#2c5684", "#3a6a9c"
I1, I2, I3, W = "#5b9bd5", "#7fb3e3", "#a9cdef", "#e6f3ff"
ORANGE = "#f2a65a"  # beaks and feet
INK = "#0b1622"     # eyes and noses

# Shading: every fill is a top-lit gradient, bright and opaque (big dots) on
# top, darker and fainter (small dots) underneath.
GRADS = {
    "d": lin("d", [(0, I3), (.45, I1, .92), (1, N2, .5)]),   # ice blue body
    "n": lin("n", [(0, I1, .9), (.5, N2, .8), (1, N1, .45)]),  # dark markings
    "w": lin("w", [(0, W), (.6, I3, .92), (1, I2, .55)]),    # snowy white
}


def sprite(name, art, box, size=1, plain="", **kw):
    defs = "".join(g for key, g in GRADS.items() if f"url(#{key})" in art)
    return Sprite(name, art, box, size, defs=defs, plain=plain, **kw)


def eye(x, y, r=2.6):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{INK}'/>"


# ---------- Swimmers: side views, facing +x ----------

orca = sprite("orca", (
    "<path fill='url(#n)' d='M150,8C150,-14 120,-34 70,-38L46,-40C40,-70 30,-98 14,-112C16,-86 12,-58 4,-40C-50,-36-100,-22-128,-8"
    "L-160,-30C-166,-18-160,-6-150,2C-160,10-166,22-160,34L-128,10C-90,26-30,42 40,40C100,38 140,28 150,8Z'/>"
    "<path fill='url(#n)' d='M60,30C50,52 36,66 20,70C22,54 30,40 40,32Z'/>"
    "<ellipse fill='url(#w)' cx='108' cy='-10' rx='16' ry='7' transform='rotate(-10 108 -10)'/>"
    "<path fill='url(#w)' d='M148,12C120,30 60,40 0,36C40,30 100,22 148,12Z'/>"
    "<path fill='url(#w)' d='M-40,24C-70,10-100,6-120,6C-100,16-70,26-40,30Z'/>"
    "<path fill='url(#d)' d='M0,-36C-20,-36-44,-30-58,-22C-40,-22-18,-24 0,-28Z'/>"),
    (-170, -116, 156, 74), 1.3)

narwhal = sprite("narwhal", (
    "<path fill='url(#d)' d='M120,4C120,-14 96,-28 50,-30C-10,-34-80,-22-130,-6L-166,-26C-170,-14-164,-4-154,2"
    "C-164,8-170,18-166,30L-130,10C-80,24-10,32 50,28C96,26 120,18 120,4Z'/>"
    "<path fill='url(#d)' d='M40,22C30,40 16,50 2,52C6,40 14,28 24,22Z'/>"
    "<path fill='url(#w)' d='M112,12C80,24 20,28-40,22C10,20 70,16 112,12Z'/>"
    "<circle fill='url(#n)' cx='-20' cy='-18' r='7'/><circle fill='url(#n)' cx='-56' cy='-12' r='5'/><circle fill='url(#n)' cx='14' cy='-22' r='5'/>"),
    (-174, -40, 254, 58), 1.15,
    plain=f"<path d='M118,-3L248,-20' {dotted(W, 3.2, 6)}/>" + eye(98, -6))

beluga = sprite("beluga", (
    "<path fill='url(#w)' d='M120,6C122,-6 116,-14 104,-16C104,-30 86,-38 62,-34C10,-40-70,-28-124,-8L-160,-28C-164,-16-158,-6-148,0"
    "C-158,8-164,18-160,30L-124,10C-70,28 10,36 70,30C100,28 118,20 120,6Z'/>"
    "<path fill='url(#w)' d='M50,24C42,42 28,52 14,54C18,42 24,30 34,24Z'/>"),
    (-168, -44, 128, 60), 1.15, plain=eye(96, -6) + f"<path d='M104,8Q112,12 119,7' fill='none' stroke='{N1}' stroke-width='1.6'/>")

seal = sprite("harp seal", (
    "<path fill='url(#d)' d='M110,0C110,-12 96,-20 78,-18C60,-30 20,-34-30,-28C-70,-24-100,-14-124,-4L-156,-18C-160,-8-156,0-150,2"
    "C-158,6-160,14-156,22L-124,8C-100,18-60,26-20,26C30,28 80,22 100,12C106,10 110,6 110,0Z'/>"
    "<path fill='url(#d)' d='M30,22C24,36 12,44 0,46C4,36 10,26 18,22Z'/>"
    "<path fill='url(#n)' d='M40,-27C10,-31-30,-28-60,-18C-30,-10 10,-10 40,-16Z'/>"
    "<path fill='url(#w)' d='M96,12C60,22 10,26-30,22C10,18 60,14 96,12Z'/>"),
    (-164, -38, 132, 50), 1.0,
    plain=eye(88, -7) + f"<path d='M106,2L124,-2M106,5L124,8' {dotted(W, 1.8, 4)}/>")

# ---------- Flyers: seen from below, wings spread, facing +x ----------
OWL_W = "M14,-10C6,-46-14,-96-44,-118C-58,-92-62,-52-50,-12Z"
TERN_W = "M6,-4C-2,-34-6,-76 4,-118C-18,-86-30,-44-26,-4Z"
PUFF_W = "M4,-8C-4,-30-10,-56-4,-78C-22,-60-30,-34-28,-8Z"


def both(d, fill):
    return f"<path fill='{fill}' d='{d}'/><path fill='{fill}' d='{d}' transform='scale(1,-1)'/>"


flat = lin("w", [(0, I2, .7), (.5, W), (1, I2, .7)])  # top views are lit along the body, wingtips fainter
flat_n = lin("n", [(0, N1, .5), (.5, I1, .9), (1, N1, .5)])


def flyer(name, art, box, size, plain=""):
    defs = (flat if "url(#w)" in art else "") + (flat_n if "url(#n)" in art else "")
    return Sprite(name, art, box, size, defs=defs, plain=plain)


owl = flyer("snowy owl", (
    both(OWL_W, "url(#w)") + "<ellipse fill='url(#w)' cx='-12' rx='42' ry='19'/><circle fill='url(#w)' cx='28' r='17'/>"
    "<path fill='url(#w)' d='M-48,-11L-76,-16L-76,16L-48,11Z'/>"),
    (-80, -122, 56, 122), .75, plain=f"<path d='M43,-3L52,0L43,3Z' fill='{N1}'/>" + eye(34, -7, 2.2) + eye(34, 7, 2.2))

tern = flyer("arctic tern", (
    both(TERN_W, "url(#w)") + "<ellipse fill='url(#w)' cx='-6' rx='34' ry='7'/>"
    "<path fill='url(#w)' d='M-32,-4L-74,-22L-54,0L-74,22L-32,4Z'/><circle fill='url(#n)' cx='26' r='9'/>"),
    (-78, -122, 50, 122), .7, plain=f"<path d='M33,-2.5L47,0L33,2.5Z' fill='{ORANGE}'/>")

puffin = flyer("puffin", (
    both(PUFF_W, "url(#n)") + "<ellipse fill='url(#n)' cx='-8' rx='30' ry='14'/><circle fill='url(#w)' cx='22' r='12'/>"
    "<path fill='url(#n)' d='M-34,-6L-50,0L-34,6Z'/>"),
    (-54, -82, 52, 82), .8, plain=f"<path d='M31,-6L49,0L31,6Z' fill='{ORANGE}'/>" + eye(24, -5, 1.8) + eye(24, 5, 1.8))

# ---------- Walkers: side views, facing +x, feet on y = 0 ----------
PG = ("<ellipse fill='url(#n)' cx='0' cy='-34' rx='17' ry='32'/><ellipse fill='url(#w)' cx='6' cy='-30' rx='10' ry='24'/>"
      "<circle fill='url(#n)' cx='4' cy='-68' r='12'/>")
PG_PLAIN = (f"<path d='M14,-72L29,-67L14,-63Z' fill='{ORANGE}'/><circle cx='8' cy='-71' r='2' fill='{W}'/>"
            f"<path d='M-5,0L7,2M5,0L17,2' stroke='{ORANGE}' stroke-width='4' stroke-linecap='round'/>")


def trio(body):
    return (body + f"<g transform='translate(-50,0) scale(.86)'>{body}</g>"
            f"<g transform='translate(-94,0) scale(.62)'>{body}</g>")


penguins = sprite("penguins", trio(PG), (-112, -84, 34, 6), 1.05, plain=trio(PG_PLAIN))

bear = sprite("polar bear", (
    "<path fill='url(#w)' d='M130,-46C130,-54 122,-60 112,-62L98,-68C94,-75 85,-77 80,-70C60,-82 30,-88 0,-88C-40,-92-84,-90-104,-72"
    "C-118,-58-120,-36-116,-14L-118,0L-90,0L-88,-24C-80,-32-70,-32-64,-26L-62,0L-36,0L-36,-30C-10,-26 14,-28 30,-34L32,0L58,0L56,-36"
    "C62,-40 68,-38 72,-32L78,0L104,0L92,-40C104,-37 120,-38 130,-46Z'/>"),
    (-124, -94, 134, 4), 1.2, plain=eye(108, -57, 2.2) + eye(128, -48, 3))

fox = sprite("arctic fox", (
    "<path fill='url(#w)' d='M74,-44L58,-52L56,-68L46,-54L40,-66L34,-52C20,-56-20,-58-52,-52C-66,-50-72,-40-70,-28L-74,0L-64,0L-56,-24"
    "C-48,-22-40,-22-32,-24L-30,0L-20,0L-16,-26C0,-24 14,-26 24,-30L30,0L40,0L40,-30L48,-34L56,0L66,0L58,-38C64,-40 70,-42 74,-44Z'/>"
    "<path fill='url(#w)' d='M-62,-48C-90,-66-128,-62-146,-40C-122,-30-90,-30-66,-34Z'/>"),
    (-152, -72, 80, 4), .95, plain=eye(58, -48, 2.2) + eye(74, -44, 2.6))

hare = sprite("snow hare", (
    "<path fill='url(#w)' d='M46,-30C48,-42 40,-50 30,-50C10,-60-30,-58-50,-40C-62,-28-60,-10-48,-6L-66,0L-36,0L-20,-8L10,-8L24,0L44,0"
    "L30,-12C40,-16 46,-22 46,-30Z'/>"
    "<path fill='url(#w)' d='M32,-48C24,-72 20,-90 26,-94C34,-84 38,-66 38,-48ZM22,-50C10,-70 2,-84 6,-90C16,-84 24,-68 28,-52Z'/>"
    "<circle fill='url(#w)' cx='-56' cy='-30' r='9'/>"),
    (-70, -98, 52, 4), .85, plain=eye(36, -36, 2.4))

walrus = sprite("walrus", (
    "<path fill='url(#d)' d='M70,-30C76,-52 60,-70 38,-70C10,-72-30,-62-70,-40C-96,-26-112,-10-120,0L60,0C68,-8 70,-18 70,-30Z'/>"
    "<path fill='url(#d)' d='M24,0L62,0L50,-14ZM-120,0L-142,-9L-112,-12Z'/>"),
    (-146, -76, 82, 6), 1.1,
    plain=eye(50, -52, 2.6) + f"<path d='M58,-28L62,0M47,-28L49,0' {dotted(W, 3.4, 4.6)}/>")

SWIMMERS = [orca, narwhal, beluga, seal]
FLYERS = [owl, tern, puffin]
WALKERS = [penguins, bear, fox, hare, walrus]

# ---------- Scenery: two still pictures that meet at the ice line ----------
LINE = "30vh"  # where the ice surface sits in the window

sky = scene_svg(
    halftone_defs(5)
    + lin("m", [(0, I1, .6), (1, N2, .16)])                 # mountains in shadow
    + lin("l", [(0, W, .95), (.7, I2, .4), (1, I1, .2)])    # moonlit faces
    + lin("f", [(0, I1, .5), (1, N2, .2)])                  # far range
    + rad("o", [(0, W), (.7, I3, .95), (1, I3, .7)])        # moon
    + rad("h", [(0, I3, .34), (.5, I2, .12), (1, I1, 0)]),  # its halo
    specks(70, W, seed=11, radii=(.8, 1.1, 1.5), opacities=(.25, .4, .6, .85), h=300),
    halftone(
        "<circle cx='760' cy='238' r='140' fill='url(#h)'/><circle cx='760' cy='238' r='34' fill='url(#o)'/>"
        "<path fill='url(#f)' d='M0,400L0,330L90,300L170,335L260,285L360,340L450,310L540,345L640,290L740,335L830,305L930,350"
        "L1020,300L1120,340L1230,280L1330,335L1420,305L1520,340L1600,315L1600,400Z'/>"
        "<path fill='url(#m)' d='M40,400L150,322L210,350L310,256L400,338L460,306L560,400ZM1040,400L1130,330L1190,356L1280,270"
        "L1350,330L1420,296L1540,400Z'/>"
        "<path fill='url(#l)' d='M310,256L400,338L372,400L318,400ZM150,322L210,350L196,400L158,400ZM460,306L560,400L474,400Z"
        "M1280,270L1350,330L1330,400L1288,400ZM1420,296L1540,400L1432,400ZM1130,330L1190,356L1176,400L1138,400Z'/>"
        f"<path fill='{W}' d='M0,400L0,392C100,384 200,396 320,390C420,384 520,396 640,392C760,386 860,396 980,390"
        "C1100,384 1220,396 1340,390C1440,386 1540,394 1600,390L1600,400Z'/>",
        (0, 0, 1600, 400)),
    h=400)

water = scene_svg(
    halftone_defs(5)
    + lin("i", [(0, W), (.14, I2, .85), (.5, I1, .5), (1, N2, .16)], 0, 0, 0, 260, units=True)  # ice, fading with depth
    + lin("b", [(0, I2, .44), (1, I1, .3)], 0, 0, 0, 560, units=True),                           # shafts of moonlight
    # (art at or below 30% opacity draws no dots at all, so "faint" means .3 to .45)
    halftone(
        "<path fill='url(#b)' d='M300,0L400,0L250,600L90,600ZM820,0L890,0L800,600L690,600ZM1230,0L1340,0L1420,600L1250,600Z'/>"
        "<path fill='url(#i)' d='M0,0L1600,0L1600,46C1560,60 1540,120 1500,150C1470,170 1440,110 1400,70C1360,44 1300,40 1240,52"
        "C1200,60 1180,120 1150,190C1130,236 1100,240 1080,200C1050,130 1020,60 960,44C900,34 820,40 760,48C700,56 640,40 580,52"
        "C540,60 520,140 480,210C460,250 430,250 410,210C380,140 360,70 300,50C240,36 180,44 130,60C100,70 80,120 50,130"
        "C30,134 10,100 0,80Z'/>",
        (0, 0, 1600, 600)),
    h=600)

SCENE = [(sky, place(1600, 400, y=f"calc({LINE} - {U(400)})")), (water, place(1600, 600, y=LINE))]

# ---------- Snow: two tiles of flakes at different depths ----------
def snow(n, color, seed, radii, opacities, size):
    return tile(specks(n, color, seed=seed, radii=radii, opacities=opacities, w=size, h=size), size, size)


far_snow = Ambient(snow(34, I3, 5, (1, 1.3, 1.7), (.3, .45, .6), 420), 420, 420, dur=44, slant=-6,
                   light=snow(34, I1, 5, (1, 1.3, 1.7), (.3, .45, .6), 420))
near_snow = Ambient(snow(15, W, 9, (2, 2.6, 3.3), (.5, .7, .9), 560), 560, 560, dur=30, slant=8,
                    light=snow(15, I1, 9, (2, 2.6, 3.3), (.4, .55, .7), 560))

# ---------- Cast: three stages that take turns ----------
rng = random.Random(23)
SLOT = 54
GROUND = f"calc({LINE} - var(--workspace-topbar-height,52px))"  # the ice line, measured inside the chat area
swimmers = Stage(SWIMMERS, crossings(5, rng, dur=(18, 24), y=(470, 900), reach=330, bend=130),
                 SLOT, offset=0, seed=3, opacity=.95)
flyers = Stage(FLYERS, crossings(4, rng, dur=(12, 16), y=(40, 230), reach=140, bend=50, tilt=70),
               SLOT, offset=18, seed=5, mirror=False, pulse=("scale", "1 1", "1 .42", .34))
walkers = Stage(WALKERS, walks(4, rng, dur=(24, 30), reach=190), SLOT, kind="ground", ground=GROUND, offset=33, seed=7,
                pulse=("rotate", "-3deg", "3deg", .42))

DARK = {"bg": "#0c1117", "veil": "#0c111700", "veil_chat": "#0c111730",
        "under": [
                  f"linear-gradient(#060a11,#0c1626 {LINE},#143246 {LINE},#0f2030 54vh,#0c1117 84vh)"]}
LIGHT = {"bg": "#eef4f8", "veil": "#eef4f826", "veil_chat": "#eef4f850",
         "under": [f"linear-gradient(#dbe8f2,#e9f1f7 {LINE},#c6ddee {LINE},#d9e9f4 54vh,#eef4f8 84vh)"]}
DARK.update(accent="#5b9bd5", sidebar="#090d12", sheen=["#5b9bd5", "#8cc4ee", "#cfe8ff"])
LIGHT.update(accent="#5b9bd5", sidebar="#e2eaf1")

# back to front: far snow, swimmers, walkers, near snow, flyers
LAYERS = [far_snow, swimmers, walkers, near_snow, flyers]
css = build_css(DARK, LIGHT, scene=SCENE, layers=LAYERS, critter=critters.PENGUIN)
# Calm version: the same scene with nothing crossing it
calm_css = build_css(DARK, LIGHT, scene=SCENE, layers=[far_snow, near_snow], critter=critters.PENGUIN)

write_theme(OUT, "arctic", "Arctic", css, accent="#5b9bd5",
            dark_chrome={"canvas": DARK["bg"], "sidebar": "#090d12", "chrome": "#090d12", "toolbar": "#090d12"},
            light_chrome={"canvas": LIGHT["bg"], "sidebar": "#e2eaf1", "chrome": "#e2eaf1", "toolbar": "#e2eaf1"},
            layers=LAYERS, sprites=SWIMMERS + FLYERS + WALKERS, gallery_bg=DARK["bg"], calm=(calm_css, [far_snow, near_snow]))
