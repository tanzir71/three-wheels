"""The tuktuks. Three chassis, eight styles. x side, y forward, z up, metres. See kit.py."""
from kit import *

# lettering sheet: 8 rows (one per vehicle) x fixed columns. x0,x1 in 0..1. Drawn by sheet.html
ROW = {'cng': 0, 'easybike': 1, 'kaalipeeli': 2, 'chhakda': 3, 'bangkok': 4, 'keke': 5, 'mombasa': 6, 'bajaj_et': 7}
COL = {'plate': (0, .125), 'slogan': (.125, .5), 'side': (.5, .75), 'badge': (.75, .875), 'art': (.875, 1)}
def uv(v, c): r = ROW[v]/8; x = COL[c]; return (x[0]+.002, r+.003, x[1]-.002, r+.122)

def person(V, hip, hands, feet, shirt='#c8cfd2', trouser='#39434d', skin='#7d6049', hair='#15110f', lean=.12, scale=1.0, cap=None, scarf=None, group='driver'):
    """A seated adult built as smooth limbs around a real joint layout. hands/feet are targets."""
    H = Vector(hip); s = scale; ch = H+Vector((0, lean*.52, .40))*s; nk = H+Vector((0, lean*.78, .565))*s; hd = nk+Vector((0, .035, .145))*s
    # trunk: elliptical rings, shoulders wide, waist in
    R = []
    for f, w, d in ((0, .172, .128), (.12, .176, .132), (.3, .160, .118), (.52, .172, .122), (.72, .196, .122), (.86, .186, .108), (.95, .11, .08), (1.0, .064, .062)):
        c = H.lerp(nk, f)+Vector((0, -.03*math.sin(f*3.1), -.02)); R.append([c+Vector((math.copysign(abs(math.cos(q))**.82, math.cos(q))*w*s, math.sin(q)*d*s, 0)) for q in [2*math.pi*k/20 for k in range(20)]])
    V.add(subd(loft(R, closed=True, cap=True)), shirt, 'cloth', group, 180)
    limb = lambda P, rad, col, sf, seg=12: V.add(tube(P, lambda t: rad[0]+(rad[1]-rad[0])*min(1, t*2) if t < .5 else rad[1]+(rad[2]-rad[1])*(t*2-1), seg, smooth=7), col, sf, group, 180)
    for i, sx in enumerate((-1, 1)):
        sh = ch+Vector((sx*.185*s, 0, .115*s)); hn = Vector(hands[i]); mid = (sh+hn)/2; d = (hn-sh).length; bend = math.sqrt(max(.0, (.29*s)**2-(d/2)**2)) if d < .58*s else .03
        el = mid+Vector((sx*.5, -.12, -.85)).normalized()*bend
        limb([sh+Vector((-sx*.05, 0, .01)), sh, sh.lerp(el, .55)], (.058*s, .066*s, .058*s), shirt, 'cloth')
        limb([sh.lerp(el, .5), el, el.lerp(hn, .94)], (.042*s, .040*s, .026*s), skin, 'skin')
        V.add(subd(rbox(.062*s, .085*s, .05*s, .02, 3, hn+Vector((0, .01, .008)))), skin, 'skin', group, 180)
        hp = H+Vector((sx*.095*s, .02, -.02)); ft = Vector(feet[i]); d = (ft-hp).length; bend = math.sqrt(max(0, (.43*s)**2-(d/2)**2)); kn = (hp+ft)/2+Vector((sx*.16, .55, .80)).normalized()*bend
        limb([hp, hp.lerp(kn, .5), kn, kn.lerp(ft, .5), ft+Vector((0, 0, .06))], (.095*s, .072*s, .056*s), trouser, 'cloth', 14)
        V.add(subd(rbox(.085*s, .235*s, .062*s, .028, 3, ft+Vector((0, .05, .03)))), '#3a2b20', 'vinyl', group, 180)
    V.add(tube([nk-Vector((0, 0, .03)), hd-Vector((0, .01, .06))], .052*s, 12, cap=False), skin, 'skin', group, 180)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1)
    for v in bm.verts:
        x, y, z = v.co; j = 1-.20*max(0, -z)**1.2; v.co = hd+Vector((x*.076*s*j, (y*.098+.012*max(0, -z)*max(0, y))*s, z*.118*s))
    V.add(new('head', bm), skin, 'skin', group, 180)
    for sx in (-1, 1): V.add(rbox(.018*s, .036*s, .058*s, .008, 2, hd+Vector((sx*.077*s, -.006, -.008))), skin, 'skin', group, 180)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=1)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.z < .12-.75*max(0, -c.y)+(.55 if c.y > .45 else 0))(f.calc_center_median())], context='FACES')
    for v in bm.verts: x, y, z = v.co; v.co = hd+Vector((x*.083*s, y*.106*s-.004, z*.126*s+.002))
    V.add(solid(new('hair', bm), .008, 0), cap or hair, 'cloth' if cap else 'hair', group, 180)
    if scarf: V.add(tube([nk+Vector((.075*math.cos(q)*s*1.15, .07*math.sin(q)*s*1.1, .012+.012*math.sin(2*q))) for q in [2*math.pi*k/16 for k in range(16)]], .024*s, 8, closed=True), scarf, 'cloth', group, 180); V.add(warp(rbox(.09, .018, .30, .008, 2, (0, 0, 0), .05), lambda x, y, z: (nk.x+.07+x+.01*math.sin(z*20), nk.y-.115+y-.03*(z+.15), nk.z-.13+z)), scarf, 'cloth', group, 180)
    V.pivot[group] = tuple(H)

def front_end(V, y=1.0, r=.205, guard='#1d6b3c', headlamps=1, nose='#1d6b3c', bar_y=.52, bar_z=.93, bar_w=.31, grips='#15171a', lamp_z=.70, surf='paint', gw=1, spokes=0, rim='#c9ccd0', link=True):
    """Front wheel, trailing link, mudguard, column, handlebar. Everything here turns with the steering."""
    wheel(V, 'wheel_f', 0, y, r, .092 if link else .125, spokes=spokes, rim=rim)
    top = (0, bar_y+.10, bar_z-.03); V.pivot['fork'] = (0, y-.09, 0)
    if link:
        V.add(tube([(0, bar_y+.02, bar_z), (0, y-.20, .43)], .021, 10), '#2b2d30', 'black', 'fork')
        V.add(tube([(.078, y-.20, .44), (.078, y-.16, .26), (.078, y, r)], .017, 8, smooth=4), '#2b2d30', 'black', 'fork')
        V.add(tube([(0, y-.20, .44), (.078, y-.20, .44)], .02, 8), '#2b2d30', 'black', 'fork')
        V.add(tube([(.105, y-.08, .50), (.105, y-.02, .24)], .02, 10), '#9aa0a5', 'steel', 'fork')
    g = [];
    for k in range(17):
        q = math.radians(-22+k*(170/16)); rr = r+.045+.008*math.sin(k/16*math.pi); w = (.062+.012*math.sin(k/16*math.pi))*gw
        c = Vector((0, y+math.cos(q)*rr, r+math.sin(q)*rr)); n = Vector((0, math.cos(q), math.sin(q))); g.append([c+Vector((w*sx, 0, 0))-n*(dp) for sx, dp in ((-1.12, .055), (-1.06, .022), (-.8, .004), (0, 0), (.8, .004), (1.06, .022), (1.12, .055))])
    if guard: V.add(solid(loft(g), .006), guard, surf, 'fork', 50)
    V.add(tube([(-bar_w, bar_y-.05, bar_z+.015), (-bar_w*.55, bar_y+.005, bar_z+.01), (0, bar_y+.02, bar_z), (bar_w*.55, bar_y+.005, bar_z+.01), (bar_w, bar_y-.05, bar_z+.015)], .0125, 10, smooth=5), '#22252a', 'black', 'fork')
    for sx in (-1, 1): V.add(tube([(sx*bar_w*.66, bar_y-.012, bar_z+.013), (sx*(bar_w+.012), bar_y-.052, bar_z+.016)], .0175, 12), grips, 'rubber', 'fork'); V.add(tube([(sx*bar_w*.5, bar_y+.035, bar_z+.008), (sx*bar_w*.98, bar_y+.01, bar_z+.006)], .005, 6), '#b9bec2', 'steel', 'fork')

# --- fronts. Both Bangladeshi ones and the Bajaj RE family were rebuilt from photographs, see handover/06-tuktuks.md.
def curve(keys):
    """Smooth value along z through (z, value) keys."""
    Z = [k[0] for k in keys]; Y = [k[1] for k in keys]; n = len(Z); D = [(Y[min(i+1, n-1)]-Y[max(i-1, 0)])/(Z[min(i+1, n-1)]-Z[max(i-1, 0)]) for i in range(n)]
    def f(z):
        z = min(max(z, Z[0]), Z[-1]); i = max(0, min(n-2, sum(z >= q for q in Z)-1)); h = Z[i+1]-Z[i]; t = (z-Z[i])/h
        return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*D[i]+(3*t*t-2*t**3)*Y[i+1]+(t**3-t*t)*h*D[i+1]
    return f
class Face:
    """A front that is one curved sheet: how far forward and how wide it is at every height, and how square its corners are. Everything on it is placed with `on`."""
    def __init__(s, fwd, wide, back, n): s.f, s.w, s.b, s.n = curve(fwd), curve(wide), back, n; s.z0, s.z1, s.drop = fwd[0][0], fwd[-1][0], 0
    def y(s, x, z): b = s.b(z); return b+(s.f(z)-b)*max(0, 1-min(1, abs(x)/s.w(z))**s.n)**(1/s.n)
    def on(s, x, z, off=0): return Vector((x, s.y(x, z), z))+s.nrm(x, z)*off
    def nrm(s, x, z): e = .004; return Vector((-(s.y(x+e, z)-s.y(x-e, z))/(2*e), 1, -(s.y(x, z+e)-s.y(x, z-e))/(2*e))).normalized()
    def ring(s, z, k=48): b = s.b(z); return [Vector((s.w(z)*math.copysign(abs(math.cos(q))**(2/s.n), math.cos(q)), b+(s.f(z)-b)*abs(math.sin(q))**(2/s.n), z)) for q in [math.pi*i/k for i in range(k+1)]]
    def line(s, z, r, off=0, a=.02): R = s.ring(z, 40); return [p+Vector((0, off, 0)) for p in R]
    def band(s, z0, z1, off=.003, k=40): return solid(outward(loft([[p+Vector((off*p.x/s.w(z), off, 0)) for p in s.ring(z, k)] for z in (z1, z0)])), .003, -1)
    def put(s, ob, x, z, off=0):   # built facing +y at the origin, stood on the sheet
        q = Vector((0, 1, 0)).rotation_difference(s.nrm(x, z)); ob.data.transform(Matrix.Translation(s.on(x, z, off)) @ q.to_matrix().to_4x4()); return ob
    def patch(s, top, bot, x0, x1, off=.012, n=16, m=6, dome=0, t=.010):
        """A plate lying on the sheet between two curves top(u) and bot(u), u from 0 at x0 to 1 at x1."""
        R = []
        for j in range(m+1):
            v = j/m; R.append([s.on(x0+(x1-x0)*i/n, top(i/n)+(bot(i/n)-top(i/n))*v, off+dome*math.sin(math.pi*v)**.5*math.sin(math.pi*(i/n))**.5) for i in range(n+1)])
        return solid(outward(loft(R)), t, -1)
def window(hb, ht, z0, z1, r, k=7):
    """Rounded opening seen from the front, wide hb at the bottom and ht at the top (half widths)."""
    C = [((hb-r), z0+r, -90), ((ht-r), z1-r, 0), (-(ht-r), z1-r, 90), (-(hb-r), z0+r, 180)]; return [(cx+r*math.cos(q), cz+r*math.sin(q)) for cx, cz, a in C for q in [math.radians(a+90*i/k) for i in range(k+1)]]
def droop(F, p): t = max(0, (p.z-F.z1+.10)/.10); return p-Vector((0, 0, F.drop*t*abs(p.x/F.w(p.z))**4))   # the top edge comes down at the corners, under the hood
def shell(V, F, W, col, top=None, split=None, rows=26):
    """The sheet with its window: painted steel, rubber round the glass, curved glass. Above `split` it can have a second colour."""
    def cutout(o): P = [Vector((x, -.5, z)) for x, z in W]; return cut(o, poly(P, 3, (0, 1, 0)))
    Zs = [F.z0+(F.z1-F.z0)*i/rows for i in range(rows+1)]
    if split: Zs = sorted(set([z for z in Zs if abs(z-split) > .01]+[split]))
    for c, part in ([(col, Zs)] if not split else [(col, [z for z in Zs if z <= split]), (top, [z for z in Zs if z >= split])]):
        o = solid(outward(loft([[droop(F, p) for p in F.ring(z, 34)] for z in part])), .012, -1); lo, hi = min(z for x, z in W), max(z for x, z in W); V.add(cutout(o) if part[-1] > lo and part[0] < hi else o, c, 'paint', smooth=50)
    V.add(tube([F.on(x, z, .003) for x, z in dense(W)], .0125, 6, closed=True), '#141517', 'rubber', smooth=60)
    cx, cz = 0, sum(z for x, z in W)/len(W); V.add(loft([[F.on(cx+(x-cx)*q, cz+(z-cz)*q, -.004) for x, z in dense(W)] for q in (1, .86, .70, .52, .34, .17, .02)], closed=True), '#9fb4b4', 'glass', 'glass', 180)
def dense(W, step=.075):
    out = []
    for a, b in zip(W, W[1:]+W[:1]): d = math.dist(a, b); k = max(1, int(d/step)); out += [(a[0]+(b[0]-a[0])*i/k, a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return out
def lens(V, F, x, z, r, kind='lampw', off=.02, ring='#dfe3e6', group='body'):
    """A headlamp as it is: a chrome ring, a bright bowl, a small lamp in the middle. Not a ball."""
    P = lambda prof: F.put(lathe(prof, (0, 0, 0), 'y', 24, cap=False), x, z, off)
    if kind == 'lampw' and r > .04: V.add(P([(-.03, r*1.02), (.006, r*1.14), (.014, r*1.10), (.012, r*.98), (-.006, r*.78), (-.014, r*.50)]), ring, 'chrome', group); V.add(P([(-.014, r*.54), (-.004, r*.40), (.001, r*.2), (.0015, .0001)]), '#e9ecef', kind, group)
    else: V.add(P([(-.02, r*1.02), (.006, r*1.14), (.012, r*1.10), (.010, r*.98)]), ring, 'chrome', group); V.add(P([(.006, r), (.012, r*.9), (.018, r*.55), (.0205, .0001)]), {'lampw': '#e9ecef', 'lampa': '#e07a12'}[kind], kind, group)
def ball(at, r): return lathe([(r*math.sin(q), max(.0001, r*math.cos(q))) for q in [math.pi*(-.5+i/8) for i in range(9)]], at, 'z', 14)
def flower(V, F, x, z, k=1.0, petal='#c5341c', leaf='#2d6db3'):   # hand painted, as on many of them
    for i in range(5):
        q = 2*math.pi*i/5+.3; c = Vector((math.cos(q), math.sin(q))); P = [(x+(c.x*u-c.y*v)*k, z+(c.y*u+c.x*v)*k) for u, v in ((.008, 0), (.030, .022), (.058, .025), (.072, .008), (.070, -.012), (.052, -.025), (.026, -.018))]; V.add(sheetpoly(F, P, .0025+.0004*i), petal, 'worn')
    V.add(sheetpoly(F, [(x+.015*k*math.cos(q), z+.015*k*math.sin(q)) for q in [2*math.pi*i/8 for i in range(8)]], .0052), '#efb92c', 'worn')
    for sx, dz, a in ((1, -.13, .9), (-1, -.16, 2.3)): c = Vector((math.cos(a), math.sin(a))); P = [(x+(.012*sx+c.x*u-c.y*v)*k, z+(dz+c.y*u+c.x*v)*k) for u, v in ((0, 0), (.03, .017), (.075, 0), (.03, -.017))]; V.add(sheetpoly(F, P, .0025), leaf, 'worn')
    V.add(sheetpoly(F, [(x-.004*k, z-.06*k), (x+.004*k, z-.06*k), (x+.006*k, z-.20*k), (x-.002*k, z-.20*k)], .002), leaf, 'worn')
def sheetpoly(F, P, off):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(F.on(x, z, off)) for x, z in P]); f.normal_update()
    if f.normal.y < 0: f.normal_flip()
    return new('mark', bm)

RE = Face([(.285, .570), (.36, .670), (.48, .788), (.62, .885), (.78, .955), (.94, .975), (1.04, .952), (1.25, .855), (1.48, .735), (1.588, .672)], [(.285, .430), (.36, .540), (.48, .602), (.62, .628), (.78, .640), (.94, .645), (1.25, .636), (1.588, .618)], lambda z: .42, 2.8); RE.drop = .055
def re_front(V, body, face, top=None, stripe=None, name='cng'):
    """The Bajaj RE front: an egg-shaped steel shell that is widest and furthest out at the waist, a leaning curved windscreen, and the wheel out in front of it all.
    face: 'guard' black mask with two lamps behind chrome bars (Bangladesh today), 'mask' the same without the bars (Ethiopia, Nigeria), 'twin' two lamps in black housings, 'single' one lamp on the mudguard."""
    F = RE; shell(V, F, window(.548, .520, 1.062, 1.535, .085), body, top, .935 if top else None)
    V.add(tube(F.line(.935, 0, .002), .0065, 6), '#141517' if not top else '#c9ced1', 'rubber' if not top else 'chrome')
    V.add(tube(F.line(.288, 0, -.004), .010, 6), body, 'paint'); V.add(tube([F.on(.02, 1.050, .02), F.on(.10, 1.13, .022), F.on(.33, 1.36, .018)], .006, 6), '#101112', 'black'); V.add(tube([F.on(.10, 1.13, .014), F.on(.33, 1.36, .010)], .009, 6), '#0c0d0e', 'rubber'); V.add(F.put(lathe([(-.01, .022), (.018, .020), (.024, .0001)], (0, 0, 0), 'y', 14), .02, 1.045, .004), '#141517', 'black')
    # side lamps, under the corners of the glass
    for sx in (-1, 1):
        x, z = sx*.475, .992; V.add(F.put((rbox(.165, .022, .062, .016, 3)), x, z, .006), '#17191b', 'black'); V.add(F.put(rbox(.128, .016, .040, .012, 3), x, z, .013), '#e07a12', 'lampa')
        if face == 'guard':
            V.add(tube([F.on(x+a, z+b, .034) for a, b in ((-.083, 0), (0, .031), (.083, 0), (0, -.031))], .0036, 6, closed=True), '#dfe3e6', 'chrome')
            for b in (-.031, .031): V.add(tube([F.on(x-.083, z+b, .030), F.on(x+.083, z+b, .030)], .0032, 6), '#dfe3e6', 'chrome')
    if face in ('guard', 'mask'):
        d = lambda u: .142+.066*math.sin(math.pi*min(1, u*.80+.14)); tp = lambda u: .898-.010*u
        V.add(F.patch(lambda u: .905, lambda u: .560+.05*abs(2*u-1)**3, -.135, .135, .020, 14, 10, .022, .02), '#121315', 'black', smooth=60)
        for i in range(4): V.add(F.put(rbox(.125-.012*i, .008, .009, .003, 2), 0, .700-i*.024, .047), '#2e3236', 'black')
        V.add(F.put((rbox(.060, .010, .060, .010, 3)), 0, .805, .044), '#aeb4b8', 'chrome'); V.add(F.put(rbox(.046, .012, .046, .007, 3), 0, .805, .045), '#1b1d20', 'black')
        for sx in (-1, 1):
            X = lambda u: sx*(.128+(.578-.128)*u); V.add(F.patch(tp, lambda u: tp(u)-d(u), X(0), X(1), .012, 18, 6, .004, .012), '#141517', 'black', smooth=60); lens(V, F, sx*.262, .800, .058, off=.016)
            G = lambda u, v, o=.052: F.on(X(u), tp(u)-d(u)*v, o)
            for j in range(6 if face == 'guard' else 0): V.add(tube([G(0, j/5, .020), *[G(.03+.94*i/9, j/5) for i in range(10)], G(1, j/5, .012)], .0052, 6), '#dfe3e6', 'chrome')
            for u in (.03, .50, .97) if face == 'guard' else (): V.add(tube([G(u, v/5, .052) for v in range(6)], .0052, 6), '#dfe3e6', 'chrome')
            lens(V, F, sx*.150, .545, .020, off=.02)
    if face == 'guard':
        V.add(F.patch(lambda u: .600, lambda u: .575, .34, .53, .002, 8, 1, 0, .002), '#e9eae6', 'worn'); flower(V, F, -.375, .560, 1.0)
        # corner posts with finials, and the bar across the top that carries the mirrors
        for sx in (-1, 1):
            V.add(tube([(sx*.648, .475, 1.02), (sx*.640, .475, 1.675)], .0105, 8), '#dfe3e6', 'chrome'); V.add(ball((sx*.640, .475, 1.692), .021), '#dfe3e6', 'chrome'); V.add(ball((sx*.640, .475, 1.635), .016), '#dfe3e6', 'chrome')
            V.add(tube([(sx*.640, .475, 1.575), (sx*.640, .79, 1.590)], .0085, 8), '#dfe3e6', 'chrome')
            V.add((rbox(.115, .034, .185, .028, 4, (sx*.700, .845, 1.335))), '#131416', 'black'); V.add(rbox(.095, .004, .160, .02, 3, (sx*.700, .826, 1.335)), '#b9c4c8', 'chrome')
        V.add(tube([(-.700, .845, 1.42), (-.700, .838, 1.555), (-.640, .79, 1.590), (.640, .79, 1.590), (.700, .838, 1.555), (.700, .845, 1.42)], .0095, 8, smooth=6), '#dfe3e6', 'chrome')
    else:
        for sx in (-1, 1): V.add(tube([(sx*.640, .50, 1.12), (sx*.740, .60, 1.17), (sx*.760, .62, 1.23)], .007, 6, smooth=4), '#111', 'black'); V.add((rbox(.115, .030, .140, .028, 4, (sx*.765, .62, 1.295))), '#15171a', 'black'); V.add(rbox(.095, .004, .118, .02, 3, (sx*.765, .603, 1.295)), '#b9c4c8', 'chrome')
        if stripe: V.add(F.band(*((.652, .700) if face != 'mask' else (.575, .620))), stripe, 'paint', smooth=60)
        if face == 'twin':
            V.add(F.patch(lambda u: .880, lambda u: .560+.03*abs(2*u-1)**3, -.075, .075, .016, 10, 10, .020, .018), '#141517', 'black', smooth=60); [V.add(F.put(rbox(.078, .008, .008, .003, 2), 0, .690-i*.022, .037), '#2e3236', 'black') for i in range(4)]
            for sx in (-1, 1): V.add(F.patch(lambda u: .888-.012*u, lambda u: .742+.035*u*u, sx*.175, sx*.560, .012, 16, 6, .010, .014), '#16181b', 'black', smooth=60); lens(V, F, sx*.300, .812, .058, off=.024); lens(V, F, sx*.435, .820, .030, 'lampa', .022, '#2a2d30')
        elif face == 'single':
            V.add(F.patch(lambda u: .890, lambda u: .500, -.062, .062, .016, 10, 10, .030, .018), '#131416', 'black', smooth=60); [V.add(F.put(rbox(.066, .008, .008, .003, 2), 0, .640-i*.020, .048), '#2e3236', 'black') for i in range(4)]
    P = lambda x, z: tuple(F.on(x, z, .012)); decal(V, 'plate', uv(name, 'plate'), [P(.125, 1.036), P(-.125, 1.036), P(-.125, .944), P(.125, .944)])
def re_fork(V, body, face, y=1.0, r=.205):
    """Wheel, link, spring, wide mudguard. All of it turns with the steering."""
    front_end(V, y, r, None); CH = '#dfe3e6'; g = []
    for k in range(21):
        q = math.radians(-8+k*(176/20)); u = k/20; rr = r+.050+.010*math.sin(u*math.pi); w = .088+.022*math.sin(min(1, u*1.25)*math.pi)**.7; n = Vector((0, math.cos(q), math.sin(q))); c = Vector((0, y, r))+n*rr; g.append([c+Vector((w*sx, 0, 0))-n*dp for sx, dp in ((-1.05, .085), (-1.04, .045), (-.96, .016), (-.72, .003), (0, -.004), (.72, .003), (.96, .016), (1.04, .045), (1.05, .085))])
    V.add(solid(loft(g), .006), body, 'paint', 'fork', 60); V.add(tube([v+Vector((0, .003, 0)) for v in g[0]], .007, 6), body, 'paint', 'fork')
    V.add(tube([(.108+.021*math.cos(a), y-.075+.05*a/50+.021*math.sin(a), .47-.21*a/50) for a in [i*.62 for i in range(81)]], .0052, 5), '#c4c8cb', 'steel', 'fork'); V.add((rbox(.17, .012, .19, .006, 2, (0, y-.262, .215))), '#111214', 'rubber', 'fork')
    if face == 'guard':
        V.add(tube([(-.128, y-.02, .418), (-.130, y+.16, .405), (-.095, y+.268, .372), (.095, y+.268, .372), (.130, y+.16, .405), (.128, y-.02, .418)], .0085, 8, smooth=5), CH, 'chrome', 'fork')
        for sx in (-1, 1): V.add(tube([(sx*.082, y+.268, .372), (sx*.082, y+.225, .480), (sx*.078, y+.190, .600)], .0085, 8), CH, 'chrome', 'fork'); V.add(ball((sx*.077, y+.186, .620), .019), CH, 'chrome', 'fork')
        V.add(tube([(-.082, y+.225, .480), (-.060, y+.198, .560), (0, y+.186, .592), (.060, y+.198, .560), (.082, y+.225, .480)], .0070, 8, smooth=5), CH, 'chrome', 'fork')
    if face == 'single':
        V.add(tube([(0, y+.02, .545), (0, y+.085, .548), (0, y+.150, .545)], lambda t: .046+.030*t, 20, cap=True), '#1a1c1e', 'black', 'fork'); V.add((rbox(.09, .10, .06, .02, 3, (0, y+.06, .490))), body, 'paint', 'fork'); lamp(V, (0, y+.150, .545), .074, 'lampw', CH, 'y', .024, 1, 'fork')

def re_body(V, body='#1e7a43', hood='#1a1c1c', trim='#17191a', cage=None, stripe=None, hood_ribs=True, window=True, name='cng', bumper='#d9dcde', flaps='#121315', seat='#5b1f1c', rails=True, inner='#23302a', face='guard', top=None):
    """Bajaj RE pattern: 2.64 x 1.30 x 1.71 m, wheelbase 2.0, 4.00-8 tyres. Front axle y=+1.0, rear axle y=-1.0."""
    # --- floor pan and sills
    V.add(bevel(rbox(1.02, 1.46, .05, .02, 2, (0, -.365, .335))), trim, 'black'); V.add(rbox(.80, .22, .05, .02, 2, (0, .44, .335)), trim, 'black')
    for sx in (-1, 1): V.add(bevel(rbox(.06, .92, .11, .02, 3, (sx*.565, -.07, .335))), body, 'paint')
    # --- rear tub: rounded box, tapered below, with wheel arches
    tub = rbox(1.27, .86, .60, .115, 7, (0, -.90, .66), .07)
    tub = warp(tub, lambda x, y, z: (x*(1-.075*max(0, (.60-z)/.24)), y-(.03*max(0, (z-.7)/.25) if y < -1.1 else 0), z))
    arch = [cyl(.262, .34, (sx*.60, -1.0, .225), 'x', 40) for sx in (-1, 1)]
    inside = rbox(1.10, .74, .62, .08, 4, (0, -.80, .80))
    tub = cut(tub, *arch, inside, rbox(1.4, .30, .7, 0, 1, (0, -.41, .78)))
    V.add(bevel(tub, .008, 2, 45), body, 'paint', smooth=38)
    # engine door on the back: raised panel, louvres, handle
    V.add(bevel(rbox(.66, .022, .255, .018, 3, (0, -1.334, .605)), .004), body, 'paint')
    for i in range(6): V.add(rbox(.215, .014, .011, .004, 1, (-.155, -1.347, .545+i*.024)), trim, 'black'); V.add(rbox(.215, .014, .011, .004, 1, (.155, -1.347, .545+i*.024)), trim, 'black')
    V.add(rbox(.05, .02, .018, .006, 2, (0, -1.352, .705)), '#c3c7ca', 'chrome')
    V.add(tube([(-.634, -.50, .955), (-.634, -1.20, .955), (-.52, -1.33, .955), (.52, -1.33, .955), (.634, -1.20, .955), (.634, -.50, .955)], .013, 8, smooth=5), trim, 'black')
    if stripe: V.add(tube([(-.640, -.52, .80), (-.640, -1.19, .80), (-.53, -1.336, .80), (.53, -1.336, .80), (.640, -1.19, .80), (.640, -.52, .80)], .012, 6, smooth=5), stripe, 'paint')
    # inner arches, exhaust, engine block, arms
    for sx in (-1, 1):
        a = lathe([(-.10, .268), (.07, .268)], (sx*.545, -1.0, .225), 'x', 40); V.add(cull(solid(a, .008), lambda x, y, z: z < .26), '#101112', 'black')
        V.add(tube([(sx*.30, -.62, .30), (sx*.44, -1.0, .215)], .024, 8), '#1b1c1e', 'black'); V.add(tube([(sx*.43, -1.05, .24), (sx*.40, -1.05, .52)], .026, 10), '#33363a', 'steel')
        V.add(bevel(rbox(.165, .014, .20, .008, 2, (sx*.505, -1.262, .245))), flaps, 'rubber')
    V.add(bevel(rbox(.40, .36, .24, .04, 3, (0, -1.02, .34))), '#2b2d2f', 'steel'); V.add(tube([(.16, -1.0, .27), (.25, -1.22, .245), (.25, -1.37, .245)], .028, 12, smooth=4), '#4d4742', 'steel'); V.add(cyl(.045, .30, (.25, -1.20, .245), 'y', 18), '#57504a', 'steel')
    # bumper
    V.add(tube([(-.60, -1.18, .43), (-.60, -1.395, .43), (.60, -1.395, .43), (.60, -1.18, .43)], .0165, 12, smooth=6), bumper, 'chrome')
    if rails: V.add(tube([(-.33, -1.395, .43), (-.33, -1.40, .335), (.33, -1.40, .335), (.33, -1.395, .43)], .0135, 10, smooth=6), bumper, 'chrome')
    # lamps
    for sx in (-1, 1):
        V.add(bevel(rbox(.085, .03, .205, .018, 3, (sx*.505, -1.333, .60))), '#202225', 'black')
        lamp(V, (sx*.505, -1.342, .655), .030, 'lampr'); lamp(V, (sx*.505, -1.342, .595), .026, 'lampa'); lamp(V, (sx*.505, -1.342, .54), .021, 'lampw')
    # --- seat and bulkhead
    V.add(subd(rbox(1.06, .44, .14, .05, 2, (0, -.72, .60)), 1), seat, 'vinyl', smooth=60); V.add(warp(subd(rbox(1.06, .11, .42, .045, 2, (0, -.985, .84), .14), 1), lambda x, y, z: (x, y-.10*(z-.64), z)), seat, 'vinyl', smooth=60)
    V.add(bevel(rbox(1.08, .05, .22, .01, 2, (0, -.50, .44))), inner, 'paint')
    V.add(subd(rbox(.44, .34, .11, .045, 2, (0, .10, .635)), 1), seat, 'vinyl', smooth=60); V.add(bevel(rbox(.40, .34, .24, .03, 3, (0, .10, .46))), inner, 'paint')
    V.add(tube([(-.555, -.16, .36), (-.555, -.16, .98), (.555, -.16, .98), (.555, -.16, .36)], .014, 8, smooth=5), inner if not cage else cage, 'worn')
    # --- the front
    re_front(V, body, face, top, stripe, name)
    V.add(bevel(rbox(.92, .27, .06, .025, 3, (0, .715, .950))), '#1b1d20', 'black'); V.add(bevel(rbox(.19, .06, .10, .025, 3, (0, .60, 1.005))), '#121315', 'black'); V.add(tube([(0, .56, .93), (0, .72, .55)], .045, 12), '#17191b', 'black')
    # --- canvas hood
    prof = spline([(.742, 1.592), (.56, 1.640), (.24, 1.680), (-.10, 1.694), (-.60, 1.690), (-1.00, 1.640), (-1.19, 1.50), (-1.275, 1.22), (-1.305, .95)], 40); S = []
    for i, p in enumerate(prof):
        t = i/39; w = .632; back = max(0, (t-.66)/.34); ring = []
        nrm = Vector((0, -math.sin(back*1.35), math.cos(back*1.35))); drop = .13*(1-back)
        for k in range(15):
            u = -1+2*k/14; e = abs(u)**5; rib = .010*math.sin(t*math.pi*6)**2*(1-abs(u)**6) if hood_ribs else 0
            ring.append(Vector((math.copysign(min(1, abs(u)*1.03)**.92, u)*w, p[0], p[1]))-nrm*(e*(.055+drop*.45)+rib)+Vector((0, .06*e*back-.225*abs(u)**2.4*max(0, 1-t*7), 0)))
        S.append(ring)
    h = loft(S)
    if window:
        from mathutils.bvhtree import BVHTree
        T = BVHTree.FromPolygons([v.co.copy() for v in h.data.vertices], [list(p.vertices) for p in h.data.polygons]); W2 = .44 if name in ('cng', 'bajaj_et') else .33
        g = [[(lambda q: q[0]+Vector((0, .010, 0)) if q[0] else Vector((x, -1.25, z)))(T.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))) for x in [-W2+2*W2*i/12 for i in range(13)]] for z in [1.11+.25*j/5 for j in range(6)]]
        V.add(loft(g), '#8b9c9c', 'glass', 'glass', 180)
    h = solid(h, .012)
    if window:
        for wx in ((-.225, .225) if name in ('cng', 'bajaj_et') else (0,)): h = cut(h, rbox(.33 if wx else .60, .40, .215, .05, 5, (wx, -1.25, 1.235)))
    V.add(h, hood, 'canvas', smooth=55); V.add(tube([p-Vector((0, .002, .006)) for p in S[0]], .010, 6), hood, 'canvas')
    for sx in (-1, 1):  # rear quarter curtains
        q = [(sx*.618, -.44, 1.575), (sx*.618, -.98, 1.555), (sx*.622, -1.17, 1.40), (sx*.626, -1.245, .95), (sx*.632, -.50, .95)]
        V.add(bevel(poly(q, -sx*.012), .004), hood, 'canvas'); V.add(tube(q[-1:]+q[:1], .010, 6), hood, 'canvas')
        V.add(tube([(sx*.616, .36, 1.545), (sx*.618, .0, 1.568), (sx*.614, -.44, 1.572)], .015, 8, smooth=5), hood, 'canvas')
        V.add(tube([(sx*.600, -.16, .37), (sx*.606, -.16, 1.55)], .017, 10), trim if not cage else cage, 'worn')
        V.add(tube([(sx*.61, -.47, .95), (sx*.612, -.45, 1.57)], .015, 8), trim, 'black')
    for y, z in ((-.12, 1.703), (-.62, 1.706)): V.add(tube([(-.57, y, z-.075), (-.40, y, z-.012), (0, y, z), (.40, y, z-.012), (.57, y, z-.075)], .011, 6, smooth=4), hood, 'canvas')
    # --- cage doors (Bangladesh)
    if cage:
        for sx in (-1, 1):
            x = sx*.630
            for ya, yb in ((-.445, -.175), (-.145, .405)):
                zt = 1.53; V.add(tube([(x, ya, .42), (x, ya, zt), (x, yb, zt), (x, yb, .42)], .0115, 8, closed=True), cage, 'worn')
                n = 5 if yb-ya < .3 else 9
                for i in range(1, n): V.add(tube([(x, ya+(yb-ya)*i/n, .98), (x, ya+(yb-ya)*i/n, zt)], .0048, 6), cage, 'worn')
                for z in (.98, 1.15, 1.32): V.add(tube([(x, ya, z), (x, yb, z)], .0062, 6), cage, 'worn')
                V.add(poly([(x, ya, .43), (x, yb, .43), (x, yb, .97), (x, ya, .97)], .004), body, 'paint')
        for i in range(-5, 6): V.add(tube([(i*.1, -.16, .98), (i*.1, -.16, 1.60)], .0045, 6), cage, 'worn')
        for z in (1.18, 1.40): V.add(tube([(-.6, -.16, z), (.6, -.16, z)], .0065, 6), cage, 'worn')
    re_fork(V, body, face); wheel(V, 'wheel_l', -.555, -1.0, .205, .092, side=-1); wheel(V, 'wheel_r', .555, -1.0, .205, .092, side=1)
    # --- lettering
    decal(V, 'plate', uv(name, 'plate'), [(-.15, -1.352, .515), (.15, -1.352, .515), (.15, -1.352, .425), (-.15, -1.352, .425)])
    y0 = -1.349; decal(V, 'slogan', uv(name, 'slogan'), [(-.44, y0, .925), (.44, y0, .925), (.44, y0+.002, .790), (-.44, y0+.002, .790)], nx=6, bulge=lambda s, t: (0, .004*(abs(2*s-1)**4)*4, 0))
    zc = 1.075; decal(V, 'badge', uv(name, 'badge'), [(-.13, -1.318, 1.12), (.13, -1.318, 1.12), (.13, -1.332, .99), (-.13, -1.332, .99)])
    for sx in (-1, 1):
        e = [(sx*.643, -.55 if sx < 0 else -1.13, .90), (sx*.643, -1.13 if sx < 0 else -.55, .90), (sx*.643, -1.13 if sx < 0 else -.55, .76), (sx*.643, -.55 if sx < 0 else -1.13, .76)]
        decal(V, 'side', uv(name, 'side'), e)

def d_re(V, shirt, skin, cap=None, scarf=None, trouser='#39434d'):
    person(V, (0, .06, .735), [(-.27, .475, .945), (.27, .475, .945)], [(-.17, .46, .37), (.17, .46, .37)], shirt, trouser, skin, lean=.10, scale=.98, cap=cap, scarf=scarf)

def cng(V):        re_body(V, '#1c7a45', '#17231d', '#141617', cage='#1c7a45', name='cng', seat='#40221d', inner='#1b5a36', hood_ribs=True); d_re(V, '#8fa7b8', '#7d6049', scarf='#a8322b')
def kaalipeeli(V): re_body(V, '#15171a', '#e3a51b', '#101112', name='kaalipeeli', face='single', top='#e3a51b', stripe='#e3a51b', seat='#6b1a17', inner='#1d1f22'); d_re(V, '#b99a63', '#654c3f', trouser='#b08f58')
def keke(V):       re_body(V, '#e9b412', '#17181a', '#17181a', name='keke', face='mask', stripe='#1c7a45', seat='#1f2226', inner='#b98d10'); d_re(V, '#e8e6df', '#4a3428', cap='#2f5f8f')
def mombasa(V):    re_body(V, '#1f5fa8', '#17181a', '#101316', name='mombasa', face='twin', stripe='#e9c21c', seat='#1c1e22', inner='#17406f'); d_re(V, '#c9402f', '#4e382b', cap='#e9e5da'); roof_rack(V)
def bajaj_et(V):   re_body(V, '#2a6fc2', '#e8e7e1', '#15181b', name='bajaj_et', face='mask', stripe='#e8e7e1', seat='#22262b', inner='#1d4f8c'); d_re(V, '#5d6b52', '#6a4a37', scarf='#efece2')
def roof_rack(V):
    for sx in (-1, 1): V.add(tube([(sx*.46, .20, 1.73), (sx*.46, -.95, 1.73)], .012, 8), '#22252a', 'black')
    for y in (.18, -.18, -.55, -.93): V.add(tube([(-.46, y, 1.73), (.46, y, 1.73)], .010, 8), '#22252a', 'black')
    V.add(warp(subd(rbox(.60, .42, .20, .07, 4, (0, -.35, 1.835), .1), 1), lambda x, y, z: (x+.01*math.sin(y*22), y, z+.012*math.sin(x*17+y*9))), '#b8a27a', 'cloth')
    V.add(tube([(-.33, -.35, 1.74), (-.20, -.35, 1.945), (.20, -.35, 1.945), (.33, -.35, 1.74)], .008, 6, smooth=5), '#1f5fa8', 'cloth')

def bangkok(V):
    """Thai pattern: 3.3 x 1.46 x 1.88 m, 12 inch wheels, open chrome frame, high bench, curved roof with a lit sign."""
    B, Y, CH = '#1c4fa3', '#e8b51e', '#dfe3e6'; ya, yf, r = -1.02, 1.20, .262
    V.add(bevel(rbox(1.06, 1.70, .06, .02, 2, (0, -.355, .42))), '#17191b', 'black'); V.add(rbox(.88, .46, .06, .02, 2, (0, .68, .42)), '#17191b', 'black')
    tub = rbox(1.40, .98, .46, .10, 6, (0, -1.0, .68), .08); tub = cut(tub, *[cyl(.33, .36, (sx*.62, ya, .27), 'x', 44) for sx in (-1, 1)], rbox(1.18, .84, .5, .08, 4, (0, -.87, .84)), rbox(1.6, .3, .6, 0, 1, (0, -.44, .78)))
    V.add(bevel(tub, .008, 2, 45), B, 'paint', smooth=38)
    for sx in (-1, 1): V.add(bevel(rbox(.08, 1.15, .13, .03, 3, (sx*.60, .02, .44))), B, 'paint'); V.add(tube([(sx*.655, -.55, .455), (sx*.655, .60, .445), (sx*.590, .84, .420), (sx*.44, .955, .395), (sx*.30, .975, .390)], .021, 10, smooth=5), CH, 'chrome')
    # front: a tall flat-faced cab, narrower than the back, with a leaning windscreen in a thick painted frame
    F = Face([(.345, .925), (.45, .970), (.65, .990), (.88, .992), (1.02, .975), (1.20, .895), (1.42, .782), (1.685, .640)], [(.345, .455), (.45, .482), (.65, .492), (.95, .500), (1.20, .497), (1.685, .478)], None, 5.0); F.b = lambda z: min(.62, F.f(z)-.17)
    shell(V, F, window(.405, .388, 1.085, 1.590, .085), B); P5 = '#e6b422'; pin = lambda P, r_=.0042, c=False: V.add(tube([F.on(x, z, .0015) for x, z in P], r_, 5, closed=c), P5, 'paint')
    pin(dense(window(.436, .418, 1.052, 1.622, .105)), c=True); pin([(-.488+.976*i/24, 1.012) for i in range(25)]); pin([(-.462+.924*i/24, .392) for i in range(25)]); V.add(tube(F.line(.350, 0, -.004), .011, 6), B, 'paint')
    for sx in (-1, 1): pin([(sx*.462, .392+.62*i/12) for i in range(13)]); V.add(tube([F.ring(z)[0 if sx > 0 else -1] for z in [.36+1.30*i/18 for i in range(19)]], .010, 6), B, 'paint')
    # nose: a raised ridge that carries the middle lamp, two bullet lamps out on the sides
    hw = lambda v: .150-.075*math.sin(math.pi*min(1, v*1.15))+.05*max(0, v-.6); R = [[F.on(u*hw(j/10), .995-.33*j/10, .004+.040*(1-abs(u)**2.2)) for u in [-1+2*i/12 for i in range(13)]] for j in range(11)]; V.add(outward(loft(R)), B, 'paint', smooth=70)
    for sx in (-1, 1): pin([(sx*(hw(j/14)+.004), .995-.33*j/14) for j in range(15)], .0050)
    def bullet(x, y0, z, r_, L): V.add(lathe([(-L, r_*.10), (-L*.93, r_*.50), (-L*.70, r_*.80), (-L*.35, r_*.97), (0, r_)], (x, y0, z), 'y', 26), CH, 'chrome'); lamp(V, (x, y0, z), r_, 'lampw', CH, 'y', .030, 1)
    bullet(0, 1.150, .820, .088, .16)
    for sx in (-1, 1): bullet(sx*.565, 1.055, .835, .072, .20); V.add(tube([(sx*.49, .90, .80), (sx*.55, .94, .81)], .016, 8), CH, 'chrome'); lens(V, F, sx*.395, .655, .032, 'lampa', .010, CH)
    V.add(F.put(rbox(.135, .020, .034, .010, 3), 0, .690, .030), CH, 'chrome'); [V.add(F.put(rbox(.110, .008, .006, .002, 1), 0, .698-i*.013, .042), '#1a1c1e', 'black') for i in range(2)]
    # number plate under the glass
    V.add(F.put(rbox(.345, .012, .138, .012, 3), 0, 1.062, .034), '#f2f0ea', 'plate'); Q = lambda x, z: tuple(F.on(0, 1.062, .044)+Vector((x, 0, 0))+(F.nrm(0, 1.062).cross(Vector((1, 0, 0))))*-z)
    q_ = [Q(.166, .064), Q(-.166, .064), Q(-.166, -.064), Q(.166, -.064)]; q_ = q_ if q_[0][2] > q_[3][2] else [Q(.166, -.064), Q(-.166, -.064), Q(-.166, .064), Q(.166, .064)]; decal(V, 'plate', uv('bangkok', 'plate'), q_)
    V.add(tube([F.on(.0, 1.605, .016), F.on(.05, 1.47, .020), F.on(.20, 1.17, .016)], .006, 6), '#101112', 'black'); V.add(tube([F.on(.05, 1.47, .012), F.on(.20, 1.17, .010)], .008, 6), '#0c0d0e', 'rubber'); V.add(rbox(.78, .24, .05, .02, 3, (0, .80, 1.015)), '#1b1d20', 'black')
    # wide car-like fender over the front wheel, fixed to the cab
    g = []
    for k_ in range(19):
        u = k_/18; q = math.radians(8+148*u); rr = r+.062+.050*max(0, 1-u*3.2)**1.5; w = .150+.045*math.sin(math.pi*u)**.6; n = Vector((0, math.cos(q), math.sin(q))); c = Vector((0, yf, r))+n*rr; g.append([c+Vector((w*x_, 0, 0))-n*dp for x_, dp in ((-1.10, .095), (-1.07, .055), (-.95, .020), (-.60, .003), (0, -.004), (.60, .003), (.95, .020), (1.07, .055), (1.10, .095))])
    V.add(solid(loft(g), .007), B, 'paint', smooth=60)
    for e in (0, -1): V.add(tube([p[e] for p in g], .0055, 5), P5, 'paint')
    V.add(tube([p+Vector((0, .003, -.002)) for p in g[0]], .0065, 5), P5, 'paint'); [V.add(tube([p[4]+(p[5]-p[4])*sx*.55*(1-i/18)+Vector((0, .0, .004)) if False else p[4 + sx]*(.45*(1-i/18))+p[4]*(1-.45*(1-i/18))+(p[4]-Vector((0, yf, r))).normalized()*.004 for i, p in enumerate(g[1:15])], .004, 5), P5, 'paint') for sx in (-1, 1)]
    # frame posts and hand rails
    for sx in (-1, 1):
        V.add(tube([(sx*.63, -.42, .5), (sx*.63, -.42, 1.64)], .019, 12), CH, 'chrome'); V.add(tube([(sx*.65, -1.38, .88), (sx*.63, -1.34, 1.64)], .019, 12), CH, 'chrome')
        V.add(tube([(sx*.665, -.46, .90), (sx*.675, -.52, 1.04), (sx*.675, -1.30, 1.04), (sx*.665, -1.38, .90)], .016, 12, smooth=6), CH, 'chrome')
        V.add(tube([(sx*.63, -.42, 1.12), (sx*.63, .10, 1.12)], .012, 8), CH, 'chrome')
    V.add(tube([(-.66, -1.40, 1.04), (-.60, -1.475, 1.04), (.60, -1.475, 1.04), (.66, -1.40, 1.04)], .017, 12, smooth=6), CH, 'chrome')
    for i in range(-4, 5): V.add(tube([(i*.13, -1.475, .905), (i*.13, -1.475, 1.04)], .008, 8), CH, 'chrome')
    # roof: thin crowned shell with rolled edge
    S = []
    for i in range(25):
        t = i/24; y = .80-2.34*t; z = 1.80-.10*(2*t-1)**4-.02*(2*t-1)**2-.015*(1-t)**2; w = .72-.06*abs(2*t-1)**3-.07*(1-t)**4; S.append([Vector((w*math.copysign(abs(u)**.95, u), y, z-.075*abs(u)**3.2)) for u in [-1+2*k/16 for k in range(17)]])
    V.add(solid(loft(S), .03), Y, 'vinyl', smooth=50); V.add(solid(warp(loft(S), lambda x, y, z: (x*.985, y*.99, z-.032)), .004), '#7f1f1b', 'vinyl', smooth=50)
    ed = [S[0][k] for k in range(17)]+[s[16] for s in S[1:]]+[S[-1][k] for k in range(15, -1, -1)]+[s[0] for s in S[-2:0:-1]]; V.add(tube(ed, .016, 8, closed=True), CH, 'chrome')
    # roof sign, lit
    V.add(bevel(rbox(.62, .10, .15, .03, 3, (0, -1.36, 1.835)), .004), '#e9e5da', 'paint'); V.add(warp(rbox(.40, .13, .125, .035, 4, (0, 0, 0), .1), lambda x, y, z: (x*(1-.9*(z+.0625)), y*(1-2.2*(z+.0625))+.60, z+1.815)), '#f0d678', 'worn'); [V.add(tube([(sx*.14, .60, 1.70), (sx*.14, .60, 1.76)], .008, 6), CH, 'chrome') for sx in (-1, 1)]; decal(V, 'badge', uv('bangkok', 'badge'), [(.155, .660, 1.862), (-.155, .660, 1.862), (-.155, .675, 1.768), (.155, .675, 1.768)])
    # seats
    V.add(subd(rbox(1.14, .50, .17, .06, 3, (0, -.80, .84)), 1), '#a4201c', 'vinyl', smooth=60); V.add(warp(subd(rbox(1.14, .13, .40, .05, 3, (0, -1.17, 1.05), .13), 1), lambda x, y, z: (x, y-.16*(z-.86), z)), '#a4201c', 'vinyl', smooth=60)
    for i in range(-3, 4): V.add(rbox(.010, .012, .36, .003, 1, (i*.155, -1.105, 1.05)), '#e8b51e', 'vinyl')
    V.add(subd(rbox(.50, .38, .12, .05, 3, (0, .10, .715)), 1), '#a4201c', 'vinyl', smooth=60); V.add(bevel(rbox(.44, .36, .24, .03, 3, (0, .10, .56))), '#17191b', 'black')
    # tail: lamp clusters, bumper, flaps
    for sx in (-1, 1):
        V.add(bevel(rbox(.27, .035, .115, .02, 3, (sx*.485, -1.492, .755))), CH, 'chrome')
        for i, (k, rr) in enumerate((('lampr', .042), ('lampa', .036), ('lampw', .030))): lamp(V, (sx*(.575-i*.092), -1.505, .755), rr, k, CH)
        V.add(bevel(rbox(.20, .014, .26, .01, 2, (sx*.60, -1.40, .33))), '#111214', 'rubber'); V.add(tube([(sx*.30, -.6, .36), (sx*.52, ya, .27)], .03, 8), '#1b1c1e', 'black')
        a = lathe([(-.14, .335), (.05, .335)], (sx*.60, ya, .27), 'x', 44); V.add(cull(solid(a, .008), lambda x, y, z: z < .30), '#101112', 'black')
    V.add(tube([(-.70, -1.30, .52), (-.70, -1.56, .52), (.70, -1.56, .52), (.70, -1.30, .52)], .021, 12, smooth=6), CH, 'chrome'); V.add(tube([(-.42, -1.56, .52), (-.42, -1.565, .42), (.42, -1.565, .42), (.42, -1.56, .52)], .016, 10, smooth=6), CH, 'chrome')
    V.add(bevel(rbox(.42, .5, .28, .04, 3, (0, -1.02, .40))), '#2b2d2f', 'steel'); V.add(cyl(.05, .42, (.30, -1.30, .335), 'y', 18), '#8d8f91', 'chrome')
    front_end(V, yf, r, None, 1, B, .62, 1.06, .33, rim='#e2a41f', link=False); V.add(tube([(0, .64, 1.06), (0, .93, .62)], .022, 10), '#17191b', 'black', 'fork')
    for sx in (-1, 1):   # leading fork: red above, bright below, spring on top
        V.add(tube([(sx*.105, .985, .700), (sx*.105, 1.090, .470)], .024, 12), '#b3150f', 'worn', 'fork'); V.add(tube([(sx*.105, 1.090, .470), (sx*.105, yf, r)], .018, 12), CH, 'chrome', 'fork'); V.add(tube([(sx*.075, yf, r), (sx*.118, yf, r)], .022, 10), '#9aa0a5', 'steel', 'fork')
    wheel(V, 'wheel_l', -.62, ya, r, .155, side=-1, rim='#c8421f'); wheel(V, 'wheel_r', .62, ya, r, .155, side=1, rim='#c8421f')
    person(V, (0, .06, .820), [(-.29, .575, 1.08), (.29, .575, 1.08)], [(-.18, .50, .455), (.18, .50, .455)], '#d8d2c0', '#2e3640', '#8c6c54', lean=.10, scale=.98)
    decal(V, 'plate', uv('bangkok', 'plate'), [(-.17, -1.592, .505), (.17, -1.592, .505), (.17, -1.592, .400), (-.17, -1.592, .400)]); u_ = uv('bangkok', 'slogan'); decal(V, 'slogan', (.235, u_[1], .39, u_[3]), [(-.27, -1.4975, .875), (.27, -1.4975, .875), (.27, -1.4975, .715), (-.27, -1.4975, .715)])
    decal(V, 'badge', uv('bangkok', 'badge'), [(-.28, -1.4125, 1.895), (.28, -1.4125, 1.895), (.28, -1.4125, 1.775), (-.28, -1.4125, 1.775)])
    for sx in (-1, 1): decal(V, 'side', uv('bangkok', 'side'), [(sx*.7015, -1.36 if sx > 0 else -.62, .895), (sx*.7015, -.62 if sx > 0 else -1.36, .895), (sx*.7015, -.62 if sx > 0 else -1.36, .80), (sx*.7015, -1.36 if sx > 0 else -.62, .80)][::1])

def easybike(V):
    """Bangladesh battery easy bike: 2.98 x 1.18 x 1.80 m. Open sides, facing benches, flat panels, roof on thin posts."""
    B, W, CH = '#b3261f', '#e9e6dc', '#c9ced1'; ya, yf, r = -.98, 1.16, .225
    V.add(bevel(rbox(1.00, 2.30, .07, .02, 2, (0, -.30, .40))), '#1a1c1e', 'black')
    # back panel, two tone, with pressed frame
    bk = rbox(1.16, .055, .62, .05, 5, (0, -1.44, .745)); V.add(bevel(bk, .004), B, 'paint'); V.add(bevel(rbox(1.02, .02, .24, .03, 4, (0, -1.472, .90))), W, 'paint')
    for sx in (-1, 1):
        s = poly([(sx*.575, -1.44, .44), (sx*.575, -1.44, 1.04), (sx*.575, -.62, .92), (sx*.575, -.52, .44)], -sx*.03); s = cut(s, cyl(.285, .2, (sx*.56, ya, .235), 'x', 40)); V.add(bevel(s, .006), B, 'paint')
        V.add(tube([(sx*.592, -1.42, .99), (sx*.592, -.62, .875)], .010, 6), W, 'paint'); V.add(bevel(rbox(.05, 1.0, .10, .02, 3, (sx*.53, .02, .40))), B, 'paint')
        for y, z0 in ((-1.40, 1.02), (-.50, .44)): V.add(tube([(sx*.560, y, z0), (sx*.555, y, 1.68)], .014, 10), CH, 'chrome')
        V.add(tube([(sx*.575, -1.40, 1.12), (sx*.575, -.52, 1.12)], .012, 8), CH, 'chrome')
        a = lathe([(-.09, .29), (.06, .29)], (sx*.50, ya, .235), 'x', 40); V.add(cull(solid(a, .006), lambda x, y, z: z < .27), '#101112', 'black')
        V.add(bevel(rbox(.09, .04, .19, .02, 3, (sx*.51, -1.475, .585))), '#202225', 'black'); lamp(V, (sx*.51, -1.487, .63), .034, 'lampr'); lamp(V, (sx*.51, -1.487, .55), .027, 'lampa'); V.add(bevel(rbox(.15, .012, .19, .008, 2, (sx*.49, -1.36, .26))), '#111214', 'rubber')
    # benches face each other, plus driver's
    for y, by, dz in ((-1.20, -1.38, 0), (-.42, -.25, 0)): V.add(subd(rbox(1.02, .32, .11, .045, 3, (0, y, .70)), 1), '#23416b', 'vinyl', smooth=60); V.add(subd(rbox(1.02, .07, .30, .03, 3, (0, by, .93)), 1), '#23416b', 'vinyl', smooth=60)
    V.add(bevel(rbox(.98, .30, .27, .02, 2, (0, -.42, .52))), B, 'paint'); V.add(bevel(rbox(.98, .28, .24, .02, 2, (0, -1.22, .54))), '#1a1c1e', 'black')
    V.add(subd(rbox(.62, .30, .11, .045, 3, (0, .10, .70)), 1), '#23416b', 'vinyl', smooth=60); V.add(bevel(rbox(.56, .28, .24, .02, 2, (0, .10, .53))), B, 'paint')
    # front: one tall curved windscreen in a moulded frame that runs from the roof nearly to the floor. There is no bonnet
    F = Face([(.455, .775), (.53, .870), (.62, .920), (.76, .945), (.92, .938), (1.12, .885), (1.32, .795), (1.50, .675), (1.67, .520)], [(.455, .455), (.53, .515), (.64, .540), (.80, .548), (1.30, .545), (1.67, .530)], None, 4.6); F.b = lambda z: F.f(z)-.19
    shell(V, F, window(.468, .455, .655, 1.600, .095), B); V.add(tube(F.line(.458, 0, -.004), .010, 6), B, 'paint')
    for sx in (-1, 1): V.add(tube([F.ring(z)[0 if sx > 0 else -1] for z in [.46+1.2*i/20 for i in range(21)]], .010, 6), B, 'paint'); lens(V, F, sx*.415, .575, .030, 'lampa', .006)
    V.add(tube([F.on(.0, 1.585, .018), F.on(-.10, 1.45, .020), F.on(-.24, 1.16, .018)], .006, 6), '#101112', 'black'); V.add(tube([F.on(-.10, 1.45, .012), F.on(-.24, 1.16, .010)], .009, 6), '#0c0d0e', 'rubber')
    # the lamp stands on the column behind the glass
    V.add(tube([(0, .60, .86), (0, .70, .87), (0, .79, .87)], lambda t: .050+.032*t, 20), CH, 'chrome'); lamp(V, (0, .79, .87), .080, 'lampw', '#dfe3e6', 'y', .024, 1); V.add((rbox(.86, .16, .05, .02, 3, (0, .72, .60))), '#1a1c1e', 'black')
    # basket guard: rails round the front, an arch and two loops on top, the number plate in the middle
    rail = lambda z, y0, r, b=0: V.add(tube([(-.575, .64, z-.01), (-.575, y0-.12, z), (-.535, y0-.02, z), (-.42, y0+b, z), (.42, y0+b, z), (.535, y0-.02, z), (.575, y0-.12, z), (.575, .64, z-.01)], r, 8, smooth=5), CH, 'chrome')
    rail(.560, 1.060, .0135); rail(.722, 1.085, .0135)
    for z in (.602, .642, .682): V.add(tube([(-.535, 1.045+(z-.56)*.15, z), (-.42, 1.062+(z-.56)*.15, z), (.42, 1.062+(z-.56)*.15, z), (.535, 1.045+(z-.56)*.15, z)], .0075, 8, smooth=3), CH, 'chrome')
    for x in (-.50, -.29, .29, .50): V.add(tube([(x, 1.048, .560), (x, 1.074, .722)], .0095, 8), CH, 'chrome')
    V.add(tube([(-.205, 1.083, .722), (-.205, 1.078, .815), (-.175, 1.074, .865), (-.085, 1.070, .915), (0, 1.066, 1.005), (.085, 1.070, .915), (.175, 1.074, .865), (.205, 1.078, .815), (.205, 1.083, .722)], .0125, 10, smooth=5), CH, 'chrome')
    for sx in (-1, 1): V.add(tube([(sx*.505, 1.060, .722), (sx*.505, 1.056, .790), (sx*.465, 1.060, .835), (sx*.265, 1.074, .835), (sx*.205, 1.076, .800)], .0120, 10, smooth=6), CH, 'chrome')
    V.add((rbox(.205, .014, .118, .012, 3, (0, 1.082, .640))), '#c9ced1', 'chrome'); decal(V, 'plate', uv('easybike', 'plate'), [(.094, 1.092, .688), (-.094, 1.092, .688), (-.094, 1.092, .594), (.094, 1.092, .594)])
    # turned posts at the front corners
    for sx in (-1, 1):
        P = [(.44, .012), (.46, .017), (.48, .012)]
        for i in range(16): z = .54+i*.071; P += [(z, .0115), (z+.012, .0165), (z+.024, .0165), (z+.036, .0115)]
        P += [(1.70, .012), (1.715, .024), (1.735, .024), (1.748, .012), (1.765, .022), (1.785, .022), (1.80, .010), (1.822, .0001)]; V.add(lathe([(z, r_) for z, r_ in P], (sx*.588, .575, 0), 'z', 12), CH, 'chrome', smooth=50); V.add(tube([(sx*.588, .575, .50), (sx*.52, .575, .43)], .012, 8), CH, 'chrome'); V.add(tube([(sx*.588, .575, 1.60), (sx*.545, .575, 1.60)], .009, 6), CH, 'chrome')
        V.add(tube([(sx*.588, .575, 1.30), (sx*.690, .64, 1.32)], .007, 6), '#111', 'black'); V.add((rbox(.105, .030, .150, .028, 4, (sx*.715, .65, 1.32))), '#15171a', 'black'); V.add(rbox(.088, .004, .128, .02, 3, (sx*.715, .633, 1.32)), '#b9c4c8', 'chrome')
    # roof: flat vinyl over bows, scalloped fringe
    S = []
    for i in range(23):
        t = i/22; y = .60-2.16*t; z = 1.755-.05*(2*t-1)**6; S.append([Vector((.62*u, y, z-.045*abs(u)**4)) for u in [-1+2*k/14 for k in range(15)]])
    V.add(solid(loft(S), .028), '#1f5f86', 'vinyl', smooth=50)
    ed = [S[0][k] for k in range(15)]+[s[14] for s in S[1:]]+[S[-1][k] for k in range(13, -1, -1)]+[s[0] for s in S[-2:0:-1]]; V.add(tube(ed, .013, 8, closed=True), CH, 'chrome')
    for ex, ey, n, ax in ((None, -1.565, 16, 'x'), (None, .604, 16, 'x')):
        for i in range(n): x = -.60+1.20*(i+.5)/n; V.add(poly([(x-.036, ey, 1.70), (x+.036, ey, 1.70), (x+.030, ey, 1.645), (x, ey, 1.622), (x-.030, ey, 1.645)], .004, (0, 1, 0)), ('#e8b51e', '#b3261f')[i % 2], 'cloth')
    V.add(tube([(-.55, -1.30, .45), (-.55, -1.525, .45), (.55, -1.525, .45), (.55, -1.30, .45)], .017, 12, smooth=6), CH, 'chrome')
    front_end(V, yf, r, '#dfe3e6', 1, B, .56, 1.0, .29, surf='chrome', gw=.92, spokes=6); wheel(V, 'wheel_l', -.515, ya, r, .095, side=-1, spokes=6); wheel(V, 'wheel_r', .515, ya, r, .095, side=1, spokes=6)
    person(V, (0, .06, .80), [(-.25, .515, 1.015), (.25, .515, 1.015)], [(-.17, .46, .44), (.17, .46, .44)], '#d9d4c6', '#5c6f8a', '#6f5340', lean=.10, scale=.97, scarf='#a8322b')
    decal(V, 'plate', uv('easybike', 'plate'), [(-.14, -1.4745, .60), (.14, -1.4745, .60), (.14, -1.4745, .515), (-.14, -1.4745, .515)]); decal(V, 'slogan', uv('easybike', 'slogan'), [(-.48, -1.4845, 1.0), (.48, -1.4845, 1.0), (.48, -1.4845, .81), (-.48, -1.4845, .81)]); decal(V, 'art', uv('easybike', 'art'), [(-.17, -1.4745, .77), (.17, -1.4745, .77), (.17, -1.4745, .63), (-.17, -1.4745, .63)])
    for sx in (-1, 1): decal(V, 'side', uv('easybike', 'side'), [(sx*.578, -1.36 if sx > 0 else -.72, .90), (sx*.578, -.72 if sx > 0 else -1.36, .90), (sx*.578, -.72 if sx > 0 else -1.36, .78), (sx*.578, -1.36 if sx > 0 else -.72, .78)])

def chhakda(V):
    """Gujarat chhakda: motorcycle front half and thumper engine, painted timber cart behind. About 3.2 x 1.45 x 1.75 m."""
    G, R_, Y, CH = '#1f7a6a', '#b5291f', '#e6ad22', '#dfe3e6'; ya, r = -1.02, .285
    # chassis rails, leaf springs, axle
    for sx in (-1, 1):
        V.add(bevel(rbox(.06, 1.95, .09, .01, 2, (sx*.36, -.68, .55))), '#33201a', 'worn'); V.add(tube([(sx*.62, -.55, .47), (sx*.62, ya, .36), (sx*.62, -1.52, .47)], .020, 6, smooth=6), '#2c2d2f', 'steel'); V.add(tube([(sx*.62, -.65, .43), (sx*.62, ya, .335), (sx*.62, -1.40, .43)], .018, 6, smooth=6), '#2c2d2f', 'steel')
    V.add(cyl(.032, 1.20, (0, ya, .285), 'x', 14), '#232426', 'steel')
    # cart floor and sides: planks
    for i in range(9): V.add(bevel(rbox(.138, 1.62, .03, .006, 1, (-.576+i*.144, -.84, .635))), ('#7a5535', '#6c4a2d', '#845d3b')[i % 3], 'wood')
    for sx in (-1, 1):
        for j, (z, c) in enumerate(((.72, G), (.83, Y), (.94, G))): V.add(bevel(rbox(.032, 1.62, .095, .008, 2, (sx*.665, -.84, z))), c, 'worn')
        for y in (-1.58, -1.05, -.52, -.08): V.add(bevel(rbox(.05, .05, .44, .008, 2, (sx*.69, y, .80))), R_, 'worn'); V.add(tube([(sx*.69, y, 1.0), (sx*.67, y, 1.62)], .013, 8), CH, 'chrome') if y in (-1.58, -.08) else None
        V.add(subd(rbox(.24, 1.50, .08, .03, 3, (sx*.53, -.84, .93)), 1), '#7d1f1b', 'vinyl', smooth=60); V.add(tube([(sx*.69, -1.62, 1.03), (sx*.69, -.05, 1.03)], .014, 8), CH, 'chrome')
        # timber mudguards
        a = lathe([(-.09, .345), (.09, .345)], (sx*.62, ya, .285), 'x', 40); V.add(cull(solid(a, .010), lambda x, y, z: z < .33), G, 'paint'); V.add(bevel(rbox(.19, .014, .24, .01, 2, (sx*.62, -1.41, .30))), '#111214', 'rubber')
    # tailboard with painted panel
    for j, (z, c) in enumerate(((.72, G), (.94, G))): V.add(bevel(rbox(1.34, .034, .095, .008, 2, (0, -1.655, z))), c, 'worn')
    V.add(bevel(rbox(1.34, .034, .115, .008, 2, (0, -1.655, .83))), Y, 'worn'); V.add(bevel(rbox(1.30, .032, .095, .008, 2, (0, -.03, .72))), G, 'worn'); V.add(bevel(rbox(1.30, .032, .095, .008, 2, (0, -.03, .94))), G, 'worn')
    for sx in (-1, 1): V.add(bevel(rbox(.06, .06, .50, .01, 2, (sx*.665, -1.655, .81))), R_, 'worn'); lamp(V, (sx*.55, -1.68, .605), .042, 'lampr', CH); lamp(V, (sx*.42, -1.68, .605), .032, 'lampa', CH)
    V.add(bevel(rbox(1.30, .03, .06, .008, 2, (0, -1.665, .605))), '#33201a', 'worn')
    # canopy: cloth over hoops with tassels
    S = []
    for i in range(17):
        t = i/16; y = .02-1.72*t; S.append([Vector((.70*math.sin(q)*(1.0), y, 1.50+.255*math.cos(q)**.8-.012*math.sin(t*math.pi*3)**2)) for q in [-1.5+3.0*k/18 for k in range(19)]])
    V.add(solid(loft(S), .010), '#a9542f', 'cloth', smooth=60)
    for i in range(18): x = -.68+1.36*(i+.5)/18; z = 1.50+.255*math.cos(math.asin(min(1, abs(x)/.70)))**.8; V.add(tube([(x, -1.705, z), (x, -1.712, z-.085)], lambda t: .011-.006*t, 6), ('#e6ad22', '#b5291f', '#1f7a6a')[i % 3], 'cloth')
    # motorcycle front: tank, engine, seat, big lamp
    V.add(warp(subd(rbox(.27, .52, .24, .09, 5, (0, .44, .86), .1), 1), lambda x, y, z: (x*(1.05-.28*max(0, (.44-y)/.26)), y, z)), '#5b1512', 'paint', smooth=180); V.add(subd(rbox(.34, .44, .11, .05, 3, (0, .10, .80)), 1), '#17181a', 'vinyl', smooth=60)
    V.add(bevel(rbox(.24, .34, .24, .05, 4, (0, .46, .42))), '#8d9094', 'steel'); V.add(lathe([(-.10, .10), (-.12, .13), (-.12, .02)], (-.02, .46, .42), 'x', 28), '#b9bec2', 'chrome'); V.add(rbox(.09, .27, .36, .05, 4, (.165, .47, .46)), '#3f7fae', 'worn'); V.add(lathe([(.0, .112), (.022, .118), (.034, .100), (.030, .060), (.012, .052), (.012, .0001)], (.212, .47, .40), 'x', 30), '#9ea3a7', 'steel')
    for i in range(8): V.add(rbox(.20-.006*i, .20-.006*i, .012, .004, 1, (0, .50, .565+i*.024)), '#9ea3a7', 'steel')
    V.add(tube([(0, .28, .72), (0, .82, .84), (0, .96, .72)], .024, 10, smooth=4), '#16181a', 'black'); V.add(tube([(0, .30, .42), (0, -.10, .56)], .03, 10), '#16181a', 'black'); V.add(tube([(.12, .62, .55), (.16, .66, .36), (.18, .20, .30), (.20, -.60, .36)], .024, 12, smooth=5), CH, 'chrome')
    # tank bands and knee plates, crash bars round the engine
    for sx in (-1, 1):
        V.add(warp(rbox(.012, .22, .11, .04, 4, (sx*.138, .50, .855)), lambda x, y, z: (x*(1.0-.28*max(0, (.44-y)/.26)), y, z)), CH, 'chrome')
        V.add(tube([(sx*.06, .80, .64), (sx*.24, .72, .665), (sx*.33, .66, .60), (sx*.34, .62, .36), (sx*.27, .66, .255), (sx*.08, .76, .26)], .0145, 10, smooth=6), '#b9bec2', 'steel'); V.add(tube([(sx*.335, .64, .47), (sx*.09, .77, .48)], .0125, 10), '#b9bec2', 'steel')
    # front fork, in painted covers above and bright below
    rw = .322; yw = 1.185; lean = lambda z: yw-(z-rw)*.36
    for sx in (-1, 1):
        V.add(tube([(sx*.092, yw, rw), (sx*.092, lean(.92), .92)], .0205, 12), CH, 'chrome', 'fork'); V.add(tube([(sx*.092, lean(.56), .56), (sx*.092, lean(.90), .90)], .031, 14), G, 'paint', 'fork'); V.add(tube([(sx*.092, yw+.004, rw-.01), (sx*.092, lean(.54), .54)], .026, 12), G, 'paint', 'fork')
    wheel(V, 'wheel_f', 0, yw, rw, .088, '#3f7fae', spokes='wire', a=.745); V.pivot['fork'] = (0, yw-.12, 0)
    # deep mudguard with stays and a flap
    g = []
    for k_ in range(23):
        u = k_/22; q = math.radians(22+168*u); n = Vector((0, math.cos(q), math.sin(q))); c = Vector((0, yw, rw))+n*(rw+.042); w = .072-.012*max(0, .2-u)/.2; g.append([c+Vector((w*x_, 0, 0))-n*dp for x_, dp in ((-1.02, .062), (-1.0, .030), (-.80, .008), (0, -.006), (.80, .008), (1.0, .030), (1.02, .062))])
    V.add(solid(loft(g), .005), '#5b1512', 'paint', 'fork', 60); V.add(tube([p[3]+(p[3]-Vector((0, yw, rw))).normalized()*.003 for p in g[1:-1]], .006, 5), Y, 'paint', 'fork')
    for sx in (-1, 1): [V.add(tube([(sx*.086, yw, rw), tuple(g[i_][0 if sx < 0 else 6])], .0065, 6), G, 'paint', 'fork') for i_ in (4, 18)]
    V.add(rbox(.13, .010, .15, .008, 2, (0, yw-rw-.045, .235)), '#111214', 'rubber', 'fork')
    # the show: headlamp, studded shield, side lamps, spot lamps on a bar, number plate
    yl = 1.105; lamp(V, (0, yl, .905), .108, 'lampw', CH, 'y', .040, 1, 'fork'); V.add(lathe([(-.17, .025), (-.145, .070), (-.06, .102), (.0, .108)], (0, yl, .905), 'y', 28), '#5b1512', 'paint', 'fork')
    ys = yl-.052; plate = lambda P, c, off=0: V.add(poly([(x, ys+off, z) for x, z in P], .007, (0, 1, 0)), c, 'paint', 'fork'); sym = lambda H: H+[(-x, z) for x, z in reversed(H) if x > 1e-6]
    low = sym([(0, .735), (.045, .770), (.090, .755), (.130, .790), (.180, .780), (.225, .812), (.250, .800), (.250, .868), (.175, .856), (.100, .880)][:]); crest = sym([(0, 1.235), (.016, 1.196), (.030, 1.150), (.052, 1.142), (.074, 1.166), (.098, 1.160), (.104, 1.130), (.084, 1.104), (.046, 1.085), (.070, 1.055), (.105, 1.015), (.125, .965), (.112, .900)][::1])
    plate(low, '#8a1636'); plate(crest, '#8a1636', .001)
    stud = lambda x, z, c=CH, r_=.0062: V.add(lathe([(.0, r_), (r_*.7, r_*.7), (r_, .0001)], (x, ys+.0075, z), 'y', 6, cap=False), c, 'chrome' if c == CH else 'worn', 'fork')
    for P in (low, crest):
        for a_, b_ in zip(P, P[1:]+P[:1]):
            m_ = max(1, round(math.dist(a_, b_)/.030)); [stud((a_[0]+(b_[0]-a_[0])*(i_+.5)/m_)*.955, (a_[1]+(b_[1]-a_[1])*(i_+.5)/m_-.95)*.975+.95) for i_ in range(m_) if math.hypot(a_[0]+(b_[0]-a_[0])*(i_+.5)/m_, a_[1]+(b_[1]-a_[1])*(i_+.5)/m_-.905) > .128]
    for x, z in ((.060, 1.030), (-.060, 1.030), (0, 1.110), (.205, .835), (-.205, .835)): stud(x, z, '#f4f1e6', .014); stud(x, z, '#1c7a45', .0075) if False else None
    V.add(tube([(-.255, ys+.01, .715), (.255, ys+.01, .715)], .012, 8), CH, 'chrome', 'fork')
    for sx in (-1, 1):
        V.add(lathe([(z, r_) for z, r_ in [(.70, .010)]+[(.73+i_*.038+d_, rr_) for i_ in range(9) for d_, rr_ in ((0, .009), (.010, .014), (.020, .014), (.030, .009))]+[(1.09, .009), (1.105, .018), (1.125, .013), (1.14, .0001)]], (sx*.255, ys+.01, 0), 'z', 10), CH, 'chrome', 'fork')
        lamp(V, (sx*.215, yl-.015, .755), .043, 'lampa', '#dfe3e6', 'y', .030, 1, 'fork'); lamp(V, (sx*.255, yl-.035, 1.02), .030, 'lampa', '#dfe3e6', 'y', .024, 1, 'fork'); V.add(tube([(sx*.150, ys+.02, .925), (sx*.150, yl+.005, .925)], .019, 12), '#2b4fa8', 'worn', 'fork')
        V.add(rbox(.122, .075, .088, .018, 3, (sx*.170, yl-.005, .655)), CH, 'chrome', 'fork'); V.add(rbox(.100, .008, .066, .012, 3, (sx*.170, yl+.034, .655)), '#e9ecef', 'lampw', 'fork')
    V.add(tube([(0, ys+.002, 1.20), (0, ys+.002, 1.305)], .007, 8), CH, 'chrome', 'fork'); V.add(lathe([(1.305, .017), (1.310, .019), (1.345, .0001)], (0, ys+.002, 0), 'z', 12), '#c22a1c', 'worn', 'fork')
    V.add(rbox(.200, .008, .098, .010, 3, (0, yl+.046, .742)), '#e9b91f', 'plate', 'fork'); V.add(tube([(0, ys+.01, .705), (0, yl+.040, .730)], .012, 6), CH, 'chrome', 'fork')
    for t_, z_, sz in (('GJ 12', .764, .036), ('Z 1962', .723, .046)): V.add(words(t_, sz, (0, yl+.0508, z_)), '#141414', 'plate', 'fork')
    V.add(tube([(-.37, .70, 1.05), (-.30, .82, 1.06), (-.09, .95, .98), (.09, .95, .98), (.30, .82, 1.06), (.37, .70, 1.05)], .0125, 10, smooth=6), CH, 'chrome', 'fork')
    for sx in (-1, 1): V.add(tube([(sx*.385, .675, 1.049), (sx*.325, .785, 1.058)], .0175, 12), '#15171a', 'rubber', 'fork'); V.add(tube([(sx*.30, .80, 1.06), (sx*.36, .84, 1.22)], .006, 6), CH, 'chrome', 'fork'); V.add(lathe([(-.012, .055), (.0, .06), (.02, .04), (.028, .0001)], (sx*.375, .84, 1.27), 'y', 22), CH, 'chrome', 'fork')
    for sx in (-1, 1):
        V.add(rbox(.030, .006, .250, .003, 1, (sx*.392, .672, .915)), '#b3203a', 'cloth', 'fork')   # ribbons from the grips
        for i, c in enumerate(('#2f6fb0', '#1f9a5a', '#e6ad22')): V.add(poly([(sx*.392, .676, .985-i*.070+.026), (sx*.392+.020, .676, .985-i*.070), (sx*.392, .676, .985-i*.070-.026), (sx*.392-.020, .676, .985-i*.070)], .003, (0, 1, 0)), c, 'cloth', 'fork')
    wheel(V, 'wheel_l', -.62, ya, r, .13, '#b5291f', side=-1); wheel(V, 'wheel_r', .62, ya, r, .13, '#b5291f', side=1)
    person(V, (0, .07, .905), [(-.355, .725, 1.065), (.355, .725, 1.065)], [(-.25, .42, .33), (.25, .42, .33)], '#ece8dc', '#e4dfd0', '#654c3f', lean=.14, scale=1.0, cap='#b5291f')
    decal(V, 'plate', uv('chhakda', 'plate'), [(-.17, -1.682, .645), (.17, -1.682, .645), (.17, -1.682, .555), (-.17, -1.682, .555)]); decal(V, 'slogan', uv('chhakda', 'slogan'), [(-.46, -1.6735, .888), (.46, -1.6735, .888), (.46, -1.6735, .772), (-.46, -1.6735, .772)])
    for sx in (-1, 1): decal(V, 'side', uv('chhakda', 'side'), [(sx*.6825, -1.50 if sx > 0 else -.60, .872), (sx*.6825, -.60 if sx > 0 else -1.50, .872), (sx*.6825, -.60 if sx > 0 else -1.50, .788), (sx*.6825, -1.50 if sx > 0 else -.60, .788)])

ALL = dict(cng=cng, easybike=easybike, kaalipeeli=kaalipeeli, chhakda=chhakda, bangkok=bangkok, keke=keke, mombasa=mombasa, bajaj_et=bajaj_et)
