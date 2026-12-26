// One small engine, fired stroke by stroke. Each firing rings the body at a fixed pitch, so it goes put-put-put when slow and turns into a buzz when fast, as a real single does.
// snd = [firings per turn, body pitch in Hz, rasp]. Zero firings means an electric motor: hum and a rising whine.
class Engine extends AudioWorkletProcessor {
  constructor() { super(); this.p = { rpm: 900, load: 0, v: 0, snd: [.5, 92, .35], on: 1, rain: 0 }; this.port.onmessage = (e) => Object.assign(this.p, e.data); this.ph = 0; this.r = [0, 0, 0, 0]; this.n = 0; this.k = 0; this.rpm = 900; this.load = 0; this.v = 0; this.w = [0, 0, 0]; this.lp = 0; this.hp = 0; this.seed = 1; }
  rnd() { this.seed = (this.seed*16807) % 2147483647; return this.seed/1073741823.5 - 1; }
  process(_, out) { const o = out[0], L = o[0], R = o[1] || L, sr = sampleRate, P = this.p, [fire, body, rasp] = P.snd, T = 6.28318/sr;
    const c1 = Math.exp(-46/sr), c2 = Math.exp(-120/sr), a1 = Math.cos(body*T), b1 = Math.sin(body*T), a2 = Math.cos(body*2.7*T), b2 = Math.sin(body*2.7*T), r = this.r;
    for (let i = 0; i < L.length; i++) { this.rpm += (P.rpm - this.rpm)*2e-4; this.load += (P.load - this.load)*3e-4; this.v += (P.v - this.v)*2e-4; const w = this.rnd(); let s = 0;
      if (fire) { this.ph += this.rpm/60*fire/sr; if (this.ph >= 1) { this.ph -= 1; this.k = (this.k + 1) % 4; const hit = (.55 + .45*this.load)*(1 + .16*this.rnd() + (this.k === 0 ? .12 : 0)); r[0] += hit; r[2] += hit*.55; this.n = hit*rasp; }
        const x = (r[0]*a1 - r[1]*b1)*c1, y = (r[0]*b1 + r[1]*a1)*c1; r[0] = x; r[1] = y; const u = (r[2]*a2 - r[3]*b2)*c2, q = (r[2]*b2 + r[3]*a2)*c2; r[2] = u; r[3] = q; this.n *= .9972; this.lp += (w*this.n - this.lp)*.34; s = Math.tanh((y + q*.8)*.9 + this.lp*1.1)*.75; }
      else { this.ph += (70 + this.v*46)*T; this.k = (this.k || 0) + (180 + this.v*118)*T; s = (Math.sin(this.ph)*.10 + Math.sin(this.k)*.035*Math.min(1, this.v/3))*(.35 + .65*this.load)*Math.min(1, this.v/1.5 + .12); }
      this.w[0] += (w - this.w[0])*.035; const wind = this.w[0]*Math.min(1, (this.v/18)**2)*.9; this.w[1] += (w - this.w[1])*.55; this.hp = w - this.w[1]; const rain = P.rain*(this.hp*.035 + this.w[0]*.10); const m = (s + wind + rain)*P.on*.7; L[i] = m; R[i] = m*.97 + this.w[0]*.01*P.on; } return true; }
}
registerProcessor('tuktuk-engine', Engine);
