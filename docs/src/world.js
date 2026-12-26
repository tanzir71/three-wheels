// The place itself, with no graphics in it: heights, roads, what grows where. The physics and the map use this file too.
export const hash = (a, b = 0, c = 0) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 2147483647 ^ 0x5bd1e995); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0)/4294967296; };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { const t = clamp((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t); };
export { clamp, ss };
const get = async (u, k) => { const r = await fetch(u); if (!r.ok) throw Error('Missing ' + u); return r[k](); };

/** The five files of a place, not yet worked on. */
export async function fetchWorld(dir) {
  const [J, hb, tb, fb, mb] = await Promise.all([get(dir + 'world.json', 'json'), get(dir + 'height.bin', 'arrayBuffer'), get(dir + 'trees.bin', 'arrayBuffer'), get(dir + 'far.bin', 'arrayBuffer'), get(dir + 'mask.png', 'blob')]);
  const bmp = await createImageBitmap(mb, { colorSpaceConversion: 'none' }), cv = new OffscreenCanvas(bmp.width, bmp.height), cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(bmp, 0, 0); return [J, new Uint16Array(hb), tb, new Float32Array(fb), cx.getImageData(0, 0, bmp.width, bmp.height)];
}
export const loadWorld = async (dir) => new World(...await fetchWorld(dir));
export class World {
  /** Built at once, or with `lazy` step by step: `for (const _ of w.build()) ...` gives up control every few milliseconds. */
  constructor(J, h16, trees, far, mask, lazy) { Object.assign(this, { J, far, mask, E: J.extent, N: 1025, cell: 2*J.extent/1024, hw: J.half, water: J.water }); const g = this.build(h16, trees); if (lazy) this.steps = g; else for (const _ of g); }
  *build(h16, trees) {
    const J = this.J, [lo, hi] = J.height, n = h16.length; this.h = new Float32Array(n); for (let i = 0; i < n; i++) { this.h[i] = lo + h16[i]/65535*(hi - lo); if (i % 262144 === 262143) yield; }
    // named roads first, then the passes and side tracks. Fares and stages only know the named ones
    this.gates = J.gates || {}; const gates = this.gates, named = J.roads.length;
    this.roads = [...J.roads, ...(J.extra || [])].map((r, k) => { const m = r.pts.length/3, R = { k, a: r.a, b: r.b, kind: r.kind || null, at: r.at || null, extra: k >= named, pass: r.b === '>east' ? 'east' : r.b === '>west' ? 'west' : null, n: m, x: new Float32Array(m), z: new Float32Array(m), y: new Float32Array(m), hx: new Float32Array(m), hz: new Float32Array(m), cur: new Float32Array(m), w: new Float32Array(m).fill(this.hw), s: new Float32Array(m), turn: 1, other: new Float32Array(m).fill(99), skip: r.skip, length: r.length }; for (let i = 0; i < m; i++) { R.x[i] = r.pts[i*3]/100; R.y[i] = r.pts[i*3 + 1]/100; R.z[i] = r.pts[i*3 + 2]/100; R.s[i] = i*2; } for (let i = 0; i < m; i++) { const a = Math.max(0, i - 2), b = Math.min(m - 1, i + 2), dx = R.x[b] - R.x[a], dz = R.z[b] - R.z[a], l = Math.hypot(dx, dz) || 1; R.hx[i] = dx/l; R.hz[i] = dz/l; } for (let i = 2; i < m - 2; i++) R.cur[i] = (R.hx[i - 2]*R.hz[i + 2] - R.hz[i - 2]*R.hx[i + 2])/8;
      // a pass road is 3 m to each side in the shared piece, and counts its metres eastwards from the map's middle, so that both maps count the same
      if (R.pass) { R.turn = R.pass === 'east' ? 1 : -1; for (let i = 0; i < m; i++) { const s = R.pass === 'east' ? R.x[i] - 1000 : R.x[i] + 1360, k = R.pass === 'east' ? ss(40, 105, s) : 1 - ss(255, 320, s); R.w[i] = this.hw + (3 - this.hw)*k; R.s[i] = R.x[i]; } } else if (R.extra) R.w.fill(Math.min(2.2, this.hw)); return R; }); yield;
    this.grid = new Map(); for (const R of this.roads) for (let i = 0; i < R.n; i++) { const k = Math.floor(R.x[i]/16)*4096 + Math.floor(R.z[i]/16); (this.grid.get(k) || this.grid.set(k, []).get(k)).push(R.k*65536 + i); } yield;
    for (const R of this.roads) { for (let i = 0; i < R.n; i++) R.other[i] = this.near(R.x[i], R.z[i], R.k).d; yield; }
    this.junctions = this.forks();
    const d = new DataView(trees), c = trees.byteLength/8; this.trees = { n: c, x: new Float32Array(c), y: new Float32Array(c), z: new Float32Array(c), t: new Uint8Array(c), s: new Float32Array(c), r: new Float32Array(c), c: new Float32Array(c) }; const T = this.trees; this.cells = new Map(); for (let i = 0; i < c; i++) { T.x[i] = d.getUint16(i*8, true)/65535*2*this.E - this.E; T.z[i] = d.getUint16(i*8 + 2, true)/65535*2*this.E - this.E; T.t[i] = d.getUint8(i*8 + 4); T.s[i] = d.getUint8(i*8 + 5)/100; T.r[i] = d.getUint8(i*8 + 6)/255; T.c[i] = d.getUint8(i*8 + 7)/255; T.y[i] = this.height(T.x[i], T.z[i]); const k = Math.floor((T.z[i] + this.E)/64)*64 + Math.floor((T.x[i] + this.E)/64), q = this.cells.get(k); if (q) q[1] = i + 1; else this.cells.set(k, [i, i + 1]); if (i % 16384 === 16383) yield; }
    // the land is drawn a little lower under the road, so the two never fight
    this.hd = Float32Array.from(this.h); yield; for (const R of this.roads) { for (let i = 0; i < R.n; i += 1) { const gi = Math.round((R.x[i] + this.E)/this.cell), gj = Math.round((R.z[i] + this.E)/this.cell), hw = R.w[i]; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) { const u = gi + a, v = gj + b; if (u < 0 || v < 0 || u > 1024 || v > 1024) continue; const dd = Math.hypot(u*this.cell - this.E - R.x[i], v*this.cell - this.E - R.z[i]), k = v*1025 + u, t = this.h[k] - .42*(1 - ss(hw + .8, hw + 4.2, dd)); if (t < this.hd[k]) this.hd[k] = t; } } yield; }
  }
  /** Every place where you have to choose: named places where two or more roads meet, and the spots where a side track leaves. exits: road, direction, where it goes. */
  forks() { const J = this.J, out = [], L = Object.fromEntries(Object.keys(J.nodes).map((n) => [n, []])); for (const R of this.roads) { if (L[R.a]) L[R.a].push({ k: R.k, dir: 1, i: 0, to: R.b }); if (L[R.b]) L[R.b].push({ k: R.k, dir: -1, i: R.n - 1, to: R.a }); } for (const [n, exits] of Object.entries(L)) out.push({ node: n, x: J.nodes[n][0], z: J.nodes[n][1], exits });
    for (const R of this.roads) if (R.at) { const [k, i] = R.at, Q = this.roads[k]; out.push({ node: null, x: Q.x[i], z: Q.z[i], exits: [{ k, dir: 1, i, to: Q.b }, { k, dir: -1, i, to: Q.a }, { k: R.k, dir: 1, i: 0, to: R.b }] }); } return out; }
  /** in the mouth of a pass, where the end of the map does not hold you back */
  inPass(x, z) { return (x > 900 && Math.abs(z - (this.gates.east?.z ?? 1e9)) < 60) || (x < -900 && Math.abs(z - (this.gates.west?.z ?? 1e9)) < 60); }
  /** metres to the nearest middle of any road, up to about 16 */
  clear(x, z, not = -1) { let best = 1e9; const gx = Math.floor(x/16), gz = Math.floor(z/16); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const L = this.grid.get((gx + a)*4096 + gz + b); if (L) for (const e of L) { if ((e >> 16) === not) continue; const R = this.roads[e >> 16], i = e & 65535, d = (R.x[i] - x)**2 + (R.z[i] - z)**2; if (d < best) best = d; } } return Math.sqrt(best); }
  height(x, z) { const u = clamp((x + this.E)/this.cell, 0, 1023.999), v = clamp((z + this.E)/this.cell, 0, 1023.999), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j*1025 + i, h = this.h; return (h[k]*(1 - a) + h[k + 1]*a)*(1 - b) + (h[k + 1025]*(1 - a) + h[k + 1026]*a)*b; }
  /** crop, forest, wet: 0..1 */
  land(x, z, ch) { const n = this.mask.width - 1, u = clamp((x + this.E)/(2*this.E)*n, 0, n - .001), v = clamp((z + this.E)/(2*this.E)*n, 0, n - .001), i = u | 0, j = v | 0, a = u - i, b = v - j, d = this.mask.data, w = this.mask.width, q = (y, x) => d[(y*w + x)*4 + ch]; return ((q(j, i)*(1 - a) + q(j, i + 1)*a)*(1 - b) + (q(j + 1, i)*(1 - a) + q(j + 1, i + 1)*a)*b)/255; }
  near(x, z, not = -1) { let best = 1e9, bk = -1, bi = 0; const gx = Math.floor(x/16), gz = Math.floor(z/16); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const L = this.grid.get((gx + a)*4096 + gz + b); if (L) for (const e of L) { const k = e >> 16, i = e & 65535; if (k === not) continue; const R = this.roads[k], d = (R.x[i] - x)**2 + (R.z[i] - z)**2; if (d < best) { best = d; bk = k; bi = i; } } }
    if (bk < 0) return { d: 99, k: -1, i: 0, u: 99, s: 0 }; const R = this.roads[bk], dx = x - R.x[bi], dz = z - R.z[bi], al = dx*R.hx[bi] + dz*R.hz[bi], u = dx*-R.hz[bi] + dz*R.hx[bi]; return { d: Math.abs(u), k: bk, i: bi, u, s: bi*2 + al }; }
  /** where the wheels stand: road surface if on it, otherwise land. Also says how far off the road. */
  surface(x, z) { const q = this.near(x, z), hw = q.k >= 0 ? this.roads[q.k].w[q.i] : this.hw; let y = this.height(x, z); if (q.k >= 0 && q.d < hw + 6) { const R = this.roads[q.k], f = clamp(q.s/2, 0, R.n - 1.001), i = f | 0, a = f - i, ry = R.y[i]*(1 - a) + R.y[i + 1]*a - .018*Math.min(q.d, hw)**2*.35; y = ry + (y - ry)*ss(hw + .5, hw + 4, q.d); } return { y, off: q.d - hw, ...q }; }
}
