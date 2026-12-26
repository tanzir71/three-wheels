# Three Wheels

Drive tuktuks from Bangladesh, India, Thailand, Nigeria, Kenya and Ethiopia through six real places joined into one world, for fares, for time, or for nothing at all. The whole tuktuk is always in view.

## Start the build

1. Open this folder in Codex or Claude Code. Both read `AGENTS.md` by themselves.
2. Paste:

```
Read AGENTS.md, then handover/02-milestones.md. Build milestone 1 now and push it to main so I can play it on GitHub Pages. Then carry on through the other build milestones without stopping, pushing each one. Do not write tests or polish checks until the last milestone. After each push, tell me the link, what I can play now, and anything you changed from the handover.
```

For a long run without you, put the same text after `/goal`.

3. After milestone 1 you can open the page and drive the green CNG around Srimangal in the rain.

## See the target first

`node serve.mjs`, then:

- http://localhost:5173/reference/look/ drives now: W A S D or arrows, H horn, R back on the road, P next place, T next tuktuk, V new paint. It drives itself until you touch a key.
- http://localhost:5173/reference/ui/ shows all 17 screens.

Figma: https://www.figma.com/design/EIzLvRGTmBDemsxApBIDEa (pages: Screens, Phone, Kit, Pictures)

## What is here

| Folder | What |
|---|---|
| `AGENTS.md` | The rules for whoever builds it |
| `handover/` | Game, milestones, world, look, fares and saves, tuktuks, one world, workshop, what we learned from the reference, credits, open gaps |
| `handover/screens/` | Pictures of the 17 screens |
| `handover/benchmark/` | Our frames, and three screenshots of the reference game to compare with |
| `handover/tools/` | Scripts that made the tuktuks, plants, maps and textures |
| `handover/research/` | The research report and its notes |
| `reference/look/` | The running engine: six places, eight tuktuks, physics, camera, sound |
| `reference/ui/` | The screens as data, and the code that draws them |
| `reference/passes/` | How the six maps join into one world, with a test that drives through every pass |
| `reference/fares/` | Endless fares, stages, saves, and a test that drives them |

Name, places and numbers are proposals. Change them in the data files, not in the code.
