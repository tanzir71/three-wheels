# Fares, stages, saves

All of it runs in `reference/fares/`. Port the files, keep the logic.

| File | What |
|---|---|
| `fares.js` | Riders, prices, offers, a ride while it happens, stages, next bend, road net |
| `stages.json` | One fixed stage per region with gold, silver and bronze times, driven by the self-driver |
| `save.js` | Load, save, ghosts |
| `test.mjs` | Drives real fares and stages with the real physics |

## Fares

`offers(region, net, state, seed)` gives three people: different riders, different places, the first one to somewhere new if anything is left. The first fares are short, later ones cross the map. After 3,000 fares in each region there was always a next one, every place came up and every kind of rider too.

Ten riders. Each has three numbers and four lines:

| Rider | Ride matters | Time matters | Weight |
|---|---|---|---|
| Eggs for the market | 1.0 | 0 | light |
| An old teacher | 0.8 | 0 | light |
| A singer and an instrument | 0.7 | 0.3 | some |
| A man and his goat | 0.5 | 0 | some |
| Medicine for the clinic | 0.5 | 0.9 | light |
| Someone seeing it for the first time | 0.4 | 0 | light |
| School run | 0.3 | 0.8 | light |
| Late for a wedding, wants the horn | 0.3 | 0.5 | some |
| Catching the bus | 0.1 | 1.0 | light |
| Six sacks of rice | 0.1 | 0.1 | heavy |

Weight: multiply `pull` by `1 - 0.35 × load` and lower `tip` by `0.06 × load` while they are aboard. The test does not include this yet.

**Far rides** go through a pass into the next country: `farOffer()` in `reference/passes/passes.js`.

**Pay** = distance × local rate × what makes it hard. `Ride.worth` says what is left of it: rough driving takes up to 55%, being late up to 60%, never under 30%. A smooth ride on time earns a tip of 12%, more for a wedding with enough horn.

Tested with two self-drivers: a careful one keeps 93 to 112% of the pay, a reckless one 83 to 95% in the four hilly places. On the straight causeways of the haor and Kutch speed costs nothing. That is true to the place, so leave it.

## Stages

| Region | Length | Gold | Bronze |
|---|---|---|---|
| Srimangal | 3.9 km | 4:54 | 5:50 |
| Nikli Haor | 3.9 km | 6:48 | 9:09 |
| Pang Mapha | 4.1 km | 4:56 | 5:57 |
| Rann of Kutch | 3.9 km | 5:41 | 6:50 |
| Magadi Road | 3.8 km | 4:50 | 5:46 |
| Simien | 4.0 km | 5:28 | 6:27 |

Driven by the computer with the region's own tuktuk. No person has driven them: expect gold to be too easy, and lower all three together after the first day of play. Times in the screens are examples, not these.

`nextBend(road, i, dir)` reads the call from the road: 6 nearly straight, 3 tight, 2 a hairpin. Show it from 90 m, or 3 s before, whichever is longer.

## Saves

One record under the key `threewheels`, about 2 KB, plus one ghost per stage of about 45 KB. Write it every 5 s, on every arrival, and when the page is hidden. `load()` fills in anything missing, so new fields need no migration. A record from a newer version starts fresh instead of breaking.

Add for the workshop: `paint`, `words`, `extras`, `horn` and `dirt` per tuktuk, colours found, words learned, passes crossed.

The ride in progress is saved too: fare, seconds, smoothness, position. Coming back puts you on the road with the same passenger, stopped.
