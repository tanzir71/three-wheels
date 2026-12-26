"""python3 foliage_atlas.py <folder with ambientCG LeafSet folders> <out.png>
Lays photographed leaves (CC0) into 16 sprays, fronds and tufts: the only leaf texture in the game. 4 x 4 tiles."""
import cv2, numpy as np, glob, sys, math, random
src, out = sys.argv[1:3]; T = 1024; rng = random.Random(5)
def leaves(i, dry=True):
    c = cv2.imread(glob.glob(f'{src}/{i}/*_Color.jpg')[0]); a = cv2.imread(glob.glob(f'{src}/{i}/*_Opacity.jpg')[0], 0); L = []
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 100).astype(np.uint8))
    for k in range(1, n):
        x, y, w, h, s = st[k]
        if s < 6000: continue
        m = ((lab[y:y+h, x:x+w] == k)*a[y:y+h, x:x+w]).astype(np.uint8); L.append(np.dstack([c[y:y+h, x:x+w], m]))
    return L
def up(L):  # stem at the bottom, tip up
    o = []
    for s in L:
        if s.shape[1] > s.shape[0]*1.1: s = cv2.rotate(s, cv2.ROTATE_90_COUNTERCLOCKWISE)
        o.append(s)
    return o
A, B, C, S = up(leaves('001')), up(leaves('022')), up(leaves('024')), up(leaves('018')); IV = up(leaves('029'))
def tone(s, sat=1, val=1, hue=0):
    h = cv2.cvtColor(s[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 0] = np.clip(h[..., 0]+hue, 0, 179); h[..., 1] = np.clip(h[..., 1]*sat, 0, 255); h[..., 2] = np.clip(h[..., 2]*val, 0, 255)
    return np.dstack([cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR), s[..., 3]])
class Tile:
    def __init__(s): s.c = np.zeros((T, T, 3), np.float32); s.a = np.zeros((T, T), np.float32)
    def leaf(s, sp, x, y, L, ang, wide=1, shade=1, droop=0):
        """base at x,y; ang in degrees, 0 is up, clockwise."""
        h, w = sp.shape[:2]; k = L/h; q = math.radians(ang); c, n = math.cos(q), math.sin(q); kx = k*wide
        M = np.float32([[c*kx, -n*k, x-(c*kx*w/2-n*k*h)], [n*kx, c*k, y-(n*kx*w/2+c*k*h)]]); R = int(L*1.25+8); x0, y0 = max(0, int(x)-R), max(0, int(y)-R); x1, y1 = min(T, int(x)+R), min(T, int(y)+R)
        if x1-x0 < 4 or y1-y0 < 4: return
        M[0, 2] -= x0; M[1, 2] -= y0; sm = sp if k > .25 else cv2.resize(sp, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        if sm is not sp: M[:, :2] *= 4
        W = cv2.warpAffine(sm, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR).astype(np.float32); a = W[..., 3:]/255.
        g = (1-.30*np.linspace(0, 1, 2)[0]); sh = cv2.GaussianBlur(a[..., 0], (0, 0), max(1, L*.03)); r = slice(y0, y1), slice(x0, x1); s.c[r] *= (1-.38*sh[..., None]); s.c[r] = s.c[r]*(1-a)+W[..., :3]*shade*a; s.a[r] = s.a[r]*(1-a[..., 0])+a[..., 0]
    def twig(s, p, w, col=(58, 78, 96)):
        P = np.array(p, np.float32)
        for i in range(len(P)-1):
            t = max(1, int(round(w*(1-.6*i/len(P))))); m = np.zeros((T, T), np.uint8); cv2.line(m, tuple(int(v) for v in P[i]), tuple(int(v) for v in P[i+1]), 255, t, cv2.LINE_AA); f = m[..., None]/255.; s.c = s.c*(1-f)+np.float32(col)*f; s.a = np.maximum(s.a, m/255.)
    def done(s):
        a = cv2.resize(s.a, (512, 512), interpolation=cv2.INTER_AREA); c = cv2.resize(s.c*s.a[..., None], (512, 512), interpolation=cv2.INTER_AREA)/np.maximum(a[..., None], 1e-3); m = (a > .5).astype(np.uint8); bl = c*m[..., None]; w = m.astype(np.float32)
        for k in (3, 9, 27, 81): bl2 = cv2.GaussianBlur(bl, (0, 0), k); w2 = cv2.GaussianBlur(w, (0, 0), k); c = np.where((w[..., None] > .02) & (a[..., None] > .3), c, bl2/np.maximum(w2[..., None], 1e-4))
        return np.dstack([np.clip(c, 0, 255), a*255]).astype(np.uint8)
R = lambda a, b: rng.uniform(a, b)
def spray(sp, n=150, L=(150, 230), wide=1, sat=.8, val=.8, hue=0, spread=.40, fall=0):
    """Round cluster of leaves on branching twigs: bright at the rim, dark within."""
    t = Tile(); c = T/2
    for i in range(7): q = 2*math.pi*i/7+R(-.3, .3); t.twig([(c, c+40), (c+math.sin(q)*T*.16, c-math.cos(q)*T*.16), (c+math.sin(q+.2)*T*.33, c-math.cos(q+.2)*T*.33)], 11)
    for i in range(n):
        f = i/n; r = T*spread*math.sqrt(1-f)*R(.80, 1.04); q = R(0, 6.283); x, y = c+math.sin(q)*r*.86, c-math.cos(q)*r*.86; a = math.degrees(q)+R(-65, 65); a = a*(1-fall)+(180+R(-28, 28))*fall
        s = tone(rng.choice(sp), sat*R(.85, 1.1), val*R(.75, 1.12), hue+R(-5, 5)); t.leaf(s, x, y, R(*L)*(.8+.3*f), a, wide*R(.8, 1.05), (.50+.55*(.35+.65*f))*(1.10-.32*(y/T)))
    return t.done()
def pinnate(sp, pairs=17, L=165, wide=.5, val=.8, sat=.8, n=11, hue=0, tiny=False):
    """Feathery compound leaves (albizia, acacia, prosopis)."""
    t = Tile(); c = T/2
    for k in range(n):
        q = 2*math.pi*k/n+R(-.25, .25); bx, by = c+R(-60, 60), c+R(-60, 60); Ln = T*R(.34, .42); cur = R(-.5, .5); P = [(bx+math.sin(q+cur*u)*Ln*u, by-math.cos(q+cur*u)*Ln*u) for u in np.linspace(0, 1, 9)]; t.twig(P, 6, (50, 82, 84)); sh = R(.62, 1.05)
        for i in range(pairs):
            u = .12+.88*i/(pairs-1); x, y = bx+math.sin(q+cur*u)*Ln*u, by-math.cos(q+cur*u)*Ln*u; l = L*(.55+.6*math.sin(math.pi*min(1, u*.85+.12)))
            for sd in (-1, 1): t.leaf(tone(rng.choice(sp), sat, val*R(.85, 1.1), hue), x, y, l*R(.88, 1.1), math.degrees(q+cur*u)+sd*R(56, 72), wide, sh*(1.08-.22*y/T))
    return t.done()
def frond(sp, L=300, pairs=46, wide=.16, val=.8, curve=.18, sat=.8, hue=0, droop=.9):
    """Palm frond, base at the bottom, tip at the top. Drawn on a strip in the game."""
    t = Tile(); P = [(T/2+math.sin(u*2.1)*T*curve*.25, T*(.985-.955*u)) for u in np.linspace(0, 1, 24)]
    for i in range(pairs):
        u = .10+.89*i/(pairs-1); x, y = T/2+math.sin(u*2.1)*T*curve*.25, T*(.985-.955*u); l = L*(.50+.62*math.sin(math.pi*min(1, u*.80+.18)))
        for sd in (-1, 1): t.leaf(tone(rng.choice(sp), sat, val*R(.8, 1.12), hue+R(-4, 4)), x, y, l*R(.9, 1.08), sd*(R(50, 60)+18*droop*(1-u)-18*u), wide, R(.78, 1.05))
    t.twig(P, 13, (70, 130, 130)); return t.done()
def banana():
    t = Tile(); n = 60; L = T*.96
    for i in range(n):
        u = i/(n-1); y = T*.98-L*u; w = T*.235*math.sin(math.pi*min(1, .06+u*.93))**.55
        for sd in (-1, 1):
            if rng.random() < .10: continue
            s = tone(rng.choice(S), .95, R(.66, .88), R(-3, 4)); t.leaf(s, T/2, y, w*R(.90, 1.06), sd*R(66, 80), .30, R(.82, 1.04))
    t.twig([(T/2, T*.99), (T/2, T*.02)], 17, (120, 190, 190)); return t.done()
def tuft(col0, col1, n=120, H=(.45, .97), lean=.42, w=(7, 13), heads=None):
    """Grass blades drawn as tapered curves."""
    t = Tile()
    for i in range(n):
        x0 = T/2+R(-.30, .30)*T; h = R(*H)*T*.97; le = R(-1, 1)*lean; f = i/n; mix = R(0, 1); c = [(a*(1-mix)+b*mix)*(.45+.62*f) for a, b in zip(col0, col1)]; W = R(*w); pts = []
        for u in np.linspace(0, 1, 14): pts.append((x0+le*h*u**1.9, T*.995-h*u*(1-.12*abs(le)*u), W*(1-u)**.65))
        Lf = [(x-ww/2, y) for x, y, ww in pts]; Rt = [(x+ww/2, y) for x, y, ww in pts[::-1]]; m = np.zeros((T, T), np.uint8); cv2.fillPoly(m, [np.int32(np.array(Lf+Rt)*8)], 255, cv2.LINE_AA, 3)
        ys = np.linspace(0, 1, T)[:, None, None]; g = np.float32(c)*(1.22-.75*ys); a = m[..., None]/255.; t.c = t.c*(1-a)+g*a; t.a = np.maximum(t.a, m/255.)
        if heads and rng.random() < heads[1]:
            x, y, _ = pts[-2]
            for k in range(13): cv2.ellipse(m2 := np.zeros((T, T), np.uint8), (int(x+R(-9, 9)+le*k*4), int(y+k*9)), (5, 12), math.degrees(le)*.5+R(-25, 25), 0, 360, 255, -1, cv2.LINE_AA); a = m2[..., None]/255.; t.c = t.c*(1-a)+np.float32(heads[0])*R(.75, 1.05)*a; t.a = np.maximum(t.a, m2/255.)
    return t.done()
def fern():
    t = Tile()
    for k in range(9):
        q = -1.15+2.3*k/8+R(-.08, .08); Ln = T*R(.74, .92)*(1-.42*abs(q)/1.15); cur = q*.75; bx, by = T/2+R(-30, 30), T*.97; P = [(bx+math.sin(q+cur*u*.6)*Ln*u, by-math.cos(q+cur*u*.6)*Ln*u) for u in np.linspace(0, 1, 14)]; t.twig(P, 6, (40, 90, 80)); sh = R(.6, 1.02)
        for i in range(26):
            u = .10+.90*i/25; x, y = bx+math.sin(q+cur*u*.6)*Ln*u, by-math.cos(q+cur*u*.6)*Ln*u; l = 128*(1-u*.86)
            for sd in (-1, 1): t.leaf(tone(rng.choice(A), .85, R(.95, 1.2), -2), x, y, l, math.degrees(q+cur*u*.6)+sd*68, .42, sh)
    return t.done()
def rosette():
    t = Tile(); c = T/2
    for ring, (r, n, L, sh) in enumerate(((.03, 26, .46, .55), (.03, 22, .38, .78), (.02, 18, .28, .95), (.0, 12, .17, 1.1))):
        for i in range(n): q = 360*i/n+ring*9+R(-5, 5); t.leaf(tone(rng.choice(B), .75, .92, 3), c+math.sin(math.radians(q))*r*T, c-math.cos(math.radians(q))*r*T, L*T*R(.9, 1.05), q, .44, sh*R(.85, 1.1))
    return t.done()
def hyacinth():
    t = Tile()
    for i in range(60): x = T*R(.06, .94); y = T*R(.55, .98); t.leaf(tone(rng.choice(S), .95, .72+.25*i/60, 6), x, y, R(150, 250), R(-55, 55), R(.9, 1.15), .55+.5*i/60)
    for i in range(7):
        x, y = T*R(.1, .9), T*R(.18, .45)
        for k in range(16): cv2.circle(m := np.zeros((T, T), np.uint8), (int(x+R(-34, 34)), int(y+R(-55, 55))), int(R(12, 20)), 255, -1, cv2.LINE_AA); a = m[..., None]/255.; t.c = t.c*(1-a)+np.float32((205, 150, 176))*R(.8, 1.1)*a; t.a = np.maximum(t.a, m/255.)
        t.twig([(x, y+50), (x+R(-20, 20), y+330)], 9, (60, 120, 90))
    return t.done()
tiles = [spray(C+A, 210, (110, 165), .95, .82, .78), spray(B, 105, (170, 250), 1.05, .85, .82), pinnate(A, 19, 120, .42, .95, .9, 13), spray(B, 170, (170, 260), .17, .8, .85, fall=.55, spread=.37),
         frond(B, 300, 50, .13), banana(), spray(B, 150, (190, 290), .20, .55, .82, 8, .36, .8), spray(A, 620, (46, 78), .36, .7, .72, 2, .44),
         spray(A+B, 300, (84, 130), .8, .95, .82, 0, .44), fern(), tuft((44, 92, 62), (70, 142, 112)), tuft((70, 128, 158), (120, 178, 205), 130, (.4, .98), .55, (5, 10), ((98, 150, 186), .35)),
         tuft((40, 128, 78), (62, 170, 128), 170, (.6, .98), .25, (7, 12)), hyacinth(), rosette(), pinnate(A, 13, 74, .55, .85, .7, 16, 5)]
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i+4]) for i in range(0, 16, 4)]))
