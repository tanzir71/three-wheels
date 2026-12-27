# Tuktuks

Eight styles on three frames, all built by script in Blender (`handover/tools/tuktuks`). Each is one GLB of 330 to 400 KB and 48,000 to 58,000 triangles, 7 or 8 parts, no texture except one shared lettering sheet.

| Id | Name on screen | From | Frame | Top km/h | Made different by |
|---|---|---|---|---|---|
| `cng` | CNG | Bangladesh | RE | 65 | Green, cage doors, bumper hoops, "মায়ের দোয়া" |
| `easybike` | Easy bike | Bangladesh | Long, open | 38 | Red, two benches, blue roof with fringe, electric |
| `kaalipeeli` | Kaali-peeli | Mumbai, India | RE | 65 | Black body, yellow hood |
| `chhakda` | Chhakda | Gujarat, India | Motorcycle and cart | 52 | Painted wooden cart, one big thump of an engine |
| `bangkok` | Tuk-tuk | Thailand | Long, open | 70 | Blue, chrome, TAXI lamp, wide track |
| `keke` | Keke | Lagos, Nigeria | RE | 65 | Yellow with green lines |
| `mombasa` | Tuk-tuk | Mombasa, Kenya | RE | 65 | Blue, roof rack with a sack, painted like a matatu |
| `bajaj_et` | Bajaj | Ethiopia | RE | 62 | Blue below, white hood |

The RE frame follows Bajaj's own sheet: 2658 × 1300 × 1700 mm, 2000 mm between axles, 398 kg, 4.00-8 tyres. Ours with bumper hoops and mirrors is 1.64 × 2.70 × 1.72 m.

## The faces

The player looks at the back all day, but the garage, the workshop, photo mode and every oncoming tuktuk show the front. All eight fronts were rebuilt on 28 December 2026 from street photos, after the owner said the first ones did not look like the real thing. Photos were used for shape only. Nothing in them was copied into a file.

| Id | What makes the face | Shaped after |
|---|---|---|
| `cng` | One curved green sheet. Black mask with two lamps behind chrome bars, amber side lights in chrome diamonds, chrome hoop on the mudguard, mirrors hanging from a bar over the roof, a painted flower | CNGs in Dhaka and Kuakata |
| `easybike` | Tall windscreen that curves back into the roof, thick red frame, chrome basket guard with an arch, chrome mudguard, turned posts, fringe | Easy bikes in Khulna |
| `kaalipeeli` | Yellow above the waist, black below, a single round lamp on the mudguard | Mumbai |
| `chhakda` | Motorcycle front: spoke wheel, painted fork covers, deep mudguard, studded maroon shield with ribbons, two spot lamps, yellow plate | A chhakda in the Heritage Transport Museum |
| `bangkok` | Tall narrow flat cab, one lamp in the middle and two at the sides, all chrome bullets, thin painted lines, flared mudguard, TAXI sign in front | Tuk-tuks in Chiang Mai |
| `keke`, `bajaj_et` | The same sheet with a black mask across it and two lamps in the mask | Keke in Nigeria, Bajaj in Gondar |
| `mombasa` | Lamps in two separate black boxes, yellow line below | General knowledge. The only free photo from Mombasa showed an Ape |

In `tuktuks.py`, `Face` is a curved sheet you can put things on: `F.on(x, z, lift)` gives the point, `F.nrm` the way out. `re_front(..., face=)` takes `guard`, `mask`, `twin` or `single`. Three things to know before changing one:

- Give sheets their thickness inwards (`outward`, then `solid(..., -1)`), or it swallows lamps and lettering.
- `lathe` closes both ends by default. A rim or a lamp bowl needs `cap=False`, or a flat disc covers it.
- Front lettering lists the +x corner first. Seen from the front, +x is on the left.

Look at every tuktuk from the front, from the front corner and from the side before you export. A picture from behind hides all of this.

## Parts and pivots

`body`, `glass`, `decal`, `driver`, `fork`, `wheel_f`, `wheel_l`, `wheel_r`. Pivots are in `models/sizes.json`. The fork turns with the steering, the front wheel hangs on it. The hull rolls apart from the wheels, so a lifted wheel hangs in the air.

Colour is stored on the points. Alpha holds the surface: rough, metal, clear coat, lamp. `kit.py` lists them. One shader draws all eight.

## Make another one

1. In `tuktuks.py` copy the nearest function, change paint, hood, extras. `ALL` at the bottom lists them.
2. Add its row of words to `sheet.html` (plate, slogan, side, badge, picture) and render it to `tex/lettering.webp`.
3. `python3 build.py --out <folder> <id>`, look at it with `preview.py`, compress with `gltf-transform` (weld, then meshopt).
4. Add its line to `TUKTUKS` in `regions.js`.

Worth adding next: Dhaka's older two-stroke "baby taxi", Lahore's Qingqi, the Philippine tricycle with its sidecar, Phnom Penh's remork, Peru's mototaxi.

## Paint and words

`reference/look/src/workshop.js` repaints any of the eight at run time and writes on its back. See `09-workshop-and-more.md`. A new tuktuk needs one line in `PARTS`: the colour of its body and of its hood.

## How it drives

`drive.js`, 120 steps a second, no physics library. Per tuktuk: `top` speed, `pull`, `tip` (how much sideways pull lifts a wheel), `mass`, sound, horn.

- Grip 0.74 dry, 0.56 wet, a quarter less off the road.
- The inside back wheel lifts near 30 km/h in a tight turn, as in the IIT Delhi simulation (28.7 to 32.4 km/h). It stops at 0.30 rad and falls back. No rollover.
- First gear crawls up anything. Speed on a hill depends on the slope.
- Trees, posts and walls turn you aside and take speed. They never hold you.
- Water: up to 12 cm nothing happens, deeper slows you, 38 cm stops you. You can back out.
- `rescue()` puts you on the nearest road, facing the way you were going.

If you change it, run `Tour` around all six regions again. It last did 48 tours of 20 minutes without getting stuck.

## Sound

`sound.worklet.js` fires the engine stroke by stroke, so a slow engine goes put-put-put and a fast one buzzes. `snd` is firings per turn, body pitch, rasp. The easy bike hums. **Nobody has listened to it yet**: it was checked by numbers only. Tune by ear against recordings of the real ones.

## Words on the tuktuks

Bangla, Hindi, Gujarati, Thai, Swahili, Nigerian English and Amharic. They are short and common, and the letters join correctly. A native reader still has to look at each one. See `open-gaps.md`.
