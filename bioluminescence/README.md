# Bioluminescence

The abyss, where every animal makes its own light. A rim-lit seabed with vents and sea whips lies along the bottom, plankton glints in the black water, and jellyfish, squid, a siphonophore, a dragonfish and a school of lanternfish take turns passing. Dark mode only.

![Home screen](preview/home.gif)

## Screenshots

| | New thread | Inside a conversation |
| --- | --- | --- |
| **Dark** | ![Dark new thread screen](preview/home.png) | ![Dark conversation screen](preview/conversation.png) |

## The scene

Near-black water with a faint glow rising from the bottom, and a seabed strip drawn in halftone: a far ridge, hydrothermal vents, glowing mats and sea whips, lit along their upper edges.

The scenery is a still picture behind the whole window, drawn with a halftone screen: the dots are large where the picture is bright and shrink to nothing where it is dark. The sidebar is see-through over it.

## What moves

Back to front, behind the chat area:

1. **Far plankton**: small points of light that rise slowly and twinkle.
2. **Drifters**: a jellyfish swarm, a comb jelly and a cloud of sea fireflies, rising and drifting upright.
3. **Jetters**: a glowing squid, a vampire squid and a siphonophore, shooting across on five routes.
4. **Near plankton**: larger, brighter points with halos.
5. **Hunters**: a dragonfish and a school of lanternfish.

One or two things are on screen at a time. Each group cycles through its sprites and its routes on loops of different lengths, so each one comes back on a different path the next time.

## Cast

![All sprites](preview/gallery.png)

Jellyfish swarm, comb jelly, sea fireflies, glowing squid, vampire squid, siphonophore, dragonfish and a school of lanternfish. Each is drawn as dim body tissue with bright light organs, so the dots are large where the animal glows.

## Typing companion

A glowing jellyfish sleeps on the composer's top edge, wakes when you click in, and follows the end of your text as you type.

## Calm version

[Bioluminescence Calm](../bioluminescence-calm/) keeps the seabed, its vents and the two layers of twinkling plankton, without the animals.

## Performance

Keeping this theme on screen takes about **5.5%** of one CPU core on the new-thread page and 5.8% inside a conversation (renderer and GPU processes together), down from 28.3% and 28.6% for the previous version. See [Performance](../README.md#performance) for how that is measured.

With "Reduce motion" on, the scenery stays and everything stops: particles hold still and nothing crosses the screen.

## About the previews

The screenshots and the GIF are rendered in Chrome from the theme's own CSS inside a mock of the T3 window, with [`../common/preview.py`](../common/preview.py). They are not captures of the T3 Code app itself. The GIF plays in real time at 10 frames a second; in the app the motion is smooth.

## Editing

Shapes, routes, timings and colours live in `generate.py`. After changing it, run from the repo root:

```sh
python3 bioluminescence/generate.py
python3 common/preview.py bioluminescence --still 25.5
```

The first command rewrites `theme.css` and `theme.json` here and in [`../bioluminescence-calm/`](../bioluminescence-calm/), plus `preview/gallery.html` and `preview/timeline.json`, and refuses to write CSS over T3's 100,000-character limit (this theme uses 48,819). The second re-renders the previews; `preview/timeline.json` lists when each sprite crosses, for picking a moment. The building blocks are in [`../common/themekit.py`](../common/themekit.py).
