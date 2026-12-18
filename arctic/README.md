# Arctic

A cross-section of the polar sea at night: moonlit peaks over an ice shelf, its keels hanging into the water below. Birds cross the sky, penguins, a bear, a fox, a hare and a walrus walk the ice, whales and a seal pass underneath, in falling snow. Dark and light modes.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## The scene

The window is cut through the ice. The top third is night sky: stars, a moon, a far range and two clusters of moonlit peaks standing on the snow line. Below the line is cold water, with the keels of the ice hanging down and shafts of moonlight falling through it. The waterline sits 30% of the way down the window at every window size.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Far snow**: small flakes, drifting down at a slight slant.
2. **Swimmers**, under the ice: orca, narwhal, beluga and harp seal, on five curved routes.
3. **Walkers**, on the ice: a file of penguins, polar bear, arctic fox, snow hare and walrus. They rock from foot to foot as they go.
4. **Near snow**: larger flakes, faster, slanting the other way.
5. **Flyers**, in the sky: snowy owl, arctic tern and puffin, seen from above, wings beating.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Orca, narwhal, beluga, harp seal, snowy owl, arctic tern, puffin, a file of penguins, polar bear, arctic fox, snow hare and walrus.

## Light mode

Dark is the main appearance. In light mode the same scene sits in pale daylight: the water turns ice blue, the snow is drawn in darker flakes so it still shows, and the animals keep their colours.

## Typing companion

A penguin sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Arctic Calm](../arctic-calm/) keeps the ice shelf under the moon and the falling snow, without the animals.

## Performance

Keeping this theme on screen takes about **5.4%** of one CPU core on the new-thread page and 5.4% inside a conversation (renderer and GPU processes together), down from 24.0% and 24.7% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 arctic/generate.py
python3 common/preview.py arctic --still 62
```

The first command rewrites `theme.css` and `theme.json` here and in [`../arctic-calm/`](../arctic-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 48,944). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
