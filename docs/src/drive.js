// How a three-wheeler moves. One wheel in front, two behind, driven at the back, tall and light.
// The signature: in a hard turn the inside back wheel lifts at about 30 km/h, the steering goes light, and it comes down again. It does not roll over on flat ground (IIT Delhi simulation, see research).
import { clamp, ss } from './world.js';
export const STEP = 1/120;
export class Drive {
  constructor(world, spec) { this.w = world; this.spec = spec; this.reset(0, 0, 0); }
  reset(x, z, heading) { Object.assign(this, { x, z, heading, v: 0, yaw: 0, steer: 0, roll: 0, rollV: 0, lift: 0, liftV: 0, slip: 0, pitch: 0, bank: 0, nose: 0, bob: 0, bobV: 0, spin: 0, rpm: 900, gear: 1, brake: 0, throttle: 0, onRoad: 1, wetRut: 0, acc: 0, dist: 0, y: this.w.surface(x, z).y }); this.ys = null; }
  place(k, i, u = 0, back = false) { const R = this.w.roads[k]; i = clamp(i, 1, R.n - 2); this.reset(R.x[i] - R.hz[i]*u, R.z[i] + R.hx[i]*u, Math.atan2(R.hx[i], R.hz[i]) + (back ? Math.PI : 0)); }
  /** Back on the nearest road, facing the way you were going. For R, for deep water, for any corner nobody thought of. */
  rescue() { const w = this.w; let m = 1e9, k = 0, i = 0; w.roads.forEach((R, a) => { for (let b = 2; b < R.n - 2; b += 2) { const e = (R.x[b] - this.x)**2 + (R.z[b] - this.z)**2; if (e < m) { m = e; k = a; i = b; } } }); const R = w.roads[k], back = Math.sin(this.heading)*R.hx[i] + Math.cos(this.heading)*R.hz[i] < 0, keep = this.dist; this.place(k, i, 0, back); this.dist = keep; }
  update(dt, inp) { this.acc += Math.min(dt, .25); while (this.acc >= STEP) { this.tick(STEP, inp); this.acc -= STEP; } }
  tick(dt, { gas = 0, brake = 0, turn = 0 }) {
    const S = this.spec, g = 9.81, top = S.top/3.6, w = this.w, fx = Math.sin(this.heading), fz = Math.cos(this.heading), q = w.surface(this.x, this.z), sp = Math.abs(this.v); this.road = q;
    const off = ss(0, 2.4, q.off), grip = (w.wet ? .56 : .74)*(1 - .28*off); this.onRoad = 1 - off; this.throttle += (gas - this.throttle)*Math.min(1, dt*7); this.brake += (brake - this.brake)*Math.min(1, dt*10);
    // steering: quick by hand at low speed, heavier and narrower when fast. Lighter while a wheel is up
    const want = turn*(.62/(1 + (sp/6.2)**1.55) + .028); this.steer += (want - this.steer)*Math.min(1, dt*(turn ? 6.5 : 8.5)); const L = 2.0; let yaw = this.v*Math.tan(this.steer)/L; const maxA = grip*g; if (Math.abs(yaw*this.v) > maxA) { yaw = Math.sign(yaw)*maxA/Math.max(sp, .1); this.slip += (Math.sign(yaw)*.16 - this.slip)*Math.min(1, dt*4); } else this.slip *= Math.exp(-dt*3.5); if (this.lift) yaw *= 1 - .35*ss(0, .2, Math.abs(this.lift)); this.yaw += (yaw - this.yaw)*Math.min(1, dt*9); this.heading += this.yaw*dt;
    // pull falls away with speed; hills matter because these are 9 horsepower
    const slope = (w.surface(this.x + fx*1.4, this.z + fz*1.4).y - w.surface(this.x - fx*1.4, this.z - fz*1.4).y)/2.8; let a = this.throttle*S.pull*(1 - .35*(this.load || 0))*(1 - (sp/top)**2.2) - .010*g*Math.sign(this.v) - .0034*this.v*sp - off*(1.1 + .16*sp)*Math.sign(this.v)*(sp > .05 ? 1 : 0) - slope*g*.62; if (gas > .5 && this.v > -.5 && sp < 2.6) a = Math.max(a, .9*(1 - off*.4)); /* first gear climbs anything, slowly */ if (this.brake > .02) { if (this.v > .15) a -= this.brake*6.4*grip/.74; else if (gas < .05) a = -1.6*this.brake; } if (sp < .12 && this.throttle < .04 && this.brake < .04) { this.v = 0; a = 0; } this.v = clamp(this.v + a*dt, -2.6, top*1.12); this.nose += (clamp(-a*.012, -.05, .05) - this.nose)*Math.min(1, dt*6);
    const x0 = this.x, z0 = this.z; this.x += (Math.sin(this.heading + this.slip)*this.v)*dt; this.z += (Math.cos(this.heading + this.slip)*this.v)*dt; this.dist += sp*dt; const E = w.E - 30;
    // the land ends softly: slower and slower over the last 60 m, then no further
    this.soft = 0; if (!w.inPass(this.x, this.z)) for (const ax of ['x', 'z']) { const o = (Math.abs(this[ax]) - E + 60)/60; if (o > 0 && Math.sign(this[ax])*(ax === 'x' ? Math.sin(this.heading) : Math.cos(this.heading))*this.v > 0) { this.v *= 1 - dt*4*o; this.soft = Math.max(this.soft, o); } this[ax] = clamp(this[ax], -E, E); }
    // water: up to the axles is fine, deeper stops you, and you can always back out
    if (w.water != null) { const deep = w.water - w.surface(this.x, this.z).y; if (deep > .12) { this.v *= 1 - dt*Math.min(6, deep*9); this.splash = Math.min(1, deep*3); if (deep > .38 && deep > w.water - w.surface(x0, z0).y) { this.x = x0; this.z = z0; this.v *= 1 - dt*22; } } else this.splash = 0; }
    // the body leans outwards on soft springs, then the inside wheel comes up
    const lat = this.yaw*this.v/g, rollT = clamp(lat*.17, -.12, .12); this.rollV += ((rollT - this.roll)*95 - this.rollV*11)*dt; this.roll += this.rollV*dt; const over = Math.abs(lat) - (S.tip - .06*(this.load || 0))*(.72 + .28*this.onRoad)*.86; if (over > 0 || this.lift) { const sg = this.lift ? Math.sign(this.lift) : Math.sign(lat); let m = Math.abs(this.lift); this.liftV += (over*13 - 1.2 - m*6 - this.liftV*2.4)*dt; m += this.liftV*dt; if (m > .30) { m = .30; this.liftV = -.4; this.v *= 1 - dt*1.4; } if (m <= 0) { m = 0; if (this.liftV < -.35) this.bobV -= .35; this.liftV = 0; } this.lift = m*sg; }
    // trees and huts push back
    for (const [cx, cz, r] of this.solids?.(this.x, this.z) || []) { const dx = this.x - cx, dz = this.z - cz, d = Math.hypot(dx, dz); if (d < r + .75 && d > .01) { this.x = cx + dx/d*(r + .75); this.z = cz + dz/d*(r + .75); const nx = dx/d, nz = dz/d, sg = Math.sign(this.v) || 1, into = -(Math.sin(this.heading)*nx + Math.cos(this.heading)*nz)*sg; if (into > 0) { this.hit = into*Math.abs(this.v); this.v *= 1 - .45*into*into; this.heading += Math.sign(Math.cos(this.heading)*nx - Math.sin(this.heading)*nz || 1)*sg*into*dt*2.2; } } }   // glances off, never sticks
    const p = (ax, az) => w.surface(this.x + Math.sin(this.heading)*az + Math.cos(this.heading)*ax, this.z + Math.cos(this.heading)*az - Math.sin(this.heading)*ax).y, yf = p(0, 1), yl = p(.55, -1), yr = p(-.55, -1), rough = (.004 + .012*off + (w.J.roads ? .003 : 0))*Math.min(1, sp/7); const y = (yf + (yl + yr)/2)/2; if (!this.ys) this.ys = [y, y]; this.y += (y - this.y)*Math.min(1, dt*26); const pt = -Math.atan2(yf - (yl + yr)/2, 2), bk = Math.atan2(yl - yr, 1.1); this.pitch += (pt - this.pitch)*Math.min(1, dt*12); this.bank += (bk - this.bank)*Math.min(1, dt*12);
    const d = this.dist, bump = rough*(Math.sin(d*2.3) + .7*Math.sin(d*5.1 + 1) + .5*Math.sin(d*9.7)); this.bobV += ((bump - this.bob)*420 - this.bobV*15)*dt; this.bob += this.bobV*dt; this.bob = clamp(this.bob, -.05, .07); this.spin += this.v*dt/.21; const gr = [0, .24, .45, .70, 9]; this.gear = this.v < -.1 ? 0 : 1 + gr.slice(1).findIndex((x) => sp/top < x); const lo = gr[Math.max(0, this.gear - 1)] || 0, hi = Math.min(1, gr[this.gear] || .24); this.rpm += ((1100 + 4100*clamp((sp/top - lo*.55)/(hi - lo*.55), 0, 1) + this.throttle*500) - this.rpm)*Math.min(1, dt*8);
  }
  get pose() { return { x: this.x, y: this.y, z: this.z, heading: this.heading, pitch: this.pitch, bank: this.bank, roll: this.roll, nose: this.nose, steer: this.steer*1.15, spin: this.spin, lift: this.lift, bob: this.bob }; }
}
/** Drives itself along a road: for the title screen, the trailer, other traffic and the pictures.
 *  Pass `lock` = { k, i } to stay on one road where several roads share a stretch. Without it the nearest road is followed. lock.u: metres beside the middle. */
export function pilot(d, dir = 1, speed = .7, lock, corner) {   // corner: sideways pull it accepts, m/s2
  const w = d.w; let k, at;
  if (lock) { const R = w.roads[lock.k]; let b = 1e9; at = lock.i; for (let i = Math.max(0, lock.i - 12); i <= Math.min(R.n - 1, lock.i + 12); i++) { const e = (R.x[i] - d.x)**2 + (R.z[i] - d.z)**2; if (e < b) { b = e; at = i; } } k = lock.k; lock.i = at; }
  else { const q = w.near(d.x, d.z); if (q.k < 0) return { gas: .3, turn: 0 }; k = q.k; at = q.i; }
  const R = w.roads[k], look = Math.round(2 + Math.abs(d.v)*.30), i = clamp(at + dir*look, 0, R.n - 1); let far = 0; for (let n = 0; n < 18; n++) far = Math.max(far, Math.abs(R.cur[clamp(at + dir*n, 0, R.n - 1)]));
  const u = lock?.u || 0; let e = Math.atan2(R.x[i] - R.hz[i]*u - d.x, R.z[i] + R.hx[i]*u - d.z) - d.heading; e = Math.atan2(Math.sin(e), Math.cos(e));
  const vmax = Math.min(d.spec.top/3.6*speed, Math.sqrt((corner || (w.wet ? 3.1 : 4.0))/Math.max(far, .004)), Math.abs(e) > 1.2 ? 2.4 : Math.abs(e) > .6 ? 4.5 : 99);
  return { gas: d.v < vmax ? 1 : 0, brake: d.v > vmax*1.12 ? .6 : 0, turn: clamp(e*3.2, -1, 1), end: dir > 0 ? at > R.n - 6 : at < 5 };
}
/** Wanders the whole region for ever, taking the road it has used least at each junction. Slows for the turn it is about to make, and backs out if it gets stuck. */
export class Tour {
  constructor(d, k = 0, dir = 1) { this.d = d; this.used = d.w.roads.map(() => 0); this.slow = this.back = 0; this.take(k, dir); }
  take(k, dir) { const was = this.dir ?? dir; this.k = k; this.dir = dir; this.next = null; this.used[k]++; const R = this.d.w.roads[k], a = dir > 0 ? 0 : Math.max(0, R.n - 60), b = dir > 0 ? Math.min(R.n, 60) : R.n; this.lock = { k, i: dir > 0 ? 0 : R.n - 1, u: (this.lock?.u || 0)*(dir === was ? 1 : -1) }; let m = 1e9; for (let i = a; i < b; i++) { const e = (R.x[i] - this.d.x)**2 + (R.z[i] - this.d.z)**2; if (e < m) { m = e; this.lock.i = i; } } }
  choose() { const { d, k, dir } = this, w = d.w, R = w.roads[k], node = dir > 0 ? R.b : R.a, out = dir > 0 ? [R.hx[R.n - 3], R.hz[R.n - 3]] : [-R.hx[2], -R.hz[2]], o = w.roads.map((r, j) => ({ j, r })).filter(({ j, r }) => (r.a === node || r.b === node) && j !== k && !r.extra).sort((a, b) => this.used[a.j] - this.used[b.j])[0], j = o ? o.j : k, r = w.roads[j], nd = o ? (r.a === node ? 1 : -1) : -dir, q = nd > 0 ? 6 : r.n - 7; this.next = { k: j, dir: nd, turn: Math.acos(clamp(out[0]*r.hx[q]*nd + out[1]*r.hz[q]*nd, -1, 1)) }; }
  input(speed = .72, dt = 1/60) { const d = this.d, R = d.w.roads[this.k];
    if (this.back > 0) { this.back -= dt; const i = pilot(d, this.dir, speed, this.lock); return { gas: 0, brake: 1, turn: -i.turn }; }
    this.slow = d.v < .6 ? this.slow + dt : 0; if (this.slow > 2) { this.slow = 0; this.back = 1.8; }
    const left = 2*(this.dir > 0 ? R.n - 1 - this.lock.i : this.lock.i); if (left < 60 && !this.next) this.choose(); const inp = pilot(d, this.dir, speed, this.lock);
    if (this.next) { const t = this.next.turn, v = Math.sqrt((t > 1.9 ? 2.4 : t > 1.1 ? 3.6 : t > .5 ? 6 : 20)**2 + 4*Math.max(0, left - 8)); if (d.v > v) { inp.gas = 0; inp.brake = Math.min(1, (d.v - v)*.8); } }
    if (inp.end) this.take(this.next.k, this.next.dir); return inp; }
}
