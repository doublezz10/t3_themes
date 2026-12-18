# Arctic Calm

[Arctic](../arctic/) with nothing crossing the screen: the ice shelf under the moon and the falling snow, without the animals. Same colours, reading cards and companion (a penguin on the composer), and the same light mode. For when you like the look but want the background to stay quiet.

![Home screen](preview/home.png)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## Performance

Keeping this theme on screen takes about **3.6%** of one CPU core on the new-thread page and 4.0% inside a conversation (renderer and GPU processes together), down from 23.1% and 23.9% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and the motion stops.

## Editing

This folder is written by [`../arctic/generate.py`](../arctic/generate.py), together with Arctic; edit the scene there. Then, from the repo root:

```sh
python3 arctic/generate.py
python3 common/preview.py arctic-calm
```

The CSS is 21,281 characters.
