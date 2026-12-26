# Open world feel, engine choice and budgets for a realistic browser driving game

Method: 24 of 24 web calls used (26 Dec 2026). Pages were read through a summarising fetch tool, some from stored copies. "Title only" means a search result not opened. "Estimate" means my judgement, not a source.

## 1. What has the creator of Rain Stage VIII said?

### Takeaway
Nothing readable was found on tools, AI models, time, assets or iterations. One X post by the creator turned up but could not be read.

### Cited Findings
- Four searches (title, name, handle, tool wording) returned no article, Hacker News or Reddit thread about the game.
- One post under the creator's handle surfaced. X disallows automated fetching, so it is unread and may not concern this game — [X post](https://x.com/DhruvvSaroha/status/2134528497070551421)
- A gallery of AI-made web 3D games showed no entry for the title or handle in the readable part — [game.rpcx.io](https://game.rpcx.io/)

### Gaps
- Blender or AI use is not confirmed by anything found. The user should open the X post and paste its text and replies.
- Unopened leads, link to the creator unverified: a [similarly named GitHub profile](https://github.com/dhruvsarohaa/dhruvsarohaa) and a [YouTube short on Opus 5.6 agents and Blender](https://www.youtube.com/shorts/En0p4QgSizg).

## 2. How do driving games fake an open world cheaply?

### Takeaway
Two sourced patterns transfer well: detail only beside a road known in advance (Slow Roads), and a compressed world that keeps a few landmarks (American Truck Simulator).

### Cited Findings
- **Corridor detail:** Slow Roads puts dense geometry only near the road and drops distant land to coarse tiles — [web.dev](https://web.dev/case-studies/slow-roads)
- **Impostors and haze:** Slow Roads 2.0 pairs 3D trees with 2D stand-ins, darkens ground under foliage instead of computing ambient occlusion, and varies fog density with altitude — [r/threejs](https://redlib.ssps.io/r/threejs/comments/1iekc71/slow_roads_20_endless_procedurallygenerated)
- **Compressed scale:** ATS works at 1:20. Designers research a real route, then thin it out, for example keeping one farm of three — [SCS Software](https://blog.scssoft.com/2020/01/how-to-build-world-for-ats.html)
- **Transitions:** SCS designs smooth changes between landscape types, and counts mirror and water reflections among its limits — [SCS Software](https://blog.scssoft.com/2020/01/how-to-build-world-for-ats.html)
- **Destinations over area:** Over the Hill joins biomes based on real places and scatters towers, cabins and ruins as goals (12 to 14 people, Unity). Its team cites art of rally's free roam as proof of demand — [80 Level](https://80.lv/articles/over-the-hill-creating-a-co-op-driving-adventure-game)

### Inferences
- Cheapest credible design (estimate): one road graph per geography, 3 to 5 km of spline road, 2 or 3 loops, 4 to 6 landmarks, each edge reusing the reference game's corridor method. Junctions are the new problem: both forward branches must be loaded.
- Join geographies by menu, ferry or tunnel, so only one texture set is in memory.
- Hide edges with a treeline, bank or buildings, then haze, then a silhouette layer. Let landmarks show above it.

### Gaps
- Nothing gathered on Forza Horizon, Lonely Mountains, Jalopy, The Long Drive, SnowRunner, or any GDC talk. Euro Truck Simulator 2 is title only.
- Floating origin, terrain falling away behind trees, and matte cards have no source here.

## 3. Slow Roads: terrain, streaming and limits

### Takeaway
One unbranched road, generated far ahead, makes streaming predictable. Even so, only about half of players got near 60 fps.

### Cited Findings
- **Look-ahead:** the centre line exists long before the player arrives, so chunks are built in small slices and likely revisits are cached — [web.dev](https://web.dev/case-studies/slow-roads)
- **Terrain:** tileable Perlin noise, varied for hillier or smoother areas. Grass tufts are two crossed planes, with about three instance chunks live — [r/threejs](https://redlib.ssps.io/r/threejs/comments/1iekc71/slow_roads_20_endless_procedurallygenerated)
- **Shortcuts:** buffers are pooled to avoid garbage-collection stutter, and collision is a distance check from the road centre — [web.dev](https://web.dev/case-studies/slow-roads)
- **Frame rate:** 52% of players exceed 55 fps. Devices without a GPU cause most of the shortfall, and disabled hardware acceleration skews the data — [web.dev](https://web.dev/case-studies/slow-roads)
- **Loading:** world generation averages 3.2 s; over 97% of users load in under 10 s — [web.dev](https://web.dev/case-studies/slow-roads)
- **Effort:** the 2.0 rewrite, with a custom engine and WebGL2, took about 18 months — [r/threejs](https://redlib.ssps.io/r/threejs/comments/1iekc71/slow_roads_20_endless_procedurallygenerated)

### Gaps
- No draw call, chunk size or tile figures. The web.dev article's date was not captured; it seems to predate 2.0.

## 4. three.js in December 2026: WebGL2 or WebGPU?

### Takeaway
Choose `WebGLRenderer` on WebGL2 for a mesh-heavy realistic game. WebGPU has wide browser support, but the one measurement found shows `WebGPURenderer` slower on many-mesh scenes.

### Cited Findings
- **Release:** r187, dated 30 Oct 2026, is the newest found — [Utsubo](https://www.utsubo.com/blog/threejs-2026-what-changed). A GitHub copy stored a day earlier shows r186 — [releases](https://github.com/mrdoob/three.js/releases)
- **Browser support:** WebGPU is on by default in Safari 26 and in Firefox on Windows and Apple Silicon, but not Firefox on Linux or Android — [Utsubo](https://www.utsubo.com/blog/threejs-2026-what-changed)
- **Fallback and TSL:** `WebGPURenderer` switches to WebGL2 by itself. Since r184 a compatibility layer also runs TSL materials on `WebGLRenderer` — [Utsubo](https://www.utsubo.com/blog/threejs-2026-what-changed)
- **BatchedMesh** is still changing: r183 added per-instance opacity, r184 removed an old multi-draw instancing path — [Utsubo](https://www.utsubo.com/blog/threejs-2026-what-changed)
- **Measured gap:** 4,000 meshes, 8M triangles, r183, RTX 4090 laptop; one user's synthetic test, no maintainer reply seen — [three.js forum](https://discourse.threejs.org/t/webgpurenderer-2x-slower-cpu-and-5-10x-slower-first-frame-than-webglrenderer-on-many-mesh-scenes-r183-same-on-both-backends/91904)

| Renderer | CPU per frame | First frame |
|---|---|---|
| WebGLRenderer | 4.5 ms | 32 ms |
| WebGPURenderer, WebGPU | 9.7 ms | 167 ms |
| WebGPURenderer, forced WebGL | 10.3 ms | 344 ms |

### Inferences
- The forced-WebGL row matters most: in this test the fallback costs more than using `WebGLRenderer` directly.
- Pin one three.js version.

### Gaps
- A newer release may exist; check `npm view three version`.
- No integrated-GPU comparison, and nothing current on KTX2 or meshopt.

## 5. Budgets for integrated graphics

### Takeaway
No source with hard budgets for Vega 7/8 or Iris Xe was found. The table is a starting estimate to test on real hardware, not a finding.

### Cited Findings
- MDN advises a smaller canvas scaled up with CSS, merged draws, compressed textures and cautious GPU memory planning, without budget figures. Mipmaps add about a third to texture memory — [MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- Slow Roads roughly halved its bundle by moving images to WebP — [web.dev](https://web.dev/case-studies/slow-roads)

### Inferences
All table figures are estimates.

| Item | Target | Ceiling |
|---|---|---|
| Draw calls, all passes | 300 | 600 |
| Triangles, all passes | 700k | 1.5M |
| Texture memory | 250 MB | 400 MB |
| Foliage layers per pixel | 2 to 3 | 4 |
| First playable load | 6 to 8 MB | 15 MB |

- Resolution: start at 1600x900 (69% of 1080p pixels), drop to 1280x720 (44%).
- A 2048 px texture with mipmaps is about 22 MB uncompressed, 5.6 MB at 1 byte per pixel (BC7, ASTC 4x4).

### Gaps
- Unopened: [Intel Xe-LP optimisation guide](https://www.intel.com/content/www/us/en/developer/articles/guide/lp-api-developer-optimization-guide.html).

## 6. If it outgrows the browser

### Takeaway
If Steam matters, wrap the same build in Electron or NW.js. Tauri on Windows uses WebView2, where the Steam overlay fails.

### Cited Findings
- **WebView2:** drawing happens outside the app's process, which the author suspects is why the overlay cannot attach. Valve did not confirm it. A DirectComposition workaround showed washed-out colour (August 2023) — [Construct](https://construct.net/en/blogs/ashleys-blog-2/trying-show-steam-overlay-1861)
- **Electron and NW.js:** the `--in-process-gpu` flag makes the overlay work — [Construct](https://construct.net/en/blogs/ashleys-blog-2/trying-show-steam-overlay-1861)
- Unverified reader comments: Tauri shares the fault, and the overlay never worked on macOS under Electron or NW.js — [Construct](https://construct.net/en/blogs/ashleys-blog-2/trying-show-steam-overlay-1861)

### Inferences
- Wrapping eases download limits, not rendering cost.
- A Godot 4 port means rewriting shaders, streaming, UI and handling. Keep GLB models, road splines and tuning data engine-neutral from day one.

### Gaps
- Godot 4 trade-offs were not researched. Overlay findings date from 2023; retest.

## 7. Three-wheeler handling

### Takeaway
No tuktuk-specific game source was found. PhysX documents a sound base: a four-wheel model with one wheel disabled and loads redistributed.

### Cited Findings
- PhysX has tadpole and delta helpers that disable a wheel, centre its partner on the axle and turn off Ackermann correction. Spring loads must then match the body's mass centre, or it may be unstable at rest — [NVIDIA PhysX 3.3.4](https://docs.nvidia.com/gameworks/content/gameworkslibrary/physx/guide/3.3.4/Manual/Vehicles.html)
- Applying suspension force too low makes the body lean and can overload the inner wheel; too high looks unnatural — [NVIDIA](https://docs.nvidia.com/gameworks/content/gameworkslibrary/physx/guide/3.3.4/Manual/Vehicles.html)

### Inferences
- Tip-over threshold, my derivation for one front wheel: lateral g = (a / L) x (T / 2) / h, where a is front axle to mass centre, L wheelbase, T rear track, h mass-centre height. Placeholders of 1.2, 2.0, 1.15 and 0.6 m give 0.58 g.
- So rear passengers add stability unless they raise the mass centre; tall roof loads remove it. Braking in a turn helps it tip.
- Arcade recipe (estimate): simulate yaw and speed simply, with roll as a separate spring. Lift the inside rear wheel from about 80% of the threshold, ease steering and grip as it lifts, and allow a full tip only on kerbs, ditches or loaded overspeed.

### Gaps
- No postmortem, academic rollover data or real tuktuk dimensions were checked.
