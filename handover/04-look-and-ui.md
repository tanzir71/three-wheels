# Look and screens

The running look is `reference/look`. When words and code disagree, the code wins. The screens are `reference/ui/kit.js`. When Figma and the kit disagree, the kit wins.

## The look in one paragraph

Few things on screen, all in the same air. Colours are painted as you will see them, on ordinary 8-bit targets, with no HDR step. One shared function gives every surface its sun, sky, shade and fog, so a tuktuk, a leaf and a hut can never disagree. Under trees it is really dark, and the sun falls through in warm pools. Wet ground mirrors the scene. Then a blur pass streaks the world and leaves the tuktuk sharp.

## One frame, in order

| Pass | Size | What it does | File |
|---|---|---|---|
| Still shade, only every 45 m | 1024² and 2048² | Tree cover seen from above, blurred by its mip levels. Sun shadow of everything that does not move | `bakeStill` |
| Tuktuk shadow | 512² | The one shadow drawn every frame | `render` |
| Mirror | 768 × 432 on high | The world upside down through the road or the water, without small plants | `render` |
| Main picture | Window × scale, MSAA 4 | Ground, road, near plants, cards, props, tuktuk, water. The tuktuk is marked in alpha | `glsl.js` |
| Shutter and lens blur | Same | Streaks by camera movement, blur by distance, contact shade, light shafts. Skips what is marked in alpha | `shutterF` |
| Rain, spray, dust | Same | On top, so they stay crisp | `rainV`, `puffV` |
| Mist of a pass | All passes | `passAir(k, m, old look)`: 60 m of sight, no sun, no sky | `engine.js` |
| Finish | Window | Glow from the mip levels, drops on the lens, exposure, split tone, grain | `postF` |

Every 5 m, `gather()` picks what is near: plants as meshes to 36 m, cards beyond, small things in between.

## Numbers that make it

| | Rain | 4 pm |
|---|---|---|
| Sun height | 27 to 29° | 23 to 27° |
| Sun colour, sky light | `#ffcf98`, cool grey-blue | `#ffd8a8`, soft blue |
| Haze per metre | 0.0058 to 0.0062 | 0.0010 to 0.0014 |
| Low mist | 0.75 to 1.5 | 0.25 to 0.7 |
| Exposure | Follows the brightness of the picture, 0.95 to 1.20 times | Same |

Shutter 1.0, lens blur 1.0. Both visible in a still picture. Camera: 4.9 m behind and 2.05 m up, 54° wide and 6° more at speed, 8.6° down, follows the heading with 0.3 s delay, small hand shake.

Checked with `handover/tools/check/look_check.py`: rain frames 50 to 120 brightness (the reference: 48 to 72), warm frames 86 to 167, under 1% pure white, under 2% pure black.

## Where it is still behind the reference

Say this plainly when comparing. Fine detail measured on the same scale: the reference 20 to 33, ours 12 to 18.

1. **The first five metres beside the road are too clean.** The reference has logs, broken branches, ferns that lean over the edge, stakes and tape. Ours has tufts and ferns on smooth ground. Milestone 3 fixes this.
2. **Banks.** The reference road runs in a cut with walls of moss and roots. Ours lies on open land in many places. Raise the land 0.5 to 1.5 m from 3 to 8 m beside the road in forests, by noise, in the bake.
3. **Tree crowns** past 60 m are cards with one light. Turn cards slowly with distance and give each a second, darker tint.
4. **The driver** is simple from the front. He is fine from behind, where he is seen 95% of the time.

Do these with more things and better placing. Not with sharper filters.

## Screens

Seventeen: Start, Garage, Places, Stage, Fare, Junction, Two wheels, Place found, Map, Paused, Stage done, Settings, Phone driving, Phone start, Workshop, World, Crossing. Pictures in `handover/screens/`.

`kit.js` describes each screen as a list of plates, texts, pictures, paths. `draw.js` turns the list into SVG. Three ways to use them, pick one and keep to it: menus as SVG in the page (recommended), HUD numbers as plain elements placed from the same list, nothing drawn in WebGL.

| Rule | Value |
|---|---|
| Lean | 6°, plates only: `x + h × tan 6°` |
| Panel | `#0b1216` at 93%, 4 px amber bar on the left edge |
| Button | 40 high, 44 on the phone, 6 px apart |
| Chosen | One stroke of white paint, `#ffffff`, bristles running dry on the right. Letters `#0c151a`, second line `#46535a`. For tabs, list rows and the name strip under a chosen card. A chosen paint is a stroke of that paint. Switches that are on are plain white |
| Never | See-through amber or an amber glow. Over the dark panels it turns brown and looks like a second go button |
| Outlines | None, on nothing |
| Accent | `#ffc126`, always solid. One amber button per screen, plus the live value |
| Good, bad | `#52f7b8`, `#ff7c55`. Never only by colour: add − or + |
| Type | Barlow Condensed for names and numbers, Barlow for sentences. Sizes: 13, 15, 18, 20, 26, 38, 44, 50, 54, 62 |
| Local scripts | Anek Bangla, Anek Gujarati, Noto Sans Thai, Menbere (Amharic) |
| Letters over the world | Soft dark shadow 1 px down, 2 px wide. No box unless it is a sentence |

The HUD holds five things at most. In Drive with nothing going on: speed, map, place name for 4 s after a change. Then the place name fades.

## The tuktuk stays in view

Panels sit left or right, never over the tuktuk. In menus the camera pans so the tuktuk stands in the free part: `pan` 0.17 to 0.27 on a wide screen, 0.44 on a phone. The shot list with every camera is `reference/look/shots.json` and `shots-phone.json`.

To take these frames again: open `reference/look/?still&w=1600&h=900&q=high`, then `await shoot(entry)` in the console with an entry from the shot list.
