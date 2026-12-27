# Status
Live: https://tanzir71.github.io/three-wheels/ from `main` `/docs` of `tanzir71/three-wheels`.
Done: all nine milestones. The check list with its results is at the end of `02-milestones.md`. Two checks were skipped by the owner, not passed: a real laptop and real Safari. What else is open is in `open-gaps.md`.
Next: play it for an afternoon, try it on a real phone and a Mac, then tune.
Built-in graphics (Radeon in a Ryzen 5 5600G, Chrome, 1280 × 720, medium): 60 frames a second steady in Srimangal forest with traffic, no frame over 17 ms. With the frame limit off, 12 to 15 ms on average. This is a desktop, no laptop was tried.
Changed: the start faces Grand Sultan, so the first ride passes a real junction. Words are learned only by following a tuktuk. No traffic during a stage.
Changed: maps are baked again with passes, side tracks, forest banks and joined roads. In Simien the valley at Debark is filled up, because its road climbed a cliff in bends 7 m apart.
Changed: textures stay WebP, not KTX2, because memory is far under the limit. No radio, no recording was looked for. Milestones 6 and 7 are one commit.
Changed: leaves between the camera and the tuktuk are left out. Trees out of sight are drawn only into the shadows. Sky light in Srimangal, Pang Mapha and Simien is a little stronger.
New: `handover/tools/more.py` builds the people, animals, bus, litter, extras and light tuktuks. Packed with gltf-transform (weld, meshopt).
