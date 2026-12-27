// Works out what grows near you, away from the game, so that the refill every 5 m never costs a frame.
import { gather } from './gather.js'; import { World } from './world.js';
const places = {}; let sets = {};
onmessage = ({ data: m }) => {
  if (m.op === 'place') { const p = m.data; Object.setPrototypeOf(p.w, World.prototype); places[m.id] = p; sets[m.id] = Object.fromEntries(Object.entries(m.caps).map(([k, cap]) => [k, { P: new Float32Array(cap*4), R: new Float32Array(cap*4), cap, n: 0 }])); return; }
  if (m.op === 'drop') { delete places[m.id]; delete sets[m.id]; return; }
  const p = places[m.id], out = sets[m.id]; if (!p) return; gather(p, m.q, m.x, m.z, m.fx, m.fz, out); const r = {}, T = []; for (const k in out) { const o = out[k], P = o.P.slice(0, o.n*4), R = o.R.slice(0, o.n*4); r[k] = [P, R, o.front]; T.push(P.buffer, R.buffer); } postMessage({ id: m.id, n: m.n, x: m.x, z: m.z, fx: m.fx, fz: m.fz, r }, T);
};
