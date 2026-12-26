# Build roads first, keep the browser

A tuktuk game with this look can stay in the browser, built with three.js on WebGL2 and models made in Blender. Rain Stage VIII gets its richness from a narrow idea: it draws only about **140 metres of forest around a road known in advance**, then spends its effort on light, haze, wet reflections and blur. Swapping the vehicle is the easy part, because one Bajaj-size shell, repainted by city, covers at least Bangladesh, India, Kenya and Tanzania. Longer Thai tuktuks, easy bikes, motorcycle carts and trailers need their own meshes. Changing geography is harder where the view opens up, because floodplains, salt flats and savanna remove the trees that hide the edge of the world. The cheapest route to an open world feel is a small network of roads with junctions, landmarks and fares, not terrain you can drive across in any direction. Start with Srimangal in rain and a green CNG, since that pairing is closest to the reference and is the only one of the six mapped places with a short closed loop. Move to a desktop wrapper only if you want to sell on Steam or ship offline. It will not make the game run faster.

## The reference looks rich because it draws 140 metres

Everything in this section was read from [the game's own shipped code](https://rain-stage-viii.dsaroha231.workers.dev/) on 26 December 2026, and from riding it, unless another source is linked.

The renderer is hand-written WebGL2 with 29 shader files. three.js is used only for loading textures and for maths. The first load is **about 5.7 MB**: 2.8 MB for the rider and 2.9 MB for the first forest block. One 6.2 km road arrives in 8 blocks while you ride, and seven named regions, from Forest to Dam Run, share the same shaders and 27 texture files that total 3.2 MB.

The key number is how little is on screen. On the default preset the road is drawn 142 m ahead, tree cards 139 m, solid trunks 91 m, bushes 56 m and leaf litter 36 m. At its thickest, the haze has already replaced about nine tenths of a surface's colour by 140 m, so the cut-off is hard to see. The rider cannot leave the road either: position is stored as distance along the road plus a sideways offset, held to about 2.6 m from the centre. That is why flat tree cards and shadows drawn once are enough.

| What you notice | How it is done | What it means for a tuktuk game |
|---|---|---|
| Dark, wet forest with honey-coloured sun pools | A top-down map of tree cover, blurred at several sizes, darkens everything beneath it. Sun openings sit at set points along the road | Copy this first. It does more for the look than any texture |
| Everything sits in the same air | One shared fog and light function is used by every surface | Never let a tuktuk or stall have its own lighting |
| Steady sun shadows | One 2048 px shadow map per stretch of road (about 570 m), drawn once. The top preset uses 4096 px | Works for scenery. A moving tuktuk needs its own small shadow |
| Glossy road and puddles | The scene is redrawn upside down at only 640x360 or 768x432 on most presets | Affordable for rain, and essential for floodplains |
| Dense undergrowth | Tree, bush and grove cards, solid trunks and instanced ferns, drawn front to back | Replace the plants and keep the order |
| Speed | A blur pass follows camera movement. The rider is marked in the image's alpha channel and stays sharp | Mark the tuktuk the same way |
| Rain and spray | 12,500 rain quads and up to 17,500 spray quads, positioned by formula on the graphics card | Recolour the spray as dust for dry regions |
| Water on the visor | Drops bend the picture behind them | Move the drops to a windscreen or the camera lens |
| Sharp cockpit at a playable speed | The cockpit is drawn at 1440 lines while the world runs at 720 to 1080 | Do the same with the vehicle in view |

Two choices go against common advice. The game paints straight into **ordinary 8-bit colour, not HDR**, so its colours are mixed as you see them and not converted down from a wider range at the end. Its interface is equally restrained: slanted dark plates with a single amber accent.

How the author made it remains unknown. Four searches found no write-up, and [one post under the creator's handle](https://x.com/DhruvvSaroha/status/2134528497070551421) could not be read automatically. The files I checked contain no mention of Blender or of an AI model, but packed game files rarely keep such traces. Treat the code and art as the author's property: rebuild the methods and do not lift the files.

## One shell and a paint system cover most tuktuks

The best-documented body is the Bajaj RE, so make it the master model. Do not stretch it into a Thai tuktuk, which is 30 to 50% longer but only 13 to 15% wider.

| Mesh to build | Length x width x height (mm) | Wheelbase | Weight | Top speed | Source |
|---|---|---|---|---|---|
| Bajaj RE type (Bangladesh CNG and relatives) | 2658 x 1300 x 1700 | 2000 | 398 kg | 65 km/h | [Bajaj brochure](https://bajajauto.com/en-tz/-/media/globalbajajauto/common-media/brochure/3wheelers/re-cng-n-t.pdf) |
| Thai type (two electric models) | 3430–3950 x 1470–1500 x 1870–1980 | 2195–2480 | 614–655 kg | 48–49 km/h, tested | [MDPI study](https://mdpi.com/2032-6653/14/7/164) |
| Easy bike, Bangladesh | 2980 x 1180 x about 1800 (my estimate) | not found | 325–425 kg (standard for new ones) | 25–30 km/h (rules) | [CPD](https://cpd.org.bd/resources/2026/04/Electric-Three-Wheelers-in-Urban-Transport-Networks-Challenges-and-Way-Forward.pdf), [Prothom Alo](https://en.prothomalo.com/bangladesh/city/96g50uoox7) |
| Electric Mishuk, Bangladesh | 2370 x 990 x 1680 | not found | not found | 25 km/h (rule) | same two |

CPD prints the easy bike's height as 1190 mm, which looks like a typo beside the 1.9 m maximum it gives for new ones. Bajaj also sells the RE in [Kenya](https://www.bajajauto.com/en-ke/three-wheelers/re-4s-petrol) and Tanzania. I did not confirm which make is most common in Nigeria, Egypt or Ethiopia, so check that before assuming the same shell. No measurements turned up for the Chhakda, Qingqi, TVS King, Piaggio Ape, Philippine tricycle or Cambodian remorque.

After these, the next meshes should be chosen by how differently they move. A Gujarati Chhakda joins [a motorcycle front to a two-wheeled cart](https://ruralindiaonline.org/articles/wheels-of-rural-indian-west). With the remorque, [the motorcycle leans while its trailer stays level](https://en.wikipedia.org/wiki/Auto_rickshaw), so it needs a hinged rig. The Philippine tricycle hangs a sidecar on one side, and Trang's frog-head descends from [a 1960s Daihatsu Midget](https://johorkaki.blogspot.com/2024/10/frog-tuk-tuk-of-trang-ride-back-to.html?m=1). Northern Bangladesh adds the nosimon, a flatbed [welded from steel angle and salvaged parts](https://www.thedailystar.net/node/1627399) that can reach 6.1 m.

### Colour follows the city, not the country

Local rules set the colours, which gives you a ready-made skin system for a zoned map. These are the best-sourced schemes.

| Place | Colours | How firm |
|---|---|---|
| Bangladesh, hired CNG | Green | Firm: [Bajaj Bangladesh](https://bajajauto.com/en-bd/threewheelersandqute/re-4s-cng) sells only green |
| Dhaka, private CNG | Ash, grey or silver | [2012 court order](https://bdnews24.com/bangladesh/hc-bans-commercial-use-of-pvt-autos); not checked for 2026 |
| Delhi and Agra | Green and yellow | [Wikipedia](https://en.wikipedia.org/wiki/Tuktuk) only |
| Mombasa, Kenya | Island green, Likoni yellow, Changamwe red, Nyali blue, Kisauni blue and yellow stripes | [2018 county motion](https://www.kenyans.co.ke/news/35095-mombasa-introduces-new-rules-govern-tuk-tuk-industry); enforcement today unconfirmed |
| Kwara State, Nigeria | Yellow with green stripes; green with a white stripe for interstate trips | [Agreed May 2025](https://leadership.ng/insecurity-kwara-adopts-colour-codes-for-commercial-vehicles-motorcycles-tricycles) |
| Aswan, Egypt | White body, black upholstery | [2026 rule](https://www.egypttelegraph.com/article/252424/ترخيص-أو-مصادرة-ضوابط-صارمة-لتنظيم-استخدام) |

Ethiopia's blue and white and Egypt's black and yellow are widely assumed, but no source confirmed them. Dhaka will also give battery rickshaws [one colour for each of eight zones](https://en.prothomalo.com/bangladesh/city/96g50uoox7), though the report does not say which colour goes where. No official paint codes were found for any vehicle.

For lettering, only coastal Kenya is well recorded. Researchers there collected [short slogans about faith, bravado and jokes](https://journals.ub.uni-koeln.de/index.php/the_mouth/article/download/2786/2898/9854) in Swahili, English, Kamba and Arabic script. Write new ones in that spirit and have a native speaker check each language.

**The biggest gap is the back of the vehicle.** A chase camera shows it all game long, yet no source described rear windows, lamps, bumpers or plates. Collect rear photos of every type before modelling.

### The handling signature is a lifted wheel

The reference bike leans into corners. A tuktuk must do the opposite: the body rolls outward and the inside rear wheel lifts. An IIT Delhi simulation put first lift at [7.98 m/s in a sharp J-turn and 9.00 m/s in a swerve](https://web.iitd.ac.in/~achawla/PDF%20Files/ROLLOVER%20STABILITY%20OF%20THREE%20WHEELED%20VEHICLES.pdf), or about 29 and 32 km/h. On flat ground its underside touched down and stopped it going over. A full roll needed a dip in the road.

My own estimate, using an assumed 1.15 m track and 0.6 m centre of gravity, puts lift at 27–28 km/h on a 10 m bend, 38–40 on a 20 m bend and 54–56 on a 40 m bend. In play, let the wheel rise and the steering go light, then let the body scrape and drop. Keep full rollovers for ditches and potholes. Braking mid-corner or carrying a tall roof load should bring the lift sooner.

Lower speed also changes the picture. At 35 km/h a tuktuk produces under a third of the blur of the reference bike at its 117 km/h limit, so lengthen the blur or set the camera lower and closer. The gain is that the same 6.2 km road lasts about 8 minutes at 45 km/h, against about 3 minutes at the bike's top speed.

## Six regions share one kit until the horizon opens

Build each region as a swap list: ground and shoulder textures, road edge, three or four signature plants, sky, fog colour and thickness, sun angle, a hill silhouette and a small set of roadside props. Stalls, poles, milestones and tin roofs can be shared and repainted. The reference supports this approach, since its seven regions already run on one set of shaders.

Distances below were measured from [OpenStreetMap](https://www.openstreetmap.org/copyright) data. The light, view and plant notes are my recommendations and need checking against photos.

| Region | Measured road | Light | View | Main change from the reference | Model in Blender |
|---|---|---|---|---|---|
| Srimangal, Bangladesh | **14 km loop** | Monsoon rain | Short | Tea rows and red-brown shoulders | Tea bush, bamboo, banana |
| Mae Hong Son, Thailand | 40 km loop | 4 pm, valley haze | Medium | Hairpins and karst silhouettes | Bamboo, banana, rice hut |
| Kishoreganj haor, Bangladesh | 15.9 km, no loop | 4 pm over water | Very long | Reflected water takes over from trees | Hijal tree, wooden boats |
| Magadi road, Kenya | 21 km descent, no loop | 4 pm, warm | Long | Red dust replaces spray | Umbrella acacia, fever tree |
| Simien, Ethiopia | 16 km, no loop | 4 pm, clear | Long, cliff edge | Drop on one side, stone walls | Giant lobelia, eucalyptus |
| Rann of Kutch, India | About 30 km causeway, no loop | 4 pm, white ground | Very long | Almost no plants, salt to the horizon | Bhunga hut, thorn scrub |

**The view column decides the effort.** From a camera 2.5 m up, a flat horizon is about 5.6 km away, roughly 40 times the reference's draw distance. Drawing 40 times more forest is not the answer. Slow Roads, a well-known browser driving game, keeps [detail in a thin strip beside the road and coarse tiles beyond it](https://web.dev/case-studies/slow-roads). Its second version adds [flat stand-ins for trees and haze that varies with height](https://redlib.ssps.io/r/threejs/comments/1iekc71/slow_roads_20_endless_procedurallygenerated). You would add two layers to the reference recipe: a coarse middle distance, and a silhouette ring baked from real elevation data. SRTM elevation is public domain, with [a requested credit to the US Geological Survey](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

Free assets cover the ground well and the plants badly. [Poly Haven](https://polyhaven.com/license) and [ambientCG](https://docs.ambientcg.com/license/) are both CC0, so commercial use needs no credit. Good starting points are [brown_mud_03](https://polyhaven.com/a/brown_mud_03) for wet Srimangal shoulders, [red_laterite_soil_stones](https://polyhaven.com/a/red_laterite_soil_stones) for Kenya and [Rock063](https://ambientcg.com/view?id=Rock063) for Thai cliffs. The [Poly Haven catalogue](https://api.polyhaven.com/assets) of 522 models has no acacia, banana plant, bamboo, eucalyptus, lobelia, rice or tea bush. Those plants make each place recognisable, so that is where Blender time belongs. If you bake real road shapes from OpenStreetMap, credit it in the game.

## Junctions create the open world feeling

The reference is a single road, and its whole engine depends on that. Shadows, trees, light and handling are all looked up by one number, the distance travelled. I also found no code that unloads a finished block, which is fine for one 6 km stage but not for a world.

The smallest useful change is to replace that number with two: **which road, and how far along it**. The player can then turn at junctions while every road keeps the corridor treatment. The new costs are loading both branches ahead of a junction and releasing roads left behind. Collision stays cheap, because Slow Roads simply [measures how far the car is from the road centre](https://web.dev/case-studies/slow-roads). At stalls, stands and viewpoints, widen the drivable strip into a small yard so that stopping feels free.

Size matters less than choice. American Truck Simulator builds its country at [1:20 and drops most of what a real route contains](https://blog.scssoft.com/2020/01/how-to-build-world-for-ats.html), keeping the features that define it. Over the Hill scatters [towers, cabins and ruins as reasons to explore](https://80.lv/articles/over-the-hill-creating-a-co-op-driving-adventure-game). For a tuktuk the natural reason is a fare: someone waiting, a place to reach, and a better road discovered on the way.

My recommended size for each region is 3 to 5 km of road, two or three loops and four to six landmarks tall enough to show above the trees. A 4 km loop at 40 km/h takes 6 minutes. Hide the edges with treelines, banks or buildings, then haze, then silhouettes. Join regions by ferry, tunnel or menu so that only one region's textures are in memory. At that size all six roads above need compressing, and the four without a loop must also be bent into circuits.

This has a real limit. Players will not be able to drive off across a field. If that freedom is central to your idea, the corridor method no longer fits, and both the cost and the engine choice change.

## The browser is enough until Steam matters

Use three.js with its standard `WebGLRenderer`, not a hand-written renderer. The look comes from the passes and the art direction, and three.js can run the same kinds of pass through custom shaders. The reference's bespoke engine saves overhead, but copying that choice would cost you far more work than it returns.

Avoid the newer `WebGPURenderer` for now. In [one user's test with 4,000 meshes](https://discourse.threejs.org/t/webgpurenderer-2x-slower-cpu-and-5-10x-slower-first-frame-than-webglrenderer-on-many-mesh-scenes-r183-same-on-both-backends/91904) it needed 9.7 ms of processor time per frame, against 4.5 ms for `WebGLRenderer`. That was a synthetic scene on version r183, so repeat the test before treating it as settled. The current release is [r188, published 21 December 2026](https://www.npmjs.com/package/three), which is also the version inside the reference game. Pin one version and stay on it. The finished build is a folder of static files, so ordinary web hosting can serve it.

Weak graphics hardware is the real risk. In Slow Roads' own data, [only 52% of players run above 55 frames per second](https://web.dev/case-studies/slow-roads), partly because some devices lack a graphics chip or have acceleration switched off. No source gave firm budgets for integrated graphics. My untested starting targets are 300 draw calls, 700,000 triangles, 250 MB of textures and a first load of 6 to 8 MB. Ship quality presets from the first version, as the reference does.

| Option | Choose it when | Main catch |
|---|---|---|
| Browser, three.js and WebGL2 | You want instant play from a link | Weak laptops need low presets |
| Electron or NW.js around the same build | You want Steam or offline play | Larger download, same frame rate |
| Tauri | You want a small app without the Steam overlay | The overlay failed on Windows' built-in web view in [2023 tests](https://construct.net/en/blogs/ashleys-blog-2/trying-show-steam-overlay-1861) |
| Godot 4 or another engine | You need off-road freedom, heavy physics or dense traffic | Shaders, streaming, interface and handling are rewritten |

The same 2023 tests found that Electron and NW.js can show the overlay with one launch setting. They are old enough to repeat before you commit. Slow Roads' author plans [a Steam version, possibly through Electron](https://redlib.ssps.io/r/threejs/comments/1iekc71/slow_roads_20_endless_procedurallygenerated), which is the same order: browser first, wrapper later. Godot was not researched in depth, so that row is my judgement.

Blender is the workshop, not the platform. Use it for tuktuk bodies, signature plants, tree cards and baked shading, then export GLB files. Keep models, road lines and handling numbers in plain files outside the game code, so a later move to another engine loses only the renderer.

## Conclusion

The useful lesson from Rain Stage VIII is about restraint. It looks expensive because it refuses to draw most of the world, and a tuktuk suits that better than a rally bike does: it is slower, stays on roads and stops often. The hard creative work moves away from graphics code and towards evidence, meaning rear photos, correct plants, and lettering checked by people who read it.

Prove the idea in one place before adding any second country. Build a 4 km Srimangal loop with one junction, one green CNG, rain, the tree-cover map and three fares. If turning at that junction feels like a choice, the rest is mostly new kits. Then build the haor next, because its open water tests the long view that Kenya, Kutch and Simien also depend on.
