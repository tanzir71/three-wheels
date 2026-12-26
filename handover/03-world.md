# The world

Six regions, each 2.56 × 2.56 km to drive in, with 12 km of real hills around it. Heights are real elevation. Sideways, one game metre stands for three real ones, so a ten-minute road takes three. Heights are kept at 0 to 55% so a nine horsepower engine can climb them.

| Region | Where | Weather | Road | Km | Named places | Own tuktuk |
|---|---|---|---|---|---|---|
| Srimangal | Bangladesh | Rain | Gravel, 5.2 m | 8.6 | 8 | CNG |
| Nikli Haor | Bangladesh | 4 pm | Raised asphalt, 7.2 m | 6.3 | 5 | Easy bike |
| Pang Mapha | Thailand | Rain | Asphalt, yellow lines, 5.8 m | 11.2 | 6 | Tuk-tuk |
| Rann of Kutch | India | 4 pm | Causeway over salt, 6.8 m | 6.9 | 6 | Chhakda |
| Magadi Road | Kenya | 4 pm | Laterite, 6.0 m | 14.0 | 6 | Tuk-tuk |
| Simien | Ethiopia | 4 pm | Stony highland track, 5.4 m | 14.3 | 6 | Bajaj |

Roads were found by a path search between the real places, over the real land. They follow the valleys as a road would, but they are **not surveyed roads**. Do not call them that.

Kaali-peeli (Mumbai) and Keke (Lagos) have no region of their own yet. They can drive anywhere.

The six maps become one world in milestone 4. How: `08-one-world.md`.

## Files, per region, in `reference/look/world/<region>/`

| File | Bytes | Holds |
|---|---|---|
| `height.bin` | 1025 × 1025, uint16 little-endian | Height from `height[0]` to `height[1]` in `world.json`. One sample every 2.5 m, rows north to south |
| `mask.png` | 513 × 513, 8-bit | Red crops, green forest, blue wet |
| `trees.bin` | 8 bytes each | x uint16, z uint16 over the whole square; kind uint8; size uint8 /100; turn uint8; colour uint8 |
| `far.bin` | 129 × 129 float32 | The hills outside: a square 11.8 km wide around the centre |
| `world.json` | | Extent, road half-width, water level, place names and positions, roads |

Roads in `world.json`: `a`, `b` (places), `length` in metres, `pts` as x, height, z in **centimetres** every 2 m, and `skip`, ranges that are not drawn because an earlier road already covers them.

`world.js` reads all of this and has no graphics in it. Physics, map and tests use the same file: `height`, `surface`, `near`, `land`.

## Make a new region (about 30 minutes)

1. Add an entry to `handover/tools/world/regions.py`: centre, size, how much height to keep, water level, 5 to 8 named places in metres from the centre, and which are joined.
2. `python3 handover/tools/world/bake_region.py reference/look/world <name>`
3. `python3 handover/tools/world/draw_maps.py reference/look/world reference/ui/img` for the map screen.
4. Add its look to `regions.js`: copy the nearest one and change the ground scans, colours, plants, haze, sun direction and default tuktuk. No shader work.
5. Add its money, riders and spellings to `PLACES` in `fares.js`, then run `node reference/fares/test.mjs --write`.

If a road is steeper than 20% for long, raise `smooth` or lower `lift`. Simien is at 32% in two spots and only passable in first gear, which is right for Simien and wrong for anywhere else.

Good next ones: Lagos lagoon road for the Keke, Sri Lanka tea hills, Lake Titicaca (Puno has mototaxis), Luxor west bank.

## Things on the ground

Trees: 19 kinds in `plants.glb`, near ones as real meshes, everything past about 60 m as flat cards painted from the same models. Which plant grows where is in `bake_region.py`; which small plants fill the ground is `cover` in `regions.js`.

Roadside things: 17 in `props.glb`, placed from the road by rule in `engine.js`: poles every 44 m with real sagging wires, kilometre stones every 500 m, chevrons before sharp bends, rails over drops, and huts, stalls or dukas around each named place.
