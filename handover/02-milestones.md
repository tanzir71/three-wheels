# Milestones

Each one is pushed to `main` and can be played from the link. Fares come before the second place, because something to do matters more than more to see.

## 1. One place, one tuktuk

**You can now:** open a link and drive the green CNG through Srimangal in the rain.

- Copy `reference/look` to `docs/`. Remove its test HUD (`hud.js`) and draw the real one from `reference/ui/kit.js` with `draw.js`: speed, revs and gear bottom left, small map bottom right, watermark.
- Screen 01 Start over the running world, with the tuktuk driving itself behind it (`Tour` in `drive.js`). Start hands you the wheel without a cut: the camera swings from the side to behind in 1.2 s.
- Only redraw what changed in the HUD: numbers at 10 times a second, plates never.
- R puts you back on the road. Water stops you. Both work already.
- Sound from `sound.js` begins with the first key or tap.
- Save place, tuktuk and position every 5 s with `reference/fares/save.js`.
- **Before going on:** write the frame rate of a laptop with built-in graphics into `handover/STATUS.md`.

## 2. Something to do

**You can now:** carry eggs, goats and a man late for his wedding, for as long as you like, and choose your way at every junction.

- Port `fares.js` without changing its logic. Offers appear when you stop within 12 m of a place, or press E while driving slowly past.
- Junction plates (screen 06) from 70 m before a junction, place found (screen 08), map (screen 09).
- Screen 05: pay counts down live from `Ride.worth`, lines from `Ride.step`.
- Passengers sit in the back. Use the driver model with other clothes. They have weight.
- The first five minutes as in `09-workshop-and-more.md`.

## 3. Six places, eight tuktuks

**You can now:** pick any tuktuk and take it to any of six places, with fares in all of them.

- Screens 02 Garage, 03 Places, 10 Paused.
- The garage is the real world with the camera in front of the parked tuktuk. No separate room.
- Easy bikes and the chhakda show two or three people, sacks or the goat, because you see into them.
- **Fill the first five metres beside the road.** This is the largest gap to the reference (see `04-look-and-ui.md`). Fallen branches, logs, stones, leaves on the track, plants on the bank that lean over the edge.

## 4. One world

**You can now:** drive from Bangladesh to Ethiopia and home again without a loading screen.

- Everything in `08-one-world.md`: baked ends, two places in memory, the hidden swap, reasons at the edges, three side tracks per map.
- Build **one pass first**, Srimangal to Pang Mapha. Show it before making the other five. If the swap can be seen, stop and fix it there.
- Screens 16 World and 17 Crossing. Logbook, far rides, jumping to places already found.

## 5. Make it yours

**You can now:** paint your tuktuk, write on its back and pick its horn.

- Screen 15 and `workshop.js`: paint, words, horn, dirt. Then the 12 extras.
- What is found, what is bought and what is taught: `09-workshop-and-more.md`.

## 6. Stages

**You can now:** race the clock and your own ghost.

- One fixed stage per region in `stages.json`, and one daily stage from `stage(region, net, dayNumber())`. Daily target times come from the self-driver, run in a worker while the start screen shows.
- Screens 04 and 11. Next bend from `nextBend`. Splits at every named place.
- The ghost is the same tuktuk, drawn as a pale shape with no shadow, ten samples a second (`packGhost`).

## 7. The road is not empty

**You can now:** meet other tuktuks, a bus on the wrong side, goats, and people waving from the stalls.

- At most 6 moving things within 150 m. Other tuktuks use `Tour` with half the physics rate, wear random paint and words, and honk before bends. Follow one for five seconds to learn its words.
- People stand at places only, 3 to 8 of them, and turn to look at you. Ducks and goats cross the road and run from the horn.
- Boats on the haor, egrets that take off, kites over Kutch. One of each kind is enough.
- Two weathers per region: its own, and the other one, one visit in four. Data only.

## 8. Finish

**You can now:** play it on a phone or with a gamepad, take photos, and set it up the way you like.

- Screens 12, 13, 14. Phone starts on low and in landscape.
- Photo mode: the world holds still, the camera circles, F saves a picture with the place name and the watermark.
- Sound for rain on the roof, gravel, water, crowd at places. One radio loop per region, only if a free recording with a clear licence is found.
- Move `gather()` into a worker so the 5 m refill never costs a frame. Textures stay WebP: 210 MB of the 350 MB allowed.
- Credits screen with the exact lines in `credits.md`.

## 9. Check everything

Now, and only now, test. Results of 27 December 2026.

- [x] `node reference/fares/test.mjs` and `node reference/passes/test.mjs` print "all good" against the ported files (`handover/tools/check/ported.mjs docs`)
- [x] `node handover/tools/check/drive-tour.mjs docs`: every tuktuk tours every region for 20 minutes, never stuck longer than 5 s. **48 tours, 670 km, never stuck**
- [x] The self-driver goes once round the world in both directions. Record it. Nobody who watches can say where the maps change. **31 minutes each way. At all 12 changes the picture changes about as much as between any two frames nearby. The largest is Simien to Pang Mapha, about a sixth more. No person has watched it yet**
- [x] The same with the network slowed to 0.5 Mbit/s: no stop, no black frame. **All six passes, driven eastward. The next place was ready 6 to 60 s before the mist began. This check found rocks standing on the road at the start of five of the six passes. They are gone: every pass was driven again from both ends in both lanes without a knock**
- [x] In 12 screenshots per region from the playing camera, no part of the tuktuk is outside the picture or under a panel. **Also on the phone**
- [x] The frames taken again with `handover/tools/check/drive-shoot.mjs` look like `handover/benchmark/`, and `look_check.py` gives the numbers in `04-look-and-ui.md`. **Two of the six measured are just outside it: Simien 85 (from 86), Magadi 169 (to 167). The valley in Pang Mapha is 12 points darker than its benchmark picture, inside the range**
- **Skipped by the owner, not passed:** Medium runs at 22 ms or less at 1280 × 720 on the laptop with built-in graphics, in Srimangal forest for 60 s, and through one pass without a frame over 50 ms. **Measured on a desktop with built-in graphics (Ryzen 5 5600G), not on a laptop. Normal play: 60 a second, no frame over 17 ms, also through three passes. With the browser's frame limit switched off for the test: 12 to 15 ms on average, the slowest 5% over 31 ms, and one stall of about a second in each run. The cause of the stall was not found, and it never came in normal play**
- [x] Draw calls, triangles and download within the budgets in `AGENTS.md`. **77 calls, 670,000 triangles, 11.4 MB, 210 MB of textures**
- [x] Close the tab in the middle of a fare, and in the middle of a pass. Open it again: same place, same passenger, same pay, same paint
- [x] Storage blocked: the game still plays
- [x] Phone in landscape: thumbs never cover the tuktuk. Nothing under 44 px to touch
- [x] Every switch in settings changes something you can see. **Steering help is felt, not seen: it brakes before bends. Sound was only measured, nobody listened**
- [x] Every screen has the watermark, no italics, no outlines, one amber button
- [x] No console errors in Chrome, Edge and Firefox
- **Skipped by the owner, not passed:** no console errors in real Safari. **Tried only as its engine, WebKit, on Windows. Not on a Mac or an iPhone**

The scripts in `handover/tools/check/` need `playwright-core` and Chrome. Install it outside `docs/`. Each prints how it is used at its top.
