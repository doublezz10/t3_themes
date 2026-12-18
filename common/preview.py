"""Render preview screenshots and GIFs for a theme, through its real theme.css.

    python3 common/preview.py deep-sea                 # stills, GIF and gallery
    python3 common/preview.py deep-sea --only stills
    python3 common/preview.py deep-sea --clip whale:106:12

The page is a mock of T3 Code's window that copies the parts of its markup the
themes hook into (sidebar wrapper, chat header, chat canvas, conversation
area, composer overlay with T3's own glass card), so the theme's CSS lands
where it would in the app.

Each frame is a fresh headless Chrome page with the theme's animations frozen
at the wanted moment (paused, with a negative delay), so frames are
deterministic. Needs Google Chrome and ffmpeg. Set T3_PREVIEW_WORKERS to limit
parallel Chrome processes (default 8).

Outputs go to <theme>/preview/:
  home.png, conversation.png            (+ -light versions if the theme has light mode)
  home.gif                              (themes with creatures)
  gallery.png                           (from gallery.html)
  any --clip name:start:seconds         -> name.gif
"""
import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
FPS = 10
WIN = (1440, 900)


def freeze_css(css, t):
    """The theme's CSS with every animation paused at time t (seconds)."""
    def fix(m):
        parts = []
        for part in m.group(1).split(","):
            toks = part.split()
            times = [i for i, x in enumerate(toks) if re.fullmatch(r"-?[\d.]+s", x)]
            if not times:
                return m.group(0)
            if len(times) == 1:
                toks.insert(times[0] + 1, "0s")
                times.append(times[0] + 1)
            toks[times[1]] = f"{float(toks[times[1]][:-1]) - t:g}s"
            parts.append(" ".join(toks + ["paused"]))
        return "animation:" + ",".join(parts)
    return re.sub(r"animation:([^;}]+)", fix, css)


def _row(kind, inner, role=None):
    # mirrors T3's markup: one [data-timeline-root] lane per timeline row
    r = f" data-message-role={role}" if role else ""
    return (f"<div class=messages-timeline-row-frame><div class=chat-content-lane data-timeline-root=true>"
            f"<div data-timeline-row-kind={kind}{r}>{inner}</div></div></div>")


MESSAGES = "".join((
    _row("message", "<div class=ub data-user-message-bubble>Can you add a jitter plot of the per-mouse firing rates "
                    "to Fig. 3b, matching the existing palette?</div>", "user"),
    _row("message", """<div class=chat-markdown><p>Done. I added a strip plot of per-mouse means on top of the bars in <code>fig3.py</code>, using the same two-tone palette, and ran the figure checker.</p>
<div class=chat-markdown-codeblock><pre>ax.scatter(x + jitter, rates, s=9, color=PALETTE["key"],
           alpha=.8, linewidths=0, zorder=3)
pubfig.finalize_figure(fig, "fig3b.pdf")</pre></div>
<p>The checker passed with no warnings. Points sit between the error bars and don't overlap the significance brackets.</p></div>""", "assistant"),
    _row("message", "<div class=ub data-user-message-bubble>Nice, can you make the dots a bit bigger?</div>", "user"),
    _row("message", "<div class=chat-markdown><p>Bumped the marker size from 9 to 14 and re-exported. Updated figure is at "
                    "<code>figures/fig3b.pdf</code>.</p></div>", "assistant"),
))

THREADS = ["Fig 3b jitter plot", "Theme ideas", "Spike sorting batch", "Reviewer 2 response", "Poster layout"]


def mock_html(css, theme, mode, view, freeze=None, size=None):
    """A page shaped like T3 Code's window, wearing the theme.
    view: "home" (new thread) or "conversation". freeze: seconds, or None to let it play."""
    dark = mode == "dark"
    roles = dict(theme.get("colors", {})) if dark else dict(theme.get("variants", {}).get("light", {}))
    canvas = theme["canvas"] if dark else roles.get("canvas", "#eef2f6")
    accent = roles.get("accent", theme["accent"])
    g = lambda k, d: roles.get(k, d)  # noqa: E731
    ink = "#f4f6fa" if dark else "#10151d"
    c = dict(canvas=canvas, ink=ink, accent=accent, sidebar=g("sidebar", canvas), toolbar=g("toolbar", canvas),
             border=g("border", "#2a2e37"), muted=g("mutedForeground", "#8a8f99"), raised=g("surfaceRaised", canvas),
             bubble=g("messageSurface", canvas), code=g("codeBackground", canvas), sel=g("sidebarRowSelected", canvas),
             inl=g("muted", canvas), chrome=g("chrome", canvas), sbmuted=g("sidebarMutedForeground", "#8a8f99"),
             action=g("messageAction", accent), actionfg=g("messageActionForeground", "#fff"))
    conv = view == "conversation"
    if freeze is not None:
        css = freeze_css(css, freeze)
    # mirrors T3's editor markup so the typing companion lands where it would in the app:
    # the conversation view has a focused draft (critter awake), the home view an empty one (asleep)
    draft = "<p>Make the dots a bit bigger</p>" if conv else "<p><br></p>"
    ph = "" if conv else "<div class=ph>Ask anything, / for commands, @ for context</div>"
    composer = (f"<div data-slot=composer-shell><div data-slot=composer-host><form data-chat-composer-form>"
                f"<div class=ed><div class=composer-tiptap contenteditable {'autofocus' if conv else ''}>{draft}</div>{ph}</div>"
                f"<div class=tools><span>Full access</span><span>project</span><span>main</span><b>Fable 5.2</b>"
                f"<button type=button class='send bg-message-action'>&#8593;</button></div></form></div></div>")
    if conv:
        body = (f"<div class=messages-timeline-scroll>{MESSAGES}</div>")
        overlay = f"<div data-workspace-area=composer data-chat-composer-overlay><div class=chat-composer-lane>{composer}</div></div>"
    else:
        body = "<div data-timeline-loading=true class=empty></div>"
        overlay = (f"<div data-workspace-area=composer data-chat-composer-overlay class=hero><div class=chat-composer-lane>"
                   f"<div class=stack><h1>What should we build?</h1>{composer}</div></div></div>")
    rows = "".join(
        f"<li data-thread-item=t{i}><a class=th{' aria-current=page' if conv and i == 0 else ''}>{name}</a></li>"
        for i, name in enumerate(THREADS))
    w = f"width:{size[0]}px;height:{size[1]}px;" if size else ""
    return f"""<!doctype html><html class="{'dark ' if dark else ''}electron" data-theme-id=preview style="background-color:{canvas};--glass-blur:12px;--glass-opacity:80%;--glass-saturation:1.14"><head><meta charset=utf-8><style>
*{{box-sizing:border-box}}html{{height:100%;color-scheme:{'dark' if dark else 'light'}}}
body{{position:relative;height:100%;margin:0;overflow:hidden;background:{c['chrome']};font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:{c['ink']};{w}}}
#root{{height:100%;overflow:clip}} #root>div{{display:contents}}
[data-slot=sidebar-wrapper]{{display:flex;height:100%;width:100%}}
[data-slot=sidebar-gap]{{width:var(--sidebar-width)}}
[data-slot=sidebar-container]{{position:fixed;inset-block:0;left:0;z-index:10;display:flex;width:var(--sidebar-width);border-right:1px solid {c['border']}55}}
[data-slot=sidebar-inner]{{display:flex;flex-direction:column;gap:2px;width:100%;height:100%;padding:12px 8px;background:{c['sidebar']};color:{c['ink']};font-size:13px}}
.lights{{padding:4px 6px 18px}} .lights span{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:8px}}
.it,.th{{display:block;padding:6px 10px;border-radius:7px}} .th[aria-current=page],.it.a{{background:{c['sel']}}}
.lbl{{color:{c['sbmuted']};font-size:11px;padding:16px 10px 6px}} ul{{list-style:none;margin:0;padding:0}}
[data-slot=sidebar-inset]{{position:relative;display:flex;flex:1;min-width:0;flex-direction:column;overflow:hidden;background:{canvas}}}
.chatview{{position:relative;display:flex;flex:1;min-height:0;min-width:0;overflow:hidden;background:{canvas}}}
[data-chat-column]{{display:flex;flex:1;min-width:0;flex-direction:column}}
[data-chat-header]{{position:relative;z-index:1;flex:none;height:52px;padding:15px 20px;font-weight:500;background:{c['toolbar']};border-bottom:1px solid {c['border']}66}}
.canvaswrap{{position:relative;display:flex;flex:1;min-height:0}}
[data-chat-canvas]{{position:relative;display:flex;flex:1;min-width:0;flex-direction:column}}
[data-workspace-area=conversation]{{position:relative;display:flex;flex:1;min-height:0;flex-direction:column;background:{canvas}}}
.messages-timeline-scroll{{flex:1;min-height:0;overflow:hidden;padding:26px 48px 0;-webkit-mask-image:linear-gradient(#0000,#000 28px)}}
.empty{{flex:1;background:{canvas}}}
.messages-timeline-row-frame{{padding-bottom:14px}}
.chat-content-lane{{margin-inline:auto;width:100%;max-width:46rem}}
[data-message-role=user]{{display:flex;justify-content:flex-end}}
.ub{{max-width:80%;padding:9px 14px;border-radius:16px;background:{c['bubble']};border:1px solid {c['border']}55}}
.chat-markdown p{{margin:0 0 10px}} .chat-markdown p:last-child{{margin:0}}
.chat-markdown-codeblock{{margin:.65rem 0;overflow:hidden;border-radius:8px;background:{c['code']}}}
pre{{margin:0;padding:12px 14px;font:12.5px/1.5 ui-monospace,Menlo,monospace;color:{c['ink']}cc}}
code{{font:12.5px ui-monospace,Menlo,monospace;background:{c['inl']};padding:1px 5px;border-radius:5px}}
[data-chat-composer-overlay]{{position:absolute;inset-inline:0;bottom:0;z-index:20;padding:0 48px 14px}}
[data-chat-composer-overlay].hero{{top:0;display:flex;flex-direction:column;padding-bottom:0}}
[data-chat-composer-overlay].hero::before{{content:"";flex:0 0 max(0px,calc(50% - 5rem))}}
.stack{{position:relative;margin-inline:auto;width:100%;max-width:46rem}}
h1{{position:absolute;inset-inline:0;bottom:100%;margin:0;padding-bottom:1rem;text-align:center;font-size:26px;font-weight:600;letter-spacing:-.01em}}
[data-slot=composer-shell]{{position:relative;isolation:isolate;margin-inline:auto;width:100%;max-width:46rem;--chat-composer-glass-surface:{c['raised']}}}
[data-slot=composer-shell]::before{{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;border-radius:1rem;
background:color-mix(in srgb,var(--chat-composer-glass-surface) var(--glass-opacity),transparent);
backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-saturation))}}
[data-slot=composer-host]{{position:relative;z-index:10;width:100%;border-radius:1rem}}
[data-slot=composer-host]::after{{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;border-radius:inherit;border:1px solid {c['border']}}}
[data-chat-composer-form]{{padding:14px 16px 10px}}
.ed{{position:relative;min-height:46px}} .ph{{position:absolute;inset:0;pointer-events:none;color:{c['muted']}}}
.composer-tiptap{{position:relative;outline:none;caret-color:transparent}} .composer-tiptap p{{margin:0}}
.tools{{display:flex;align-items:center;gap:16px;color:{c['muted']};font-size:12px}} .tools b{{margin-left:auto;font-weight:500}}
.send{{width:28px;height:28px;border-radius:50%;border:0;background:{c['action']};color:{c['actionfg']};font-size:15px}}
</style><style>{css}</style></head><body><div id=root><div>
<div data-slot=sidebar-wrapper style="--sidebar-width:16rem">
<div data-slot=sidebar><div data-slot=sidebar-gap></div>
<div data-slot=sidebar-container data-app-sidebar data-workspace-area=sidebar><div data-slot=sidebar-inner>
<div class=lights><span style=background:#ff5f57></span><span style=background:#febc2e></span><span style=background:#28c840></span></div>
<div class="it{'' if conv else ' a'}">New thread</div><div class=it>Pull requests</div><div class=it>Usage</div>
<div class=lbl>Threads</div><ul>{rows}</ul></div></div></div>
<main data-slot=sidebar-inset><div class=chatview><div data-chat-column>
<header data-chat-header>{'Fig 3b jitter plot' if conv else 'New thread'}</header>
<div class=canvaswrap><div data-chat-canvas><div data-workspace-area=conversation>{body}</div>{overlay}</div></div>
</div></div></main></div></div></div></body></html>"""


class Renderer:
    def __init__(self, workers=None):
        workers = workers or int(os.environ.get("T3_PREVIEW_WORKERS", "8"))
        self.tmp = tempfile.mkdtemp(prefix="t3preview-")
        self.profiles = queue.Queue()
        for i in range(workers):
            self.profiles.put(os.path.join(self.tmp, f"profile{i}"))
        self.workers = workers

    def shot(self, html_path, out_png, size=WIN, scale=1):
        for _ in range(3):
            prof = self.profiles.get()
            try:
                subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--user-data-dir={prof}",
                                f"--window-size={size[0]},{size[1]}", f"--force-device-scale-factor={scale}",
                                "--virtual-time-budget=1500", f"--screenshot={out_png}", "file://" + html_path],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
            except subprocess.TimeoutExpired:
                pass
            finally:
                self.profiles.put(prof)
            if os.path.exists(out_png) and os.path.getsize(out_png) > 0:
                return
        raise RuntimeError(f"Chrome failed to render {out_png}")

    def page(self, css, theme, mode, view, t):
        p = os.path.join(self.tmp, f"{mode}-{view}-{t:.2f}-{len(css)}.html")
        with open(p, "w") as fh:
            fh.write(mock_html(css, theme, mode, view, freeze=t))
        return p

    def still(self, css, theme, mode, view, t, out_png, scale=1, size=WIN):
        self.shot(self.page(css, theme, mode, view, t), out_png, size=size, scale=scale)

    def clip(self, css, theme, mode, view, start, seconds, out_gif, width=720):
        frames = os.path.join(self.tmp, os.path.basename(out_gif) + "-frames")
        os.makedirs(frames, exist_ok=True)
        n = int(seconds * FPS)
        with ThreadPoolExecutor(self.workers) as ex:
            list(ex.map(lambda i: self.still(css, theme, mode, view, start + i / FPS, os.path.join(frames, f"f{i:04d}.png")),
                        range(n)))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(frames, "f%04d.png"),
                        "-vf", f"scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none",
                        out_gif], check=True)
        shutil.rmtree(frames)

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def best_time(sched, default=20.0):
    """A moment with something on screen: the middle of the overlap of the first
    two passes that overlap, else the middle of the first pass."""
    for a, b in zip(sched, sched[1:]):
        lo, hi = max(a["start"], b["start"]), min(a["end"], b["end"])
        if hi - lo > 3:
            return (lo + hi) / 2
    if sched:
        return (sched[0]["start"] + sched[0]["end"]) / 2
    return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme_dir")
    ap.add_argument("--only", choices=["stills", "gifs", "gallery"], action="append")
    ap.add_argument("--still", type=float, help="time (s) for the stills; default: a moment with creatures on screen")
    ap.add_argument("--clip", action="append", default=[], help="name:start:seconds, home view, dark mode")
    args = ap.parse_args()

    tdir = os.path.abspath(args.theme_dir)
    pdir = os.path.join(tdir, "preview")
    css = open(os.path.join(tdir, "theme.css")).read()
    theme = json.load(open(os.path.join(tdir, "theme.json")))
    tl = json.load(open(os.path.join(pdir, "timeline.json")))
    sched = tl["schedule"]
    modes = ["dark", "light"] if tl.get("has_light") else ["dark"]
    want = set(args.only or ["stills", "gifs", "gallery"])

    r = Renderer()
    try:
        t_still = args.still if args.still is not None else best_time(sched)
        if "stills" in want:
            for mode in modes:
                sfx = "" if mode == "dark" else "-light"
                for view in ("home", "conversation"):
                    out = os.path.join(pdir, f"{view}{sfx}.png")
                    r.still(css, theme, mode, view, t_still, out)
                    print("wrote", os.path.relpath(out, tdir))
        clips = []
        if "gifs" in want and sched:
            clips.append(("home", max(0, t_still - 6), 12))
        for spec in args.clip:
            name, start, secs = spec.split(":")
            clips.append((name, float(start), float(secs)))
        for name, start, secs in clips:
            out = os.path.join(pdir, f"{name}.gif")
            r.clip(css, theme, "dark", "home", start, secs, out)
            print("wrote", os.path.relpath(out, tdir))

        ghtml = os.path.join(pdir, "gallery.html")
        if "gallery" in want and os.path.exists(ghtml):
            out = os.path.join(pdir, "gallery.png")
            n = open(ghtml).read().count("<figure")
            r.shot(ghtml, out, size=(1500, 340 * ((n + 3) // 4)))
            print("wrote preview/gallery.png")
    finally:
        r.close()


if __name__ == "__main__":
    sys.exit(main())
