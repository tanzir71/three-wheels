// Work that never runs out. No graphics in here: the game, the test and the title screen all use the same file.
// Same seed, same fares. Everything about a place comes from its world.json, so a new region needs no new code here, only a line in PLACES.
export const rng = (seed) => { let s = (seed >>> 0) || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0)/4294967296; }; };
const pick = (r, a) => a[Math.floor(r()*a.length)], clamp = (x, a, b) => Math.min(b, Math.max(a, x));

/** What people carry changes how you must drive. smooth: how much the ride matters. rush: how much time matters. load: how heavy. says: asked, early, rough, late, tip. */
export const RIDERS = {
  eggs: { smooth: 1, rush: 0, load: .1, title: 'Eggs for the market', says: ['Mind the holes, I have eggs.', 'Slow down, my eggs are in the back.', 'That was six eggs.', 'Whole, every one of them. Here.'] },
  school: { smooth: .3, rush: .8, load: .1, title: 'School run', says: ['The bell is in a few minutes.', 'We can still make it.', 'She is laughing at the bumps. Slow down anyway.', 'On time. Tell her to study.'] },
  bus: { smooth: .1, rush: 1, load: .2, title: 'Catching the bus', says: ['My bus leaves soon. Please.', 'I can hear it from here.', 'I would like to arrive as well.', 'You are a pilot. Keep the change.'] },
  elder: { smooth: .8, rush: 0, load: .1, title: 'An old teacher', says: ['No hurry. I am eighty.', 'I taught half this road to read.', 'I felt that one in my teeth.', 'Good driver. Good manners.'] },
  music: { smooth: .7, rush: .3, load: .25, title: 'A singer and an instrument', says: ['It is older than me. Gently.', 'Do you mind if I practise?', 'Now it is out of tune.', 'Come tonight, you do not pay.'] },
  sacks: { smooth: .1, rush: .1, load: 1, title: 'Six sacks of rice', says: ['It is only six sacks.', 'She pulls slowly today, no?', 'One is leaking. It is fine.', 'Strong machine.'] },
  goat: { smooth: .5, rush: 0, load: .35, title: 'A man and his goat', says: ['He does not like corners.', 'He is looking at your seat cover.', 'He is upset now.', 'He would like to stay.'] },
  nurse: { smooth: .5, rush: .9, load: .1, title: 'Medicine for the clinic', says: ['It has to stay cold. Quickly, please.', 'Good, keep this pace.', 'The bottles are glass.', 'Thank you. Truly.'] },
  visitor: { smooth: .4, rush: 0, load: .2, title: 'Someone seeing it for the first time', says: ['Take the pretty road.', 'What is that tree called?', 'Is it always like this?', 'I will send the photo.'], pretty: 1 },
  wedding: { smooth: .3, rush: .5, load: .4, title: 'Late for a wedding', says: ['Use the horn. It is a wedding.', 'Louder!', 'My hair took two hours.', 'Have you eaten? Come in.'], horn: 1 } };

export const PLACES = {
  srimangal: { money: '৳', rate: 34, step: 5, riders: ['eggs', 'school', 'bus', 'elder', 'music', 'sacks', 'visitor', 'nurse', 'wedding'], names: { Sreemangal: 'Sreemangal', TeaResearch: 'Tea Research', GrandSultan: 'Grand Sultan', Lawachara: 'Lawachara', Kamalganj: 'Kamalganj', Madhabpur: 'Madhabpur Lake', Nurjahan: 'Nurjahan garden', Bhanugach: 'Bhanugach' } },
  haor: { money: '৳', rate: 34, step: 5, riders: ['eggs', 'school', 'elder', 'music', 'sacks', 'goat', 'nurse', 'wedding', 'visitor'], names: {} },
  panghmapha: { money: '฿', rate: 28, step: 5, riders: ['eggs', 'school', 'bus', 'elder', 'sacks', 'visitor', 'nurse', 'music'], names: { SopPong: 'Sop Pong', BanRai: 'Ban Rai', BanJabo: 'Ban Jabo', BanMaeLana: 'Ban Mae Lana', BanYaPaNae: 'Ban Ya Pa Nae', ThamLot: 'Tham Lot' } },
  kutch: { money: '₹', rate: 26, step: 5, riders: ['goat', 'elder', 'music', 'sacks', 'visitor', 'wedding', 'nurse', 'school'], names: { KunariyaJam: 'Kunariya Jam', KalaDungar: 'Kala Dungar' } },
  magadi: { money: 'KSh ', rate: 70, step: 10, riders: ['goat', 'school', 'bus', 'sacks', 'visitor', 'nurse', 'elder', 'eggs'], names: { KonaBaridi: 'Kona Baridi', KampiYaBibi: 'Kampi ya Bibi', Ngong: 'Ngong road end' } },
  simien: { money: 'Br ', rate: 45, step: 5, riders: ['goat', 'school', 'elder', 'sacks', 'visitor', 'nurse', 'eggs', 'music'], names: { BuyitRas: 'Buyit Ras' } } };
export const placeName = (region, node) => PLACES[region].names[node] || node;

/** Roads as a graph. J is world.json. */
export class Net {
  constructor(J) { this.J = J; this.nodes = Object.keys(J.nodes); this.links = Object.fromEntries(this.nodes.map((n) => [n, []])); J.roads.forEach((r, k) => { this.links[r.a].push({ to: r.b, k, dir: 1, len: r.length }); this.links[r.b].push({ to: r.a, k, dir: -1, len: r.length }); }); }
  /** shortest way: { len, legs: [{k, dir, to}] } */
  way(a, b) { const D = { [a]: 0 }, P = {}, todo = new Set(this.nodes); while (todo.size) { let u = null; for (const n of todo) if (D[n] != null && (u == null || D[n] < D[u])) u = n; if (u == null || u === b) break; todo.delete(u); for (const l of this.links[u]) if (D[l.to] == null || D[u] + l.len < D[l.to]) { D[l.to] = D[u] + l.len; P[l.to] = [u, l]; } } if (D[b] == null) return null; const legs = []; for (let n = b; n !== a; n = P[n][0]) legs.unshift({ k: P[n][1].k, dir: P[n][1].dir, to: n }); return { len: D[b], legs }; }
  nearest(x, z) { let m = 1e9, o; for (const n of this.nodes) { const d = Math.hypot(this.J.nodes[n][0] - x, this.J.nodes[n][1] - z); if (d < m) { m = d; o = n; } } return { node: o, d: m }; }
}

/** Offers at a place: three people, different needs, different ways. `state`: { at, found: [], done: number, last: [riders] } */
export function offers(region, net, state, seed) {
  const r = rng(seed*7919 + (state.done || 0)*104729 + net.nodes.indexOf(state.at)*31), P = PLACES[region], far = net.nodes.filter((n) => n !== state.at).map((n) => ({ n, w: net.way(state.at, n) })).filter((o) => o.w && o.w.len > 250).sort((a, b) => a.w.len - b.w.len), out = [], used = new Set(state.last || []);
  const reach = clamp(1 + Math.floor((state.done || 0)/4), 1, 9), pool = far.slice(0, Math.max(3, Math.min(far.length, 2 + reach)));     // first fares are short, later ones cross the map
  for (let i = 0; i < 3 && pool.length; i++) { const fresh = pool.filter((o) => !(state.found || []).includes(o.n)), src = i === 0 && fresh.length ? fresh : pool, t = pick(r, src); pool.splice(pool.indexOf(t), 1); let kinds = P.riders.filter((k) => !used.has(k)); if (!kinds.length) kinds = P.riders; const kind = pick(r, kinds); used.add(kind); const K = RIDERS[kind], km = t.w.len/1000, base = P.rate*(1 + km*1.25)*(1 + .35*K.rush + .25*K.load + .2*K.smooth); const wet = 1.12;
    out.push({ id: `${region}-${seed}-${state.done || 0}-${i}`, region, kind, title: K.title, from: state.at, to: t.n, len: Math.round(t.w.len), legs: t.w.legs, pay: Math.max(P.step, Math.round(base/P.step)*P.step), time: K.rush > .4 ? Math.round(t.w.len/(9.6 - 2.2*(1 - K.rush))*wet + 14) : null, new: fresh.includes(t) }); }
  return out;
}

/** One ride, told what the tuktuk does each step. Returns the line to show, if there is one. */
export class Ride {
  constructor(fare) { this.f = fare; this.K = RIDERS[fare.kind]; this.smooth = 1; this.t = 0; this.said = 0; this.quiet = 6; this.horn = 0; this.line = this.K.says[0]; }
  /** m: { lat: sideways pull in g, bump: metres per second the body jumps, lift: wheel up 0..1, hit: speed of a knock in m/s, horn: bool, left: metres to go } */
  step(dt, m) { this.t += dt; this.quiet -= dt; if (m.horn) this.horn = Math.min(1, this.horn + dt*.25); const S = this.K.smooth; const bad = Math.max(0, Math.abs(m.lat) - .30)*1.1 + Math.max(0, Math.abs(m.bump) - .30)*.9 + (m.lift ? .16 : 0) + (m.hit ? Math.min(5, m.hit)*1.2 : 0); this.smooth = clamp(this.smooth - bad*S*dt*.55 + dt*.0022, 0, 1); if (this.quiet > 0) return null;
    if (bad*S > .22 && this.said < 3) { this.said++; this.quiet = 9; return this.K.says[2]; } if (this.t > 14 && !this.mid) { this.mid = 1; this.quiet = 9; return this.K.says[1]; } return null; }
  get late() { return this.f.time ? Math.max(0, this.t - this.f.time) : 0; }
  /** what you are paid right now if you stop here: shown live, top left */
  get worth() { const S = this.K.smooth, slow = this.f.time ? clamp(this.late/(this.f.time*.6), 0, 1)*this.K.rush : 0; return Math.max(.3, 1 - S*.55*(1 - this.smooth) - slow*.6); }
  finish() { const P = PLACES[this.f.region], st = P.step, kept = Math.round(this.f.pay*this.worth/st)*st, good = this.smooth > .82 && !this.late, tip = good ? Math.max(st, Math.round(this.f.pay*(.12 + (this.K.horn ? .1*this.horn : 0))/st)*st) : 0; return { kept, tip, total: kept + tip, smooth: this.smooth, late: this.late, line: this.K.says[good ? 3 : 2] }; }
}

/** A timed stage: 3 to 6 km of joined roads without using one twice. kind 'daily' changes with the date, for everyone alike. */
export function stage(region, net, seed) { const r = rng(seed*131 + region.length*977); let best = null; for (let n = 0; n < 60; n++) { let at = pick(r, net.nodes), len = 0; const legs = [], used = new Set(); for (let i = 0; i < 6 && len < 3000 + r()*2200; i++) { const L = net.links[at].filter((l) => !used.has(l.k)); if (!L.length) break; const l = pick(r, L); used.add(l.k); legs.push({ k: l.k, dir: l.dir, to: l.to }); len += l.len; at = l.to; } const start = legs.length ? net.J.roads[legs[0].k][legs[0].dir > 0 ? 'a' : 'b'] : null, sc = -Math.abs(len - 3900); if (legs.length > 1 && (!best || sc > best.sc)) best = { sc, region, start, legs, len: Math.round(len), end: at }; } delete best.sc; return best; }
export const dayNumber = (d = new Date()) => Math.floor((d.getTime() - d.getTimezoneOffset()*60000)/86400000);
/** Next bend for the call-out, read off the road itself: 6 is nearly straight, 2 is a hairpin. */
export function nextBend(R, i, dir) { for (let n = 4, run = 0, top = 0, turn = 0, at = 0; n < 90; n++) { const j = i + dir*n; if (j < 2 || j > R.n - 3) return null; const c = R.cur[j]*dir; if (Math.abs(c) > .010) { if (!run) at = n; run++; turn += c*2; if (Math.abs(c) > Math.abs(top)) top = c; } else if (run) { if (Math.abs(turn) > .22) { const rad = 1/Math.abs(top); return { side: top > 0 ? 'R' : 'L', grade: Math.abs(turn) > 2.2 ? 2 : rad < 13 ? 3 : rad < 24 ? 4 : rad < 45 ? 5 : 6, metres: Math.max(0, at*2) }; } run = 0; top = 0; turn = 0; } } return null; }
