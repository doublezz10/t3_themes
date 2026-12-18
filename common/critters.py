"""Typing companions: a small dot-matrix critter that sits on the composer's top
edge, sleeps while the composer isn't focused, wakes when you click in, and
moves along above the end of your text as you type.

The trick (from the Koi Pond and Biscuit skins on t3skins.dev): the critter is
the ::after of the composer's last paragraph, positioned with left:auto. A
positioned box with no left keeps its "static" horizontal position, which is
just after the last character typed. It's position:fixed, and the composer
card has contain:layout, so the card (not the window) is its containing block:
top is measured from the card's top edge whatever sits above the text
(attached images, banners), and the scrolling editor can't clip it.

Each critter is drawn as rows of characters, one dot per character. The two
poses (asleep, awake) are plain still pictures: an animation inside an SVG
image makes the browser repaint it on every frame, which costs more than the
rest of the theme put together.
"""
import xml.dom.minidom

from themekit import _alpha, data_url

DOT = 3  # px between dots; the sprite is drawn at 1 SVG unit = 1 CSS px


class Critter:
    def __init__(self, name, art, colors, eyes="E", eye_under="W", sleep_art=None, extra_awake="", glow=None, lift=0):
        """art: rows of characters; '.' is empty, every other character is a key into colors.
        eyes: characters that are open eyes (closed when asleep); eye_under: the color drawn under them.
        sleep_art: a different pose for sleeping; default is the awake pose with eyes closed.
        extra_awake: raw SVG drawn on top while awake (a drip, bubbles).
        lift: px to raise (+) or lower (-) the critter relative to the composer edge."""
        self.name, self.art, self.colors, self.eyes, self.eye_under = name, art, colors, eyes, eye_under
        self.sleep_art, self.extra_awake, self.glow, self.lift = sleep_art, extra_awake, glow, lift

    def _rows(self, art):
        return [r for r in art.strip("\n").split("\n")]

    def size(self):
        rows = self._rows(self.art)
        return max(len(r) for r in rows) * DOT, len(rows) * DOT

    def svg(self, asleep):
        rows = self._rows(self.sleep_art if (asleep and self.sleep_art) else self.art)
        w, h = self.size()
        groups = {}  # color -> path data
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch == ".":
                    continue
                pos = f"M{x * DOT + DOT / 2:g} {y * DOT + DOT / 2:g}h0"
                col = self.colors[self.eye_under if (ch in self.eyes and asleep) else ch]
                groups.setdefault(col, []).append(pos)
        paths = "".join(f"<path stroke='{col}' d='{''.join(d)}'/>" for col, d in groups.items())
        zz = ""
        if asleep:
            zc = self.glow or "#ffffff"
            zz = (f"<g fill='{zc}' font-family='monospace' font-weight='bold'><text x='{w - 9}' y='8' font-size='7' opacity='.8'>z</text>"
                  f"<text x='{w - 4}' y='1' font-size='9' opacity='.5'>z</text></g>")
        # the box is padded 10px on top for the z's
        out = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 -10 {w} {h + 10}'>"
               f"<g fill='none' stroke-width='2.6' stroke-linecap='round'>{paths}"
               f"{'' if asleep else self.extra_awake}</g>{zz}</svg>")
        xml.dom.minidom.parseString(out)  # one XML error blanks the sprite
        return out

    def css(self, P):
        """CSS for the theme. P is the selector prefix ('.dark ' for dark-only themes)."""
        w, h = self.size()
        h += 10
        glow = f"filter:drop-shadow(0 0 5px {_alpha(self.glow, .45)});" if self.glow else ""
        # contain:layout makes the composer card the containing block for the fixed critter
        return (f"{P}[data-slot=composer-host]{{contain:layout}}"
                f'{P}.composer-tiptap>p:last-child::after{{content:"";position:fixed;top:{-(h - 1 + self.lift)}px;'
                f'margin-left:-3px;width:{w}px;height:{h}px;pointer-events:none;z-index:40;{glow}'
                f'background:url("{data_url(self.svg(True))}") 0 0/100% 100% no-repeat}}'
                f'{P}.composer-tiptap:focus>p:last-child::after{{background-image:url("{data_url(self.svg(False))}")}}')


# ---------------------------------------------------------------------------
# The cast, one per theme
# ---------------------------------------------------------------------------

FOX = Critter("arctic fox", """
...........W...W.
..........WW..WW.
..........WWWWWW.
..........WWEWWWW
...........WWWWWN
.....WWWWWWWWWW..
....WWWWWWWWWWW..
GW..WWWWWWWWWS...
GWW.WWWWWWWWWS...
.WWWWWWWWWWWWS...
..WWWWSWW.SWW....
...SS..SS..SS....
""", {"W": "#e2ecfa", "S": "#93a7c8", "E": "#07101a", "N": "#07101a", "G": "#8ff5d2"},
    sleep_art="""
.................
.................
.................
.................
...........W.W...
..........WWWWW..
.....WWWWWWWWWWW.
...WWWWWWWWWWSWWN
..GWWWWWWWWWWWWW.
..GGWWWWWWWWWWW..
...GGGWWWWWWWW...
....SSSSSSSSS....
""", glow="#8ff5d2")

PENGUIN = Critter("penguin", """
....KKKK.....
...KKKKKK....
...KKKWEKK...
...KKKWWKKO..
..KKKWWWWK...
..KKWWWWWWK..
.KKKWWWWWWKK.
.KKKWWWWWWKK.
..KKWWWWWWK..
..KKWWWWWWK..
...KWWWWWK...
...OO...OO...
""", {"K": "#4a6488", "W": "#e8f2fb", "E": "#0a0f16", "O": "#f2a65a"}, glow="#8cc4ee")

FISH = Critter("fish", """
.................
.......BBBB......
.....BBBBBBBB....
.T..BBBBBBBWEB...
.TTBBBBBBBBBBBB..
.TTTBBBBBBBBBBBB.
.TTBBBLLLLLLLBB..
.T..BBBLLLLLBB...
.....BBBBBBBB....
.......BBBB......
""", {"B": "#4a7bf0", "L": "#b6cbff", "T": "#2f5fe0", "W": "#dfe8ff", "E": "#06101a"},
    extra_awake=("<circle cx='50' cy='6' r='1.6' stroke='#b6cbff' stroke-width='.8'/>"
                 "<circle cx='48' cy='8' r='1.1' stroke='#b6cbff' stroke-width='.8'/>"),
    glow="#4a7bf0")

JELLY = Critter("jellyfish", """
.....CCCCC.....
...CCCCCCCCC...
..CCLCCCCCLCC..
..CCCECCCECCC..
..CCCCCCCCCCC..
..C.C.C.C.C.C..
..t.t.t.t.t.t..
...t.t.t.t.t...
..t.t.t.t.t.t..
...t...t...t...
""", {"C": "#2bc4c4", "L": "#b8fff4", "t": "#1fa3b8", "E": "#03161a"}, eye_under="C",
    glow="#5ef0e0")

DUCK = Critter("duck in a rain hat", """
....HHHHH........
...HHHHHHH.......
..HHHHHHHHH......
....YYYYEY.......
....YYYYYYOO.....
....YYYYYYOO.....
.....YYYY........
..YYYYYYYYY......
.YYYYYYYYYYY.....
.YYYYYYYYYYY.....
..YYYYYYYYY......
....OO..OO.......
""", {"H": "#5b8cc4", "Y": "#f2d36b", "O": "#f0a050", "E": "#0b0f14"}, eye_under="Y",
    extra_awake="<circle cx='4.5' cy='9' r='1.2' fill='#b9d4ee' stroke='none'/>",
    glow="#86aad0")

OWL = Critter("owl", """
..B.........B..
..BB.......BB..
..BBBBBBBBBBB..
.BBWWWBBBWWWBB.
.BBWEWBOBWEWBB.
.BBWWWBOBWWWBB.
.BBBBBBBBBBBBB.
.BBLBLBLBLBLBB.
.BBBLBLBLBLBBB.
..BBBBBBBBBBB..
...BBBBBBBBB...
....YY...YY....
""", {"B": "#6f78a8", "W": "#e8f0ff", "E": "#ffd27a", "O": "#c9a46a", "L": "#9db8ff", "Y": "#c9a46a"},
    glow="#9db8ff")

ASTRONAUT = Critter("astronaut", """
....WWWWW....
...WWWWWWW...
..WWVVVVVWW..
..WWVVVVGWW..
..WWVVVVVWW..
...WWWWWWW...
..PWWWWWWWP..
.WW.WWWWW.WW.
.W..WWRWW..W.
....WWWWW....
....WW.WW....
....WW.WW....
""", {"W": "#e6e4f5", "V": "#2a2560", "G": "#b4a8ff", "P": "#7b6cf0", "R": "#f07b8a"}, eyes="G", eye_under="V", glow="#b4a8ff")
