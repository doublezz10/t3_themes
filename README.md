# t3_themes

Animated themes for T3 Code. Each folder holds one theme.

Every theme:

- draws a dot-matrix scene behind the whole window, shaded with a real halftone screen (dot size carries light and depth), with the sidebar see-through over it;
- moves only what the graphics card can move for free: snow, rain and stars drift, creatures cross the chat area one or two at a time, and the browser never repaints (see [Performance](#performance));
- recolors the rest of T3 to match (about 35 color roles: message bubbles, buttons, menus, inputs, code blocks, the terminal);
- tints your messages, the current thread, menus, dialogs, switches and scrollbars in the theme's colors, with a glowing composer, a gradient send button and a thin line of theme colors along the top of code blocks;
- has a small dot-matrix companion that naps on the composer's top edge and wakes up and follows the end of your text while you type (see below);
- keeps text readable: each block of chat sits on its own rounded reading card, so the scene stays at full strength around the text;
- holds still when "Reduce motion" is on: the scenery stays, the motion stops.

| Theme | Preview |
| --- | --- |
| [**Arctic**](arctic/)<br>A cross-section of the polar sea at night: moonlit peaks over an ice shelf, its keels hanging into the water below. Birds cross the sky, penguins, a bear, a fox, a hare and a walrus walk the ice, whales and a seal pass underneath, in falling snow. Dark and light modes. | ![Arctic](arctic/preview/home.gif) |
| [**Deep Sea**](deep-sea/)<br>An open column of water: shafts of light fall from the surface, the blue fades to near-black with depth, and a seabed of rocks, kelp and coral runs along the bottom. Fifteen animals take turns passing through while marine snow sinks and bubbles rise. Dark and light modes. | ![Deep Sea](deep-sea/preview/home.gif) |
| [**Night Sky**](night-sky/)<br>A clear night over wooded hills: a still starfield with the Milky Way across it, a thin crescent moon, and stars that twinkle in two slow rhythms. Constellations take turns fading in and out, and now and then a shooting star, a satellite or a comet goes by. | ![Night Sky](night-sky/preview/home.gif) |
| [**Deep Space**](deep-space/)<br>A quiet corner of space: a faint nebula, a band of dust, a ringed giant rising out of the lower right corner and a small crescent moon, under stars that twinkle and drift. Moons, a station, an astronaut, a UFO, a rocket, a comet and a space whale pass by. | ![Deep Space](deep-space/preview/home.gif) |
| [**Bioluminescence**](bioluminescence/)<br>The abyss, where every animal makes its own light. A rim-lit seabed with vents and sea whips lies along the bottom, plankton glints in the black water, and jellyfish, squid, a siphonophore, a dragonfish and a school of lanternfish take turns passing. | ![Bioluminescence](bioluminescence/preview/home.gif) |
| [**Night Rain**](night-rain/)<br>A rainy city at night: a dot-matrix skyline with lit windows, street lamps glowing amber over a wet street, rain falling at a slant and distant lightning about once a minute. Now and then someone passes under an umbrella, or a gull blows across the sky. Dark and light modes. | ![Night Rain](night-rain/preview/home.gif) |
| [**Aurora**](aurora/)<br>Curtains of northern lights ripple over snow-capped ranges and a pine forest. They sway, stretch and brighten on separate clocks, and now and then one flares. Shooting stars, a fireball, a satellite and flocks of birds cross at uneven intervals. | ![Aurora](aurora/preview/home.gif) |

### Calm versions

Every theme also comes in a calm version, `<theme>-calm`: the same scenery, colors and companion, with nothing crossing the screen (no animals, ships, comets or birds). Pick one if the passing creatures pull your eye away from your work.

| Theme | Calm version keeps |
| --- | --- |
| [**Arctic Calm**](arctic-calm/) | The ice shelf under the moon, and falling snow |
| [**Aurora Calm**](aurora-calm/) | The curtains, still swaying and brightening, and the shimmering stars |
| [**Deep Sea Calm**](deep-sea-calm/) | The light shafts and the seabed, sinking marine snow and rising bubbles |
| [**Bioluminescence Calm**](bioluminescence-calm/) | The seabed and its vents, and twinkling plankton |
| [**Deep Space Calm**](deep-space-calm/) | The nebula and the ringed giant, with twinkling, drifting stars |
| [**Night Rain Calm**](night-rain-calm/) | The city, the rain and the lightning |
| [**Night Sky Calm**](night-sky-calm/) | The twinkling stars and the constellations |

## Installing and updating

On each machine that runs T3 Code:

```sh
curl -fsSL https://raw.githubusercontent.com/doublezz10/t3_themes/main/install.py | python3 -
```

or, from a clone of this repo, `python3 install.py` (add theme ids to install only some; `--list` shows what is installed and whether it is current).

The script copies every `<theme>/theme.json` into T3's themes folder (`~/.t3/userdata/themes`) as `<theme>.json`. T3 watches that folder, so open windows pick the new version up within a second and the theme you have selected stays selected. Choose a theme under Settings > Appearance. Run the same command again to update.

If you have added CSS of your own to an installed theme, put it between marker comments and the installer carries it over on every update:

```css
/* >>> my-tweaks */
...your rules...
/* <<< my-tweaks */
```

The replaced files are kept in `~/.t3/userdata/theme-backups/`.

You can also ask the agent in a T3 Code thread:

> Apply the T3 theme in `deep-sea/theme.json` from this repo, with theme id `deep-sea`.

### Instructions for agents

1. Prefer the installer above: it installs or updates every theme without switching the selected one, and keeps the user's add-on blocks.
2. To apply a single theme and switch to it: download `https://raw.githubusercontent.com/doublezz10/t3_themes/main/<theme>/theme.json` (for example `aurora/theme.json`) and call the `t3_theme_set` tool with `themeId` set to the folder name and the file's JSON, unchanged, as `theme`.
3. Don't edit the files.

Themes apply to the desktop and web apps. The T3 mobile app does not use custom themes.

## Performance

A theme is on screen all day, so its idle cost matters more than anything else about it. These themes are built so that the browser's main thread does nothing while they play, and the GPU only moves finished pictures around.

CPU time needed to keep the new-thread page on screen, renderer and GPU processes together, as a share of one core (Apple M4 Pro, 20-second samples). "Before" is the previous version of each theme.

| Theme | Before | After | | Calm version | Before | After |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Arctic | 24.0% | **5.4%** | | Arctic Calm | 23.1% | **3.6%** |
| Deep Sea | 25.3% | **5.6%** | | Deep Sea Calm | 23.8% | **3.7%** |
| Night Sky | 27.2% | **4.8%** | | Night Sky Calm | 26.5% | **4.4%** |
| Deep Space | 27.2% | **5.4%** | | Deep Space Calm | 25.6% | **3.4%** |
| Bioluminescence | 28.3% | **5.5%** | | Bioluminescence Calm | 24.6% | **4.1%** |
| Night Rain | 25.8% | **6.2%** | | Night Rain Calm | 26.4% | **4.9%** |
| Aurora | 29.2% | **3.3%** | | Aurora Calm | 29.6% | **2.9%** |

Averaged over all fourteen: 26.2% before, 4.5% after on the new-thread page, and 25.9% before, 4.8% after inside a conversation. The browser's main thread produced 55 frames a second before and 0.1 after.

How:

- **The scenery is a still picture**, CSS gradients plus static SVG, painted once.
- **Everything that moves is its own layer**, animated only with `translate`, `rotate`, `scale`, `transform` and `opacity`. Those are the properties the compositor animates by itself, with no style, layout or paint work per frame. There is no SMIL, no animation inside an SVG image and no animated background: each of those repaints on every frame, however small the thing that moves.
- **Particles** (snow, rain, plankton, stars) are a repeating tile on an element one tile larger than the chat area, slid by exactly one tile and looped, in steps at 30 frames a second.
- **Creatures** share a few elements. One "stage" element holds a tall strip of sprites; a stepped `transform` picks the sprite while `translate` and `rotate` keyframes fly it along a route. Sprites and routes cycle with coprime counts, so four sprites and five routes give twenty different passes per element.
- **No blur behind panels.** `backdrop-filter` has to be recomputed on every frame in which anything on screen moves, even if nothing moves behind the blurred panel, and that alone cost more than the whole animation. The sidebar, header and composer are tinted and see-through instead, and T3's own blur inside the window (the composer card, floating buttons) is switched off while one of these themes is active; menus and dialogs keep theirs. In the mock, leaving just the composer's blur on more than doubled Arctic Calm's cost (16.6% against 7.4% in the same run). To get frosted glass back at about three times the GPU cost, build with `build_css(..., glass=True)`.
- The moving layers live inside the chat area only, behind its content.

The numbers come from `common/preview.py`'s mock of the T3 window in headless Chrome with GPU compositing (a 1728 x 1117 window at 2x), not from the app itself; the app adds its own work on top, the same for every theme. They move by a point or two with whatever else the machine is doing, so read them as a comparison, not as exact costs.

## Repo layout

```
install.py        # installs or updates the themes on this machine
common/
  themekit.py     # building blocks: halftone, particle layers, sprite stages, CSS assembly, size checks
  critters.py     # the typing companions
  preview.py      # renders each theme's screenshots and GIFs through its real CSS in headless Chrome
<theme-name>/
  theme.json      # the theme as T3 applies it (generated)
  theme.css       # the theme's custom CSS alone (generated)
  generate.py     # source; edit this, then run it to rebuild the files above
  preview/        # screenshots, a sprite sheet and a GIF for the README
```

To rebuild a theme and its previews:

```sh
python3 deep-sea/generate.py            # also writes deep-sea-calm/
python3 common/preview.py deep-sea      # needs Google Chrome and ffmpeg
```

## Drawing with dots

The drawings are ordinary smooth vector art put through a halftone screen inside the SVG: the art is multiplied by a grid of soft cones and its alpha is then thresholded hard. Where the art is opaque a whole cone survives, a dot that almost touches its neighbours; where it is faint only the tip does, a small dot. So a shape's colour is its dot colour and its opacity is its dot size, and a plain gradient from opaque to faint becomes light falling across a whale's back. `themekit.halftone()` does it; eyes, whiskers and other details that must stay crisp are drawn on top without the screen.

## Typing companions

| Theme | Companion |
| --- | --- |
| Aurora | an arctic fox with a glowing tail tip |
| Arctic | a penguin |
| Deep Sea | a little fish that blows bubbles |
| Bioluminescence | a glowing jellyfish |
| Night Rain | a duck in a rain hat |
| Night Sky | an owl |
| Deep Space | an astronaut |

![Companions, asleep and awake](common/critters.png)

The companion is the `::after` of the composer's last paragraph, positioned without a `left`, so it keeps the horizontal spot where the text ends (the trick the Koi Pond and Biscuit skins on [t3skins.dev](https://www.t3skins.dev) use). It is `position:fixed` inside a composer card with `contain:layout`, so its height is measured from the card's top edge: attached images or banners above the text don't push it down into the card. It sleeps while the composer isn't focused. Its two poses are still pictures: the blink and bob it used to have were animations inside its SVG, and that one small sprite cost about as much as a whole theme does now. The cast lives in `common/critters.py`.

## How the animation stays unpredictable

Themes can't run code, so there's no true randomness. Each stage of creatures runs two loops of different lengths, one stepping through its routes and one through a shuffled order of its sprites, and the two lengths share no factor, so every sprite eventually takes every route. Routes are random curves (`themekit.crossings()`), each with its own lane, bends, speed and start time. Stages share one slot length and start at staggered offsets, which keeps one or two creatures on screen at a time; because their loops differ, the combined picture takes many hours to repeat.

## Limits worth knowing

- A theme's custom CSS can be at most 100,000 characters. The full themes here are around 34,000 to 57,000, the calm ones 19,000 to 30,000. `themekit.write_theme()` refuses to write a theme that's over.
- T3 keeps at most 32 theme files and 2 MB of theme JSON in its themes folder.
- CSS cannot load files, so every picture is an SVG embedded as a `data:` URL. Only `%` and `#` are escaped in it; leaving `<` and `>` raw saves about 6 characters per tag.
- One XML error in an SVG blanks that picture, so the toolkit parses each one before writing.
- T3 documents a set of stable selectors (such as `[data-workspace-area="conversation"]`); other class names change between releases. The scenery hangs off T3's sidebar markup (`[data-slot=sidebar-wrapper]`) and the moving layers off the chat canvas (`[data-chat-canvas]`), which aren't on that list. If an update renames one, that part quietly disappears and the rest keeps working.
- The moving layers play behind the chat area only, not behind the sidebar.
- The previews are rendered in a mock of the T3 window, not captured from the app itself.

## Credits

The whole-window layout, the full matching palette and the accent touches were inspired by [Nyx](https://github.com/Deepusleepy/t3-nyx-theme) (MIT), a still night-sky theme for T3 Code. The reading cards, the glowing composer and the code-block line came from studying the skins on [t3skins.dev](https://www.t3skins.dev), especially Starry Ridge.

## License

MIT. See [LICENSE](LICENSE).
