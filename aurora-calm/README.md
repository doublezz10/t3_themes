# Aurora Calm

[Aurora](../aurora/) with nothing crossing the screen: the mountains, the curtains (still swaying, stretching and brightening) and the shimmering stars, without meteors, birds or the satellite. Same colours, reading cards and companion (an arctic fox with a glowing tail tip on the composer). For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## Performance

Keeping this theme on screen takes about **2.9%** of one CPU core on the new-thread page and 2.8% inside a conversation (renderer and GPU processes together), down from 29.6% and 30.3% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../aurora/generate.py`](../aurora/generate.py), together with Aurora; edit the scene there. Then, from the repo root:

```sh
python3 aurora/generate.py
python3 common/preview.py aurora-calm
```

The CSS is 29,841 characters.
