# Aurora

Curtains of northern lights ripple over snow-capped ranges and a pine forest. They sway, stretch and brighten on separate clocks, and now and then one flares. Shooting stars, a fireball, a satellite and flocks of birds cross at uneven intervals. Dark mode only.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## The scene

The still picture is a night sky with a green glow on the horizon, two snow-capped ranges whose caps and faces catch the green light, and a dotted pine ridge along the bottom. The aurora hangs in the upper sky; its lowest hem stays just above the new-thread heading, so text only ever sits over the dim upper fade.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Shimmer**: a dozen stars that brighten and dim.
2. **Far curtains**: a pair of ribbons, bright green at the hem shading through blue to violet. They slide sideways over 59 seconds, stretch upward over 41 and follow an 80-second brightness cycle with one flare in it.
3. **Near curtains**: a brighter, lower pair on 47, 31 and 50-second clocks. The six clocks have different lengths, so the sky practically never repeats exactly.
4. **Meteors**: a shooting star, a faint one and a green fireball, on four fading streaks with rests between.
5. **Travellers**: a flock of seven birds, a group of three and a satellite.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Shooting star, faint shooting star, fireball, a flock of birds, three birds and a satellite. They are small on purpose: the curtains are the show.

## Typing companion

An arctic fox with a glowing tail tip sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Aurora Calm](../aurora-calm/) keeps the mountains, the curtains (still swaying, stretching and brightening) and the shimmering stars, without meteors, birds or the satellite.

## Performance

Keeping this theme on screen takes about **3.3%** of one CPU core on the new-thread page and 3.6% inside a conversation (renderer and GPU processes together), down from 29.2% and 29.2% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 aurora/generate.py
python3 common/preview.py aurora --still 15.85
```

The first command rewrites `theme.css` and `theme.json` here and in [`../aurora-calm/`](../aurora-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 38,479). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
