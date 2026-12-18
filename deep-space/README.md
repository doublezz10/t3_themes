# Deep Space

A quiet corner of space: a faint nebula, a band of dust, a ringed giant rising out of the lower right corner and a small crescent moon, under stars that twinkle and drift. Moons, a station, an astronaut, a UFO, a rocket, a comet and a space whale pass by. Dark mode only.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## The scene

A violet nebula made of CSS gradients, with a halftone picture over it: a band of dust, a crescent moon, about 140 stars and a ringed giant whose lit limb climbs out of the lower right corner.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Far stars**: a field that twinkles and slides very slowly to the left.
2. **Far bodies**: a moon, a ringed ice planet, a space station and a cluster of asteroids, small and slow.
3. **Near stars**: a few bright ones on a second twinkle rhythm.
4. **Floaters**: an astronaut, a satellite and a UFO, bobbing as they drift.
5. **Flyers**: a rocket, a comet and a space whale.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Moon, ringed planet, space station, asteroids, astronaut, satellite, UFO, rocket, comet and space whale. Every fill is a gradient, bright on the lit side, so the halftone shades each body like a small planet.

## Typing companion

An astronaut sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Deep Space Calm](../deep-space-calm/) keeps the nebula, the ringed giant and the two layers of twinkling stars, without anything flying past.

## Performance

Keeping this theme on screen takes about **5.4%** of one CPU core on the new-thread page and 5.5% inside a conversation (renderer and GPU processes together), down from 27.2% and 26.8% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 deep-space/generate.py
python3 common/preview.py deep-space --still 212
```

The first command rewrites `theme.css` and `theme.json` here and in [`../deep-space-calm/`](../deep-space-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 49,565). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
