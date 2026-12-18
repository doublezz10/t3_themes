# Night Rain

A rainy city at night: a dot-matrix skyline with lit windows, street lamps glowing amber over a wet street, rain falling at a slant and distant lightning about once a minute. Now and then someone passes under an umbrella, or a gull blows across the sky. Dark and light modes.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## The scene

Two depths of skyline along the bottom of the window: dotted outlines of far towers, then halftone buildings with amber windows. Four street lamps stand on the kerb, each with a halo and a reflection in the wet road, among ripples from the rain.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Far rain**: short streaks, a little over a second per pass.
2. **In the sky**: a gull, a lost umbrella or a leaf, tumbling as the wind takes it.
3. **On the street**: a walker under an umbrella, a child in a yellow raincoat, a cat, and a paper boat in the gutter, with quiet stretches between them.
4. **Near rain**: longer, brighter streaks, faster.
5. **Lightning**: the whole sky flickers twice, at two uneven points of a 97-second loop.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Umbrella walker, raincoat kid, paper boat, cat, gull, lost umbrella and leaf.

## Light mode

Dark is the main appearance. In light mode it is a grey, rainy afternoon: the rain is drawn in darker streaks and the lamps are dimmer.

## Typing companion

A duck in a rain hat sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Night Rain Calm](../night-rain-calm/) keeps the city, both layers of rain and the lightning, without passers-by.

## Performance

Keeping this theme on screen takes about **6.2%** of one CPU core on the new-thread page and 6.3% inside a conversation (renderer and GPU processes together), down from 25.8% and 26.6% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 night-rain/generate.py
python3 common/preview.py night-rain --still 88
```

The first command rewrites `theme.css` and `theme.json` here and in [`../night-rain-calm/`](../night-rain-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 34,128). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
