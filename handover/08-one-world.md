# One world out of six maps

The player drives from Bangladesh to Ethiopia and home again without a loading screen. Nothing big has to be built: the six maps stay as they are and get joined by six short passes.

## The idea

Every map is left by its east edge and entered by its west edge, through **250 m of road in thick mist**. Both maps contain the same middle piece of that road. When the tuktuk is in the middle, where you see about 60 m, the game moves it from one map to the other between two frames. Same road, same bend, same mist. You never stop.

| Leaving | Pass | Arriving | What hides it |
|---|---|---|---|
| Nikli Haor, by Bajitpur | **Rain wall** | Srimangal, at Sreemangal | Sun ends in a curtain of rain |
| Srimangal, by Kamalganj | **Bamboo tunnel** | Pang Mapha, at Sop Pong | Wet bamboo on both sides |
| Pang Mapha, by Ban Ya Pa Nae | **Cloud pass** | Simien, at Debark | Uphill through cloud, out into sun |
| Simien, by Ambaras | **Rock cut** | Magadi, at Olorgesailie | Rock walls and cold mist |
| Magadi, by Kona Baridi | **Dust road** | Kutch, at Khavda | Red dust that turns white |
| Kutch, by Dholavira | **Salt haze** | Nikli Haor, at Nikli | Heat haze over salt that becomes water |

Once round is **24.3 km, about 36 minutes at 40 km/h**. All 37 places are joined into one road net. It works in both directions.

One system, six skins: mist colour, one kind of plant or rock, one sound. Driving out of rain into sun is the best moment in the game and costs nothing extra.

The places are real. The passes are invented, and the game says so: "Six real places, folded together."

## Why this way

| Way | Verdict |
|---|---|
| One huge continuous map | Weeks of terrain work, worse frame rate, and the countries still do not touch |
| Loading screen between maps | What we have now. Breaks the drive |
| **Mist pass with a hidden swap** | Uses the maps, engine and fog we have. Chosen |

## What is already proven

| Question | Answer | Where |
|---|---|---|
| Does the logic hold? | 240 crossings at 8 to 78 km/h, both ways, downloads from 0 to 200 s: one swap each, always in thick mist, no jump in light | `node reference/passes/test.mjs` |
| Does the mist hide enough? | Srimangal and Pang Mapha look alike in it. Only the road surface differs, see step 4 | `handover/benchmark/pass-srimangal.jpg`, `pass-pang-mapha.jpg` |
| Is a map quick to build? | 91 to 295 ms of work on a slow two-core computer without graphics chip. Roads (up to 109 ms) and roadside things (up to 167 ms) are the two big parts | measured in `engine.region()` |
| Is there time to download? | 50 s from 900 m away at full speed. 4.1 MB needs 0.7 Mbit/s | same test |
| And if the net is slower? | The same 60 m of mist repeats until the next map is there. The player drives on and notices nothing | same test |

**Proven in the game since milestone 4:** all six passes, both ways, compared frame by frame at 45 km/h. The frame of the swap differs from the one before by 2 to 7 levels of 255, as much as any other two frames next to each other, and the light by less than one level. No frame in a pass takes longer than 50 ms.

## Build it

1. **Bake the ends.** In `handover/tools/world/regions.py` move four places to within 1000 m of the centre line: Kamalganj 1040 to 990, Dholavira 1020 to 990, Debark -1040 to -990, Khavda -1040 to -990. Give each map an east gate and a west gate. A road runs from the last named place to x = 1000, then the pass: `s` counts metres from there. East end of a map holds s 0 to 250, west end holds s 110 to 360 (`xEast`, `xWest` in `passes.js`).
   - s 110 to 250 is **the shared piece**: straight, due east, level, 6 m wide, identical in both maps.
   - Before and after it the road bends away by 30 m, so nobody looks straight through.
   - Write `gates: { east: { y, z }, west: { y, z } }` into `world.json`.
2. **Close the sides.** From s 60 to 250 the ground rises 4 m between 6 and 14 m from the road, except on the haor and in Kutch, where empty water and salt in mist need nothing. Plants inside come from one seed and repeat every 60 m, the same in both maps.
3. **Hold two places at once.** Move what `region()` makes into a `Place` object with its own scene. `prepare(place)` is a generator that gives up control after each road piece, each kind of roadside thing and each texture, at most 4 ms a frame. Shaders are shared and compiled once.
4. **One road surface inside the pass.** One extra scan, wet gravel, that road and verge blend into between s 60 and 110, and out of between s 250 and 300. No painted lines inside. This is the one thing the eye would catch.
5. **Ask `cross()` every step.** It says when to load, when to swap, how thick the mist is and how much of the old place's light is still there. Feed the last two to `engine.passAir(k, m, look of the old place)`, which exists.
6. **On the swap, shift everything by `moved`:** tuktuk, camera, camera smoothing, **the last camera matrix** (or one frame smears), drops and dust, ghosts. Then run `gather()` and `bakeStill()` for the new place, before the picture.
7. **Forget** the old place 1400 m later. Two places in memory at most.
8. **HUD:** screen 17. The pass name in the middle for 4 s, the place ahead on the right, the place behind fading on the left. No minimap inside.

## The edges that are not passes

Now the land slows you down over the last 60 m and then stops you. In the bake, give each map a reason:

| Map | Edge |
|---|---|
| Srimangal, Pang Mapha, Simien, Magadi | Ground rises 10 to 25 m, thick with plants or rock |
| Nikli Haor | Open water. It already stops you |
| Kutch | The salt gets soft: slower and slower, wheel marks, "Too soft. Turn round." |

## More to choose on the way

A choice of road comes every 75 to 165 seconds on average, which is too seldom. Since the maps are baked again anyway, add **three short side tracks per map**, 150 to 400 m, each to something worth it: a hilltop, a shore, a tea stall with nobody there. Give the bake a new place with one link; the path search finds the way. Target: a choice about once a minute.

## What the joined world gives for free

- **Far rides.** After ten rides, one offer in five trips goes to the next country, paid in its money: `farOffer()`.
- **A long goal.** Once round the world, in the logbook with the date.
- **Jumping.** From the world map to any place already found, through the same mist. The first time, you drive.
- **Tuktuks that travel.** A green CNG in Kenya is the picture people will share.
