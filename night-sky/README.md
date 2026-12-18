# Night Sky

A clear night over wooded hills: a still starfield with the Milky Way across it, a thin crescent moon, and stars that twinkle in two slow rhythms. Constellations take turns fading in and out, and now and then a shooting star, a satellite or a comet goes by. Dark mode only.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## The scene

A starfield with the Milky Way's dust band crossing it, a crescent moon, and two ridges of hills with pines along the bottom.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Twinkling stars**: two tiles of stars that brighten and dim on 4.3 and 6.7-second rhythms.
2. **Constellations**: the Big Dipper, Cassiopeia, Orion, Cygnus, Lyra, Leo and Scorpius. One at a time fades in at one of seven places in the sky, holds for about twenty seconds and fades out.
3. **Drifters**: a satellite or a comet, taking over a minute to cross.
4. **Meteors**: a shooting star or a faint meteor every so often, with rests between.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Big Dipper, Cassiopeia, Orion, Cygnus, Lyra, Leo, Scorpius, shooting star, faint meteor, comet and satellite. The constellations are drawn as plain stars and lines, without the dot screen, which would swallow the thin lines.

## Typing companion

An owl sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Night Sky Calm](../night-sky-calm/) keeps the twinkling stars and the constellations fading in and out, without meteors, the comet or the satellite.

## Performance

Keeping this theme on screen takes about **4.8%** of one CPU core on the new-thread page and 5.4% inside a conversation (renderer and GPU processes together), down from 27.2% and 25.4% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 night-sky/generate.py
python3 common/preview.py night-sky --still 239
```

The first command rewrites `theme.css` and `theme.json` here and in [`../night-sky-calm/`](../night-sky-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 36,772). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
