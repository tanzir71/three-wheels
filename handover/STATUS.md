# Status
Done: 1 One place. 2 Something to do. 3 Six places, eight tuktuks. 4 One world: all six passes, both ways, no visible swap. 5 Make it yours: paint, words, horn, dirt, twelve extras. 6 Stages: fixed and daily, splits, medals, ghost. 7 The road is not empty: tuktuks, bus, goats, ducks, birds, a boat, people. 8 Finish: phone, gamepad, photo mode, sounds, Bangla menus, plants refilled in a worker. Next: 9 checks.
Built-in graphics (Radeon in a Ryzen 5 5600G, Chrome, 1280 × 720, medium): 8.8 ms a frame on average, 20 ms at the 95th percentile.
Changed: the start faces Grand Sultan, so the first ride passes a real junction.
New: `handover/tools/more.py` builds the people, animals, bus, roadside litter, extras and light tuktuks. Packed with gltf-transform (weld, meshopt).
Changed: maps are baked again with passes, side tracks, forest banks and joined roads. In Simien the valley at Debark is filled up, because its road climbed a cliff in bends 7 m apart. Lengths in `03-world.md` and stage times in `05` are from this bake.
Changed: 6 and 7 are one commit, because the ghost is drawn by the same code as the traffic. No traffic during a stage. Words are now learned only by following a tuktuk, no longer at places.
Changed: textures stay WebP, not KTX2: memory is about 210 MB of the 350 MB allowed, and WebP is the smaller download. No radio loop, no recording was looked for. Leaves between camera and tuktuk are left out.
