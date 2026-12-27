# Three Wheels

**[Play in your browser](https://tanzir71.github.io/three-wheels/)** · [Controls](#controls) · [Run it yourself](#run-it-yourself) · [Credits](#credits)

Three Wheels is a tuktuk driving game. You start in the rain in Srimangal, Bangladesh. Keep going and the road takes you through Thailand, Ethiopia, Kenya and India, and then home again. A tuktuk is slow, tall and light, and it tips when you get greedy.

[![A blue Mombasa tuktuk on two wheels in a dirt bend, with the lean gauge at the bottom](handover/screens/07-two-wheels.jpg)](https://tanzir71.github.io/three-wheels/)

It's free, with nothing to install and no account. It opens after a download of about 10 MB, and fetches each new place while you drive.

## Six places, one road

![The six places: forest in the rain, a road beside water, wet hills, a salt flat, a red dirt road and a mountain valley](readme/six-places.jpg)

The hills come from measured heights of six real places. The misty passes between them are invented, and they hide the change from one map to the next, so there's no loading screen. Once round is 24.3 km, about 36 minutes at 40 km/h.

| Heading east | Country | What's on the road | Local ride |
|---|---|---|---|
| Srimangal | Bangladesh | Rain, tea gardens, forest | CNG |
| Pang Mapha | Thailand | Wet bends between limestone hills | Tuk-tuk |
| Simien | Ethiopia | Stony mountain tracks | Bajaj |
| Magadi Road | Kenya | Red dirt and acacia trees | Tuk-tuk with a roof rack |
| Rann of Kutch | India | Long straights over salt | Chhakda |
| Nikli Haor | Bangladesh | A causeway with water on both sides | Easy bike |

A Kaali-peeli from Mumbai and a Keke from Lagos make eight. You can drive any of them anywhere, from the start.

## Three ways to play

- **Drive.** Go where you like and find all 37 named places.
- **Fares.** Pick one of three passengers and drive them the way they asked. Every hole you hit comes off the pay. The fares never run out.
- **Stage.** Race the clock over a closed route, with bend calls and a ghost of your best run. There are nine in each place.

You can't lose. You can arrive late, with broken eggs, for less money.

## Controls

| Action | Keyboard | Phone, held sideways |
|---|---|---|
| Go, brake, reverse | W / S or arrow keys | Right thumb |
| Steer | A / D or arrow keys | Left thumb |
| Horn | H | Tap the tuktuk |
| Map, camera, photo | M, C, F | Corner buttons |
| Pause | Esc | Corner button |
| Back on the road | R | In the pause menu |

A gamepad works too. If the blur or the sway bothers you, **Settings** has a switch for each, and one called **Easy on the stomach** that turns them all off.

Progress stays in your browser. The menus are in English or Bangla.

## State of the game

All of the above works. A self-driver has taken it round the world in both directions without getting stuck. But a program has driven it far more than people have, and it hasn't been tried on a real phone, a Mac or a laptop yet. If something breaks or feels wrong, [open an issue](https://github.com/tanzir71/three-wheels/issues) and say which device and browser you used.

If it runs slowly, set **Picture** to Low in Settings.

## Run it yourself

The game is plain JavaScript modules with [three.js](https://threejs.org) and WebGL 2. There's no build step and nothing to install except Node.js.

```sh
git clone https://github.com/tanzir71/three-wheels.git
cd three-wheels
node serve.mjs
```

Then open http://localhost:5173/docs/.

| Folder | What's in it |
|---|---|
| [`docs/`](docs) | The game, as GitHub Pages serves it |
| [`docs/src/`](docs/src) | The code. Start with `main.js` |
| [`handover/`](handover) | The design: rules, looks, places, fares, and [what's still open](handover/open-gaps.md) |
| [`reference/`](reference) | The prototypes the game was built from |

## Credits

Three Wheels is a project by Tanzir Rahman, [tanziro.com](https://tanziro.com).

- **Heights:** Terrain Tiles by Mapzen on AWS Open Data. SRTM data courtesy of the U.S. Geological Survey.
- **Ground, skies and leaves:** Poly Haven and ambientCG (CC0).
- **Letters:** Barlow, Anek, Noto Sans and Menbere, under the SIL Open Font License.
- **Code:** three.js and the meshoptimizer decoder (MIT).

The full list is in [handover/credits.md](handover/credits.md). Never use the maps for navigation: the roads run between real places, but not where the real roads run.
