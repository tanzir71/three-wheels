"""blender --background --python more.py -- <out folder> [folk|litter|extras|lite]   Everything milestone 2 to 7 adds: people, animals, cargo and a bus (folk.glb), what lies beside the road (litter.glb),
the twelve things to hang on a tuktuk (extras.glb) and light copies of the eight tuktuks for traffic (lite.glb). Built with the tuktuk kit, front is +Z in the game.
Folk are dressed in the shader: Mat.a says which cloth a face belongs to (.3 top, .4 below, .5 skin, .6 scarf or cap, .7 hair), Mat.g which part moves (.25 right arm or legs A or wings, .5 legs B, .75 head)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'tuktuks')); sys.argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
from kit import *
import kit
from tuktuks import person
OUT = sys.argv[0]; WANT = sys.argv[1:] or ['folk', 'litter', 'extras', 'lite']
SURF.update(thatch=(.95, 0, 0, .04), plaster=(.9, 0, 0, .08), rock=(.85, 0, .1, .12), plank=(.8, 0, 0, .16), tin=(.45, .6, 0, 0))
rnd = random.Random(11); R = rnd.uniform
ZONE = {'#010101': .3, '#020202': .4, '#030303': .5, '#040404': .6, '#050505': .7}; TOP, LOW, SKIN, SCARF, HAIR = ZONE
class Folk(Veh):
    part = 0
    def add(s, ob, col, surf='cloth', group='body', smooth=180):
        if col in ZONE or s.part: SURF['_f'] = (.8, s.part, 0, ZONE.get(col, 0)); return super().add(ob, '#ffffff' if col in ZONE else col, '_f', 'body', smooth)
        return super().add(ob, col, surf, 'body', smooth)
def ball(at, r, seg=(14, 10), f=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1)
    for v in bm.verts: x, y, z = v.co; q = (x*r[0], y*r[1], z*r[2]); v.co = Vector(f(*q) if f else q)+Vector(at)
    return new('ball', bm)
def limb(V, P, rad, col, seg=10): V.add(tube(P, lambda t: rad[0]+(rad[1]-rad[0])*min(1, t*2) if t < .5 else rad[1]+(rad[2]-rad[1])*(t*2-1), seg, smooth=4), col)
def head(V, hd, s=1, scarf=False, cap=False, turban=False):
    old = V.part; V.part = .75; hd = Vector(hd)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1)
    for v in bm.verts: x, y, z = v.co; j = 1-.20*max(0, -z)**1.2; v.co = hd+Vector((x*.076*s*j, (y*.098+.012*max(0, -z)*max(0, y))*s, z*.118*s))
    V.add(new('head', bm), SKIN); V.add(ball(hd+Vector((0, .098*s, -.012*s)), (.013*s, .020*s, .022*s), (8, 6)), SKIN)
    for sx in (-1, 1): V.add(ball(hd+Vector((sx*.030*s, .086*s, .016*s)), (.010*s, .010*s, .007*s), (8, 6)), '#17110d'); V.add(rbox(.030*s, .010*s, .006*s, .002, 1, hd+Vector((sx*.031*s, .089*s, .036*s))), HAIR); V.add(rbox(.016*s, .034*s, .054*s, .006, 1, hd+Vector((sx*.077*s, -.006, -.008))), SKIN) if not scarf else None
    V.add(rbox(.036*s, .010*s, .007*s, .003, 1, hd+Vector((0, .090*s, -.050*s))), '#6b3a30')
    if scarf:   # a cloth over the hair, falling behind the shoulders
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.y > .52-.30*max(0, c.z) and c.z < .80)(f.calc_center_median())], context='FACES')
        for v in bm.verts: x, y, z = v.co; v.co = hd+Vector((x*.098*s*(1+.10*max(0, -z)), y*.118*s-.008, z*.136*s))
        V.add(solid(new('scarf', bm), .008, 0), SCARF); V.part = 0
        V.add(solid(loft([[hd+Vector((math.sin(q)*(.10+.12*t**.7)*s, (-math.cos(q)*(.10+.045*t)-.01)*s, (-.09-.42*t+.015*math.sin(q*7))*s)) for q in [-1.9+3.8*k/16 for k in range(17)]] for t in (0, .25, .5, .75, 1)]), .010, 0), SCARF)
    else:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=1); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.z < .12-.75*max(0, -c.y)+(.55 if c.y > .45 else 0))(f.calc_center_median())], context='FACES')
        for v in bm.verts: x, y, z = v.co; v.co = hd+Vector((x*.083*s, y*.106*s-.004, z*.126*s+.002))
        V.add(solid(new('hair', bm), .008, 0), SCARF if cap else HAIR)
        if turban:
            for k in range(4): V.add(tube([hd+Vector((math.cos(q)*(.088-.006*k)*s, math.sin(q)*(.108-.008*k)*s-.006, (.045+.024*k+.014*math.sin(q+k*1.3))*s)) for q in [2*math.pi*j/14 for j in range(14)]], .021*s, 7, closed=True), SCARF)
    V.part = old
def stand(V, low='trouser', scarf=False, cap=False, turban=False, s=1.0, long_top=False, carry=None):
    H = Vector((0, 0, .93*s)); nk = Vector((0, .0, 1.455*s)); rings = []
    for f, w, d in ((-.55 if long_top else -.10, .200 if long_top else .176, .145 if long_top else .126), (0, .172, .128), (.12, .172, .128), (.3, .156, .114), (.52, .170, .120), (.72, .194, .120), (.86, .184, .106), (.95, .11, .08), (1.0, .064, .062)):
        c = H.lerp(nk, f); rings.append([c+Vector((math.copysign(abs(math.cos(q))**.82, math.cos(q))*w*s, math.sin(q)*d*s*(1+(.05*math.sin(q*9) if f < 0 and long_top else 0)), 0)) for q in [2*math.pi*k/18 for k in range(18)]])
    V.add(loft(rings, closed=True, cap=True), TOP)
    if low == 'skirt':   # to the ankle, with folds
        V.add(loft([[Vector((math.cos(q)*w*(1+.055*t*math.sin(q*8+t*2)), math.sin(q)*w*.80*(1+.055*t*math.cos(q*7)), z))*s for q in [2*math.pi*k/32 for k in range(32)]] for t, z, w in ((0, .99, .165), (.2, .84, .185), (.5, .55, .200), (.8, .28, .222), (1, .07, .240))], closed=True), LOW)
    elif low == 'lungi': V.add(loft([[Vector((math.cos(q)*w*(1+.05*t*math.sin(q*6)), math.sin(q)*w*.74+(.03*t if math.sin(q) > .6 else 0), z))*s for q in [2*math.pi*k/28 for k in range(28)]] for t, z, w in ((0, .99, .165), (.3, .75, .178), (.7, .45, .176), (1, .22, .182))], closed=True), LOW)
    for sx in (-1, 1):
        if low == 'trouser': limb(V, [Vector((sx*.088, 0, .96))*s, Vector((sx*.096, .012, .52))*s, Vector((sx*.102, -.012, .10))*s], (.092*s, .070*s, .058*s), LOW, 12)
        elif low == 'lungi': limb(V, [Vector((sx*.09, 0, .40))*s, Vector((sx*.10, -.01, .06))*s], (.046*s, .044*s, .034*s), SKIN)
        V.add(rbox(.082*s, .225*s, .055*s, .024, 2, Vector((sx*.10, .045, .030))*s), '#3a2b20' if sx < 0 else '#3b2c21')
        V.part = .25 if sx > 0 else 0; sh = Vector((sx*.180, 0, 1.375))*s   # the right arm hangs from (.18, 0, 1.375) and is lifted in the shader
        el = Vector((sx*.232, -.035, 1.10))*s; hn = Vector((sx*.226, .055, .86))*s
        if carry and sx < 0: el = Vector((sx*.250, -.02, 1.12))*s; hn = Vector((sx*.10, .24, 1.10))*s
        limb(V, [sh+Vector((-sx*.05, 0, .012)), sh, sh.lerp(el, .62)], (.060*s, .066*s, .060*s), TOP); limb(V, [sh.lerp(el, .55), el, el.lerp(hn, .95)], (.042*s, .039*s, .026*s), SKIN); V.add(ball(hn+Vector((0, .006, -.03))*s, (.026*s, .042*s, .058*s), (8, 6)), SKIN); V.part = 0
    V.add(tube([nk-Vector((0, 0, .03*s)), nk+Vector((0, .010, .075))*s if False else nk+Vector((0, .012*s, .08*s))], .050*s, 10, cap=False), SKIN); head(V, nk+Vector((0, .018*s, .152*s)), s, scarf, cap, turban)
    if carry == 'bag': V.add(rbox(.30*s, .12*s, .24*s, .03, 2, Vector((0, .27, 1.0))*s), '#7a5535')
    if carry == 'basket': basket(V, Vector((0, .27, 1.02))*s)
def basket(V, at, eggs=True):
    V.add(lathe([(0, .0001), (0, .12), (.10, .165), (.14, .170), (.14, .150), (.02, .11), (.02, .0001)], at, 'z', 16), '#b08a4e'); [V.add(tube([Vector(at)+Vector((math.cos(q)*(.126+.30*z), math.sin(q)*(.126+.30*z), z)) for q in [2*math.pi*j/12 for j in range(12)]], .006, 4, closed=True), '#8a6a38') for z in (.03, .065, .10)]
    if eggs: [V.add(ball(Vector(at)+Vector((math.cos(a)*r, math.sin(a)*r, z)), (.026, .026, .034), (8, 6)), '#efe6d6') for a, r, z in [(i*1.05, .085, .10) for i in range(6)]+[(i*2.1+.5, .036, .125) for i in range(3)]]
# ------------------------------------------------------------------ people
def man(V): stand(V)
def lungi(V): stand(V, 'lungi', cap=False)
def long_shirt(V): stand(V, 'trouser', turban=True, long_top=True)
def woman(V): stand(V, 'skirt', scarf=True, s=.95)
def seller(V): stand(V, 'skirt', scarf=True, s=.95, carry='basket')
def pupil(V): stand(V, 'trouser', s=.74); V.add(rbox(.22, .11, .28, .04, 2, (0, -.15, .90)), '#2b5d8f')
def seated(V, scarf=False, cap=False, turban=False, s=1.0, skirt=False):
    person(V, (0, 0, 0), [(-.13*s, .30*s, .085*s), (.13*s, .30*s, .085*s)], [(-.13*s, .40*s, -.40*s), (.13*s, .40*s, -.40*s)], TOP, LOW, SKIN, HAIR, lean=.02, scale=s, group='body')
    # person() draws its own head; ours has a face. Take off whatever is above the neck
    L = V.groups['body']; cut_z = .625*s
    for o in list(L):
        if min(v.co.z for v in o.data.vertices) > cut_z-.10*s and max(v.co.z for v in o.data.vertices) > cut_z: L.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    head(V, (0, .055*s, .715*s), s, scarf, cap, turban)
    if skirt: V.add(loft([[Vector((math.cos(q)*w, y+math.sin(q)*.10, z+math.sin(q)*h))*s for q in [2*math.pi*k/16 for k in range(16)]] for y, z, w, h in ((-.05, .03, .19, .10), (.20, .06, .20, .11), (.38, .02, .20, .13), (.44, -.18, .19, .06), (.45, -.34, .20, .05))], closed=True), LOW)
def sit_man(V): seated(V)
def sit_old(V): seated(V, cap=True); V.add(tube([(.24, .46, -.40), (.20, .36, .16), (.17, .34, .20), (.12, .33, .19)], .011, 6, smooth=4), '#6c4a2d')
def sit_turban(V): seated(V, turban=True)
def sit_woman(V): seated(V, scarf=True, s=.95, skirt=True)
def sit_child(V): seated(V, s=.72); V.add(rbox(.20, .10, .24, .04, 2, (0, -.14, .20)), '#b5432f')
# ------------------------------------------------------------------ what they bring along. Origin on the seat
def c_eggs(V): basket(V, (0, .06, 0))
def c_sacks(V):
    for i, (x, y, z, a) in enumerate([(-.27, 0, 0, 0), (.02, .02, 0, .1), (.30, 0, 0, -.05), (-.14, -.02, .23, .05), (.18, .02, .23, -.08), (.02, 0, .46, .04)]):
        o = rbox(.31, .46, .24, .10, 4, (0, 0, .12), .11); o = warp(o, lambda a, b, c: (a*(1-.10*abs(b)/.23), b, c*(1-.16*(b/.23)**2)+.012*math.sin(a*21+b*17+i))); o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')); V.add(o, ('#cdbb93', '#c3b087', '#d6c69f')[i % 3], 'cloth', smooth=60)
def c_music(V):   # a long-necked lute, leaning
    V.add(ball((0, .10, .14), (.115, .075, .15), (16, 12)), '#8a4f22', 'wood'); V.add(tube([(0, .10, .24), (0, .02, .86)], .017, 8), '#5b3417', 'wood'); V.add(rbox(.05, .03, .12, .01, 2, (0, .0, .90)), '#5b3417', 'wood'); [V.add(tube([(sx*.012, .168, .10), (sx*.010, .04, .86)], .0016, 4), '#e8dfc8') for sx in (-1, 0, 1)]
def c_cooler(V): V.add(rbox(.34, .26, .24, .03, 3, (0, .04, .12)), '#2f77b8', 'worn', smooth=40); V.add(rbox(.355, .275, .05, .02, 2, (0, .04, .255)), '#eceae2', 'worn', smooth=40); V.add(tube([(-.15, .04, .28), (-.10, .04, .35), (.10, .04, .35), (.15, .04, .28)], .009, 6, smooth=4), '#d8d6cf')
def c_gift(V): V.add(rbox(.34, .24, .16, .01, 1, (0, .05, .08)), '#b3203a', 'paint'); V.add(rbox(.05, .245, .165, .004, 1, (0, .05, .08)), '#e8b93a', 'paint'); V.add(rbox(.345, .05, .165, .004, 1, (0, .05, .08)), '#e8b93a', 'paint'); [V.add(ball((sx*.05, .05, .18), (.05, .025, .022), (10, 6)), '#e8b93a') for sx in (-1, 1)]
def c_bag(V): V.add(rbox(.44, .18, .30, .05, 3, (0, .02, .15)), '#3f5a49', 'cloth', smooth=60); V.add(tube([(-.10, .02, .30), (-.08, .02, .38), (.08, .02, .38), (.10, .02, .30)], .010, 6, smooth=4), '#20262a')
def goat_body(V, lie=False):
    z = .24 if lie else .52; body = [[Vector((math.cos(q)*w, y, z+dz+math.sin(q)*h)) for q in [2*math.pi*k/16 for k in range(16)]] for y, w, h, dz in ((-.36, .035, .05, .06), (-.33, .10, .12, .03), (-.18, .135, .155, 0), (.05, .140, .160, -.015), (.24, .115, .150, .015), (.34, .070, .11, .07), (.40, .050, .07, .13))]
    V.add(loft(body, closed=True, cap=True), TOP); V.part = .75; limb(V, [(0, .34, z+.10), (0, .44, z+.24), (0, .50, z+.32)], (.075, .060, .052), TOP)
    V.add(loft([[Vector((math.cos(q)*w, y, zz+math.sin(q)*h)) for q in [2*math.pi*k/12 for k in range(12)]] for y, zz, w, h in ((.44, z+.36, .035, .04), (.49, z+.36, .056, .062), (.57, z+.33, .048, .052), (.66, z+.285, .034, .036), (.69, z+.275, .020, .022))], closed=True, cap=True), LOW)
    for sx in (-1, 1): V.add(tube([(sx*.028, .47, z+.40), (sx*.040, .42, z+.49), (sx*.055, .35, z+.52)], lambda t: .013-.009*t, 6, smooth=3), '#5c5347'); V.add(warp(rbox(.13, .012, .045, .005, 1), lambda x, y, zq: (sx*(.105+abs(x)*.0)+x*1.0, .475+y, z+.355+zq-.18*(sx*x+.065))), LOW); V.add(ball((sx*.050, .535, z+.355), (.008, .010, .010), (6, 5)), '#0e0b09')
    V.add(tube([(0, .60, z+.26), (0, .585, z+.20)], lambda t: .014-.010*t, 5), SCARF); V.part = 0; V.add(tube([(0, -.35, z+.10), (0, -.42, z+.17)], .022, 6), LOW)
    for sx in (-1, 1):
        for y, ph in ((.23, .25), (-.25, .5)):
            if lie: V.add(tube([(sx*.12, y, .16), (sx*.16, y+.16, .06), (sx*.12, y+.02, .035)], .024, 6, smooth=3), LOW); continue
            V.part = ph if sx > 0 else .75-ph; V.add(tube([(sx*.075, y, z-.02), (sx*.078, y+(.02 if y > 0 else -.035), .27), (sx*.078, y, .05)], lambda t: .042-.022*t, 7, smooth=3), TOP); V.add(rbox(.034, .046, .055, .008, 1, (sx*.078, y+.006, .028)), '#231d18')
    V.part = 0
def goat(V): goat_body(V)
def goat_lie(V): goat_body(V, True)
def duck(V):
    V.add(loft([[Vector((math.cos(q)*w, y, z+math.sin(q)*h)) for q in [2*math.pi*k/14 for k in range(14)]] for y, z, w, h in ((-.20, .19, .012, .010), (-.15, .165, .05, .030), (-.05, .140, .082, .066), (.05, .140, .080, .070), (.12, .155, .050, .055), (.15, .18, .030, .035))], closed=True, cap=True), TOP); V.part = .75; limb(V, [(0, .11, .16), (0, .145, .23), (0, .15, .29)], (.038, .026, .027), TOP, 8); V.add(ball((0, .165, .305), (.030, .038, .030), (10, 8)), SCARF); V.add(rbox(.026, .055, .012, .005, 1, (0, .220, .297)), '#d08a1c'); V.part = 0
    for sx in (-1, 1): V.part = .25 if sx > 0 else .5; V.add(tube([(sx*.032, 0, .09), (sx*.034, .005, .015)], .007, 5), '#d08a1c'); V.add(rbox(.045, .06, .008, .003, 1, (sx*.034, .018, .006)), '#d08a1c'); V.part = 0; V.add(loft([[Vector((sx*(.060+.028*math.sin(p)), .07-.22*t, .165+.045*math.cos(p)*(1-t)-.01)) for p in (0, .8, 1.6, 2.4)] for t in (0, .5, 1)]), LOW)
def bird(V, span, neck, legs):   # wings are flat and beat in the shader
    V.add(loft([[Vector((math.cos(q)*w, y, math.sin(q)*w*.9)) for q in [2*math.pi*k/10 for k in range(10)]] for y, w in ((-.24, .012), (-.16, .035), (-.02, .058), (.10, .050), (.16, .024))], closed=True, cap=True), TOP)
    if neck: limb(V, [(0, .14, .01), (0, .22, .085), (0, .19, .15), (0, .25, .185)], (.022, .016, .018), TOP, 7); V.add(tube([(0, .26, .185), (0, .37, .165)], lambda t: .010*(1-t)+.0015, 5), '#d9a21f')
    else: V.add(ball((0, .185, .015), (.030, .042, .030), (10, 8)), TOP); V.add(tube([(0, .22, .012), (0, .250, -.004)], lambda t: .010*(1-t)+.002, 5), '#1d1a17'); V.add(solid(loft([[Vector((x*(.03+.16*t), -.18-.20*t-(.03*abs(x) if t else 0), 0)) for x in (-1, -.5, 0, .5, 1)] for t in (0, 1)]), .004, 0), LOW)
    if legs: [V.add(tube([(sx*.018, -.14, -.02), (sx*.018, -.46, -.01)], .005, 4), '#2a2724') for sx in (-1, 1)]
    V.part = .25
    for sx in (-1, 1): V.add(solid(loft([[Vector((sx*(.03+span*t), .11-.03*t+(.05*t if t < .5 else .05*(1-t))-c*(.20-.11*t), .012)) for c in (0, .35, .7, 1)] for t in (0, .2, .4, .6, .8, 1)]), .004, 0), LOW if not neck else TOP)
    V.part = 0
def egret(V): bird(V, .46, True, True)
def kite(V): bird(V, .62, False, False)
def bus(V):       # country bus, 8.4 m. Top colour and band come from the instance
    L, W_, H0, H1 = 8.4, 2.36, .55, 2.95; o = rbox(W_, L, H1-H0, .16, 4, (0, 0, (H0+H1)/2)); arches = [cyl(.60, .5, (sx*1.10, y, .52), 'x', 28) for sx in (-1, 1) for y in (2.55, -2.35)]; V.add(cut(o, *arches), TOP, smooth=40)
    for sx in (-1, 1):
        for i in range(7): V.add(rbox(.03, .86, .72, .05, 2, (sx*1.172, 2.75-i*1.02, 2.10)), '#141c21', 'glass'); V.add(rbox(.04, .06, .74, .01, 1, (sx*1.176, 2.75-i*1.02+.05, 2.10)), '#c9cdd0', 'steel') if i % 2 else None
        V.add(rbox(.03, L-.5, .26, .02, 1, (sx*1.176, 0, 1.42)), LOW); V.add(rbox(.034, L-.7, .05, .01, 1, (sx*1.178, 0, 1.24)), '#efe9d6', 'worn')
        for y in (2.55, -2.35): V.add(lathe([(-.14, .30), (-.15, .47), (-.10, .52), (.10, .52), (.15, .47), (.14, .30), (.06, .24), (.06, .0001)] if sx > 0 else [(.14, .30), (.15, .47), (.10, .52), (-.10, .52), (-.15, .47), (-.14, .30), (-.06, .24), (-.06, .0001)], (sx*1.0, y, .52), 'x', 26), '#1a1b1d', 'rubber'); V.add(cyl(.24, .04, (sx*1.09, y, .52), 'x', 18), '#a9adb0', 'worn')
        V.add(lathe([(0, .0001), (0, .12), (.03, .11), (.06, .0001)], (sx*.86, L/2-.01, 1.02), 'y', 16), '#f1eee2', 'lampw'); V.add(rbox(.16, .03, .12, .02, 1, (sx*.92, -L/2-.005, 1.05)), '#a51d14', 'lampr'); V.add(tube([(sx*1.18, L/2-.35, 2.25), (sx*1.42, L/2+.10, 2.20)], .015, 5), '#22252a'); V.add(rbox(.16, .05, .28, .03, 1, (sx*1.44, L/2+.10, 2.08)), '#22252a')
    V.add(rbox(2.02, .03, .95, .08, 2, (0, L/2+.002, 2.02)), '#141c21', 'glass'); V.add(rbox(1.7, .03, .55, .06, 2, (0, -L/2-.002, 2.20)), '#141c21', 'glass'); V.add(rbox(1.7, .04, .24, .03, 1, (0, L/2+.004, 2.66)), '#efe9d6', 'worn'); V.add(rbox(1.3, .05, .34, .03, 1, (0, L/2+.01, 1.02)), '#24282b', 'black'); V.add(rbox(2.4, .12, .18, .04, 2, (0, L/2+.03, .66)), '#d6d9db', 'steel'); V.add(rbox(2.4, .12, .16, .04, 2, (0, -L/2-.03, .66)), '#2b2e31', 'black'); V.add(rbox(2.0, .03, .30, .02, 1, (0, -L/2-.004, 1.45)), LOW)
    for y in (-3.4, -1.7, 0, 1.7, 3.0): V.add(tube([(-1.0, y, 2.95), (-1.0, y, 3.13), (1.0, y, 3.13), (1.0, y, 2.95)], .020, 5), '#b9bdc0', 'steel')
    [V.add(tube([(x, -3.5, 3.14), (x, 3.1, 3.14)], .018, 5), '#b9bdc0', 'steel') for x in (-1, -.35, .35, 1)]
    for i in range(9): V.add(warp(rbox(R(.5, .8), R(.5, .9), R(.25, .5), .10, 2, (R(-.6, .6), -3.0+i*.62, 3.36)), lambda a, b, c: (a, b, c)), ('#c7b68f', '#355f86', '#a8432c', '#6d7f4a', '#c9a23a')[i % 5], 'cloth', smooth=60)
FOLK = [man, lungi, long_shirt, woman, seller, pupil, sit_man, sit_old, sit_turban, sit_woman, sit_child, c_eggs, c_sacks, c_music, c_cooler, c_gift, c_bag, goat, goat_lie, duck, egret, kite, bus]
# ------------------------------------------------------------------ what lies beside the road
def log(V):
    P = [Vector((-1.5+3.0*i/9, .05*math.sin(i*1.1), .20+.02*math.sin(i*2.3))) for i in range(10)]; o = tube(P, lambda t: .205-.05*t+.012*math.sin(t*23), 14); o = warp(o, lambda x, y, z: (x, y+.012*math.sin(x*9+z*20), z+.012*math.sin(x*13+y*22))); V.add(o, '#6d5a47', 'plank', smooth=50)
    for x, a, l in ((-.7, .8, .42), (.35, -1.0, .30), (.95, .5, .55)): V.add(tube([(x, 0, .25), (x+.16*l, math.sin(a)*l*.6, .25+l*.7), (x+.30*l, math.sin(a)*l, .25+l)], lambda t: .05-.03*t, 7, smooth=3), '#65533f', 'plank')
    for x, r in ((-1.5, .20), (1.5, .15)): V.add(cyl(r*.94, .012, (x+(-.004 if x < 0 else .004), .05*math.sin((x+1.5)*3.3), .20), 'x', 14), '#b3946a', 'plank')
    for i in range(7): V.add(ball((R(-1.2, 1.1), R(-.08, .08), .37), (R(.10, .24), R(.08, .13), .035), (8, 5)), ('#4e6b2c', '#5d7a34', '#446026')[i % 3], 'cloth')
def branch(V):
    def tw(p, d, l, r, n):
        q = p+d*l*.5+Vector((R(-.05, .05), R(-.05, .05), R(-.02, .05)))*l; e = p+d*l; e.z = max(.02, e.z); V.add(tube([p, q, e], lambda t: r*(1-.55*t), 6, smooth=3), ('#5f4d3c', '#6b5844')[n % 2], 'plank')
        if n > 0:
            for k in range(3 if n > 1 else 2): a = R(-1, 1); tw(p.lerp(e, R(.35, .95)), Vector((d.x+a*.7, d.y+(.8 if k % 2 else -.8), R(.05, .5))).normalized(), l*R(.38, .55), r*.52, n-1)
        else:
            for k in range(3): c = e+Vector((R(-.10, .10), R(-.10, .10), R(-.01, .06))); V.add(warp(rbox(.11, .055, .004, .001, 1), lambda x, y, z, c=c, a=R(0, 6): (c.x+x*math.cos(a)-y*math.sin(a), c.y+x*math.sin(a)+y*math.cos(a), max(.01, c.z+z+.03*math.cos(x*20)))), ('#8a6a35', '#7d5a2c', '#6d7a35')[k % 3], 'cloth')
    tw(Vector((-.95, 0, .06)), Vector((1, .1, .05)).normalized(), 1.9, .045, 2)
def stone_s(V):
    from mathutils import noise as N_
    for i in range(7):
        s = R(.05, .17); at = Vector((R(-.55, .55), R(-.45, .45), s*.3)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts: d = v.co.normalized(); v.co = at+Vector((d.x*1.2, d.y, d.z*.7))*s*(1+.45*N_.noise(d*1.4+Vector((i*7, 0, 0))))
        V.add(new('st', bm), ('#8d8a84', '#7f7a70', '#98928a')[i % 3], 'rock', smooth=30)
def leafpile(V):
    for i in range(95):
        a, r = R(0, 6.28), abs(rnd.gauss(0, .38)); x, y = math.cos(a)*r*1.5, math.sin(a)*r; z = .012+.09*math.exp(-r*r*7)+R(0, .02); t, l, w = R(0, 6.28), R(.07, .13), R(.030, .055); n = Vector((R(-.35, .35), R(-.35, .35), 1)).normalized(); u = Vector((math.cos(t), math.sin(t), 0)); u = (u-n*u.dot(n)).normalized(); v = n.cross(u); c = Vector((x, y, z)); bm = bmesh.new(); bm.faces.new([bm.verts.new(c+u*l*p+v*w*q+n*h) for p, q, h in ((-1, 0, .012), (-.3, -1, 0), (.5, -.7, 0), (1, 0, .015), (.5, .7, 0), (-.3, 1, 0))]); V.add(new('leaf', bm), ('#9a6d32', '#8a5526', '#b38a3e', '#6e4a24', '#7c7a35', '#a15a2a')[i % 6], 'cloth')
def stake(V):      # two bamboo stakes with a strip of cloth: somebody marked the soft edge
    for x in (-.9, .9): V.add(tube([(x, 0, -.25), (x+R(-.06, .06), R(-.05, .05), 1.05)], .024, 7), '#a98d5a', 'plank')
    V.add(solid(loft([[Vector((-.9+1.8*i/14, .02*math.sin(i*1.7), .92-.20*math.sin(math.pi*i/14)+dz+.01*math.sin(i*2.1))) for i in range(15)] for dz in (0, -.055)]), .004, 0), '#c43a28', 'cloth'); V.add(solid(loft([[Vector((.92+.02*k, .03*math.sin(k*1.4), .93-.07*k+dz)) for k in range(6)] for dz in (0, -.05)]), .004, 0), '#c43a28', 'cloth')
def cone_post(V):  # painted oil drum, for dry places
    V.add(lathe([(0, .0001), (0, .285), (.02, .295), (.28, .285), (.30, .298), (.32, .285), (.58, .285), (.60, .298), (.62, .285), (.86, .285), (.88, .295), (.88, .27), (.85, .26), (.85, .0001)], (0, 0, 0), 'z', 24), '#b9b2a2', 'worn', smooth=40); V.add(cyl(.291, .20, (0, 0, .46), 'z', 24), '#b5372a', 'worn')
LITTER = [log, branch, stone_s, leafpile, stake, cone_post]
# ------------------------------------------------------------------ twelve extras. Roof: origin on the roof. Back: origin on the rear panel, z 0 = ground. Inside: one metre of the side opening's upper edge
def e_rack(V):
    for sx in (-1, 1): V.add(tube([(sx*.42, -.48, .10), (sx*.42, .48, .10)], .013, 8), '#c9cdd0', 'chrome'); [V.add(tube([(sx*.42, y, .10), (sx*.45, y, -.05)], .011, 6), '#c9cdd0', 'chrome') for y in (-.40, .40)]
    [V.add(tube([(-.42, y, .10), (.42, y, .10)], .011, 8), '#c9cdd0', 'chrome') for y in (-.48, -.24, 0, .24, .48)]
    for x, y, a in ((-.06, .02, .2), ): o = rbox(.56, .82, .26, .12, 4, (0, 0, .13), .11); o = warp(o, lambda p, q, r: (p*(1-.12*(q/.41)**2), q, r*(1-.22*(q/.41)**2)+.012*math.sin(p*19+q*15))); o.data.transform(Matrix.Translation((x, y, .11)) @ Matrix.Rotation(a, 4, 'Z')); V.add(o, '#cbb88f', 'cloth', smooth=60)
    V.add(tube([(-.44, -.10, .10), (-.20, -.06, .345), (.14, .02, .35), (.42, .08, .10)], .009, 6, smooth=5), '#a8432c', 'cloth'); V.add(tube([(-.43, .30, .10), (-.16, .24, .34), (.16, .16, .345), (.42, .12, .10)], .009, 6, smooth=5), '#a8432c', 'cloth')
def flat_leaf(c, t, l, w, up):
    bm = bmesh.new(); u = Vector((math.cos(t), math.sin(t), up*.6)); v = Vector((-math.sin(t), math.cos(t), 0)); bm.faces.new([bm.verts.new(c+u*l*p+v*w*q+Vector((0, 0, h))) for p, q, h in ((-1, 0, 0), (-.2, -1, .006), (1, 0, -.004), (-.2, 1, .006))]); return new('leaf', bm)
def e_basket(V):
    V.add(lathe([(0, .0001), (0, .25), (.16, .33), (.30, .37), (.33, .385), (.33, .355), (.18, .30), (.03, .0001)], (0, 0, 0), 'z', 28), '#b3894a', 'thatch', smooth=60)
    for z in (.05, .12, .19, .26): V.add(tube([(math.cos(q)*(.262+.38*z), math.sin(q)*(.262+.38*z), z) for q in [2*math.pi*j/24 for j in range(24)]], .011, 5, closed=True), ('#8f6a34', '#c79d5a')[int(z*14) % 2], 'plank')
    rs = [(R(0, 6.28), .31*math.sqrt(R(0, 1))) for _ in range(230)]; V.add(ball((0, 0, .27), (.33, .33, .13), (18, 8)), '#35602a', 'cloth')
    for i, (a, r) in enumerate(rs): c = Vector((math.cos(a)*r, math.sin(a)*r, .30+.12*(1-(r/.32)**2)+R(-.01, .02))); t = R(0, 6.28); V.add(flat_leaf(c, t, R(.045, .062), R(.017, .025), R(-.5, .5)), ('#3f7a2c', '#58923a', '#71a548', '#356b26')[i % 4], 'cloth')
def e_net(V):
    for k in range(5): V.add(warp(ball((0, 0, 0), (.46-.05*k, .34-.04*k, .055), (20, 8)), lambda x, y, z, k=k: (x+.03*math.sin(y*9+k), y+.03*math.cos(x*8+k), z+.05+.055*k+.012*math.sin(x*26)*math.cos(y*24))), ('#4f6d63', '#5b7a6d', '#46635b')[k % 3], 'cloth')
    for i in range(12): q = i*.52; V.add(lathe([(-.03, .0001), (-.028, .022), (.028, .022), (.03, .0001)], (math.cos(q)*.46, math.sin(q)*.34, .07+.02*(i % 3)), 'x', 8), ('#e8dfc8', '#c8472e')[i % 2], 'plank')
    V.add(tube([(-.5, -.30, .02), (-.2, -.06, .34), (.2, .10, .34), (.5, .30, .02)], .010, 6, smooth=5), '#c9b27a', 'cloth')
def e_speaker(V):
    V.add(lathe([(-.30, .0001), (-.30, .075), (-.20, .085), (-.12, .05), (.0, .065), (.10, .11), (.18, .18), (.24, .245), (.255, .25), (.245, .235), (.17, .165), (.0, .045), (-.05, .0001)], (0, 0, .30), 'y', 28), '#8f979b', 'worn', smooth=60); V.add(tube([(-.18, -.06, 0), (-.18, -.06, .30), (.18, -.06, .30), (.18, -.06, 0)], .014, 8, smooth=4), '#2a2d30', 'black'); V.add(rbox(.44, .12, .02, .006, 1, (0, -.06, .0)), '#2a2d30', 'black'); V.add(tube([(0, -.30, .30), (.06, -.42, .18), (.10, -.52, .0)], .008, 6, smooth=5), '#17181a', 'rubber')
def e_cans(V):
    for i, (x, c) in enumerate(((-.26, '#d9a21a'), (0, '#2f6f9f'), (.26, '#d9a21a'))): V.add(rbox(.21, .36, .30, .035, 3, (x, 0, .16)), c, 'worn', smooth=40); V.add(tube([(x, -.10, .31), (x, -.08, .36), (x, .06, .36), (x, .08, .31)], .014, 8, smooth=4), c, 'worn'); V.add(cyl(.028, .05, (x, .135, .325), 'z', 12), '#1c1d1f', 'black'); V.add(rbox(.215, .20, .012, .003, 1, (x, 0, .17)), c, 'worn')
    V.add(tube([(-.42, 0, .0), (-.38, 0, .30), (0, 0, .335), (.38, 0, .30), (.42, 0, .0)], .008, 6, smooth=4), '#a8432c', 'cloth'); V.add(rbox(.88, .40, .02, .006, 1, (0, 0, 0)), '#6c4a2d', 'wood')
def e_flaps(V):
    for sx in (-1, 1): V.add(warp(rbox(.27, .012, .36, .02, 2, (sx*.50, -.015, .27), .09), lambda x, y, z: (x, y-.05*max(0, (.40-z)/.3)**2, z)), '#17181a', 'rubber'); V.add(poly([(sx*.50+(.066 if k % 2 == 0 else .028)*math.sin(k*math.pi/5), -.052, .27+(.066 if k % 2 == 0 else .028)*math.cos(k*math.pi/5)) for k in range(10)], .012, (0, -1, 0)), '#e2b21f', 'paint'); V.add(rbox(.27, .016, .022, .004, 1, (sx*.50, -.030, .435)), '#c9cdd0', 'steel')
def e_spare(V): W = Veh(); wheel(W, 'w', 0, 0, .205, .10, '#c9ccd0', side=1); T = Matrix.Translation((0, -.075, .60)) @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Translation((0, 0, -.205)); [o.data.transform(T) or V.groups.setdefault('body', []).append(o) for o in W.groups['w']]; V.add(tube([(-.14, -.02, .60), (.14, -.02, .60)], .016, 6), '#2a2d30', 'black')
def e_flags(V):
    P = lambda t: Vector((-.60+1.2*t, -.02-.03*math.sin(math.pi*t), 1.50-.16*math.sin(math.pi*t))); V.add(tube([P(i/12) for i in range(13)], .005, 5), '#e8dfc8', 'cloth')
    for i in range(9): a, b = P((i+.14)/9), P((i+.86)/9); m = (a+b)/2-Vector((0, .012*(1 if i % 2 else -1), .135)); V.add(solid(poly([a, b, m], .002, (0, 1, 0)), .003, 0), ('#d8432c', '#e8b52a', '#2f8a5a', '#2f77b8', '#efe9d6')[i % 5], 'cloth')
def e_reflect(V):
    for i in range(7): x = -.48+.16*i; V.add(lathe([(-.006, .0001), (-.010, .034), (-.030, .032), (-.036, .0001)], (x, 0, .455), 'y', 16), ('#c4231a', '#e59a1c')[i % 2], 'lampr' if i % 2 == 0 else 'lampa'); V.add(lathe([(.0, .044), (-.012, .044), (-.014, .034)], (x, 0, .455), 'y', 16), '#dfe3e6', 'chrome')
def swag(n=3): return [(i+t/6)/n for i in range(n) for t in range(6)]+[1]
def e_garland(V):   # marigolds in three loops
    for k, u in enumerate([i/45 for i in range(46)]): z = -.035-.095*abs(math.sin(u*3*math.pi)); V.add(warp(ball((0, 0, 0), (.028, .028, .026), (6, 5)), lambda x, y, zz, u=u, z=z: (x, -.5+u+y, z+zz)), ('#f0a313', '#f0a313', '#e4761a', '#f6c02c')[k % 4], 'cloth')
    for i in range(4): V.add(tube([(0, -.5+i/3, -.03), (0, -.5+i/3, -.24)], .008, 5), '#4f7a2c', 'cloth'); V.add(ball((0, -.5+i/3, -.26), (.030, .030, .034), (8, 6)), '#efe9da', 'cloth')
def e_fringe(V):    # cloth with small mirrors and tassels
    V.add(rbox(.010, 1.0, .10, .003, 1, (0, 0, -.06)), '#8f1f3a', 'cloth'); V.add(rbox(.012, 1.0, .018, .003, 1, (0, 0, -.018)), '#e8b52a', 'cloth'); V.add(rbox(.012, 1.0, .014, .003, 1, (0, 0, -.104)), '#1f7a6a', 'cloth')
    for i in range(12): y = -.46+i*.0836; V.add(lathe([(-.009, .0001), (-.009, .020), (.009, .020), (.009, .0001)], (0, y, -.06), 'x', 10), '#e9eef0', 'chrome'); V.add(lathe([(-.007, .030), (.007, .030), (.007, .021), (-.007, .021)], (0, y, -.06), 'x', 10), ('#e8b52a', '#efe9da')[i % 2], 'cloth'); V.add(tube([(0, y, -.11), (0, y, -.18)], lambda t: .006+.008*t, 6), ('#e8b52a', '#2f8a5a', '#d8432c')[i % 3], 'cloth')
def e_fan(V):       # clipped to the front edge, faces the driver
    c = Vector((0, 0, -.14)); V.add(tube([(0, .03, .0), (0, .035, -.08), c+Vector((0, .03, 0))], .009, 6, smooth=3), '#e9e6da', 'worn'); V.add(lathe([(.045, .0001), (.045, .030), (.0, .032), (-.012, .0001)], c, 'y', 14), '#2f77b8', 'paint')
    [V.add(tube([c+Vector((math.cos(q)*r, -.020-.03*(1-r/.1), math.sin(q)*r)) for q in [2*math.pi*j/20 for j in range(20)]], .0028, 4, closed=True), '#dfe3e6', 'chrome') for r in (.10, .066, .033)]; [V.add(tube([c+Vector((math.cos(q)*.10, -.020, math.sin(q)*.10)), c+Vector((0, -.05, 0))], .0025, 4), '#dfe3e6', 'chrome') for q in [2*math.pi*j/10 for j in range(10)]]
    for k in range(3): q = k*2.094; V.add(solid(poly([c+Vector((math.cos(q+a)*r, -.012+.010*a, math.sin(q+a)*r)) for a, r in ((-.2, .02), (-.35, .085), (.35, .088), (.25, .02))], .002, (0, 1, 0)), .003, 0), '#9ec6de', 'glass')
EXTRAS = [e_rack, e_basket, e_net, e_speaker, e_cans, e_flaps, e_spare, e_flags, e_reflect, e_garland, e_fringe, e_fan]
# ------------------------------------------------------------------ out
def tidy(o, shade=True):
    o.data.color_attributes['Mat'].name = '_MAT'; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4]); bm.to_mesh(o.data); bm.free()
    if shade:   # soft shade from rays against itself and the ground
        from mathutils.bvhtree import BVHTree; me = o.data; vs = [v.co.copy() for v in me.vertices]; k = len(vs); fs = [list(p.vertices) for p in me.polygons]; lo = min(v.z for v in vs)-.002; vs += [Vector((x, y, lo)) for x, y in ((-9, -9), (9, -9), (9, 9), (-9, 9))]; fs.append([k, k+1, k+2, k+3]); T = BVHTree.FromPolygons(vs, fs); g = random.Random(3); D = [Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized() for _ in range(20)]; ao = []
        for v in me.vertices:
            h = w = 0
            for d in D:
                e = d+v.normal*1.02
                if e.length < .05: continue
                w += 1; hit = T.ray_cast(v.co+v.normal*.006, e.normalized(), .9)
                if hit[0] is not None: h += 1-(hit[3]/.9)**.7*.6
            ao.append(max(.25, 1-h/max(1, w)))
        c = me.color_attributes['Col']; buf = [0.0]*(len(me.loops)*4); c.data.foreach_get('color', buf)
        for i, l in enumerate(me.loops): buf[i*4+3] = ao[l.vertex_index]
        c.data.foreach_set('color', buf)
def export(path): bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_attributes=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_all_vertex_colors=False, export_normals=True, export_animations=False); print('#', path, os.path.getsize(path)//1024, 'KB', flush=True)
def build(name, L, cls):
    bpy.ops.wm.read_factory_settings(use_empty=True); n = []
    for f in L:
        V = cls(); f(V); G_ = V.groups['body']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in G_]; bpy.context.view_layer.objects.active = G_[0]
        for o in list(bpy.data.objects):
            if o not in G_ and not o.get('done'): bpy.data.objects.remove(o, do_unlink=True)
        if len(G_) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = f.__name__; o['done'] = 1; t_ = sum(len(p.vertices)-2 for p in o.data.polygons)
        if f.__name__.startswith('sit_'): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 4200/t_; apply(o)
        o.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); o.data.update(); tidy(o, f is not bus or True); m = bpy.data.materials.new(f.__name__); o.data.materials.clear(); o.data.materials.append(m); n.append((f.__name__, sum(len(p.vertices)-2 for p in o.data.polygons)))
    export(f'{OUT}/{name}.glb'); print('#', n, flush=True)
def lite():   # the finished tuktuks again, in one piece and with a quarter of the triangles
    done = []; M = os.path.join(HERE, '..', '..', 'docs', 'models'); bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in ('cng', 'easybike', 'kaalipeeli', 'chhakda', 'bangkok', 'keke', 'mombasa', 'bajaj_et'):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{M}/{n}.glb'); O = [o for o in bpy.data.objects if o not in before]; P = [o for o in O if o.type == 'MESH' and not o.name.startswith(('glass', 'decal'))]; W = {}
        for o in P:
            me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix(); a = me.attributes.new('_PART', 'FLOAT', 'POINT'); k = {'wheel_f': 1, 'wheel_l': 2, 'wheel_r': 3}.get(o.name.split('.')[0], 0); a.data.foreach_set('value', [k/4]*len(me.vertices))
        for o in O:
            if o not in P: bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = n; o.parent = None
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bm.to_mesh(o.data); bm.free(); t = sum(len(p.vertices)-2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 11000/t); apply(o); mt = bpy.data.materials.new(n); o.data.materials.clear(); o.data.materials.append(mt); done.append((n, sum(len(p.vertices)-2 for p in o.data.polygons)))
    export(f'{OUT}/lite.glb'); print('#', done, flush=True)
if 'folk' in WANT: build('folk', FOLK, Folk)
if 'litter' in WANT: build('litter', LITTER, Veh)
if 'extras' in WANT: build('extras', EXTRAS, Veh)
if 'lite' in WANT: lite()
