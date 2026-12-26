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

def front_end(V, y=1.0, r=.205, guard='#1d6b3c', headlamps=1, nose='#1d6b3c', bar_y=.52, bar_z=.93, bar_w=.31, grips='#15171a', lamp_z=.70):
    """Front wheel, trailing link, mudguard, column, handlebar. Everything here turns with the steering."""
    wheel(V, 'wheel_f', 0, y, r, .092)
    top = (0, bar_y+.10, bar_z-.03); V.pivot['fork'] = (0, y-.09, 0)
    V.add(tube([(0, bar_y+.02, bar_z), (0, y-.20, .43)], .021, 10), '#2b2d30', 'black', 'fork')
    V.add(tube([(.078, y-.20, .44), (.078, y-.16, .26), (.078, y, r)], .017, 8, smooth=4), '#2b2d30', 'black', 'fork')
    V.add(tube([(0, y-.20, .44), (.078, y-.20, .44)], .02, 8), '#2b2d30', 'black', 'fork')
    V.add(tube([(.105, y-.08, .50), (.105, y-.02, .24)], .02, 10), '#9aa0a5', 'steel', 'fork')
    g = [];
    for k in range(17):
        q = math.radians(-22+k*(170/16)); rr = r+.045+.008*math.sin(k/16*math.pi); w = .062+.012*math.sin(k/16*math.pi)
        c = Vector((0, y+math.cos(q)*rr, r+math.sin(q)*rr)); n = Vector((0, math.cos(q), math.sin(q))); g.append([c+Vector((w*sx, 0, 0))-n*(dp) for sx, dp in ((-1.12, .055), (-1.06, .022), (-.8, .004), (0, 0), (.8, .004), (1.06, .022), (1.12, .055))])
    V.add(solid(loft(g), .006), guard, 'paint', 'fork', 50)
    V.add(tube([(-bar_w, bar_y-.05, bar_z+.015), (-bar_w*.55, bar_y+.005, bar_z+.01), (0, bar_y+.02, bar_z), (bar_w*.55, bar_y+.005, bar_z+.01), (bar_w, bar_y-.05, bar_z+.015)], .0125, 10, smooth=5), '#22252a', 'black', 'fork')
    for sx in (-1, 1): V.add(tube([(sx*bar_w*.66, bar_y-.012, bar_z+.013), (sx*(bar_w+.012), bar_y-.052, bar_z+.016)], .0175, 12), grips, 'rubber', 'fork'); V.add(tube([(sx*bar_w*.5, bar_y+.035, bar_z+.008), (sx*bar_w*.98, bar_y+.01, bar_z+.006)], .005, 6), '#b9bec2', 'steel', 'fork')

def re_body(V, body='#1e7a43', hood='#1a1c1c', trim='#17191a', cage=None, stripe=None, hood_ribs=True, headlamps=2, window=True, name='cng', bumper='#d9dcde', flaps='#121315', seat='#5b1f1c', rails=True, inner='#23302a'):
    """Bajaj RE pattern: 2.64 x 1.30 x 1.71 m, wheelbase 2.0, 4.00-8 tyres. Front axle y=+1.0, rear axle y=-1.0."""
    # --- floor pan and sills
    V.add(bevel(rbox(1.02, 1.95, .05, .02, 2, (0, -.12, .335))), trim, 'black')
    for sx in (-1, 1): V.add(bevel(rbox(.06, 1.02, .11, .02, 3, (sx*.565, -.02, .335))), body, 'paint')
    # --- rear tub: rounded box, tapered below, with wheel arches
    tub = rbox(1.27, .86, .60, .115, 7, (0, -.90, .66), .07)
    tub = warp(tub, lambda x, y, z: (x*(1-.075*max(0, (.60-z)/.24)), y-(.03*max(0, (z-.7)/.25) if y < -1.1 else 0), z))
    arch = [cyl(.262, .34, (sx*.60, -1.0, .225), 'x', 40) for sx in (-1, 1)]
    inside = rbox(1.10, .74, .62, .08, 4, (0, -.80, .80))
    tub = cut(tub, *arch, inside, rbox(1.4, .30, .7, 0, 1, (0, -.41, .78)))
    V.add(bevel(tub, .008, 2, 45), body, 'paint', smooth=38)
    # engine door on the back: raised panel, louvres, handle
    V.add(bevel(rbox(.66, .022, .255, .018, 3, (0, -1.334, .605)), .004), body, 'paint')
    for i in range(6): V.add(rbox(.215, .014, .011, .004, 2, (-.155, -1.347, .545+i*.024)), trim, 'black'); V.add(rbox(.215, .014, .011, .004, 2, (.155, -1.347, .545+i*.024)), trim, 'black')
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
    V.add(subd(rbox(1.06, .44, .14, .05, 3, (0, -.72, .60)), 1), seat, 'vinyl', smooth=60); V.add(warp(subd(rbox(1.06, .11, .42, .045, 3, (0, -.985, .84), .14), 1), lambda x, y, z: (x, y-.10*(z-.64), z)), seat, 'vinyl', smooth=60)
    V.add(bevel(rbox(1.08, .05, .22, .01, 2, (0, -.50, .44))), inner, 'paint')
    V.add(subd(rbox(.44, .34, .11, .045, 3, (0, .10, .635)), 1), seat, 'vinyl', smooth=60); V.add(bevel(rbox(.40, .34, .24, .03, 3, (0, .10, .46))), inner, 'paint')
    V.add(tube([(-.555, -.16, .36), (-.555, -.16, .98), (.555, -.16, .98), (.555, -.16, .36)], .014, 8, smooth=5), inner if not cage else cage, 'worn')
    # --- front cowl: loft from the dash edge to the nose
    S = []
    for f in [i/12 for i in range(13)]:
        y = .50+.565*math.sin(f*1.5708); w = .60*(1-f**3.2*.66); top = .93-.30*f**2.6; bot = .33+.06*f; ring = []
        for k in range(23):
            q = math.pi*k/22; cx, cz = math.cos(q), math.sin(q); e = .40; ring.append(Vector((math.copysign(abs(cx)**e, cx)*w, y+.055*cz*(1-f)-.02*abs(cx)*f, bot+(top-bot)*abs(cz)**e)))
        S.append(ring)
    c = loft(S); c = cut(solid(c, .012), cyl(.285, .30, (0, 1.0, .22), 'x', 40)); V.add(bevel(c, .004, 2, 50), body, 'paint', smooth=45)
    nz = [Vector((math.copysign(abs(math.cos(q))**.7, math.cos(q))*.20, 1.062+.035*(1-abs(math.cos(q))**2), .392+.235*abs(math.sin(q))**.50)) for q in [math.pi*k/22 for k in range(23)]]
    V.add(solid(loft([nz, [Vector((p.x*.5, p.y+.05, .40+(p.z-.385)*.5)) for p in nz], [Vector((0, 1.17, .42)) for p in nz]]), .006), body, 'paint', smooth=60)
    if headlamps == 2:
        for sx in (-1, 1): lamp(V, (sx*.265, 1.03, .60), .068, 'lampw', '#dfe3e6', 'y', .05, 1); lamp(V, (sx*.43, .93, .60), .03, 'lampa', '#202225', 'y', .04, 1)
    else:
        lamp(V, (0, 1.105, .60), .082, 'lampw', '#dfe3e6', 'y', .055, 1)
        for sx in (-1, 1): lamp(V, (sx*.38, .965, .60), .03, 'lampa', '#202225', 'y', .04, 1)
    V.add(bevel(rbox(1.08, .16, .10, .03, 3, (0, .47, .88))), '#1b1d20', 'black'); V.add(bevel(rbox(.17, .05, .10, .02, 3, (0, .46, .965))), '#121315', 'black')
    # --- windscreen
    fr = [(-.555, .535, .925), (-.50, .60, 1.50), (.50, .60, 1.50), (.555, .535, .925)]
    fr = [(-.560, .545, .93), (-.515, .455, 1.52), (.515, .455, 1.52), (.560, .545, .93)]
    V.add(tube(fr, .020, 10, closed=True), body, 'paint'); V.add(loft([[Vector(fr[0]), Vector(fr[3])], [Vector(fr[1]), Vector(fr[2])]]), '#9fb4b4', 'glass', 'glass')
    V.add(tube([(.0, .575, .94), (.17, .52, 1.27)], .006, 6), '#111', 'black')
    for sx in (-1, 1): V.add(tube([(sx*.565, .53, .97), (sx*.70, .60, 1.05), (sx*.72, .60, 1.10)], .007, 6, smooth=4), '#111', 'black'); V.add(bevel(rbox(.115, .028, .135, .025, 3, (sx*.735, .60, 1.16))), '#15171a', 'black'); V.add(rbox(.095, .004, .115, .02, 3, (sx*.735, .584, 1.16)), '#b9c4c8', 'chrome')
    # --- canvas hood
    prof = spline([(.50, 1.525), (.30, 1.635), (-.10, 1.690), (-.60, 1.690), (-1.00, 1.640), (-1.19, 1.50), (-1.275, 1.22), (-1.305, .95)], 40); S = []
    for i, p in enumerate(prof):
        t = i/39; w = .545+.075*min(1, t*2.2); back = max(0, (t-.66)/.34); ring = []
        nrm = Vector((0, -math.sin(back*1.35), math.cos(back*1.35))); drop = .13*(1-back)
        for k in range(15):
            u = -1+2*k/14; e = abs(u)**5; rib = .010*math.sin(t*math.pi*6)**2*(1-abs(u)**6) if hood_ribs else 0
            ring.append(Vector((math.copysign(min(1, abs(u)*1.03)**.92, u)*w, p[0], p[1]))-nrm*(e*(.055+drop*.45)+rib)+Vector((0, .06*e*back, 0)))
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
    V.add(h, hood, 'canvas', smooth=55)
    for sx in (-1, 1):  # rear quarter curtains
        q = [(sx*.618, -.44, 1.575), (sx*.618, -.98, 1.555), (sx*.622, -1.17, 1.40), (sx*.626, -1.245, .95), (sx*.632, -.50, .95)]
        V.add(bevel(poly(q, -sx*.012), .004), hood, 'canvas'); V.add(tube(q[-1:]+q[:1], .010, 6), hood, 'canvas')
        V.add(tube([(sx*.555, .47, 1.50), (sx*.605, .0, 1.565), (sx*.612, -.44, 1.572)], .015, 8, smooth=5), hood, 'canvas')
        V.add(tube([(sx*.600, -.16, .37), (sx*.606, -.16, 1.55)], .017, 10), trim if not cage else cage, 'worn')
        V.add(tube([(sx*.61, -.47, .95), (sx*.612, -.45, 1.57)], .015, 8), trim, 'black')
    for y, z in ((-.12, 1.703), (-.62, 1.706)): V.add(tube([(-.57, y, z-.075), (-.40, y, z-.012), (0, y, z), (.40, y, z-.012), (.57, y, z-.075)], .011, 6, smooth=4), hood, 'canvas')
    # --- cage doors (Bangladesh)
    if cage:
        for sx in (-1, 1):
            x = sx*.622
            for ya, yb in ((-.445, -.175), (-.145, .42)):
                zt = 1.50; V.add(tube([(x, ya, .42), (x, ya, zt), (x, yb, zt), (x, yb, .42)], .0115, 8, closed=True), cage, 'worn')
                n = 5 if yb-ya < .3 else 9
                for i in range(1, n): V.add(tube([(x, ya+(yb-ya)*i/n, .98), (x, ya+(yb-ya)*i/n, zt)], .0048, 6), cage, 'worn')
                for z in (.98, 1.15, 1.32): V.add(tube([(x, ya, z), (x, yb, z)], .0062, 6), cage, 'worn')
                V.add(poly([(x, ya, .43), (x, yb, .43), (x, yb, .97), (x, ya, .97)], .004), body, 'paint')
        for i in range(-5, 6): V.add(tube([(i*.1, -.16, .98), (i*.1, -.16, 1.60)], .0045, 6), cage, 'worn')
        for z in (1.18, 1.40): V.add(tube([(-.6, -.16, z), (.6, -.16, z)], .0065, 6), cage, 'worn')
    front_end(V, 1.0, .205, body, headlamps); wheel(V, 'wheel_l', -.555, -1.0, .205, .092, side=-1); wheel(V, 'wheel_r', .555, -1.0, .205, .092, side=1)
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
def kaalipeeli(V): re_body(V, '#15171a', '#e3a51b', '#101112', name='kaalipeeli', headlamps=1, stripe='#e3a51b', seat='#6b1a17', inner='#1d1f22'); d_re(V, '#b99a63', '#654c3f', trouser='#b08f58')
def keke(V):       re_body(V, '#e9b412', '#17181a', '#17181a', name='keke', stripe='#1c7a45', seat='#1f2226', inner='#b98d10'); d_re(V, '#e8e6df', '#4a3428', cap='#2f5f8f')
def mombasa(V):    re_body(V, '#1f5fa8', '#17181a', '#101316', name='mombasa', stripe='#e9c21c', seat='#1c1e22', inner='#17406f', headlamps=2); d_re(V, '#c9402f', '#4e382b', cap='#e9e5da'); roof_rack(V)
def bajaj_et(V):   re_body(V, '#2a6fc2', '#e8e7e1', '#15181b', name='bajaj_et', stripe='#e8e7e1', seat='#22262b', inner='#1d4f8c'); d_re(V, '#5d6b52', '#6a4a37', scarf='#efece2')
def roof_rack(V):
    for sx in (-1, 1): V.add(tube([(sx*.46, .20, 1.73), (sx*.46, -.95, 1.73)], .012, 8), '#22252a', 'black')
    for y in (.18, -.18, -.55, -.93): V.add(tube([(-.46, y, 1.73), (.46, y, 1.73)], .010, 8), '#22252a', 'black')
    V.add(warp(subd(rbox(.60, .42, .20, .07, 4, (0, -.35, 1.835), .1), 1), lambda x, y, z: (x+.01*math.sin(y*22), y, z+.012*math.sin(x*17+y*9))), '#b8a27a', 'cloth')
    V.add(tube([(-.33, -.35, 1.74), (-.20, -.35, 1.945), (.20, -.35, 1.945), (.33, -.35, 1.74)], .008, 6, smooth=5), '#1f5fa8', 'cloth')

def bangkok(V):
    """Thai pattern: 3.3 x 1.46 x 1.88 m, 12 inch wheels, open chrome frame, high bench, curved roof with a lit sign."""
    B, Y, CH = '#1c4fa3', '#e8b51e', '#dfe3e6'; ya, yf, r = -1.02, 1.20, .262
    V.add(bevel(rbox(1.06, 2.05, .06, .02, 2, (0, -.18, .42))), '#17191b', 'black')
    tub = rbox(1.40, .98, .46, .10, 6, (0, -1.0, .68), .08); tub = cut(tub, *[cyl(.33, .36, (sx*.62, ya, .27), 'x', 44) for sx in (-1, 1)], rbox(1.18, .84, .5, .08, 4, (0, -.87, .84)), rbox(1.6, .3, .6, 0, 1, (0, -.44, .78)))
    V.add(bevel(tub, .008, 2, 45), B, 'paint', smooth=38)
    for sx in (-1, 1): V.add(bevel(rbox(.08, 1.15, .13, .03, 3, (sx*.60, .02, .44))), B, 'paint'); V.add(tube([(sx*.645, -.55, .505), (sx*.645, .58, .505)], .012, 8), CH, 'chrome')
    # curved front apron
    S = []
    for f in [i/10 for i in range(11)]:
        y = .60+.62*f; w = .62*(1-f**2*.62); top = 1.0-.34*f**1.5; ring = []
        for k in range(21): q = math.pi*k/20; cx, cz = math.cos(q), math.sin(q); ring.append(Vector((math.copysign(abs(cx)**.55, cx)*w, y, .42+(top-.42)*abs(cz)**.55)))
        S.append(ring)
    V.add(cut(solid(loft(S), .012), cyl(.345, .34, (0, yf, .27), 'x', 44)), B, 'paint', smooth=45)
    lamp(V, (0, 1.235, .74), .098, 'lampw', CH, 'y', .06, 1)
    for sx in (-1, 1): lamp(V, (sx*.30, 1.06, .72), .06, 'lampw', CH, 'y', .05, 1); lamp(V, (sx*.42, .92, .70), .035, 'lampa', CH, 'y', .04, 1)
    # frame posts and hand rails
    for sx in (-1, 1):
        V.add(tube([(sx*.60, .60, 1.0), (sx*.60, .52, 1.62)], .019, 12), CH, 'chrome'); V.add(tube([(sx*.63, -.42, .5), (sx*.63, -.42, 1.64)], .019, 12), CH, 'chrome'); V.add(tube([(sx*.65, -1.38, .88), (sx*.63, -1.34, 1.64)], .019, 12), CH, 'chrome')
        V.add(tube([(sx*.665, -.46, .90), (sx*.675, -.52, 1.04), (sx*.675, -1.30, 1.04), (sx*.665, -1.38, .90)], .016, 12, smooth=6), CH, 'chrome')
        V.add(tube([(sx*.63, -.42, 1.12), (sx*.63, .10, 1.12)], .012, 8), CH, 'chrome')
    V.add(tube([(-.66, -1.40, 1.04), (-.60, -1.475, 1.04), (.60, -1.475, 1.04), (.66, -1.40, 1.04)], .017, 12, smooth=6), CH, 'chrome')
    for i in range(-4, 5): V.add(tube([(i*.13, -1.475, .905), (i*.13, -1.475, 1.04)], .008, 8), CH, 'chrome')
    # windscreen
    fr = [(-.58, .615, 1.0), (-.565, .535, 1.58), (.565, .535, 1.58), (.58, .615, 1.0)]; V.add(tube(fr, .018, 10, closed=True), CH, 'chrome'); V.add(loft([[Vector(fr[0]), Vector(fr[3])], [Vector(fr[1]), Vector(fr[2])]]), '#9fb4b4', 'glass', 'glass')
    # roof: thin crowned shell with rolled edge
    S = []
    for i in range(25):
        t = i/24; y = .80-2.34*t; z = 1.79-.10*(2*t-1)**4-.02*(2*t-1)**2; w = .72-.06*abs(2*t-1)**3; S.append([Vector((w*math.copysign(abs(u)**.95, u), y, z-.075*abs(u)**3.2)) for u in [-1+2*k/16 for k in range(17)]])
    V.add(solid(loft(S), .03), Y, 'vinyl', smooth=50); V.add(solid(warp(loft(S), lambda x, y, z: (x*.985, y*.99, z-.032)), .004), '#7f1f1b', 'vinyl', smooth=50)
    ed = [S[0][k] for k in range(17)]+[s[16] for s in S[1:]]+[S[-1][k] for k in range(15, -1, -1)]+[s[0] for s in S[-2:0:-1]]; V.add(tube(ed, .016, 8, closed=True), CH, 'chrome')
    # roof sign, lit
    V.add(bevel(rbox(.62, .10, .15, .03, 3, (0, -1.36, 1.835)), .004), '#e9e5da', 'paint'); V.add(bevel(rbox(.58, .12, .11, .03, 3, (0, .62, 1.80)), .004), '#e9e5da', 'lampw')
    # seats
    V.add(subd(rbox(1.14, .50, .17, .06, 3, (0, -.80, .84)), 1), '#a4201c', 'vinyl', smooth=60); V.add(warp(subd(rbox(1.14, .13, .40, .05, 3, (0, -1.17, 1.05), .13), 1), lambda x, y, z: (x, y-.16*(z-.86), z)), '#a4201c', 'vinyl', smooth=60)
    for i in range(-3, 4): V.add(rbox(.010, .012, .36, .003, 1, (i*.155, -1.105, 1.05)), '#e8b51e', 'vinyl')
    V.add(subd(rbox(.50, .38, .12, .05, 3, (0, .10, .80)), 1), '#a4201c', 'vinyl', smooth=60); V.add(bevel(rbox(.44, .36, .36, .03, 3, (0, .10, .58))), '#17191b', 'black')
    # tail: lamp clusters, bumper, flaps
    for sx in (-1, 1):
        V.add(bevel(rbox(.27, .035, .115, .02, 3, (sx*.485, -1.492, .755))), CH, 'chrome')
        for i, (k, rr) in enumerate((('lampr', .042), ('lampa', .036), ('lampw', .030))): lamp(V, (sx*(.575-i*.092), -1.505, .755), rr, k, CH)
        V.add(bevel(rbox(.20, .014, .26, .01, 2, (sx*.60, -1.40, .33))), '#111214', 'rubber'); V.add(tube([(sx*.30, -.6, .36), (sx*.52, ya, .27)], .03, 8), '#1b1c1e', 'black')
        a = lathe([(-.14, .335), (.05, .335)], (sx*.60, ya, .27), 'x', 44); V.add(cull(solid(a, .008), lambda x, y, z: z < .30), '#101112', 'black')
    V.add(tube([(-.70, -1.30, .52), (-.70, -1.56, .52), (.70, -1.56, .52), (.70, -1.30, .52)], .021, 12, smooth=6), CH, 'chrome'); V.add(tube([(-.42, -1.56, .52), (-.42, -1.565, .42), (.42, -1.565, .42), (.42, -1.56, .52)], .016, 10, smooth=6), CH, 'chrome')
    V.add(bevel(rbox(.42, .5, .28, .04, 3, (0, -1.02, .40))), '#2b2d2f', 'steel'); V.add(cyl(.05, .42, (.30, -1.30, .335), 'y', 18), '#8d8f91', 'chrome')
    front_end(V, yf, r, B, 1, B, .62, 1.06, .33); wheel(V, 'wheel_l', -.62, ya, r, .155, side=-1, rim='#e3e6e8'); wheel(V, 'wheel_r', .62, ya, r, .155, side=1, rim='#e3e6e8')
    person(V, (0, .06, .905), [(-.29, .575, 1.08), (.29, .575, 1.08)], [(-.18, .50, .455), (.18, .50, .455)], '#d8d2c0', '#2e3640', '#8c6c54', lean=.10, scale=.98)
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
        for y, z0 in ((-1.40, 1.02), (-.50, .44), (.50, .95)): V.add(tube([(sx*.560, y, z0), (sx*.555, y, 1.68)], .014, 10), CH, 'chrome')
        V.add(tube([(sx*.575, -1.40, 1.12), (sx*.575, -.52, 1.12)], .012, 8), CH, 'chrome')
        a = lathe([(-.09, .29), (.06, .29)], (sx*.50, ya, .235), 'x', 40); V.add(cull(solid(a, .006), lambda x, y, z: z < .27), '#101112', 'black')
        V.add(bevel(rbox(.09, .04, .19, .02, 3, (sx*.51, -1.475, .585))), '#202225', 'black'); lamp(V, (sx*.51, -1.487, .63), .034, 'lampr'); lamp(V, (sx*.51, -1.487, .55), .027, 'lampa'); V.add(bevel(rbox(.15, .012, .19, .008, 2, (sx*.49, -1.36, .26))), '#111214', 'rubber')
    # benches face each other, plus driver's
    for y, by, dz in ((-1.20, -1.38, 0), (-.42, -.25, 0)): V.add(subd(rbox(1.02, .32, .11, .045, 3, (0, y, .70)), 1), '#23416b', 'vinyl', smooth=60); V.add(subd(rbox(1.02, .07, .30, .03, 3, (0, by, .93)), 1), '#23416b', 'vinyl', smooth=60)
    V.add(bevel(rbox(.98, .30, .27, .02, 2, (0, -.42, .52))), B, 'paint'); V.add(bevel(rbox(.98, .28, .24, .02, 2, (0, -1.22, .54))), '#1a1c1e', 'black')
    V.add(subd(rbox(.62, .30, .11, .045, 3, (0, .10, .70)), 1), '#23416b', 'vinyl', smooth=60); V.add(bevel(rbox(.56, .28, .24, .02, 2, (0, .10, .53))), B, 'paint')
    # front apron: folded sheet
    S = []
    for f in [i/8 for i in range(9)]:
        y = .52+.55*f; w = .55*(1-f**1.8*.60); top = .96-.24*f**1.3; ring = []
        for k in range(21): q = math.pi*k/20; cx, cz = math.cos(q), math.sin(q); ring.append(Vector((math.copysign(abs(cx)**.42, cx)*w, y, .42+(top-.42)*abs(cz)**.42)))
        S.append(ring)
    V.add(cut(solid(loft(S), .010), cyl(.30, .30, (0, yf, .235), 'x', 40)), B, 'paint', smooth=45); lamp(V, (0, 1.095, .70), .078, 'lampw', '#dfe3e6', 'y', .05, 1)
    for sx in (-1, 1): lamp(V, (sx*.31, .955, .66), .032, 'lampa', '#202225', 'y', .04, 1)
    fr = [(-.52, .535, .96), (-.515, .50, 1.60), (.515, .50, 1.60), (.52, .535, .96)]; V.add(tube(fr, .016, 10, closed=True), CH, 'chrome'); V.add(loft([[Vector(fr[0]), Vector(fr[3])], [Vector(fr[1]), Vector(fr[2])]]), '#9fb4b4', 'glass', 'glass')
    # roof: flat vinyl over bows, scalloped fringe
    S = []
    for i in range(23):
        t = i/22; y = .74-2.30*t; z = 1.755-.05*(2*t-1)**6; S.append([Vector((.62*u, y, z-.045*abs(u)**4)) for u in [-1+2*k/14 for k in range(15)]])
    V.add(solid(loft(S), .028), '#1f5f86', 'vinyl', smooth=50)
    ed = [S[0][k] for k in range(15)]+[s[14] for s in S[1:]]+[S[-1][k] for k in range(13, -1, -1)]+[s[0] for s in S[-2:0:-1]]; V.add(tube(ed, .013, 8, closed=True), CH, 'chrome')
    for ex, ey, n, ax in ((None, -1.565, 16, 'x'),):
        for i in range(n): x = -.60+1.20*(i+.5)/n; V.add(poly([(x-.036, ey, 1.70), (x+.036, ey, 1.70), (x+.030, ey-.004, 1.645), (x, ey-.006, 1.622), (x-.030, ey-.004, 1.645)], .004, (0, 1, 0)), ('#e8b51e', '#b3261f')[i % 2], 'cloth')
    V.add(tube([(-.55, -1.30, .45), (-.55, -1.525, .45), (.55, -1.525, .45), (.55, -1.30, .45)], .017, 12, smooth=6), CH, 'chrome')
    front_end(V, yf, r, B, 1, B, .56, 1.0, .29); wheel(V, 'wheel_l', -.515, ya, r, .095, side=-1); wheel(V, 'wheel_r', .515, ya, r, .095, side=1)
    person(V, (0, .06, .80), [(-.25, .515, 1.015), (.25, .515, 1.015)], [(-.17, .46, .44), (.17, .46, .44)], '#d9d4c6', '#5c6f8a', '#6f5340', lean=.10, scale=.97, scarf='#a8322b')
    decal(V, 'plate', uv('easybike', 'plate'), [(-.14, -1.4745, .60), (.14, -1.4745, .60), (.14, -1.4745, .515), (-.14, -1.4745, .515)]); decal(V, 'slogan', uv('easybike', 'slogan'), [(-.48, -1.4845, 1.0), (.48, -1.4845, 1.0), (.48, -1.4845, .81), (-.48, -1.4845, .81)]); decal(V, 'art', uv('easybike', 'art'), [(-.17, -1.4745, .77), (.17, -1.4745, .77), (.17, -1.4745, .63), (-.17, -1.4745, .63)])
    for sx in (-1, 1): decal(V, 'side', uv('easybike', 'side'), [(sx*.578, -1.36 if sx > 0 else -.72, .90), (sx*.578, -.72 if sx > 0 else -1.36, .90), (sx*.578, -.72 if sx > 0 else -1.36, .78), (sx*.578, -1.36 if sx > 0 else -.72, .78)])

def chhakda(V):
    """Gujarat chhakda: motorcycle front half and thumper engine, painted timber cart behind. About 3.2 x 1.45 x 1.75 m."""
    G, R_, Y, CH = '#1f7a6a', '#b5291f', '#e6ad22', '#dfe3e6'; ya, yf, r = -1.02, 1.18, .285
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
    V.add(bevel(rbox(.24, .34, .24, .05, 4, (0, .46, .42))), '#8d9094', 'steel'); V.add(lathe([(-.10, .10), (-.12, .13), (-.12, .02)], (-.02, .46, .42), 'x', 28), '#b9bec2', 'chrome'); V.add(cyl(.165, .05, (.17, .46, .42), 'x', 36), '#3a3d40', 'steel')
    for i in range(8): V.add(rbox(.20-.006*i, .20-.006*i, .012, .004, 1, (0, .50, .565+i*.024)), '#9ea3a7', 'steel')
    V.add(tube([(0, .28, .72), (0, .82, .84), (0, .96, .72)], .024, 10, smooth=4), '#16181a', 'black'); V.add(tube([(0, .30, .42), (0, -.10, .56)], .03, 10), '#16181a', 'black'); V.add(tube([(.12, .62, .55), (.16, .66, .36), (.18, .20, .30), (.20, -.60, .36)], .024, 12, smooth=5), CH, 'chrome')
    for sx in (-1, 1):  # front fork
        V.add(tube([(sx*.085, yf, r), (sx*.085, yf-.19, .84)], .022, 12), CH, 'chrome', 'fork'); V.add(tube([(sx*.085, yf-.02, r+.06), (sx*.085, yf-.10, .55)], .031, 12), '#16181a', 'black', 'fork')
    wheel(V, 'wheel_f', 0, yf, r, .095, '#d5d8da'); V.pivot['fork'] = (0, yf-.12, 0)
    g = [[Vector((sx*.066, yf+math.cos(q)*(r+.04), r+math.sin(q)*(r+.04)-abs(sx)*.02)) for sx in (-1, -.5, 0, .5, 1)] for q in [math.radians(-10+k*11) for k in range(17)]]; V.add(solid(loft(g), .006), '#5b1512', 'paint', 'fork', 60)
    lamp(V, (0, yf-.10, .90), .105, 'lampw', CH, 'y', .06, 1, 'fork'); V.add(lathe([(-.15, .03), (-.12, .08), (-.03, .107), (.0, .107)], (0, yf-.10, .90), 'y', 28), '#5b1512', 'paint', 'fork')
    V.add(tube([(-.37, .70, 1.05), (-.30, .82, 1.06), (-.09, .95, .98), (.09, .95, .98), (.30, .82, 1.06), (.37, .70, 1.05)], .0125, 10, smooth=6), CH, 'chrome', 'fork')
    for sx in (-1, 1): V.add(tube([(sx*.385, .675, 1.049), (sx*.325, .785, 1.058)], .0175, 12), '#15171a', 'rubber', 'fork'); V.add(tube([(sx*.30, .80, 1.06), (sx*.36, .84, 1.22)], .006, 6), CH, 'chrome', 'fork'); V.add(lathe([(-.012, .055), (.0, .06), (.02, .04), (.028, .0001)], (sx*.375, .84, 1.27), 'y', 22), CH, 'chrome', 'fork')
    for sx in (-1, 1):
        for i in range(5): V.add(tube([(sx*.39, .675, 1.045), (sx*(.395+.012*i), .66-.01*i, .93-.012*i)], .0035, 5), ('#e6ad22', '#b5291f', '#1f7a6a')[i % 3], 'cloth', 'fork')
    wheel(V, 'wheel_l', -.62, ya, r, .13, '#b5291f', side=-1); wheel(V, 'wheel_r', .62, ya, r, .13, '#b5291f', side=1)
    person(V, (0, .07, .905), [(-.355, .725, 1.065), (.355, .725, 1.065)], [(-.25, .42, .33), (.25, .42, .33)], '#ece8dc', '#e4dfd0', '#654c3f', lean=.14, scale=1.0, cap='#b5291f')
    decal(V, 'plate', uv('chhakda', 'plate'), [(-.17, -1.682, .645), (.17, -1.682, .645), (.17, -1.682, .555), (-.17, -1.682, .555)]); decal(V, 'slogan', uv('chhakda', 'slogan'), [(-.46, -1.6735, .888), (.46, -1.6735, .888), (.46, -1.6735, .772), (-.46, -1.6735, .772)])
    for sx in (-1, 1): decal(V, 'side', uv('chhakda', 'side'), [(sx*.6825, -1.50 if sx > 0 else -.60, .872), (sx*.6825, -.60 if sx > 0 else -1.50, .872), (sx*.6825, -.60 if sx > 0 else -1.50, .788), (sx*.6825, -1.50 if sx > 0 else -.60, .788)])

ALL = dict(cng=cng, easybike=easybike, kaalipeeli=kaalipeeli, chhakda=chhakda, bangkok=bangkok, keke=keke, mombasa=mombasa, bajaj_et=bajaj_et)
