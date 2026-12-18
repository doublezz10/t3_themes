"""Shared toolkit for animated T3 Code themes.

T3 themes are CSS only: no JavaScript, no external files, at most 100,000
characters. These themes are built so that the browser never has to repaint
while they play:

  * the scenery is a static picture (CSS gradients plus one SVG), drawn once
    behind the whole window;
  * everything that moves is its own layer that the GPU slides, turns, scales
    or fades (CSS `translate`, `rotate`, `scale`, `transform`, `opacity`).
    No SMIL, no animation inside an SVG, no animated backgrounds.

Two kinds of moving layer:

  Ambient   a repeating tile of particles (snow, rain, plankton, stars) that
            scrolls by exactly one tile and loops.
  Stage     creatures that take turns crossing the screen. One stage is one
            element holding a tall strip of sprites; a stepped `transform`
            picks the sprite, `translate`/`rotate` keyframes fly it along a
            route. Sprites and routes cycle with coprime counts, so a stage
            with 4 sprites and 5 routes shows 20 different passes per loop.

Drawings are shaded with a real halftone screen (see halftone()): the art is
smooth, its opacity sets the dot size, so shapes get light and depth while
keeping the dot-matrix look.

Sizes are in "design units": the scene is 1600 x 1000 units and scales to
cover the window, like `background-size: cover` (CSS variable --u is one unit).

A theme's generate.py describes its scene with these helpers and calls
build_css() and write_theme().
"""
import json
import math
import os
import random
import re
import xml.dom.minidom

CSS_LIMIT = 100000  # T3's THEME_CSS_MAX_LENGTH
VIEW_W, VIEW_H = 1600, 1000
UNIT = "max(.0625vw,.1vh)"  # one design unit: the scene covers the window
FPS = 30  # frame rate of the moving layers; None = every display frame

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

_LEAD0 = re.compile(r"(?<![\d.])0\.(\d)")


def _n(v, p=2):
    """Compact number: 0.350 -> .35, -0.5 -> -.5, 12.0 -> 12."""
    s = f"{round(v, p):.{p}f}".rstrip("0").rstrip(".") if p else str(int(round(v)))
    if s in ("-0", ""):
        s = "0"
    return _LEAD0.sub(r".\1", s)


def U(v):
    """CSS length of v design units."""
    return "0" if not v else f"calc(var(--u)*{_n(v)})"


def squeeze(svg):
    """Shorten numbers (0.35 -> .35) and check the SVG parses: one XML error
    silently blanks the whole image."""
    svg = _LEAD0.sub(r".\1", svg)
    assert '"' not in svg, "use single quotes inside the SVG"
    xml.dom.minidom.parseString(svg)
    return svg


def data_url(svg):
    # Only % and # must be escaped (plus the quote style, which the SVG never uses).
    # Raw < and > are fine in every current browser and save ~6 characters per tag.
    return "data:image/svg+xml," + svg.replace("%", "%25").replace("#", "%23")


def dotted(color, width=3, gap=5):
    """Attributes for a dotted stroke (round dots spaced `gap` apart)."""
    return (f"fill='none' stroke='{color}' stroke-linecap='round' "
            f"stroke-dasharray='0 {gap:g}' stroke-width='{width:g}'")


def lin(gid, stops, x1=0, y1=0, x2=0, y2=1, units=None):
    """linearGradient. stops: (offset, color[, opacity]) tuples."""
    u = " gradientUnits='userSpaceOnUse'" if units else ""
    return (f"<linearGradient id='{gid}' x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}'{u}>" + _stops(stops)
            + "</linearGradient>")


def rad(gid, stops, cx=.5, cy=.5, r=.5, units=None):
    """radialGradient. stops: (offset, color[, opacity]) tuples."""
    u = " gradientUnits='userSpaceOnUse'" if units else ""
    return f"<radialGradient id='{gid}' cx='{cx:g}' cy='{cy:g}' r='{r:g}'{u}>" + _stops(stops) + "</radialGradient>"


def _stops(stops):
    out = ""
    for st in stops:
        off, col = st[0], st[1]
        op = f" stop-opacity='{st[2]:g}'" if len(st) > 2 and st[2] != 1 else ""
        out += f"<stop offset='{off:g}' stop-color='{col}'{op}/>"
    return out


# ---------------------------------------------------------------------------
# Halftone: smooth art in, dots out
# ---------------------------------------------------------------------------


def halftone_defs(pitch=5, tau=.3, k=8, glow=0, angle=0, s=""):
    """Defs for halftone(). pitch: dot spacing. glow: blur radius of a soft halo
    around the dots (0 = none). angle: screen angle in degrees. s: id suffix,
    for SVGs that use more than one screen.

    How it works: the art is multiplied by a grid of soft cones (white in the
    middle of each cell, black at its corners), then its alpha is thresholded
    hard. Where the art is opaque the whole cone survives (dots that almost
    touch); where it is faint only the tip does (a small dot). So the art's
    colour is the dot colour and its opacity is the dot size.
    """
    rot = f" patternTransform='rotate({angle:g})'" if angle else ""
    halo = (f"<feGaussianBlur stdDeviation='{glow:g}'/><feMerge><feMergeNode/><feMergeNode in='d'/></feMerge>"
            if glow else "")
    return (f"<radialGradient id='hc{s}'><stop stop-color='#fff'/><stop offset='1'/></radialGradient>"
            f"<pattern id='hp{s}' width='{pitch:g}' height='{pitch:g}' patternUnits='userSpaceOnUse'{rot}>"
            f"<circle cx='{pitch / 2:g}' cy='{pitch / 2:g}' r='{pitch * .72:.3g}' fill='url(#hc{s})'/></pattern>"
            f"<filter id='hf{s}' color-interpolation-filters='sRGB'>"
            f"<feColorMatrix values='1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 {k:g} {-k * tau:.3g}'"
            + (" result='d'" if glow else "") + f"/>{halo}</filter>")


def halftone(art, box, s=""):
    """Draw `art` through the dot screen. box = (x0, y0, x1, y1) around the art."""
    x0, y0, x1, y1 = box
    return (f"<g filter='url(#hf{s})'><mask id='hm{s}'><rect x='{x0:g}' y='{y0:g}' width='{x1 - x0:g}' height='{y1 - y0:g}' "
            f"fill='url(#hp{s})'/></mask><g mask='url(#hm{s})'>{art}</g></g>")


class Sprite:
    """One drawing that a Stage moves around.

    art     SVG drawn through the dot screen. Side views face +x.
    box     (x0, y0, x1, y1) around the art, in its own coordinates.
    size    scale on screen (1 = one art unit is one design unit).
    defs    extra <defs> (gradients).
    plain   SVG drawn on top without the screen (eyes, whiskers, thin lines).
    glow    halo radius around the dots.
    pitch   dot spacing on screen, in design units.
    """

    def __init__(self, name, art, box, size=1, defs="", plain="", glow=0, pitch=5, tau=.3):
        self.name, self.art, self.box, self.size = name, art, box, size
        self.defs, self.plain, self.glow, self.pitch, self.tau = defs, plain, glow, pitch, tau
        self.w = (box[2] - box[0]) * size
        self.h = (box[3] - box[1]) * size

    def svg(self):
        x0, y0, x1, y1 = self.box
        out = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}'><defs>"
               f"{halftone_defs(self.pitch / self.size, self.tau, glow=self.glow / self.size)}{self.defs}</defs>"
               f"{halftone(self.art, self.box)}{self.plain}</svg>")
        return squeeze(out)


# ---------------------------------------------------------------------------
# Paths: parse, bend, sample
# ---------------------------------------------------------------------------

_TOKEN = re.compile(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?")


def shift_path(d, dx, dy):
    """Translate a path that uses only absolute M/L/C/S/Q/T commands (x,y pairs)."""
    out, nums = [], []

    def flush():
        for i in range(0, len(nums), 2):
            out.append(f"{nums[i] + dx:g},{nums[i + 1] + dy:g}")
        nums.clear()

    for tok in _TOKEN.findall(d):
        if tok.isalpha():
            assert tok in "MLCSQTZ", f"shift_path only handles absolute M/L/C/S/Q/T/Z, got {tok}"
            flush()
            out.append(tok)
        else:
            nums.append(float(tok))
    flush()
    s = ""
    for part in out:  # join, adding a space only between two coordinate pairs
        s += (" " if s and not s[-1].isalpha() and not part.isalpha() else "") + part
    return s


def _cubics(d):
    """Parse an absolute M/L/C/S path (one subpath) into [p0, [(c1, c2, p), ...]]."""
    toks = _TOKEN.findall(d)
    cmd, nums, segs, start = None, [], [], None

    def pt(i):
        return (nums[i], nums[i + 1])

    def emit():
        nonlocal start
        if cmd is None:
            return
        if cmd == "M":
            start = pt(0)
            for i in range(2, len(nums), 2):  # implicit line-tos
                seg_line(pt(i))
        elif cmd == "L":
            for i in range(0, len(nums), 2):
                seg_line(pt(i))
        elif cmd == "C":
            for i in range(0, len(nums), 6):
                segs.append((pt(i), pt(i + 2), pt(i + 4)))
        elif cmd == "S":
            for i in range(0, len(nums), 4):
                last = segs[-1] if segs else None
                cur = last[2] if last else start
                c1 = (2 * cur[0] - last[1][0], 2 * cur[1] - last[1][1]) if last else cur
                segs.append((c1, pt(i), pt(i + 2)))
        else:
            raise AssertionError(f"routes support absolute M/L/C/S only, got {cmd}")

    def seg_line(p):
        a = segs[-1][2] if segs else start
        segs.append(((a[0] + (p[0] - a[0]) / 3, a[1] + (p[1] - a[1]) / 3),
                     (a[0] + 2 * (p[0] - a[0]) / 3, a[1] + 2 * (p[1] - a[1]) / 3), p))

    for tok in toks:
        if tok.isalpha():
            emit()
            cmd, nums = tok, []
        else:
            nums.append(float(tok))
    emit()
    return start, segs


def _split(p0, seg, t=.5):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p0, *seg
    lerp = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)  # noqa: E731
    a, b, c = lerp((x0, y0), (x1, y1)), lerp((x1, y1), (x2, y2)), lerp((x2, y2), (x3, y3))
    ab, bc = lerp(a, b), lerp(b, c)
    m = lerp(ab, bc)
    return (a, ab, m), (bc, c, (x3, y3))


def _fmt(p):
    return f"{round(p[0])},{round(p[1])}"


def _write(p0, segs):
    d = "M" + _fmt(p0)
    for c1, c2, p in segs:
        d += f"C{_fmt(c1)} {_fmt(c2)} {_fmt(p)}"
    return d


def wander_path(d, amount, rng):
    """A random variation of path d: bends of up to `amount` units sideways to the
    direction of travel (y for mostly-horizontal paths, x for vertical ones).
    Endpoints keep their off-screen coordinate, so sprites still park hidden."""
    p0, segs = _cubics(d)
    if not amount:
        return d
    if len(segs) == 1:
        segs = list(_split(p0, segs[0]))
    end = segs[-1][2]
    ax = 1 if abs(end[0] - p0[0]) >= abs(end[1] - p0[1]) else 0  # axis to bend along: 1 = y
    lo, hi = (90, VIEW_H - 90) if ax else (90, VIEW_W - 90)

    def nudge(p, dv):
        q = list(p)
        if lo <= p[ax] <= hi:  # leave deliberately off-screen points alone
            q[ax] = min(hi, max(lo, p[ax] + dv))
        return tuple(q)

    if rng.random() < .2:  # gentle: mostly the designed route
        amount *= .35
    out = []
    shared = rng.uniform(-1, 1)  # a common bias makes arcs/dips; independent parts make S-bends
    for i, (c1, c2, p) in enumerate(segs):
        last = i == len(segs) - 1
        dp = rng.uniform(-.6, .6) * amount if last else (shared * .6 + rng.uniform(-.7, .7)) * amount
        if i == 0:
            n1 = nudge(c1, (shared * .5 + rng.uniform(-.8, .8)) * amount)
        else:  # keep the joint smooth: mirror the previous outgoing control
            pc2, pp = out[-1][1], out[-1][2]
            n1 = (2 * pp[0] - pc2[0], 2 * pp[1] - pc2[1])
        n2 = nudge(c2, (shared * .5 + rng.uniform(-.8, .8)) * amount)
        np_ = nudge(p, dp) if not last else tuple((p[k] + (dp if k == ax else 0)) for k in (0, 1))
        out.append((n1, n2, np_))
    return _write(p0, out)


def _sample(d, n):
    """n points evenly spaced along path d, each with its heading: [(x, y, degrees)]."""
    p0, segs = _cubics(d)
    if not segs:  # a single point: stay put
        return [(p0[0], p0[1], 0.0)] * n
    fine, a = [p0], p0
    for c1, c2, p in segs:
        for i in range(1, 49):
            t = i / 48
            u = 1 - t
            fine.append((u ** 3 * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * p[0],
                         u ** 3 * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * p[1]))
        a = p
    acc = [0.0]
    for i in range(1, len(fine)):
        acc.append(acc[-1] + math.dist(fine[i], fine[i - 1]))
    out, j, prev = [], 0, None
    for k in range(n):
        want = acc[-1] * k / (n - 1)
        while j < len(acc) - 2 and acc[j + 1] < want:
            j += 1
        span = acc[j + 1] - acc[j] or 1
        f = (want - acc[j]) / span
        x = fine[j][0] + (fine[j + 1][0] - fine[j][0]) * f
        y = fine[j][1] + (fine[j + 1][1] - fine[j][1]) * f
        # heading from a window around the point, so it turns smoothly
        lo, hi = max(0, j - 6), min(len(fine) - 1, j + 7)
        th = math.degrees(math.atan2(fine[hi][1] - fine[lo][1], fine[hi][0] - fine[lo][0]))
        if prev is not None:  # unwrap, so the sprite never spins the long way round
            while th - prev > 180:
                th -= 360
            while th - prev < -180:
                th += 360
        prev = th
        out.append((x, y, th))
    return out


def _pos(x, y):
    """CSS `translate` value for a design point. Points beyond the scene's edge
    are measured from the window's edge in design units, so a sprite parked
    just outside stays outside at any window shape."""
    def ax(v, full, unit):
        if v < 0:
            return f"calc(var(--u)*{_n(v, 0)})"
        if v > full:
            return f"calc(100{unit} + var(--u)*{_n(v - full, 0)})"
        return f"{_n(v * 100 / full, 1)}{unit}"
    return f"{ax(x, VIEW_W, 'vw')} {ax(y, VIEW_H, 'vh')}"


# ---------------------------------------------------------------------------
# Moving layers
# ---------------------------------------------------------------------------


class Ambient:
    """A repeating tile of particles that scrolls by one tile and loops.

    tile      SVG text for one tile, tw x th design units (it repeats).
    dur       seconds to move by one tile.
    move      "down", "up", "left", "right", or None to stay put.
    slant     degrees the fall leans (down/up only): the layer is skewed and
              moves along the skew, so rain streaks point the way they fall.
    twinkle   (low, seconds): fade the whole layer between its opacity and
              `low` times it. Use two or three layers with different periods.
    light     a different tile for light mode (same size), e.g. darker flakes.
    fps       steps per second. Slow drifts look the same at 30 as at 60.
    """
    kind = "ambient"

    def __init__(self, tile, tw, th, dur=60, move="down", slant=0, opacity=1, twinkle=None, fps=FPS, light=None):
        self.tile, self.tw, self.th, self.dur, self.move = squeeze(tile), tw, th, dur, move
        self.slant, self.opacity, self.twinkle, self.fps = slant, opacity, twinkle, fps
        self.light = squeeze(light) if light else None
        assert move in ("down", "up", "left", "right", None)

    def css(self, host, k):
        tan = math.tan(math.radians(self.slant))
        m = math.ceil((VIEW_H + self.th) / 2 * abs(tan)) + 4 if self.slant else 0
        inset = {"down": f"{U(-self.th)} {U(-m)} 0", "up": f"0 {U(-m)} {U(-self.th)}",
                 "left": f"0 {U(-self.tw)} 0 0", "right": f"0 0 0 {U(-self.tw)}", None: "0"}[self.move]
        to = {"down": (self.th * tan, self.th), "up": (-self.th * tan, -self.th),
              "left": (-self.tw, 0), "right": (self.tw, 0), None: None}[self.move]
        anims, frames = [], ""
        if to:
            timing = f"steps({max(1, round(self.dur * self.fps))})" if self.fps else "linear"
            anims.append(f"za{k} {_n(self.dur)}s {timing} 0s infinite")
            frames += f"@keyframes za{k}{{to{{translate:{U(to[0])} {U(to[1])}}}}}"
        if self.twinkle:
            low, tdur = self.twinkle
            anims.append(f"zt{k} {_n(tdur)}s steps({max(2, round(tdur * 8))}) 0s infinite alternate")
            frames += f"@keyframes zt{k}{{to{{opacity:{_n(self.opacity * low)}}}}}"
        css = (f'{host}{{inset:{inset};background:url("{data_url(self.tile)}") 0 0/{U(self.tw)} {U(self.th)}'
               + (f";opacity:{_n(self.opacity)}" if self.opacity != 1 else "")
               + (f";transform:skewX({_n(self.slant)}deg)" if self.slant else "")
               + (f";animation:{','.join(anims)}" if anims else "") + "}")
        if self.light:
            assert not host.startswith(".dark "), "a light tile needs a theme with a light variant"
            css += f':root:not(.dark) {host}{{background-image:url("{data_url(self.light)}")}}'
        return css + frames

    def timeline(self):
        return []


class Custom:
    """Any other one-element layer. You write its CSS; `{k}` in both strings is
    replaced by the layer's number so keyframe names stay unique (call them
    z...{k}).

    style    declarations for the element, e.g.
             "inset:0;background:...;animation:zx{k} 9s steps(72) 0s infinite alternate"
             Write every animation as `name duration timing delay infinite`,
             with both times in seconds: the preview tool finds them that way.
    frames   its @keyframes. Only translate, rotate, scale, transform and
             opacity may be animated: those are the properties the GPU can
             animate without repainting. Use steps() for slow fades and sways.
    reduced  what prefers-reduced-motion does: "still" stops it, "gone" hides it.
    schedule optional [{name, start, end}] for the preview tool.
    """
    OK = {"translate", "rotate", "scale", "transform", "opacity", "animation-timing-function"}

    def __init__(self, style, frames="", reduced="still", schedule=()):
        self.style, self.frames, self.reduced, self.schedule = style, frames, reduced, list(schedule)
        for body in re.findall(r"\{([^{}]*)\}", frames.replace("{k}", "")):
            for decl in body.split(";"):
                if decl.strip():
                    prop = decl.split(":")[0].strip()
                    assert prop in self.OK, f"{prop} cannot be animated without repainting; animate one of {sorted(self.OK)}"

    def css(self, host, k):
        return f"{host}{{{self.style.replace('{k}', str(k))}}}" + self.frames.replace("{k}", str(k))

    def timeline(self):
        return self.schedule


class Route:
    """One way across the screen.

    path   absolute M/L/C/S path in design units (the scene is 1600 x 1000).
           Start and end it outside the scene by at least half the longest
           sprite, so sprites appear and leave at the edge. For ground stages
           only x matters.
    dur    seconds the crossing takes.
    at     seconds into the slot at which it sets off.
    lift   ground stages: extra height above the ground line, design units.
    fade   (seconds in, seconds out): fade in at the start and out at the end.
           With it a route may start or end on screen, or stay in one place
           ("M400,300" alone is a path of one point): a constellation that
           appears and fades, a meteor that burns out.
    """

    def __init__(self, path, dur, at=1, lift=0, fade=None):
        self.path, self.dur, self.at, self.lift, self.fade = path, dur, at, lift, fade


REST = None  # a route that stays off screen: the stage skips that turn


class Stage:
    """Sprites that take turns crossing the screen, one at a time.

    sprites   Sprite list. Side views face +x; they are mirrored on routes
              that run right to left.
    routes    Route list (REST entries skip a turn). Slot k uses route
              k mod len(routes) and the next sprite in a shuffled order whose
              length is coprime with len(routes), so pairings keep changing.
    slot      seconds per turn; every route must fit: at + dur < slot.
    kind      "free"     turns to face along the route (swimmers, flyers)
              "upright"  stays upright (drifters, things that float)
              "ground"   upright, walking along a ground line; pivots at its
                         feet. `ground` is the line's CSS `top` within the chat
                         area (default: 120 units above its bottom edge)
    offset    seconds before this stage's first slot starts. Give stages the
              same slot and different offsets to make them take turns.
    pulse     (property, from, to, seconds): a looping wobble on a channel the
              route does not use, e.g. ("rotate", "-4deg", "4deg", .45) for a
              waddle, or ("scale", "1 1", "1 .4", .3) to flap a bird seen from
              below (that needs mirror=False).
    mirror    False for sprites that look right in any direction (top views).
    fps       steps per second along the route; None = every display frame.
    """
    kind_ = "stage"

    def __init__(self, sprites, routes, slot, kind="free", offset=0, pulse=None, opacity=1, ground=None,
                 rounds=2, seed=1, mirror=True, fps=None, seg=2.0, spacing=2400):
        assert kind in ("free", "upright", "ground")
        self.sprites, self.routes, self.slot, self.kind = sprites, routes, slot, kind
        self.offset, self.pulse, self.opacity = offset, pulse, opacity
        self.ground = ground or f"calc(100% - {U(120)})"
        self.mirror, self.fps, self.seg, self.spacing = mirror, fps, seg, spacing
        for r in routes:
            assert r is REST or (r.at >= .3 and r.at + r.dur <= slot - .3), "route does not fit its slot"
        if pulse:
            used = {"translate", "transform"} | ({"rotate"} if kind == "free" else set()) | ({"scale"} if mirror else set())
            assert pulse[0] not in used, f"pulse on {pulse[0]} would fight the route; use another channel"
        n, R = len(sprites), len(routes)
        rng = random.Random(seed)
        M = max(1, n * rounds)
        while math.gcd(M, R) != 1:
            M += 1
        seq = []
        while len(seq) < M:
            r = list(range(n))
            rng.shuffle(r)
            if seq and r[0] == seq[-1] and n > 1:
                r[0], r[1] = r[1], r[0]
            seq += r
        seq = seq[:M]
        if n > 1 and seq[-1] == seq[0]:  # the order wraps around
            for i in range(M - 2, 0, -1):
                if seq[i] != seq[0] and seq[i - 1] != seq[-1] and seq[i] != seq[-2 if M > 2 else 0]:
                    seq[i], seq[-1] = seq[-1], seq[i]
                    break
        self.seq = seq

    # -- geometry of one route -------------------------------------------------
    def _points(self, r):
        n = max(1, round(r.dur / self.seg)) + 1 if self.kind != "ground" else 2
        pts = _sample(r.path, n)
        left = pts[-1][0] < pts[0][0]
        return pts, left and self.mirror

    def css(self, host, k):
        N, R, M, L, S = len(self.sprites), len(self.routes), len(self.seq), self.slot, self.spacing
        W = math.ceil(max(s.w for s in self.sprites)) + 2
        any_mirror = self.mirror and any(r is not REST and self._points(r)[1] for r in self.routes)
        any_fade = any(r is not REST and r.fade for r in self.routes)
        assert not (any_fade and self.opacity != 1), "a stage with fading routes cannot also set opacity"
        # the strip: one cell per sprite, S apart, each sprite centred on its cell
        # (ground sprites stand with their feet on the cell centre)
        bgs = []
        for i, s in enumerate(self.sprites):
            top = i * S + S / 2 - (s.h if self.kind == "ground" else s.h / 2)
            bgs.append(f'url("{data_url(s.svg())}") 50% {U(top)}/{U(s.w)} {U(s.h)} no-repeat')
        sel = lambda i: f"translate(-50%,{_n(-(i + .5) / N * 100, 3)}%)"  # noqa: E731
        T = R * L
        pct = lambda t: _n(t / T * 100, 3) + "%"  # noqa: E731
        steps = f"steps({max(1, round(self.seg * self.fps))})" if self.fps else "linear"
        park = "-300vw 0"
        frames = [f"0%{{translate:{park};animation-timing-function:step-end}}"]
        for j, r in enumerate(self.routes):
            if r is REST:
                continue
            pts, mir = self._points(r)
            t0 = j * L + r.at
            for i, (x, y, th) in enumerate(pts):
                last = i == len(pts) - 1
                if self.kind == "ground":
                    xs = _pos(x, 0).rsplit(" ", 1)[0]
                    decl = f"translate:{xs} {_n(-r.lift / (N * S) * 100, 3)}%"
                else:
                    decl = f"translate:{_pos(x, y)}"
                if self.kind == "free":
                    decl += f";rotate:{_n(th - 180 if mir else th, 0)}deg"
                if any_mirror and (i == 0 or last):
                    decl += ";scale:-1 1" if mir else ";scale:1"
                if any_fade and (i == 0 or last):
                    decl += ";opacity:0" if r.fade else ";opacity:1"
                if last:
                    decl += ";animation-timing-function:step-end"
                elif self.kind == "ground" and self.fps:
                    decl += f";animation-timing-function:steps({round(r.dur * self.fps)})"
                frames.append(f"{pct(t0 + r.dur * i / (len(pts) - 1))}{{{decl}}}")
            if r.fade:  # opacity has its own keyframes, between the first and the last
                fi, fo = r.fade
                assert fi + fo <= r.dur
                frames.insert(len(frames) - len(pts) + 1, f"{pct(t0 + fi)}{{opacity:1}}")
                frames.insert(len(frames) - 1, f"{pct(t0 + r.dur - fo)}{{opacity:1}}")
        cast = "".join(f"{_n(i / M * 100, 3)}%{{transform:{sel(s)}}}" for i, s in enumerate(self.seq))
        d = _n(self.offset)
        anims = [f"zr{k} {_n(T)}s {steps} {d}s infinite", f"zc{k} {_n(M * L)}s step-end {d}s infinite"]
        extra = ""
        if self.pulse:
            prop, a, b, pd = self.pulse
            anims.append(f"zp{k} {_n(pd)}s steps({max(2, round(pd * 30))}) 0s infinite alternate")
            extra = f"@keyframes zp{k}{{from{{{prop}:{a}}}to{{{prop}:{b}}}}}"
        top = self.ground if self.kind == "ground" else "0"
        css = (f"{host}{{left:0;top:{top};width:{U(W)};height:{U(N * S)};transform-origin:0 0;translate:{park};"
               f"transform:{sel(self.seq[0])};background:{','.join(bgs)}"
               + (f";opacity:{_n(self.opacity)}" if self.opacity != 1 else "")
               + f";animation:{','.join(anims)}}}"
               f"@keyframes zr{k}{{{''.join(frames)}}}@keyframes zc{k}{{{cast}}}{extra}")
        return css

    def timeline(self, passes=80):
        out = []
        R, M = len(self.routes), len(self.seq)
        for j in range(min(R * M, passes)):
            r = self.routes[j % R]
            if r is REST:
                continue
            s = self.offset + j * self.slot + r.at
            out.append({"name": self.sprites[self.seq[j % M]].name, "start": round(s, 2), "end": round(s + r.dur, 2)})
        return out

    def loop(self):
        return len(self.routes) * len(self.seq) * self.slot


def crossings(n, rng, dur=(16, 24), y=(180, 760), reach=320, bend=160, to_left=None, at=(1, 4), tilt=140):
    """n random routes across the scene: each starts `reach` units outside one
    side, ends outside the other and bends on the way. to_left: True/False to
    fix the direction, None to mix. Returns Route objects."""
    out = []
    for i in range(n):
        left = rng.random() < .5 if to_left is None else to_left
        y0 = rng.uniform(*y)
        y1 = min(y[1], max(y[0], y0 + rng.uniform(-tilt, tilt)))
        xa, xb = (VIEW_W + reach, -reach) if left else (-reach, VIEW_W + reach)
        d = f"M{xa:g},{y0:.0f}C{xa + (xb - xa) * .33:.0f},{y0:.0f} {xa + (xb - xa) * .66:.0f},{y1:.0f} {xb:g},{y1:.0f}"
        out.append(Route(wander_path(d, bend, rng), rng.randrange(dur[0], dur[1] + 1, 2), round(rng.uniform(*at), 1)))
    return out


def walks(n, rng, dur=(22, 30), reach=300, to_left=None, at=(1, 4), lift=(0, 14)):
    """n routes for a ground stage: straight walks, some each way."""
    out = []
    for i in range(n):
        left = (i % 2 == 1) if to_left is None else to_left
        xa, xb = (VIEW_W + reach, -reach) if left else (-reach, VIEW_W + reach)
        out.append(Route(f"M{xa:g},0L{xb:g},0", rng.randrange(dur[0], dur[1] + 1, 2), round(rng.uniform(*at), 1),
                         lift=round(rng.uniform(*lift))))
    return out


def specks(n, color, seed=7, radii=(1.3, 1.6, 2), opacities=(.25, .35, .5, .65), w=VIEW_W, h=VIEW_H, margin=0):
    """Scattered dots (plankton, stars, dust, snow) as one <g>."""
    rng = random.Random(seed)
    dots = "".join(f"<circle cx='{rng.randint(margin, w - margin)}' cy='{rng.randint(margin, h - margin)}' "
                   f"r='{rng.choice(radii):g}' opacity='{rng.choice(opacities):g}'/>" for _ in range(n))
    return f"<g fill='{color}'>{dots}</g>"


def tile(inner, tw, th, defs=""):
    """Wrap particles as a tw x th tile for Ambient."""
    d = f"<defs>{defs}</defs>" if defs else ""
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {tw:g} {th:g}'>{d}{inner}</svg>"


def scene_svg(defs, *layers, w=VIEW_W, h=VIEW_H):
    """A static scenery picture, w x h design units."""
    return squeeze(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w:g} {h:g}'>"
                   f"<defs>{defs}</defs>{''.join(layers)}</svg>")


def place(w, h, x="50%", y="0"):
    """Placement for a scenery picture of w x h design units: its top-left corner at (x, y)."""
    return f"{x} {y}/{U(w)} {U(h)} no-repeat"


# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------


def _rgb(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    """Blend hex colors: t=0 gives a, t=1 gives b."""
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(_rgb(a), _rgb(b)))


def _lum(c):
    r, g, b = (v / 255 for v in _rgb(c))
    return .2126 * r + .7152 * g + .0722 * b


def palette(canvas, accent, sidebar, dark=True):
    """A full set of T3 color roles tinted to match the scene, so message bubbles,
    menus, code blocks, inputs and the terminal all belong to the theme.
    Roles cost nothing against the CSS size limit."""
    ink = "#ffffff" if dark else "#0b1220"
    lift = (lambda t: mix(canvas, mix("#ffffff", accent, .25), t)) if dark else (lambda t: mix(canvas, "#ffffff", t * 4))
    on_accent = "#06101a" if _lum(accent) > .45 else "#ffffff"
    tint = lambda t: mix(canvas, accent, t)  # noqa: E731
    muted_text = mix(mix(ink, accent, .12), canvas, .38)
    return {
        "canvas": canvas, "chrome": sidebar, "toolbar": sidebar, "sidebar": sidebar,
        "sidebarBorder": mix(sidebar, accent, .1 if dark else .14),
        "border": mix(lift(.07), accent, .06) if dark else mix(canvas, ink, .1),
        "accent": accent, "accentForeground": on_accent, "focus": accent,
        "surface": lift(.035), "surfaceRaised": lift(.06), "surfaceOverlay": lift(.045),
        "input": mix(lift(.08), accent, .1) if dark else mix(canvas, ink, .14),
        "messageSurface": tint(.18 if dark else .12),
        "messageAction": accent, "messageActionForeground": on_accent,
        "messageActionHover": mix(accent, "#ffffff" if dark else "#000000", .15),
        "accentSurface": tint(.14 if dark else .1), "accentSurfaceForeground": mix(accent, ink, .45),
        "update": accent, "updateForeground": mix(accent, ink, .4), "updateSurface": tint(.12),
        "muted": tint(.1), "secondary": tint(.08), "secondaryForeground": mix(ink, accent, .06),
        "mutedForeground": muted_text, "secondaryLabel": muted_text, "sidebarMutedForeground": muted_text,
        "sidebarControlSurface": sidebar,
        "sidebarRowHover": mix(sidebar, accent, .1), "sidebarRowActive": mix(sidebar, accent, .16),
        "sidebarRowSelected": mix(sidebar, accent, .2),
        "codeBackground": mix(canvas, "#000000", .3) if dark else mix(canvas, "#ffffff", .6),
        "terminalBackground": mix(canvas, "#000000", .25) if dark else mix(canvas, "#ffffff", .5),
        "terminalCursor": mix(accent, ink, .35), "terminalSelection": tint(.3),
        "searchMatchBackground": tint(.35), "searchMatchActiveBackground": accent,
        "searchMatchActiveForeground": on_accent,
    }


def _alpha(c, a):
    return c + f"{round(a * 255):02x}"


# ---------------------------------------------------------------------------
# Theme CSS
# ---------------------------------------------------------------------------

WRAP = "[data-slot=sidebar-wrapper]"
MAIN = "[data-slot=sidebar-inset]>div"
CANVAS = "[data-chat-canvas]"
CHAT = "[data-workspace-area=conversation]"
# pseudo-elements that can carry a moving layer, back to front (they all sit
# behind the chat's own content)
HOSTS = [MAIN + "::before", CANVAS + "::before", CHAT + "::before", CHAT + "::after", CANVAS + "::after", MAIN + "::after"]
_PICK = {0: [], 1: [2], 2: [2, 3], 3: [1, 2, 3], 4: [1, 2, 3, 4], 5: [1, 2, 3, 4, 5], 6: [0, 1, 2, 3, 4, 5]}


def build_css(dark, light=None, scene=None, layers=(), critter=None, glass=False):
    """Theme CSS.

    dark / light: dicts with
        bg         scene color behind everything
        under      CSS gradients behind the scenery (sky, water), front first
        over       CSS gradients in front of it (glow, vignette)
        veil       color over the chat area (alpha hex)
        veil_chat  extra veil once a thread has messages, so text stays readable
        accent     theme accent (tints bubbles, the current thread, menus)
        sidebar    sidebar color; drawn see-through, with the scenery behind it
        sheen      optional list of 2-4 theme colors for gradients (send button, code-block line, switches)
    scene: static scenery. Either one SVG (scene_svg()), which covers the window
        anchored to its bottom edge, or a list of (svg, placement) pairs, front
        first, where placement is CSS `position/size repeat`.
    layers: Ambient and Stage objects, back to front (at most 6). They play
        inside the chat area only, behind its content and veil.
    critter: an optional critters.Critter that keeps you company on the composer.
    glass: True blurs what is behind the sidebar, the header and the composer
        (frosted glass). It looks lovely and roughly triples the theme's GPU
        cost: a blur has to be redone on every frame in which anything on screen
        moves, even if nothing moves behind it. Off by default: panels are
        tinted and see-through but not blurred, and T3's own blur inside the
        window (the composer card, floating buttons) is switched off too.
        Menus and dialogs are drawn outside the window's wrapper and keep
        theirs; they are short-lived.
    Without `light`, everything applies in dark mode only.

    The layout relies on T3's markup: the scenery hangs off the sidebar wrapper
    and the moving layers off the chat canvas. If a T3 update renames one, that
    part quietly disappears and the rest keeps working.
    """
    P = "" if light else ".dark "
    R = ":root" if light else ".dark"
    ac = dark["accent"]
    sheen = dark.get("sheen") or [ac, mix(ac, "#ffffff", .35)]  # theme colors for gradients
    t = lambda a: _alpha(ac, a)  # noqa: E731  accent at alpha a
    assert len(layers) <= 6, "at most six moving layers"
    scenes = [(scene, "50% 100%/cover no-repeat")] if isinstance(scene, str) else list(scene or [])

    def vars_(p, lm=False):
        bg = p["bg"]
        sn = list(p.get("over") or []) + [f"var(--s{i}) {place}" for i, (_, place) in enumerate(scenes)] + list(p.get("under") or [])
        return (f"--bg:{bg};--sn:{','.join(sn + [bg])};--veil:{p['veil']};--vc:{p['veil_chat']};"
                f"--sb:{_alpha(p['sidebar'], (.78 if lm else .5) if glass else (.9 if lm else .8))};"
                f"--hd:{_alpha(bg, .8 if glass else .88)};"
                f"--bu:{_alpha(mix(bg, ac, .12 if lm else .16), .8)};--po:{_alpha(mix(bg, '#ffffff' if lm else ac, .6 if lm else .07), .86)};"
                f"--rc:{_alpha(bg, .86 if lm else .74)};--cp:{_alpha(mix(bg, '#ffffff' if lm else ac, .5 if lm else .06), .4 if glass else .55)};"
                f"--ds:{'#0f172a26' if lm else '#000000a6'}")

    W = P + WRAP
    blur = ";backdrop-filter:var(--glass-backdrop-filter,blur(var(--glass-blur,12px)) saturate(1.25))" if glass else ""
    css = (
        f"{R}{{--u:{UNIT};" + "".join(f'--s{i}:url("{data_url(svg)}");' for i, (svg, _) in enumerate(scenes)) + f"{vars_(dark)};"
        f"--sh:inset 0 -14px 22px -16px {t(.6)},inset 0 1px 0 #ffffff0d}}"
        + (f":root:not(.dark){{{vars_(light, True)}}}" if light else "")
        # the scenery: one static picture behind the whole window
        + f"{W}{{isolation:isolate" + ("" if glass else ";--glass-backdrop-filter:none") + "}"
        # no blur inside the window. Newer T3 builds read --glass-backdrop-filter;
        # older ones blur the composer with utility classes, which need overriding.
        + ("" if glass else f"{W} *,{W} ::before,{W} ::after{{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}}")
        + f'{W}::before{{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:var(--sn);will-change:transform}}'
        f"{W} :is([data-slot=sidebar-inset],{MAIN},{CANVAS},[data-timeline-loading],[data-chat-composer-form]){{background:#0000!important}}"
        f"{W} {CHAT}{{background:var(--veil)!important}}"
        f"{W} .messages-timeline-scroll{{background:var(--vc)!important}}"
        # see-through panels (blurred only with glass=True)
        f"{P}[data-slot=sidebar-inner]{{background:var(--sb)!important{blur}}}"
        f"{W} [data-chat-header]{{background:var(--hd)!important{blur}}}"
        # reading card: a rounded scrim behind each block of chat text, so the
        # scene can show at full strength around it (idea from Starry Ridge)
        f"{W} [data-timeline-root]{{background:var(--rc);background-clip:padding-box;border-block:.2rem solid #0000;"
        f"border-radius:1rem;padding:.35rem .85rem}}"
        f"{W} [data-timeline-root]:has([data-message-role]){{padding-block:.65rem}}"
        f"{W} [data-timeline-root]:has([data-timeline-row-kind]:empty){{padding:0;border:0;background:none}}"
        f"{W} [data-timeline-root]:has([data-message-role=user]){{background:none;padding-inline:0}}"
        # composer: T3's own glass card, tinted, with an accent glow that brightens while you type
        f"{P}[data-slot=composer-host]{{background:linear-gradient(160deg,{t(.1)},#0000 55%),var(--cp)!important;"
        f"box-shadow:0 14px 34px -14px {t(.45)},0 10px 28px -8px var(--ds),inset 0 1px 0 #ffffff12!important;"
        f"transition:box-shadow .4s}}"
        f"{P}[data-slot=composer-host]::after{{border-color:{t(.22)}!important;transition:border-color .4s}}"
        f"{P}[data-slot=composer-host]:focus-within{{"
        f"box-shadow:0 0 0 1px {t(.22)},0 16px 44px -12px {t(.6)},0 10px 28px -8px var(--ds),inset 0 1px 0 #ffffff18!important}}"
        f"{P}[data-slot=composer-host]:focus-within::after{{border-color:{t(.48)}!important}}"
        f"{P}.composer-tiptap{{caret-color:{sheen[1]}}}"
        f"{P}[data-chat-composer-form] button[class~=bg-message-action]:not(:disabled){{"
        f"background:radial-gradient(100% 60% at 50% 0%,#ffffff2e,#0000 70%),linear-gradient(150deg,{sheen[0]},{sheen[1]})!important;"
        f"box-shadow:inset 0 1px 0 #ffffff38,0 0 14px -3px {t(.7)}!important}}"
        # accent touches: bubbles, current thread, menus, dialogs, tooltips
        f"{P}[data-user-message-bubble]{{background:linear-gradient(90deg,{t(.26)},{t(.06)}),var(--bu)!important;box-shadow:var(--sh),0 10px 22px -10px {t(.4)}!important}}"
        f"{P}[data-thread-item] [aria-current=page]{{background:linear-gradient(90deg,{t(.32)},{t(.08)} 60%,#0000)!important;box-shadow:var(--sh)!important}}"
        f"{P}:is([data-slot=popover-popup],[data-slot=menu-popup],[data-slot=dialog-popup],[data-slot=tooltip-popup]){{"
        f"background:linear-gradient(160deg,{t(.14)},#0000 45%),var(--po)!important;border-color:{t(.18)}!important;"
        f"backdrop-filter:blur(18px) saturate(1.3);box-shadow:inset 0 1px 0 #ffffff0f,0 24px 60px -20px var(--ds)!important}}"
        f"{P}[data-thread-details-card]{{background-image:linear-gradient(135deg,{t(.14)},#0000 60%)!important;border-color:{t(.14)}!important}}"
        f"{P}[data-slot=switch][data-checked]{{background:linear-gradient(90deg,{sheen[0]},{sheen[1]})!important}}"
        # code blocks get a thin line of the theme's colors along the top
        f"{P}.chat-markdown-codeblock{{position:relative}}"
        f'{P}.chat-markdown-codeblock::before{{content:"";position:absolute;inset:0 0 auto;height:1px;z-index:2;pointer-events:none;'
        f"background:linear-gradient(90deg,#0000,{','.join(sheen)},#0000)}}"
        f"{P}::selection{{background:{t(.38)}}}"
        f"{P}::-webkit-scrollbar-thumb{{background:{t(.28)};border-radius:99px}}"
        f"{P}[data-slot=scroll-area-thumb]{{background:{t(.32)}!important}}"
    )
    if layers:
        # moving layers: each is one element the GPU moves; nothing is repainted
        picks = _PICK[len(layers)]
        hosts = [P + HOSTS[i] for i in picks]
        css += (f'{",".join(hosts)}{{content:"";position:absolute;z-index:-1;pointer-events:none;will-change:transform}}'
                # position:relative for T3's side-panel chat canvas, which is not positioned
                f"{P}{CANVAS}{{position:relative;overflow:clip}}")
        if 0 in picks or 5 in picks:
            css += f"{P}{MAIN}{{overflow:clip!important}}"
        still, gone = [], []
        for k, (layer, host, i) in enumerate(zip(layers, hosts, picks)):
            if isinstance(layer, Stage):
                assert layer.kind != "ground" or i in (1, 2, 3, 4), "put ground stages in the middle of the layer list"
            (gone if isinstance(layer, Stage) or getattr(layer, "reduced", "") == "gone" else still).append(host)
            css += layer.css(host, k)
        css += "@media (prefers-reduced-motion:reduce){"
        if still:
            css += f"{','.join(still)}{{animation:none!important}}"
        if gone:
            css += f"{','.join(gone)}{{content:none!important}}"
        css += "}"
    if critter:
        css += critter.css(P)
    return css


def timeline(layers):
    """Who is on screen when: [{name, start, end}] sorted by start."""
    out = []
    for layer in layers:
        out += layer.timeline()
    return sorted(out, key=lambda p: p["start"])


def loop_seconds(layers):
    loops = [round(layer.loop()) for layer in layers if isinstance(layer, Stage) and len(layer.sprites) * len(layer.routes) > 1]
    if not loops:
        return None
    out = loops[0]
    for v in loops[1:]:
        out = out * v // math.gcd(out, v)
    return out


def gallery_html(sprites, bg, scale=1, cols=4):
    """Static sheet of every sprite, for checking the drawings."""
    cells = ""
    for s in sprites:
        k = min(scale, 340 / s.w, 300 / s.h)
        cells += (f"<figure style='margin:0;width:375px;height:340px;display:flex;flex-direction:column;align-items:center;justify-content:center'>"
                  f"<img src=\"{data_url(s.svg())}\" width='{s.w * k:g}' height='{s.h * k:g}'>"
                  f"<figcaption style='color:#8a93a3;font:13px sans-serif;padding-top:8px'>{s.name}</figcaption></figure>")
    return (f"<!doctype html><meta charset=utf-8><body style='margin:0;background:{bg};display:flex;flex-wrap:wrap;"
            f"width:1500px'>{cells}</body>")


def write_theme(out_dir, theme_id, name, css, accent, dark_chrome, light_chrome=None, layers=(), sprites=(),
                gallery_bg="#0c1117", notes=None, calm=None):
    """Validate and write everything a theme folder needs.

    dark_chrome / light_chrome: at least {"canvas": ..., "sidebar": ...}. The rest of
    T3's color roles are derived from these and the accent (see palette()); any role
    given here overrides the derived one.
    calm: (css, layers) for the same scene with nothing crossing it. It is
    written as a sibling theme, ../<theme_id>-calm, named "<name> Calm".
    """
    if calm:
        write_theme(os.path.join(out_dir, "..", theme_id + "-calm"), theme_id + "-calm", name + " Calm", calm[0],
                    accent, dark_chrome, light_chrome, layers=calm[1])
    assert len(css) <= CSS_LIMIT, f"theme css is {len(css)} chars; T3 allows {CSS_LIMIT}"
    assert "\\" not in css, "T3 drops declarations that contain a backslash"
    assert "@import" not in css and "image-set(" not in css
    for m in re.finditer(r"url\(([^)]{0,12})", css):
        # (url(%23id) is a reference inside one of the embedded SVGs)
        assert m.group(1).startswith(('"data:', "#", "%23")), f"T3 only allows data: urls, got url({m.group(1)}"
    os.makedirs(os.path.join(out_dir, "preview"), exist_ok=True)

    def w(path, text):
        with open(os.path.join(out_dir, path), "w") as fh:
            fh.write(text)

    w("theme.css", css)
    chrome = palette(dark_chrome["canvas"], accent, dark_chrome["sidebar"])
    chrome.update(dark_chrome)
    canvas = chrome.pop("canvas")
    chrome.pop("accent")
    theme = {"version": 1, "name": name, "appearance": "dark", "canvas": canvas, "accent": accent, "colors": chrome}
    if light_chrome:
        lc = palette(light_chrome["canvas"], light_chrome.get("accent", accent), light_chrome["sidebar"], dark=False)
        lc.update(light_chrome)
        theme["variants"] = {"light": lc}
    theme["css"] = css
    w("theme.json", json.dumps(theme, indent=2) + "\n")
    if sprites:
        w("preview/gallery.html", gallery_html(sprites, gallery_bg))
    loop = loop_seconds(layers)
    info = {"id": theme_id, "loop_seconds": loop, "has_light": bool(light_chrome), "schedule": timeline(layers)}
    if notes:
        info["notes"] = notes
    w("preview/timeline.json", json.dumps(info, indent=1) + "\n")
    print(f"{name}: css {len(css)}/{CSS_LIMIT} chars, {len(layers)} moving layers"
          + (f", loop {loop / 3600:.1f} h" if loop else ""))
    return theme
