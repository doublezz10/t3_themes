# Deep Space Calm

[Deep Space](../deep-space/) with nothing crossing the screen: the nebula, the ringed giant and the two layers of twinkling stars, without anything flying past. Same colours, reading cards and companion (an astronaut on the composer). For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## Performance

Keeping this theme on screen takes about **3.4%** of one CPU core on the new-thread page and 4.0% inside a conversation (renderer and GPU processes together), down from 25.6% and 25.8% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../deep-space/generate.py`](../deep-space/generate.py), together with Deep Space; edit the scene there. Then, from the repo root:

```sh
python3 deep-space/generate.py
python3 common/preview.py deep-space-calm
```

The CSS is 21,233 characters.
