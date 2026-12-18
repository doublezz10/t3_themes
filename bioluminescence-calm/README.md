# Bioluminescence Calm

[Bioluminescence](../bioluminescence/) with nothing crossing the screen: the seabed, its vents and the two layers of twinkling plankton, without the animals. Same colours, reading cards and companion (a glowing jellyfish on the composer). For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## Performance

Keeping this theme on screen takes about **4.1%** of one CPU core on the new-thread page and 4.4% inside a conversation (renderer and GPU processes together), down from 24.6% and 23.7% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../bioluminescence/generate.py`](../bioluminescence/generate.py), together with Bioluminescence; edit the scene there. Then, from the repo root:

```sh
python3 bioluminescence/generate.py
python3 common/preview.py bioluminescence-calm
```

The CSS is 19,516 characters.
