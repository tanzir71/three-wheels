# Status
Done: 1 One place, one tuktuk. 2 Something to do. 3 Six places, eight tuktuks. Next: 4 One world, then 5 to 9.
Built-in graphics (Radeon in a Ryzen 5 5600G, Chrome, 1280 × 720, medium): 8.8 ms a frame on average, 20 ms at the 95th percentile.
Changed: all six maps are baked again now, with passes and side tracks, because rebaking after milestone 3 would move every tree twice.
Changed: `handover/tools/world` got new road nets, so lengths in `03-world.md` and stage times in `05` differ. `docs/img/maps.json` and `docs/src/stages.json` are right.
Changed: the start faces Grand Sultan, so the first ride passes a real junction.
New: `handover/tools/more.py` builds the people, animals, bus, roadside litter, extras and light tuktuks. Packed with gltf-transform (weld, meshopt).
Changed: forest banks (0.5 to 1.5 m) are raised when a map loads (`banks()` in `world.js`), not baked, so roads and trees stay where they are.
