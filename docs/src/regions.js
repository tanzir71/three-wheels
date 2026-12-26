// How each region looks. Numbers only: change these before touching a shader. Colours are what you see on screen.
const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)/255);
const RAIN = { solar: .86, sun: h('#ffcf98'), sky: [.70, .80, .87], hazeNear: h('#425863'), hazeFar: h('#94a9b5'), haze: .0058, hazeLow: .75, wet: 1, wind: 1.15, warmth: .10, skyTex: 'rain', skyTone: [.85, .985, 1.05], skyGain: .92, sunHeight: 27, exposure: 1 };
const WARM = { solar: .80, sun: h('#ffd8a8'), sky: [.555, .635, .735], hazeNear: h('#7f95a2'), hazeFar: h('#c3cbcc'), haze: .0012, hazeLow: .25, wet: 0, wind: .8, warmth: 1, sunHeight: 25, skyGain: 1 };
export const REGIONS = {
  srimangal: { title: 'Srimangal', native: 'শ্রীমঙ্গল', country: 'Bangladesh', tuktuk: 'cng', ...RAIN, sunAz: 38,
    road: 'gravel', roadTint: h('#7d6c5a'), P: [1, .56, 0, 1], line: null, A: 'litter', tA: h('#54452f'), B: 'grass', tB: h('#4c5a32'), rock: 'mossrock', tC: h('#6d6c5c'), rockAt: .34, tea: 1, crop: 0, farA: h('#4f6a4a'), farB: h('#5d6a58'), leaf: [.80, .84, .74], mud: h('#5d4633'), dust: h('#8a6a4c'),
    cover: [['grass', .62, 0, .95, 28], ['fern', 2.1, 1, .8, 34], ['tea', 1.34, 2, 1, 46]] },
  haor: { title: 'Nikli Haor', native: 'নিকলী হাওর', country: 'Bangladesh', tuktuk: 'easybike', ...WARM, skyTex: 'haor', skyTone: [.84, .94, 1.03], sunAz: 62, sunHeight: 26, haze: .0014, hazeLow: .7, hazeNear: h('#7f9baa'), hazeFar: h('#bccbd0'),
    road: 'asphalt', roadTint: h('#86847f'), P: [.35, 0, 1, .6], line: h('#e9e6da'), A: 'clay', tA: h('#8f7f62'), B: 'grass', tB: h('#6c7440'), rock: 'clay', tC: h('#8d7d63'), rockAt: .9, tea: 0, crop: 0, farA: h('#7f9584'), farB: h('#7f9584'), leaf: [.98, 1, .86], mud: h('#7c6a50'), dust: h('#b8a27e'), deep: h('#24566a'), shore: h('#5f7f78'),
    cover: [['grass', .62, 0, .95, 28], ['hyacinth', 1.7, 4, .8, 60], ['paddy', .9, 5, .7, 40]] },
  panghmapha: { title: 'Pang Mapha', native: 'ปางมะผ้า', country: 'Thailand', tuktuk: 'bangkok', ...RAIN, solar: .85, haze: .0062, hazeLow: 1.5, sunAz: -44, sunHeight: 29, hazeNear: h('#6d838a'), hazeFar: h('#bccacb'), wet: .75, warmth: .35,
    road: 'asphalt', roadTint: h('#6b6a68'), P: [.45, .40, 1, .5], line: h('#d9b23a'), A: 'litter', tA: h('#6b4d33'), B: 'grass', tB: h('#66743c'), rock: 'lime', tC: h('#a6a49b'), rockAt: .20, tea: 0, crop: 1, farA: h('#567058'), farB: h('#8b9186'), leaf: [.92, .94, .78], mud: h('#8a5638'), dust: h('#b07a52'),
    cover: [['grass', .62, 0, .95, 28], ['fern', 2.3, 1, .7, 34], ['paddy', .8, 3, .95, 42]] },
  kutch: { title: 'Rann of Kutch', native: 'કચ્છનું રણ', country: 'India', tuktuk: 'chhakda', ...WARM, skyTex: 'kutch', sunAz: -50, sunHeight: 23, haze: .0011, hazeLow: .5, hazeNear: h('#93a5b2'), hazeFar: h('#d3d5d2'),
    road: 'asphalt', roadTint: h('#64615f'), P: [.35, 0, 1, .8], line: h('#ece8dc'), A: 'dry', tA: h('#b39c74'), B: 'cracked', tB: h('#a8967a'), rock: 'rocky', tC: h('#a08a6c'), rockAt: .5, tea: 0, crop: 2, farA: h('#b3a78e'), farB: h('#93836c'), leaf: [.90, .92, .86], mud: h('#c9bda6'), dust: h('#e3d9c5'), deep: h('#7f9aa3'), shore: h('#cfc7b6'),
    cover: [['drygrass', .75, 6, .8, 34], ['thorn', 9, 6, .3, 40]] },
  magadi: { title: 'Magadi Road', native: 'Barabara ya Magadi', country: 'Kenya', tuktuk: 'mombasa', ...WARM, skyTex: 'kenya', sunAz: 46, sunHeight: 27, haze: .0010, hazeLow: .3, hazeNear: h('#8195a3'), hazeFar: h('#c6cbc8'),
    road: 'laterite', roadTint: h('#87644c'), P: [1, 0, 0, 1.2], line: null, A: 'redmud', tA: h('#89664c'), B: 'dry', tB: h('#988963'), rock: 'rocky', tC: h('#8e6b52'), rockAt: .26, tea: 0, crop: 0, farA: h('#a08a58'), farB: h('#86705a'), leaf: [.86, .90, .84], mud: h('#9b5a38'), dust: h('#c09e80'),
    cover: [['drygrass', .60, 7, .95, 32], ['thorn', 7, 7, .25, 44]] },
  simien: { title: 'Simien', native: 'ስሜን ተራሮች', country: 'Ethiopia', tuktuk: 'bajaj_et', ...WARM, skyTex: 'simien', sunAz: -40, sunHeight: 26, haze: .0013, hazeLow: .3, hazeNear: h('#7a92a6'), hazeFar: h('#bfcad1'), sky: [.68, .77, .90],
    road: 'rocky', roadTint: h('#8a7660'), P: [.8, 0, 0, 1.3], line: null, A: 'dry', tA: h('#85764e'), B: 'grass', tB: h('#747445'), rock: 'basalt', tC: h('#67605a'), rockAt: .20, tea: 0, crop: 3, farA: h('#8c8a55'), farB: h('#6d645c'), leaf: [.84, .90, .82], mud: h('#7a5a42'), dust: h('#b99c7a'),
    cover: [['grass', .66, 0, .85, 28], ['drygrass', .95, 7, .7, 32], ['heath', 3.4, 1, .5, 40]] } };
export const TUKTUKS = {
  cng: { name: 'CNG', native: 'সিএনজি', from: 'Bangladesh', row: 0, top: 65, pull: 2.5, tip: .62, mass: 398, snd: [.5, 92, .35], horn: [410, 512], line: 'Green cage, gas engine, never quiet' },
  easybike: { name: 'Easy bike', native: 'ইজিবাইক', from: 'Bangladesh', row: 1, top: 38, pull: 2.9, tip: .55, mass: 420, snd: [0, 0, 0], horn: [620, 0], line: 'Battery hum, two benches, no hurry' },
  kaalipeeli: { name: 'Kaali-peeli', native: 'काली-पीली', from: 'India', row: 2, top: 65, pull: 2.6, tip: .62, mass: 348, snd: [.5, 98, .40], horn: [392, 494], line: 'Black and yellow, quick off the line' },
  chhakda: { name: 'Chhakda', native: 'છકડો', from: 'Gujarat, India', row: 3, top: 52, pull: 1.9, tip: .70, mass: 540, snd: [.5, 58, .75], horn: [330, 0], line: 'Motorcycle in front, cart behind' },
  bangkok: { name: 'Tuk-tuk', native: 'ตุ๊กตุ๊ก', from: 'Thailand', row: 4, top: 70, pull: 2.9, tip: .66, mass: 614, snd: [1, 128, .60], horn: [440, 554], line: 'Chrome, wide track, loud on purpose' },
  keke: { name: 'Keke', native: 'Keke', from: 'Nigeria', row: 5, top: 65, pull: 2.6, tip: .62, mass: 348, snd: [.5, 96, .45], horn: [415, 523], line: 'Yellow, tough springs, no shaking' },
  mombasa: { name: 'Tuk-tuk', native: 'Tuktuk', from: 'Kenya', row: 6, top: 65, pull: 2.5, tip: .56, mass: 380, snd: [.5, 92, .42], horn: [466, 587], line: 'Roof rack, painted like a matatu' },
  bajaj_et: { name: 'Bajaj', native: 'ባጃጅ', from: 'Ethiopia', row: 7, top: 62, pull: 2.7, tip: .62, mass: 348, snd: [.5, 94, .38], horn: [392, 523], line: 'Blue and white, geared for hills' } };
