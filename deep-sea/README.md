# Deep Sea

An open column of water: shafts of light fall from the surface, the blue fades to near-black with depth, and a seabed of rocks, kelp and coral runs along the bottom. Fifteen animals take turns passing through while marine snow sinks and bubbles rise. Dark and light modes.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |
| **Light** | ![Light new thread screen](preview/home-light.png) | ![Light conversation screen](preview/conversation-light.png) |

## The scene

Light shafts drawn in halftone fall from the top of the window and thin out with depth. Along the bottom is a ridge with rocks, kelp, branching corals and a crab keeping watch.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Marine snow**: fine specks sinking at a slant.
2. **Swimmers**: whale, shark, dolphin, swordfish, a school of fish, anglerfish, pufferfish and eel, on five curved routes.
3. **Drifters**: jellyfish, seahorse and octopus, upright, swaying as they go.
4. **Bubbles**: a few strings of bubbles rising.
5. **Gliders**: manta ray, sea turtle, hammerhead and squid, seen from above, with a slow wing beat.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Whale, shark, dolphin, swordfish, a school of fish, anglerfish, pufferfish, eel, manta ray, sea turtle, hammerhead, squid, jellyfish, seahorse and octopus.

## Light mode

Dark is the main appearance. In light mode the water is a pale, sunlit blue; the snow and bubbles are drawn darker so they still show.

## Typing companion

A little fish that blows bubbles sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Deep Sea Calm](../deep-sea-calm/) keeps the light shafts, the seabed, the marine snow and the bubbles, without the animals.

## Performance

Keeping this theme on screen takes about **5.6%** of one CPU core on the new-thread page and 5.5% inside a conversation (renderer and GPU processes together), down from 25.3% and 25.2% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 deep-sea/generate.py
python3 common/preview.py deep-sea --still 193.5
```

The first command rewrites `theme.css` and `theme.json` here and in [`../deep-sea-calm/`](../deep-sea-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 57,080). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
