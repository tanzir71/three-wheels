// One world out of six maps. Each map leaves by its east edge and is entered by its west edge, through a pass: 250 m of road in thick mist.
// Both maps hold the same piece of road there. In the middle, where you see about 60 m, the game moves you from one map to the other between two frames.
// No graphics in here. The engine asks: how thick is the mist, is it time to load, is it time to swap.
import { Net, PLACES, RIDERS, rng } from '../fares/fares.js';
export const P = { east: 1000, west: -1360, hold: [110, 250], swap: 180, wait: 190, back: 60, ends: [10, 350], preload: 900, forget: 1400, sight: 60 };   // s runs 0..360 along the pass, always eastwards
/** The loop. `out` and `into` are the last and first named place, `skin` is what hides the change. All six are the same code. */
export const LOOP = [
  { from: 'haor', out: 'Bajitpur', to: 'srimangal', into: 'Sreemangal', name: 'Rain wall', skin: 'rain', says: 'The sun stops. The rain does not.' },
  { from: 'srimangal', out: 'Kamalganj', to: 'panghmapha', into: 'SopPong', name: 'Bamboo tunnel', skin: 'bamboo', says: 'Gravel turns into asphalt somewhere in here.' },
  { from: 'panghmapha', out: 'BanYaPaNae', to: 'simien', into: 'Debark', name: 'Cloud pass', skin: 'cloud', says: 'Up through the cloud, out into the sun.' },
  { from: 'simien', out: 'Ambaras', to: 'magadi', into: 'Olorgesailie', name: 'Rock cut', skin: 'rock', says: 'Cold behind, warm in front.' },
  { from: 'magadi', out: 'KonaBaridi', to: 'kutch', into: 'Khavda', name: 'Dust road', skin: 'dust', says: 'Red dust goes in, white dust comes out.' },
  { from: 'kutch', out: 'Dholavira', to: 'haor', into: 'Nikli', name: 'Salt haze', skin: 'haze', says: 'The salt gets wet, and then it is water.' } ];
export const eastOf = (id) => LOOP.find((p) => p.from === id), westOf = (id) => LOOP.find((p) => p.to === id);
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a)/(b - a))); return t*t*(3 - 2*t); };
/** x on a map to s in its east or west pass */
export const sEast = (x) => x - P.east, sWest = (x) => x - P.west, xEast = (s) => s + P.east, xWest = (s) => s + P.west;
/** The piece both maps share, from s = 110 to 250: dead straight, level, going east, and the same every 60 m, so it can be repeated. Bake both maps so that this holds.
 *  Before and after it each map bends the road away by 30 m, so nobody looks straight through. */
export const mist = (s) => ss(P.ends[0], P.hold[0], s)*(1 - ss(P.hold[1], P.ends[1], s));
/** Call once a step. `d` moves: { region, x, z, y, heading, v }. `gate(region, side)` gives { y, z } of the pass road there. `ready(region)`: is that map built. `load(region)`: start. `drop(region)`: forget.
 *  Returns { k, m, was, moved } for eng.passAir(k, m, look of `was`). After a swap the old place's light stays for 60 m of mist and fades, so the swap itself changes nothing you see. `moved` = [dx, dy, dz]: shift the camera, its last matrix, drops and dust by the same amount, or one frame smears. */
export function cross(d, { gate, ready, load, drop }, dt = 1/60) {
  if (d.tint > 0) d.tint = Math.max(0, d.tint - Math.abs(d.v)*dt/60);
  const e = eastOf(d.region), w = westOf(d.region), se = sEast(d.x), sw = sWest(d.x), inE = se > 0 && Math.abs(d.z - gate(d.region, 'east').z) < 60, inW = sw < 360 && Math.abs(d.z - gate(d.region, 'west').z) < 60, far = (g, x) => Math.hypot(d.x - x, d.z - g.z);
  const de = far(gate(d.region, 'east'), xEast(P.swap)), dw = far(gate(d.region, 'west'), xWest(P.swap)); if (de < P.preload && de <= dw) load(e.to); else if (dw < P.preload) load(w.from); if (de > P.forget && dw > P.forget) drop(d.region);
  const go = (s, dir, p, to, x2, g1, g2) => { const past = dir > 0 ? s >= P.swap : s <= P.swap, moving = Math.cos(d.heading - Math.PI/2)*d.v*dir > 0; if (past && moving) { if (ready(to)) { const m = [x2 - d.x, g2.y - g1.y, g2.z - g1.z]; d.x += m[0]; d.y += m[1]; d.z += m[2]; d.tint = 1 - (d.was === to ? d.tint || 0 : 0); d.was = d.region; d.region = to; return { moved: m, to }; } if (dir > 0 ? s >= P.wait : s <= 2*P.swap - P.wait) { const m = [-dir*P.back, 0, 0]; d.x += m[0]; return { moved: m, waiting: 1 }; } } return null; };   // not loaded yet: the same 60 m of mist again. You drive on and notice nothing
  if (inE) { const r = go(se, 1, e, e.to, xWest(se), gate(e.from, 'east'), gate(e.to, 'west')), s = r?.waiting ? se - P.back : se; return { k: mist(s), m: d.tint || 0, was: d.was, pass: e, ...r }; }
  if (inW) { const r = go(sw, -1, w, w.from, xEast(sw), gate(w.to, 'west'), gate(w.from, 'east')), s = r?.waiting ? sw + P.back : sw; return { k: mist(s), m: d.tint || 0, was: d.was, pass: w, ...r }; }
  return { k: 0, m: 0, pass: null };
}
/** All six road nets as one, joined by the passes. Places are called 'region:Place'. */
export class WorldNet {
  constructor(worlds) { this.nets = Object.fromEntries(Object.entries(worlds).map(([id, J]) => [id, new Net(J)])); const J = { nodes: {}, roads: [] }; for (const [id, n] of Object.entries(this.nets)) { for (const k of n.nodes) J.nodes[id + ':' + k] = n.J.nodes[k]; n.J.roads.forEach((r, k) => J.roads.push({ a: id + ':' + r.a, b: id + ':' + r.b, length: r.length, region: id, k })); } for (const p of LOOP) { const a = worlds[p.from].nodes[p.out], b = worlds[p.to].nodes[p.into]; J.roads.push({ a: p.from + ':' + p.out, b: p.to + ':' + p.into, length: Math.max(0, P.east - a[0]) + 360 + Math.max(0, b[0] - xWest(360)), pass: p.name }); } this.net = new Net(J); }
  way(a, b) { return this.net.way(a, b); }
  /** once round the world, eastwards */
  loop() { let m = 0; for (const id of Object.keys(this.nets)) m += this.nets[id].way(westOf(id).into, eastOf(id).out).len; return m + this.net.J.roads.filter((r) => r.pass).reduce((s, r) => s + r.length, 0); }
}
/** A ride into the next country. Turns up as the third offer, one time in five, after ten rides. Paid in the money of where it ends. */
export function farOffer(world, region, at, seed, done = 0) { const r = rng(seed*31 + done*7907 + at.length*13); if (done < 10 || r() > .2) return null; const p = r() < .5 ? eastOf(region) : westOf(region), to = p.from === region ? p.to : p.from, T = world.nets[to].nodes, n = T[Math.floor(r()*T.length)], w = world.way(region + ':' + at, to + ':' + n), kinds = PLACES[to].riders, kind = kinds[Math.floor(r()*kinds.length)], K = RIDERS[kind], M = PLACES[to]; return { id: `far-${region}-${seed}-${done}`, region: to, kind, title: K.title, from: region + ':' + at, to: to + ':' + n, over: p.name, len: Math.round(w.len), legs: w.legs, time: null, pay: Math.round(M.rate*(1 + w.len/1000*1.25)*1.25/M.step)*M.step }; }
