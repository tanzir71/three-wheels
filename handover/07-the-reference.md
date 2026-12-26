# What we learned from Rain Stage VIII

Read from the shipped code of https://rain-stage-viii.dsaroha231.workers.dev/ on 26 December 2026, and by riding it. **Take the ideas. Take no file, no shader, no model, no sound.** The code and art belong to their author, who has published no licence we could find.

## Why it looks so good

1. **It shows very little.** The default setting draws road for 142 m, tree cards 139 m, trunks 91 m, bushes 56 m. Fog has eaten nine tenths of the colour by then. All the effort goes into 140 m of forest.
2. **Darkness is designed.** A map of the tree cover from above, blurred, decides how dark each spot is. Then the sun is let through at chosen places. Cool wet forest, honey-coloured pools of light. This does more than any texture.
3. **One light for everything.** Every surface calls the same few functions for sun, shade and fog. Nothing looks pasted in.
4. **Shadows are drawn once.** One sun shadow map for each stretch of road, never again. Only spray and rain move.
5. **Colours are painted, not computed.** No HDR, no tone mapping. What the artist typed is what you see.
6. **Wet ground is a real mirror**, a small one: 640 × 360 is enough because water is never flat.
7. **Blur hides and sells.** The world streaks at the edges, the bike stays sharp because it is marked in the alpha channel.
8. **The part next to your eyes is perfect.** Half of the first download is the bike and the hands, drawn at 1440 lines while the forest runs at 720 to 1080.
9. **Rain is felt on the lens.** Drops on the visor bend the picture behind them.
10. **The screen design stays out of the way.** Corners only, two colours, one amber button.

three.js does little there: it loads textures and does the maths. The renderer is hand-written WebGL2, 29 small shader files, about 5.7 MB before you can ride. Nothing in the files says how the models were made, so "built with Blender" could not be confirmed.

## What we do the same, and what differs

| | Reference | Three Wheels |
|---|---|---|
| Path | One 6 km road, you cannot leave it | A net of roads on open land |
| Camera | Rider's eyes | Behind, whole vehicle in view |
| Sharp part | Bike and hands, about half the picture | The tuktuk, about a fifth |
| Still shade | Once per stretch of road | Around the player, every 45 m, because you can go anywhere |
| Moving shadow | None | The tuktuk's own, 512 px |
| Places | One forest in seven moods | Six countries, as data |
| Renderer | Hand-written | three.js with our own shaders, so others can read it |
| Trees | Cards and trunks | Near trees are meshes of real leaves, far ones are cards of the same trees |

What an open world costs us: longer views in four of six regions, so less detail beside the road. `04-look-and-ui.md` says where that still shows.
