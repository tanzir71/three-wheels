"""python3 bake_region.py <out folder> [region names]
Real elevation -> squashed play area -> roads found by path search -> cut and fill -> land masks -> trees. Needs numpy, opencv-python, scipy.
The passes, the side tracks, the rim and the forest banks are made here too: see regions.py. world.json: `roads` join named places, `extra` holds passes and side tracks, `gates` the pass ends.
Writes <region>/height.bin (1025x1025 uint16), mask.png (513x513), far.bin (129x129 float32, 12 km of real hills), trees.bin, world.json."""
import sys, os, json, math, heapq, tempfile, urllib.request, numpy as np, cv2
from scipy.ndimage import map_coordinates, gaussian_filter
from regions import R
E = 1280.0; N = 1025; C = 2*E/(N-1); G = 257; GC = 2*E/(G-1)       # half extent, height cells, routing cells
TREES = ['forest_a', 'forest_b', 'shade', 'bamboo', 'areca', 'banana', 'teak', 'hijal', 'acacia', 'euphorbia', 'eucalyptus', 'erica', 'prosopis', 'lobelia', 'coconut', 'fever', 'shrub', 'thorn', 'heath']
def tile(z, x, y, d=os.path.join(tempfile.gettempdir(), 'terrarium')):
    os.makedirs(d, exist_ok=True); f = f'{d}/{z}_{x}_{y}.png'
    if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', timeout=60).read())
    a = cv2.imread(f)[..., ::-1].astype(np.float64); return a[..., 0]*256+a[..., 1]+a[..., 2]/256-32768
def dem(lat, lon, half, n, z):
    """n x n heights over a square of +-half metres, row = south."""
    m = 40075016.686/2**z/256; r = math.radians(lat); cx = (lon+180)/360*2**z*256; cy = (1-math.asinh(math.tan(r))/math.pi)/2*2**z*256; k = half/(m*math.cos(r)); x0, x1, y0, y1 = [int(math.floor(v/256)) for v in (cx-k-2, cx+k+2, cy-k-2, cy+k+2)]
    A = np.vstack([np.hstack([tile(z, x, y) for x in range(x0, x1+1)]) for y in range(y0, y1+1)]); t = np.linspace(-k, k, n); yy, xx = np.meshgrid(cy-y0*256+t, cx-x0*256+t, indexing='ij'); return map_coordinates(A, [yy, xx], order=1, mode='nearest')
def noise(n, wave, oct, rng):
    o = np.zeros((n, n), np.float32); a = 1
    for i in range(oct): k = max(3, int(2*E/wave*2**i)); o += a*cv2.resize(rng.normal(size=(k, k)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); a *= .5
    return o/o.std()
def smooth_path(P, s):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, d[-1], 2.0); q = np.stack([np.interp(t, d, P[:, i]) for i in (0, 1)], 1); k = int(3*s); w = np.exp(-.5*(np.arange(-k, k+1)/s)**2); w /= w.sum(); o = q.copy()
    pad = np.vstack([2*q[0]-q[k:0:-1], q, 2*q[-1]-q[-2:-k-2:-1]]) if len(q) > k+2 else None
    if pad is not None: o = np.stack([np.convolve(pad[:, i], w, 'valid') for i in (0, 1)], 1)
    o[0], o[-1] = P[0], P[-1]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; n = max(8, int(round(d[-1]/2))); t = np.linspace(0, d[-1], n+1); return np.stack([np.interp(t, d, o[:, i]) for i in (0, 1)], 1)
def route(H, a, b, grade, used):
    """Cheapest way over the hills: steepness costs a lot, sharing an existing road costs less."""
    ia, ib = [tuple(int(round((v+E)/GC)) for v in (p[1], p[0])) for p in (a, b)]; D = {ia: 0}; came = {}; Q = [(0, ia)]; mv = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if math.gcd(i, j) == 1]
    while Q:
        f, c = heapq.heappop(Q)
        if c == ib: break
        g0 = D[c]
        for di, dj in mv:
            n = (c[0]+di, c[1]+dj)
            if not (22 <= n[0] < G-22 and 27 <= n[1] < G-27): continue      # stays off the rim, and out of the ends where the passes are
            L = math.hypot(di, dj)*GC; s = abs(H[n]-H[c])/L; g = g0+L*(1+(s/grade)**2*2.2)*(.62 if used[n] else 1)*(1.0 if c not in came or (n[0]-c[0], n[1]-c[1]) == (c[0]-came[c][0], c[1]-came[c][1]) else 1.0+.10*(1-((n[0]-c[0])*(c[0]-came[c][0])+(n[1]-c[1])*(c[1]-came[c][1]))/max(1e-6, L/GC*math.hypot(c[0]-came[c][0], c[1]-came[c][1]))))
            if g < D.get(n, 1e18)-1e-9: D[n] = g; came[n] = c; heapq.heappush(Q, (g+math.hypot(n[0]-ib[0], n[1]-ib[1])*GC, n))
    P = [ib]
    while P[-1] != ia: P.append(came[P[-1]])
    return np.array([[j*GC-E, i*GC-E] for i, j in P[::-1]], float)
S01 = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
XE, XW = 1000.0, -1360.0          # s = x-XE in an east pass, x-XW in a west pass. The shared piece is s 110..250
def join(p, roads):
    """Where a new road runs beside an earlier one for a while, it uses that road. Two tracks four metres apart at two heights look like a mistake."""
    from scipy.spatial import cKDTree
    if not roads: return p
    Q = np.vstack([q for _, _, q in roads]); t = lambda q: (lambda d: d/np.maximum(1e-6, np.hypot(*d.T))[:, None])(np.gradient(q, axis=0)); TQ = np.vstack([t(q) for _, _, q in roads]); d, k = cKDTree(Q).query(p); w = S01(24, 10, d)*S01(.70, .92, np.abs((t(p)*TQ[k]).sum(1)))
    T2 = cKDTree(p)                                                    # a road that turns back on itself keeps its two legs apart: only the nearer one moves
    for i in np.flatnonzero(w > 0):
        j = np.array(T2.query_ball_point(p[i], 34)); j = j[np.abs(j-i) > 22]
        if len(j) and d[j].min() < d[i]+1e-6: w[i] = 0
    w = np.convolve(np.r_[np.full(8, w[0]), w, np.full(8, w[-1])], np.ones(17)/17, 'valid'); u = p-Q[k]; al = (u*TQ[k]).sum(1)[:, None]*TQ[k]; q = Q[k]+al*(d < 24)[:, None]; r = p+(q-p)*np.clip(w*1.15, 0, 1)[:, None]; r[0] = p[0]; r[-1] = p[-1]
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; n = int(round(c[-1]/2)); g = np.linspace(0, c[-1], n+1); return np.stack([np.interp(g, c, r[:, i]) for i in (0, 1)], 1)
def pass_road(side, node, gz):
    """From the last named place outwards. A bend of 30 m, then dead straight and level past the edge of what you can see."""
    s = np.arange(0, 277, 2.0) if side == 'east' else np.arange(360, 83, -2.0); z = gz+(node[1]-gz)*(1-S01(0, 110, s) if side == 'east' else S01(250, 360, s)); x = s+(XE if side == 'east' else XW)
    P = np.vstack([[node], np.stack([x, z], 1)]) if abs(node[0]-x[0]) > 3 else np.stack([x, z], 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(round(d[-1]/2)); t = np.linspace(0, d[-1], n+1); return np.stack([np.interp(t, d, P[:, i]) for i in (0, 1)], 1)
def pass_land(skin, y, s, u):
    """The ground beside the road in a pass. Depends on s only through waves that repeat every 60 m, so both maps get the same numbers and the piece can be driven twice."""
    a = np.abs(u); q = 2*np.pi*s/60; w = .5*np.sin(q*2+np.sign(u)*1.1)+.3*np.sin(q*5+u*.21)+.2*np.sin(q*9-u*.37)
    if skin == 'haze': return y-.34*S01(3.6, 9, a)+.05*w*S01(6, 16, a)
    h = {'rock': 5.2, 'bamboo': 3.6}.get(skin, 4.0); return y-.10*S01(3.4, 5, a)+(h*(1+.16*w))*S01(6-.7*w, 14-1.2*w, a)+.5*w*S01(12, 26, a)
def bake(name, out):
    r = R[name]; rng = np.random.default_rng(abs(hash(name)) % 1000 if False else sum(map(ord, name))); os.makedirs(f'{out}/{name}', exist_ok=True); half = E*r['squash']
    base = dem(r['lat'], r['lon'], half, N, 13); b0 = np.median(base); H = (base-b0)*r['lift']; H = gaussian_filter(H, r['smooth']/C*1.0) if r['smooth'] else H*0; amp, wave, oc = r['noise']; nz = noise(N, wave, oc, rng); H = H+amp*nz
    if 'bed' in r: H = H*0+r['bed']+amp*nz*.3
    for x, z, rad, level in r.get('lift_at', ()): yy, xx = np.mgrid[0:N, 0:N]; w = S01(rad, rad*.42, np.hypot(xx*C-E-x, yy*C-E-z)); H = H+np.maximum(0, level+.35*(H-H.mean())*.2-H)*w      # a valley filled up so that a road can climb out of it
    if r.get('mounds'):
        for n, (x, z) in r['nodes'].items():
            for k in range(5): q = rng.uniform(0, 6.28); d = rng.uniform(20, 120)*(k > 0); yy, xx = np.mgrid[0:N, 0:N]; dd = np.hypot(xx*C-E-x-d*math.cos(q), (yy*C-E-z-d*math.sin(q))*1.25); H = np.maximum(H, -2.2+4.9*np.clip(1.35-dd/rng.uniform(34, 62), 0, 1)**.7)
    g = cv2.resize(H.astype(np.float32), (G, G), interpolation=cv2.INTER_AREA); used = np.zeros((G, G), bool); roads = []; yy, xx = np.mgrid[0:N, 0:N]
    wob = noise(G, 420, 2, rng)*(r.get('curve', 0)/30)
    for a, b in r['links']:
        p = route(g+wob, r['nodes'][a], r['nodes'][b], r['grade'], used); 
        for x, z in p: used[int(round((z+E)/GC)), int(round((x+E)/GC))] = 1
        roads.append([a, b, join(smooth_path(p, r.get('ease', 12)), roads)])
    inroad = len(roads); gates = r.get('gates', {}); ends = []
    for side, (n, gz, skin) in gates.items(): roads.append([n, '>'+side, pass_road(side, r['nodes'][n], gz)]); ends.append(dict(kind=side, skin=skin))
    samp = lambda A, x, z: map_coordinates(A, [(np.asarray(z)+E)/C, (np.asarray(x)+E)/C], order=1, mode='nearest'); soft = gaussian_filter(H, r.get('level', 3)); nodeh = {n: float(samp(soft, [x], [z])[0]) for n, (x, z) in r['nodes'].items()}
    if 'bank' in r: nodeh = {n: r['bank'] for n in nodeh}
    for side, (n, gz, skin) in gates.items():      # level with the place, or with the land out there if that is near
        nodeh['>'+side] = r['bank'] if 'bank' in r else round(float(np.clip(np.median(samp(H, (XE if side == 'east' else XW)+np.arange(110, 251, 10.), np.full(15, float(gz)))), nodeh[n]-9, nodeh[n]+9)), 2)
    from scipy.spatial import cKDTree
    for k, kind in enumerate(r.get('spurs', ())):  # short side tracks: from the middle of one of the longest roads to the best spot 160 to 330 m away
        order = sorted(range(inroad), key=lambda q: -len(roads[q][2])); T0 = cKDTree(np.vstack([q for _, _, q in roads])); best = None
        for q in [o for o in order if not any(e.get('at', [-1])[0] == o for e in ends)][:4]:
            for f in (.5, .38, .62):
                i = int(len(roads[q][2])*f); p0 = roads[q][2][i]
                for a in np.arange(0, 6.28, .26):
                    for L in (170, 230, 290):
                        c = p0+L*np.array([math.cos(a), math.sin(a)])
                        if np.abs(c).max() > 1010 or T0.query(c)[0] < 105: continue
                        h = float(samp(H, [c[0]], [c[1]])[0]); around = float(samp(gaussian_filter(H, 24) if False else H, [c[0]+40, c[0]-40, c[0], c[0]], [c[1], c[1], c[1]+40, c[1]-40]).mean()); up = h-float(samp(H, [p0[0]], [p0[1]])[0])
                        v = (up+(h-around)*2-abs(up)/L*60 if kind == 'hill' else -abs(up)*2-abs(h-around)*3)+rng.uniform(0, 1.5)
                        if best is None or v > best[0]: best = (v, q, i, c)
        if best is None: print('    no room for a side track'); continue
        _, q, i, c = best; p0 = roads[q][2][i]; c = np.round(c/2.5)*2.5
        if 'bed' in r and r.get('mounds'):
            for m in range(4): qq = rng.uniform(0, 6.28); d = rng.uniform(12, 50)*(m > 0); dd = np.hypot(xx*C-E-c[0]-d*math.cos(qq), (yy*C-E-c[1]-d*math.sin(qq))*1.2); H = np.maximum(H, -2.2+4.9*np.clip(1.35-dd/rng.uniform(24, 40), 0, 1)**.7)
        p = route(g+wob, tuple(p0), tuple(c), r['grade']*1.5, used*False); p[0] = p0; p[-1] = c; roads.append([f'~{q}:{i}', f'~{k}', smooth_path(p, 8)]); nodeh[f'~{q}:{i}'] = None; nodeh[f'~{k}'] = r['bank'] if 'bank' in r else float(samp(H, [c[0]], [c[1]])[0]); ends.append(dict(kind=kind, at=[q, i]))
    prof = []
    for a, b, p in roads:
        if a[0] == '~': q, i = map(int, a[1:].split(':')); nodeh[a] = float(prof[q][min(i, len(prof[q])-1)])   # road height: the land, smoothed along the road, tied down at both ends
        h = samp(gaussian_filter(H, r.get('level', 3)), p[:, 0], p[:, 1]) if 'bank' not in r else np.full(len(p), r['bank']); k = 28; h = np.convolve(np.r_[np.full(k, h[0]), h, np.full(k, h[-1])], np.hanning(2*k+3)[1:-1]/np.hanning(2*k+3)[1:-1].sum(), 'valid'); t = np.arange(len(p))*2.0; L = t[-1]; f0 = np.clip(1-t/60, 0, 1); f1 = np.clip(1-(L-t)/60, 0, 1); s = lambda f: f*f*(3-2*f); h = h*(1-s(f0))*(1-s(f1))+nodeh[a]*s(f0)+nodeh[b]*s(f1)*(1-s(f0))
        if b[0] == '>': d = np.arange(len(p))*2.0; e = nodeh[b]; k = S01(105, 40, p[:, 0]-XE if b == '>east' else 360-(p[:, 0]-XW)); h = nodeh[a]*k+e*(1-k)
        if prof:                     # on a shared piece it has the height of the earlier road, and comes back to its own over 110 m
            P0 = np.vstack([q for _, _, q in roads[:len(prof)]]); d0, k0 = cKDTree(P0).query(p); on = d0 < 3.2; on[[0, -1]] = True; dl = np.where(d0 < 3.2, np.concatenate(prof)[k0]-h, 0); F = np.flatnonzero(on); I = np.arange(len(p)); a0 = F[np.searchsorted(F, I, 'right')-1]; a1 = F[np.minimum(np.searchsorted(F, I), len(F)-1)]; w0, w1 = S01(55, 0, I-a0), S01(55, 0, a1-I); h = h+np.where(on, dl, (dl[a0]*w0+dl[a1]*w1)/np.maximum(1, w0+w1))
        prof.append(h)
    if 'bank' not in r:              # nothing steeper than a loaded chhakda can climb: heights over the whole road net are held to one steepest slope, crests come down and dips come up by the same amount
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
        P0 = np.vstack([q for _, _, q in roads]); n0 = len(P0); h0 = np.concatenate(prof); G0 = r.get('steepest', .23); I = []; J_ = []; o = 0
        for q in prof: I.append(np.arange(o, o+len(q)-1)); J_.append(I[-1]+1); o += len(q)
        dd, kk = cKDTree(P0).query(P0, k=8, distance_upper_bound=4.0); ok = np.isfinite(dd) & (kk != np.arange(n0)[:, None]); I.append(np.nonzero(ok)[0]); J_.append(kk[ok]); I = np.concatenate(I); J_ = np.concatenate(J_); W = G0*np.maximum(.02, np.hypot(*(P0[I]-P0[J_]).T))
        env = lambda v: dijkstra(coo_matrix((np.r_[W, v-v.min()+1e-3], (np.r_[I, np.full(n0, n0)], np.r_[J_, np.arange(n0)])), (n0+1, n0+1)).tocsr(), directed=False, indices=n0)[:n0]+v.min()-1e-3
        h1 = (env(h0)-env(-h0))/2; o = 0
        for k, (a, b, p) in enumerate(roads):
            q = h1[o:o+len(p)].copy(); o += len(p)
            if b[0] == '>': kk = S01(105, 40, p[:, 0]-XE if b == '>east' else 360-(p[:, 0]-XW)); nodeh[b] = round(float(q[-60]), 2); q = q*kk+nodeh[b]*(1-kk)
            prof[k] = q; nodeh[a] = float(q[0]); nodeh[b] = nodeh[b] if b[0] == '>' else float(q[-1])
    skip = []                        # where a later road runs on top of an earlier one, only the first is drawn
    for i, (a, b, p) in enumerate(roads):
        if not i: skip.append([]); continue
        from scipy.spatial import cKDTree
        m = cKDTree(np.vstack([q for _, _, q in roads[:i]])).query(p)[0] < 1.6; e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); skip.append([[int(x)+2, int(y)-3] for x, y in zip(e[::2], e[1::2]) if y-x > 8])
    # distance to the nearest road and the height there
    big = np.full((N, N), 1e9, np.float32); rh = np.zeros((N, N), np.float32); idx = np.zeros((N, N), np.int32); seed = np.ones((N, N), np.uint8); lab = np.zeros((N, N), np.float32)
    P = np.vstack([p for _, _, p in roads]); PH = np.concatenate(prof); ii, jj = np.round((P[:, 1]+E)/C).astype(int), np.round((P[:, 0]+E)/C).astype(int); seed[ii, jj] = 0
    from scipy.spatial import cKDTree
    T = cKDTree(P); d, k = T.query(np.stack([xx.ravel()*C-E, yy.ravel()*C-E], 1), workers=2); D = d.reshape(N, N).astype(np.float32); near_h = PH[k].reshape(N, N); d3, k3 = T.query(np.stack([xx.ravel()*C-E, yy.ravel()*C-E], 1), k=6, workers=2); w = 1/(d3+2)**2; rh = ((PH[k3]*w).sum(1)/w.sum(1)).reshape(N, N); far_ = np.clip((D-r['half']-3)/10, 0, 1); rh = rh*(1-far_)+gaussian_filter(rh, 11)*far_
    if r.get('karst'):               # limestone towers, kept back from the road
        c = 230; K = np.zeros((N, N), np.float32)
        for i in range(int(2*E/c)+1):
            for j in range(int(2*E/c)+1):
                x, z = -E+(i+rng.uniform(0, 1))*c, -E+(j+rng.uniform(0, 1))*c
                if T.query([x, z])[0] < 95 or rng.random() < .30: continue
                rr = rng.uniform(40, 80); hh = rng.uniform(45, 115); q = np.arctan2(yy*C-E-z, xx*C-E-x); dd = np.hypot(xx*C-E-x, yy*C-E-z)/rr*(1+.13*np.sin(3*q+i)+.08*np.sin(7*q+j)); K = np.maximum(K, hh*np.clip(1.12-dd**3.2, 0, 1)**.55*(dd < 1.05))
        H = H+K*np.clip((D-45)/40, 0, 1)*(1+.05*nz); r['K'] = K
    hw = r['half']; sh = hw+1.6; fall = 13 if 'bank' not in r else 5.2*(r['bank']-r['bed'])**.6; f = np.clip((D-sh)/fall, 0, 1); f = f*f*(3-2*f)
    if 'bank' not in r: over = np.clip(np.abs(H-rh)/26, 0, 1); f = np.clip((D-sh)/(fall+62*over), 0, 1); f = f*f*(3-2*f)
    H = rh*(1-f)+H*f; X, Z = xx*C-E, yy*C-E; inpass = np.zeros((N, N))
    for side, (n, gz, skin) in gates.items():      # close the sides of the pass; the same numbers in both maps
        s = X-(XE if side == 'east' else XW); zr = gz+(r['nodes'][n][1]-gz)*(1-S01(0, 110, s) if side == 'east' else S01(250, 360, s)); u = Z-zr; k = (S01(45, 105, s) if side == 'east' else 1-S01(255, 330, s))*(1-S01(75, 140, np.abs(u))); kk = S01(105, 40, s if side == 'east' else 360-s); H = H*(1-k)+pass_land(skin, nodeh[n]*kk+nodeh['>'+side]*(1-kk), s, u)*k; inpass = np.maximum(inpass, (1-S01(90, 170, np.abs(u)))*(S01(0, 60, s) if side == 'east' else 1-S01(300, 360, s)))
    edge = S01(1178, 1262, np.maximum(np.abs(X), np.abs(Z)))*(1-inpass); H = H+r.get('rim', 0)*edge*np.clip(1+.28*noise(N, 210, 2, np.random.default_rng(5)), .55, 1.45)   # a reason to turn round
    gy, gx = np.gradient(H, C); slope = np.hypot(gx, gy); wl = r['water']
    # masks: R wet ground, G forest, B crop or special ground
    n1, n2 = noise(N, 260, 2, rng), noise(N, 90, 2, rng); wetm = np.clip(.35+.28*n2-slope*1.5, 0, 1); forest = np.zeros((N, N), np.float32); crop = np.zeros((N, N), np.float32); sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
    if name == 'srimangal': forest = sm(150, 520, X+n1*140-Z*.12)*(1-sm(.8, 1.3, slope)); crop = (1-forest)*sm(-.6, .1, n1+.3)
    elif name == 'haor': forest = sm(-.6, .6, H-1.0)*.8; crop = np.clip(-n1*.5+.2, 0, 1)*(H < .2)
    elif name == 'panghmapha': flat = 1-sm(.10, .26, slope); crop = flat*sm(-.4, .3, -n1); forest = np.clip(1.05-crop*1.3, 0, 1)
    elif name == 'kutch': crop = 1-sm(-260, -640, X+n1*160-Z*.1)*1.0; forest = np.clip(.42-crop, 0, 1)*sm(-.5, .5, n2)
    elif name == 'magadi': forest = np.clip(.30+.30*n1, 0, 1)*(1-sm(.5, .9, slope)); crop = np.clip(.4+.4*n2, 0, 1)
    elif name == 'simien': flat = 1-sm(.16, .36, slope); crop = flat*sm(-.3, .4, n1); forest = np.clip(.35-.45*n1, 0, 1)*(1-sm(.7, 1.1, slope))*(1-crop*.8)
    if r.get('bankup'):              # forest roads run in a shallow cut: 0.5 to 1.5 m, uneven, open where another road or a place comes in
        e = D-hw; up = np.clip(.95+.42*noise(N, 34, 2, np.random.default_rng(9)), .35, 1.55)*r['bankup']; near = np.ones((N, N)); 
        for n, (x, z) in r['nodes'].items(): near *= S01(26, 60, np.hypot(X-x, Z-z))
        H = H+up*sm(.15, .75, forest)*S01(1.0, 3.4, e)*(1-S01(9, 24, e))*near*(1-np.clip(inpass*1.6, 0, 1)); gy, gx = np.gradient(H, C); slope = np.hypot(gx, gy)
    t = np.maximum(0, D-hw-2.0); lim = .55*t+.12*t*t; H = np.where((D < 40) & ('bank' not in r), np.maximum(H, near_h-.35-lim), H); m = D < 22; Vq = np.stack([X[m], Z[m]], 1); cap = np.full(len(Vq), 1e9); dq, kq = T.query(Vq, k=48, workers=2, distance_upper_bound=26)      # no road hangs in the air, and land never lies on a road, also not where two run side by side
    ok = np.isfinite(dq); tt = np.maximum(0, np.where(ok, dq, 0)-hw-2.0); cap = np.where(ok, PH[np.where(ok, kq, 0)]-.02+.55*tt+.12*tt*tt, 1e9).min(1); H[m] = np.minimum(H[m], cap)
    gy, gx = np.gradient(H, C); slope = np.hypot(gx, gy)
    if r.get('rim'): forest = np.maximum(forest, edge*.95); crop = crop*(1-edge)
    # trees
    S = []; road_clear = {'tea': hw+2.6, 'shrub': hw+2.0, 'thorn': hw+2.0, 'heath': hw+1.8}
    def put(kind, cell, dens, lo=None, hi=400, smin=.8, smax=1.2, maxslope=.9, row=None):
        n = int(2*E/cell); i, j = np.mgrid[0:n, 0:n]
        if row: x = -E+(i+.5+rng.uniform(-.12, .12, i.shape))*cell; z = -E+(j+.5+rng.uniform(-.16, .16, i.shape))*cell; wv = 6*np.sin(x*.017+1)+5*np.sin(z*.013); z = z+wv*.0
        else: x = -E+(i+rng.uniform(0, 1, i.shape))*cell; z = -E+(j+rng.uniform(0, 1, i.shape))*cell
        x, z = x.ravel(), z.ravel(); m = (np.abs(x) < E-8) & (np.abs(z) < E-8); x, z = x[m], z[m]; dd = samp(D, x, z); lo_ = lo if lo is not None else road_clear.get(kind, hw+3.6); de = samp(dens.astype(np.float32), x, z); h = samp(H, x, z); m = (dd > lo_) & ((dd < hi) | (samp(edge, x, z) > .15)) & (rng.random(len(x)) < de) & ((samp(slope, x, z) < maxslope) | (samp(edge, x, z) > .2)) & (samp(inpass, x, z) < .5) & ((h > wl+.25) if wl is not None else True); x, z = x[m], z[m]; k = len(x); S.append(np.stack([np.full(k, TREES.index(kind)), x, z, rng.uniform(smin, smax, k), rng.uniform(0, 1, k), rng.uniform(0, 1, k)], 1)); print('   ', kind, k)
    if name == 'srimangal':
        put('forest_a', 7.5, forest*.75, hi=300, smin=.75, smax=1.2); put('forest_b', 8.5, forest*.7, hi=300, smin=.8, smax=1.25); put('bamboo', 13, forest*.4+.02, hi=150); put('banana', 15, forest*.35+.03, hi=70); put('shrub', 4.2, forest*.55, hi=46, smin=.7, smax=1.5); put('areca', 26, (1-forest)*.18, hi=170); put('shade', 17, crop*.72, hi=420, smin=.7, smax=1.05); put('teak', 11, (1-crop)*(1-forest)*.5, hi=260)
    elif name == 'haor': put('hijal', 13, forest*.42, lo=hw+7, smin=.7, smax=1.15); put('coconut', 17, forest*.35, lo=hw+7); put('banana', 12, forest*.35, lo=hw+6); put('bamboo', 19, forest*.4, lo=hw+8); put('shrub', 6, forest*.35, lo=hw+4)
    elif name == 'panghmapha': put('teak', 7.5, forest*.6, hi=260); put('forest_a', 9, forest*.5, hi=300, smin=.7); put('forest_b', 10, forest*.45, hi=420, smin=.8, smax=1.3); put('bamboo', 10, forest*.5, hi=200); put('banana', 14, forest*.3+.04, hi=80); put('shrub', 4.4, forest*.5, hi=46, smin=.7, smax=1.5)
    elif name == 'kutch': put('prosopis', 11, forest*.9+.004, hi=600, smin=.6); put('thorn', 7, forest*.8+.004, hi=300, smin=.5, smax=1.0)
    elif name == 'magadi': put('acacia', 21, forest*.62+.05, hi=700, smin=.75, smax=1.35, maxslope=.5); put('thorn', 7, forest*.55+.05, hi=240, smin=.6, smax=1.5); put('euphorbia', 60, forest*.45+.06, hi=400, maxslope=.6); put('fever', 60, np.clip(wetm-.4, 0, 1), hi=300); put('shrub', 9, forest*.3+.03, hi=90, smin=.5, smax=1.0)
    elif name == 'simien': put('eucalyptus', 6, (sm(.55, .9, forest+.25*(D < 60)*(n2 > .3)))*.55, hi=170, smin=.7, smax=1.1); put('erica', 9, forest*.5, hi=420, smin=.6, smax=1.3); put('lobelia', 17, (1-crop)*.22, hi=200, smin=.7, smax=1.15); put('heath', 4.6, forest*.55+.08, hi=52, smin=.6, smax=1.4)
    S = np.vstack(S); S = S[np.lexsort((np.floor((S[:, 1]+E)/64), np.floor((S[:, 2]+E)/64)))]; q = np.zeros(len(S), np.dtype([('x', '<u2'), ('z', '<u2'), ('t', 'u1'), ('s', 'u1'), ('r', 'u1'), ('c', 'u1')])); q['x'] = (S[:, 1]+E)/(2*E)*65535; q['z'] = (S[:, 2]+E)/(2*E)*65535; q['t'] = S[:, 0]; q['s'] = np.clip(S[:, 3]*100, 0, 255); q['r'] = S[:, 4]*255; q['c'] = S[:, 5]*255; q.tofile(f'{out}/{name}/trees.bin')
    lo, hi = float(H.min()), float(H.max()); np.round((H-lo)/(hi-lo+1e-9)*65535).astype('<u2').tofile(f'{out}/{name}/height.bin'); m = np.dstack([crop, forest, wetm]); cv2.imwrite(f'{out}/{name}/mask.png', (cv2.resize(m.astype(np.float32), (513, 513), interpolation=cv2.INTER_AREA).clip(0, 1)*255).astype(np.uint8))
    F = 129; far = (dem(r['lat'], r['lon'], half*4.6, F, 11)-b0)*max(r['lift'], .42); far.astype('<f4').tofile(f'{out}/{name}/far.bin')
    J = dict(name=name, extent=E, height=[lo, hi], far=dict(half=round(E*4.6, 1), n=F), water=wl, half=hw, squash=r['squash'], trees=TREES, tree_count=len(S), nodes={n: [x, z, round(nodeh[n], 2)] for n, (x, z) in r['nodes'].items()}, gates={side: dict(y=nodeh['>'+side], z=gz, skin=skin) for side, (n, gz, skin) in gates.items()}, roads=[dict(a=a, b=b, length=round(2.0*(len(p)-1)), steepest=round(float(np.abs(np.diff(h)).max()/2), 3), skip=sk, pts=[v for (x, z), y in zip(np.round(p*100).astype(int).tolist(), np.round(h*100).astype(int).tolist()) for v in (x, y, z)]) for (a, b, p), h, sk in zip(roads, prof, skip)]); J['extra'] = [dict(q, **e) for q, e in zip(J['roads'][inroad:], ends)]; J['roads'] = J['roads'][:inroad]; json.dump(J, open(f'{out}/{name}/world.json', 'w'), separators=(',', ':'))
    print(name, 'roads', sum(q['length'] for q in J['roads']), 'm, steepest', max(q['steepest'] for q in J['roads']), 'height', round(lo), round(hi), 'trees', len(S), flush=True)
    im = np.dstack([crop, forest, wetm*.3])*200; sh_ = np.clip(.6+.5*(gx-gy), .2, 1.2)[..., None]; im = np.clip(im*sh_+30, 0, 255).astype(np.uint8)
    for a, b, p in roads: cv2.polylines(im, [np.int32((p+E)/C)], False, (240, 240, 240), 5, cv2.LINE_AA)
    for n, (x, z) in r['nodes'].items(): cv2.circle(im, (int((x+E)/C), int((z+E)/C)), 10, (40, 190, 255), -1); cv2.putText(im, n, (int((x+E)/C)+12, int((z+E)/C)), 0, .8, (255, 255, 255), 2, cv2.LINE_AA)
    return cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    out, *names = sys.argv[1:]; I = [bake(n, out) for n in (names or R)]
    I += [I[0]*0]*(-len(I) % 3); cv2.imwrite(os.path.join(tempfile.gettempdir(), 'worlds.png'), np.vstack([np.hstack(I[i:i+3]) for i in range(0, len(I), 3)]))
