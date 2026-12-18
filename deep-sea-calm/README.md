# Deep Sea Calm

[Deep Sea](../deep-sea/) with nothing crossing the screen: the light shafts, the seabed, the marine snow and the bubbles, without the animals. Same colours, reading cards and companion (a little fish that blows bubbles on the composer), and the same light mode. For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## Performance

Keeping this theme on screen takes about **3.7%** of one CPU core on the new-thread page and 4.1% inside a conversation (renderer and GPU processes together), down from 23.8% and 21.8% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../deep-sea/generate.py`](../deep-sea/generate.py), together with Deep Sea; edit the scene there. Then, from the repo root:

```sh
python3 deep-sea/generate.py
python3 common/preview.py deep-sea-calm
```

The CSS is 18,889 characters.
