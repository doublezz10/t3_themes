# Night Sky Calm

[Night Sky](../night-sky/) with nothing crossing the screen: the twinkling stars and the constellations fading in and out, without meteors, the comet or the satellite. Same colours, reading cards and companion (an owl on the composer). For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## Performance

Keeping this theme on screen takes about **4.4%** of one CPU core on the new-thread page and 5.1% inside a conversation (renderer and GPU processes together), down from 26.5% and 25.0% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../night-sky/generate.py`](../night-sky/generate.py), together with Night Sky; edit the scene there. Then, from the repo root:

```sh
python3 night-sky/generate.py
python3 common/preview.py night-sky-calm
```

The CSS is 30,102 characters.
