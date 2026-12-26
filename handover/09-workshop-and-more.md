# Make it yours, and the small things that were missing

Each line says how big it is: **S** is a few dozen lines or data, **M** needs new models or a new screen.

## The workshop

Reached from the garage, from pause, and at any named place. Screen 15. The tuktuk stands in the real world, whole and in view, and turns slowly. Every change shows at once.

| Part | What | Size | State |
|---|---|---|---|
| **Paint** | Body and hood, 12 colours each | S | **Works** in the prototype, key V. `repaint()` in `workshop.js` |
| **Words** | Your own words on the back, up to 18 letters, in any script | S | Drawing **works**: `letter()`. The input field is to do |
| **Horn** | 8 horns, one from each tuktuk | S | Sound exists. Choosing is to do |
| **Extras** | Three spots, roof, back and inside, with 12 things | M | To do |
| **Dirt** | Mud and dust build up in about 400 m. Wet asphalt and puddles wash them off | S | **Works** |

**No engine parts, no better tyres.** Every tuktuk drives the way it does because of what it is. That stays the reason to own more than one.

### Paint

Every point on a tuktuk knows its colour and its material, so painting is a swap of colours, a few milliseconds, no new model. `PARTS` lists what can be painted on each of the eight.

Each tuktuk always keeps its own two colours. Six more are found, one in each region when all its places are found: Sky on the haor, Tea leaf in Srimangal, Rose in Pang Mapha, Milk in Kutch, Clay on the Magadi road, Indigo in Simien. The other six cost about three good rides each, in the money of the place you are in.

### Words

Pick from the ones you have learned or write your own. You learn new ones by **following another tuktuk for five seconds**, close enough to read its back. Until there is traffic, each named place teaches one.

The browser draws the letters, so Bangla, Gujarati, Thai and Amharic join correctly. `tidy()` cuts to 18 letters and removes invisible characters. Words stay on the player's device.

### Extras

One small GLB, up to 3,000 triangles each, made with `kit.py`. A tuktuk has three points to hang them on.

| Spot | Things |
|---|---|
| Roof | Rack with a sack, tea basket, folded fishing net, loudspeaker, jerrycans |
| Back | Mud flaps, spare wheel, string of little flags, reflectors |
| Inside | Flower garland, mirror-work fringe, small fan |

Each comes from the place it belongs to, after five rides there. Ask a native reader to check that none of them means something else.

## What was missing, and is now in the plan

| Missing | Why it matters | What to do | Size | Milestone |
|---|---|---|---|---|
| Water did not stop you | You could drive on the lake bed | **Done.** Axle deep slows, deeper stops, you can back out | S | 1 |
| No way out when stuck | One bad corner ends the session | **Done.** R puts you on the nearest road, facing the way you were going | S | 1 |
| Nothing to do at the start | A pretty drive gets old in five minutes | Fares and junction plates move up to milestone 2 | M | 2 |
| Nobody explains the game | Tutorials get skipped | The first ride teaches it, see below | S | 2 |
| Passengers weigh nothing | Rice and a schoolchild feel the same | `pull × (1 − 0.35 × load)`, `tip − 0.06 × load` | S | 2 |
| No long goal | Why come back tomorrow | Logbook: 37 places, 6 passes, once round the world, one photo each | S | 4 |
| Long way back | 25 km is far | Jump to any place already found, through mist | S | 4 |
| Invisible wall at the edge | Breaks the spell | Reasons at every edge, `08-one-world.md` | S | 4 |
| Too few choices | 75 to 165 s between junctions | Three side tracks per map | S | 4 |
| Horn does nothing | Everybody will press it first | Goats run, people wave, other tuktuks answer | S | 7 |
| Gamepad | Many play driving games with one | Triggers and left stick, rumble on lift and holes | S | 8 |
| Motion comfort | Blur and sway make some people ill | Sway, blur and lift camera each have a switch, and one switch for all three | S | 8 |

## The first five minutes

1. Start. You sit in a green CNG in the rain, engine running. No text.
2. After 6 s without a key: the keys appear, small, bottom middle. They go when used.
3. 200 m on, somebody waves. Stopping takes them aboard: an old teacher, no hurry, one junction away.
4. The teacher says what matters, one line at a time: "Left here." "I felt that one in my teeth." "Good driver."
5. Paid, tip, and three new people. The third one wants to go far.

That is the whole tutorial.

## Left out on purpose

| Not included | Why |
|---|---|
| Day and night | Two looks only: real rain, or full light at four in the afternoon. The passes give the change of light instead |
| Walking | Doubles the animation and interior work. You stay in the tuktuk |
| Police, crime, chases | Wrong mood, and real forces would be involved |
| Fuel, repairs, damage | Chores. Dirt shows a hard life well enough |
| Story | The passengers are the story |
| Online play | Needs a server. The daily stage is the same for everyone instead |

Say so if one of these should come back. Online ghosts, sent as a file, would be the cheapest.
