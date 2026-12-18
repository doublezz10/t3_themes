# Night Rain Calm

[Night Rain](../night-rain/) with nothing crossing the screen: the city, both layers of rain and the lightning, without passers-by. Same colours, reading cards and companion (a duck in a rain hat on the composer), and the same light mode. For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## Performance

Keeping this theme on screen takes about **4.9%** of one CPU core on the new-thread page and 5.7% inside a conversation (renderer and GPU processes together), down from 26.4% and 26.0% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../night-rain/generate.py`](../night-rain/generate.py), together with Night Rain; edit the scene there. Then, from the repo root:

```sh
python3 night-rain/generate.py
python3 common/preview.py night-rain-calm
```

The CSS is 20,113 characters.
