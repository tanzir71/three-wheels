# Three Wheels: rules for the builder

A browser driving game. Third person, whole tuktuk in view. Six real places joined into one loop. Start from `reference/`, which already runs. Port it, do not redesign it.

## Never break

1. **The whole tuktuk is on screen, always**: wheels, roof, and its shadow or reflection. No panel covers it. No first-person view.
2. **Look comes from `reference/look`.** Keep the shaders, light, fog and camera as they are. Change a region in `regions.js`, not in a shader.
3. **Two weathers only:** real rain, or full light at about four in the afternoon. No grey, no sunset.
4. **Speed blur and lens blur stay visible in a still picture.** Do not lower them. Each has a switch in settings.
5. **Screens come from `reference/ui/kit.js`.** Plates lean 6 degrees, letters stand upright, one amber button per screen, everything in the corners. No italics. **No outlines** around buttons, cards or panels. What is chosen gets one stroke of white paint with dark letters (`brush` in `kit.js`). Solid amber is for the go button and the live gear, and is never see-through: over the dark panels it turns brown.
6. **`tanziro.com` in the bottom right corner of every screen.** On the phone too.
7. **Fares never run out.** Use `reference/fares`. Same seed, same fares.
8. **Local names beside Latin names**, in the right script. No real company, party, force or faith as a joke or a villain.
9. **Nothing from the reference game (Rain Stage VIII) in this project:** no code, shader, model, texture or sound. `handover/07-the-reference.md` says what was learned; that is all we take.

## Stack

- Plain JavaScript modules, three.js r188 from `lib/`, WebGL2. No bundler, no framework, no TypeScript, no server. What is in the folder is what runs.
- The game lives in `docs/`. GitHub Pages serves `main` from `/docs`. No GitHub Actions.
- `docs/` starts as a copy of `reference/look`. Leave `reference/` untouched so it can be compared.
- No CDN at run time. Every file is in the repo. Relative paths only, lower case names, no spaces.
- Saves in `localStorage`, through `save.js`. The game must still run when storage is blocked.

## Working

- Build first, test last. Before the last milestone the only check is: the page opens, plays, and shows no console error.
- Push each milestone straight to `main`. Keep `handover/STATUS.md`: done, next, changed from the plan and why. Ten lines at most.
- Every milestone ends with something new to play.
- When a file here is wrong, fix the file and say so.
- Do not add packages, menus, currencies, upgrades or tutorials that the handover does not ask for.

## Budgets

| | Limit | Now |
|---|---|---|
| First load, one place and one tuktuk | 12 MB | 9.9 MB |
| Places in memory | 2 | 1 |
| Each further place | 4.5 MB | 3.2 to 4.1 MB |
| Draw calls, main picture | 90 | 48 to 68 |
| Triangles, main picture, high | 750,000 | 235,000 to 749,000 with the new fronts |
| Moving things besides the player | 6 | 0 |
| Memory for textures | 350 MB | not measured |
| Frame, on a laptop with built-in graphics, medium | 22 ms | not measured |

If medium misses 22 ms on that laptop, the picture shrinks by itself (already in `main.js`, never below half). If it still misses, cut in this order: mirror size, `near` radius, `cards` distance, MSAA. Never the blur, the fog or the cover map.

**If it becomes too heavy for a browser**, wrap the same `docs/` folder as a desktop app with Electron. Do not port to another engine. A wrapper removes the download and the tab limits; it does not make a frame faster, so do the cuts first.

## Traps already hit

- Moving the player between two maps moves the camera's last matrix too, or one frame smears.
- Repaint by colour **and** material: the black of a hood is also the black of the tyres.
- `world.json` points are x, height, z in centimetres.
- Vehicles face +z. Right of the vehicle is -x when it faces +z. Map: +x east, +z south.
- Do not use `polygonOffset` on roads. It steps at every triangle and the contact shade turns the steps into dashed lines. The road shader pulls itself nearer instead (`pull`).
- A `//` comment inside a one-line shader swallows the rest of that line. Use `/* */`.
- Clear every shadow and cover target once at the start, or the first frame reports a sampler type mismatch.
- Several roads share a stretch near junctions. Follow a road with `pilot(d, dir, speed, lock)`, never by the nearest road alone.
- Colours are what you see on screen. There is no linear or HDR step anywhere. Do not turn on three.js colour management or tone mapping.
