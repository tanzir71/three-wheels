"""python3 trees.py <foliage.png> <out folder> [--cards]
Every plant in the game, grown from a seed. Writes plants.glb (near meshes) and, with --cards, tree_cards.png: the same trees photographed
under a soft sky for everything past 60 m. 16 slots, 4 x 4. COLOR_0 = shade, sway, kind (0 bark, 1 leaf), tint. z up here, y up in the file."""
import numpy as np, math, random, sys, json, struct, os
V3 = lambda *a: np.array(a, float); nz = lambda v: v/max(1e-9, np.linalg.norm(v))
class P:
    def __init__(s, seed): s.r = random.Random(seed); s.v = []; s.n = []; s.t = []; s.c = []; s.f = []
    def R(s, a, b): return s.r.uniform(a, b)
    def tube(s, path, r0, r1, seg=7, col=.8, sway=0, vrep=1.0):
        path = [np.array(p, float) for p in path]; k0 = len(s.v); up = V3(.3, .8, .2); L = 0
        for i, p in enumerate(path):
            d = nz(path[min(i+1, len(path)-1)]-path[max(i-1, 0)]); a = nz(np.cross(d, up)); b = np.cross(d, a); f = i/(len(path)-1); r = r0+(r1-r0)*f**.8
            if i: L += np.linalg.norm(p-path[i-1])
            for j in range(seg+1): q = 2*math.pi*j/seg; n = a*math.cos(q)+b*math.sin(q); s.v.append(p+n*r); s.n.append(n); s.t.append((j/seg, L*vrep)); s.c.append((col*(.62+.38*min(1, p[2]/1.2)), sway*(max(0, p[2])/10)**1.5, 0, s.r.random()*0+.5))
        for i in range(len(path)-1):
            for j in range(seg): a, b = k0+i*(seg+1)+j, k0+(i+1)*(seg+1)+j; s.f += [(a, b, b+1), (a, b+1, a+1)]
    def card(s, c, u, v, tile, centre=None, shade=1, sway=.5, tint=.5, uv=(0, 0, 1, 1)):
        """c centre, u and v half axes. Normals point away from the crown centre, so the crown is lit as one volume."""
        k = len(s.v); tx, ty = tile % 4, tile//4; n0 = nz(np.cross(u, v))
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = c+u*a+v*b; n = nz(nz(p-centre)*.8+V3(0, 0, .35)) if centre is not None else (n0 if n0[2] > 0 else -n0); s.v.append(p); s.n.append(n); U = uv[0]+(uv[2]-uv[0])*(a+1)/2; W = uv[1]+(uv[3]-uv[1])*(b+1)/2
            s.t.append(((tx+.008+.984*U)/4, (ty+.008+.984*(1-W))/4)); s.c.append((shade, sway, 1, tint))
        s.f += [(k, k+1, k+2), (k, k+2, k+3)]
    def strip(s, path, side, w, tile, shade=1, sway=.6, tint=.5, fold=.25):
        """A frond: the texture runs along the path, with a fold down the middle."""
        m = len(path)-1; tx, ty = tile % 4, tile//4
        for h in (-1, 1):
            k = len(s.v)
            for i, p in enumerate(path):
                d = nz(path[min(i+1, m)]-path[max(i-1, 0)]); n = nz(np.cross(side, d)); n = n if n[2] > 0 else -n; W = 1-i/m
                for a in (0, 1): s.v.append(p+side*h*a*w-n*a*w*fold); s.n.append(nz(n+side*h*.35)); s.t.append(((tx+.5+h*a*.49)/4, (ty+.006+.988*W)/4)); s.c.append((shade*(.72+.28*i/m), sway*(i/m), 1, tint))
            for i in range(m): a = k+2*i; s.f += [(a, a+1, a+3), (a, a+3, a+2)] if h > 0 else [(a, a+3, a+1), (a, a+2, a+3)]
def limb(p, a, b, r0, r1, bend=.12, n=5, seg=6, col=.8):
    d = b-a; L = np.linalg.norm(d); o = V3(p.R(-1, 1), p.R(-1, 1), p.R(-.3, .6))*L*bend; path = [a+d*t+o*math.sin(math.pi*t) for t in np.linspace(0, 1, n)]; p.tube(path, r0, r1, seg, col); return path
def broad(p, h, r, base, flat, tile, n, size, tr, limbs=7, lean=.03, layers=0, dark=.42, bark=.8, tint=(.35, .65)):
    """Trunk, limbs and a crown of leaf sprays. base: where the crown starts, 0..1. flat: crown height over width."""
    top = V3(p.R(-lean, lean)*h, p.R(-lean, lean)*h, h*(base+(1-base)*.55)); path = [V3(0, 0, -.3), V3(p.R(-.01, .01)*h, p.R(-.01, .01)*h, h*base*.5), top*V3(.6, .6, base/(base+(1-base)*.55)), top]; p.tube([path[0], path[1]*.5+path[0]*.5, path[1], path[2], path[3]], tr, tr*.28, 9, bark); cz = h*(base+(1-base)*.5); C = V3(top[0], top[1], cz); hz = r*flat
    for i in range(limbs):
        q = 2*math.pi*i/limbs+p.R(-.4, .4); a = path[2]*(1-(f := p.R(.0, .6)))+path[3]*f; e = C+V3(math.cos(q)*r*p.R(.45, .66), math.sin(q)*r*p.R(.45, .66), hz*p.R(-.2, .35)); q2 = limb(p, a, e, tr*.42, tr*.07, .10, 6, 6, bark)
        for k in range(2): limb(p, q2[3], e+V3(p.R(-1, 1), p.R(-1, 1), p.R(-.1, .3))*r*.24, tr*.15, tr*.04, .1, 4, 5, bark)
    lob = [C+V3(math.cos(q)*r*p.R(.25, .62), math.sin(q)*r*p.R(.25, .62), hz*p.R(-.45, .55)) for q in [2*math.pi*i/9+p.R(-.3, .3) for i in range(9)]]+[C+V3(0, 0, hz*.5)]
    for i in range(n):
        if layers: q, f = p.R(0, 6.283), math.sqrt(p.R(.02, 1)); c = C+V3(math.cos(q)*r*f, math.sin(q)*r*f, hz*(1-f*f*.55)*p.R(.35, 1)); o = nz(V3(math.cos(q)*f*.35+p.R(-.3, .3), math.sin(q)*f*.35+p.R(-.3, .3), 1))
        else:
            L = p.r.choice(lob); d = nz(V3(p.r.gauss(0, 1), p.r.gauss(0, 1), p.r.gauss(.25, .9))); c = L+d*V3(r*.42, r*.42, hz*.46)*(p.R(.62, 1.06) if p.r.random() > .18 else p.R(1.05, 1.45)); o = nz(d+V3(p.R(-.5, .5), p.R(-.5, .5), p.R(-.2, .6)))
        u = nz(np.cross(o, V3(p.R(-1, 1), p.R(-1, 1), p.R(-.4, .4)))); v = np.cross(o, u); k = size*p.R(.75, 1.2); e = np.linalg.norm((c-C)/V3(r, r, hz)); g = (c[2]-(C[2]-hz))/(2*hz)
        p.card(c, u*k, v*k, tile, C-V3(0, 0, hz*.4), dark+(1.04-dark)*min(1, max(0, .30*e+.72*g)), .35+.5*e, p.R(*tint))
def palm(p, h, tr, n, L, tile, lean=.12, droop=.95, crown=0, tint=(.4, .6), w=.30):
    b = V3(p.R(-1, 1), p.R(-1, 1), 0); path = [V3(0, 0, -.2)+b*lean*h*(t**1.7)+V3(0, 0, h*t) for t in np.linspace(0, 1, 9)]; p.tube(path, tr*1.35, tr*.8, 9, .85); top = path[-1]
    if crown: p.tube([top-V3(0, 0, .1), top+V3(0, 0, crown)], tr*1.0, tr*.7, 9, 1.0)
    top = top+V3(0, 0, crown)
    for i in range(n):
        q = i*2.399+p.R(-.2, .2); f = i/(n-1); el = 1.25-1.55*f+p.R(-.1, .1); l = L*p.R(.85, 1.08); d = V3(math.cos(q), math.sin(q), 0); pt = [top]; a = el
        for k in range(7): pt.append(pt[-1]+(d*math.cos(a)+V3(0, 0, math.sin(a)))*l/7); a -= droop*(.16+.05*k)*(.7+.5*f)
        p.strip(pt, V3(-d[1], d[0], 0), L*w, tile, 1.05-.42*f, .7, p.R(*tint))
def banana(p):
    for s in range(4):
        b = V3(p.R(-.7, .7), p.R(-.7, .7), 0)*(s > 0); h = p.R(1.5, 2.6); p.tube([b-V3(0, 0, .1), b+V3(p.R(-.1, .1), p.R(-.1, .1), h)], .13, .075, 8, .95); top = b+V3(0, 0, h)
        for i in range(8):
            q = i*2.4+s; f = i/7; el = 1.35-1.15*f; l = p.R(1.5, 2.3); d = V3(math.cos(q), math.sin(q), 0); pt = [top-V3(0, 0, .15)]; a = el
            for k in range(6): pt.append(pt[-1]+(d*math.cos(a)+V3(0, 0, math.sin(a)))*l/6); a -= .24+.10*k*f+.05
            p.strip(pt, V3(-d[1], d[0], 0), .62, 5, 1.05-.4*f, .8, p.R(.35, .65), .35)
def bamboo(p, h=11, n=20):
    for i in range(n):
        q = p.R(0, 6.283); r0 = p.R(0, .8); b = V3(math.cos(q)*r0, math.sin(q)*r0, -.1); H = h*p.R(.7, 1.05); out = p.R(.12, .34); d = V3(math.cos(q), math.sin(q), 0); pt = [b+d*H*out*t**2.4+V3(0, 0, H*(t-.16*t**4*out*3)) for t in np.linspace(0, 1, 9)]; p.tube(pt, .05, .012, 6, 1.05)
        for k in range(8):
            t = p.R(.32, 1.0); j = min(7, int(t*8)); c = pt[j]+(pt[j+1]-pt[j])*(t*8-j)+V3(p.R(-.5, .5), p.R(-.5, .5), p.R(-.3, .2)); u = nz(V3(p.R(-1, 1), p.R(-1, 1), 0)); k2 = p.R(.65, 1.0); p.card(c, u*k2, V3(p.R(-.2, .2), p.R(-.2, .2), 1)*k2, 3, V3(0, 0, h*.5), .55+.5*t, .7, p.R(.3, .7))
def euphorbia(p):
    p.tube([V3(0, 0, -.2), V3(0, 0, 1.2), V3(.05, 0, 2.5)], .24, .16, 9, .75); A = []
    for i in range(34):
        q = p.R(0, 6.283); r = p.R(.3, 2.6); z = 2.0+p.R(-.3, .9); d = V3(math.cos(q), math.sin(q), 0); H = p.R(2.4, 4.6)*(1-.12*r); p.tube([V3(0, 0, z), d*r*.55+V3(0, 0, z+.15), d*r*.95+V3(0, 0, z+.65), d*r+V3(0, 0, z+H*.6), d*r*1.03+V3(0, 0, z+H)], .085, .06, 6, .98)
def lobelia(p):
    p.tube([V3(0, 0, -.1), V3(.03, 0, 1.5)], .11, .10, 9, .55); C = V3(.03, 0, 1.5)
    for i in range(4): q = p.R(0, 3); p.card(C+V3(0, 0, .04*i), V3(math.cos(q), math.sin(q), .05*i)*(.95-.12*i), V3(-math.sin(q), math.cos(q), .05)*(.95-.12*i), 14, None, .8+.08*i, .15, .5)
    for i in range(9): q = 2*math.pi*i/9; d = V3(math.cos(q), math.sin(q), 0); p.card(C+d*.42+V3(0, 0, .14), nz(V3(-d[1], d[0], 0))*.5, nz(d+V3(0, 0, .8))*.5, 14, C-V3(0, 0, .5), .8, .15, .5)
    p.tube([C, C+V3(0, 0, 1.2), C+V3(.03, 0, 2.7), C+V3(.05, 0, 3.7)], .13, .045, 9, 1.0)
def tea(p):
    for i in range(3): p.tube([V3(0, 0, -.05), V3(p.R(-.2, .2), p.R(-.2, .2), .55)], .03, .012, 5, .6)
    for i in range(16): q, f = p.R(0, 6.283), math.sqrt(p.R(0, 1)); c = V3(math.cos(q)*f*.56, math.sin(q)*f*.56, .60+.12*(1-f*f)+p.R(-.05, .05)); a = p.R(0, 3); p.card(c, V3(math.cos(a), math.sin(a), p.R(-.2, .2))*.34, V3(-math.sin(a), math.cos(a), p.R(-.2, .2))*.34, 8, V3(0, 0, -.6), 1.0+p.R(-.08, .08), .12, p.R(.3, .7))
    for i in range(12): q = 2*math.pi*i/12; d = V3(math.cos(q), math.sin(q), 0); p.card(d*.52+V3(0, 0, .34), V3(-d[1], d[0], 0)*.34, nz(d*.35+V3(0, 0, 1))*.33, 8, V3(0, 0, .2), .58, .08, p.R(.3, .7))
def bush(p, tile, r=.9, h=1.2, n=34, s=.42):
    for i in range(3): q = p.R(0, 6.283); limb(p, V3(0, 0, -.05), V3(math.cos(q)*r*.7, math.sin(q)*r*.7, h*.75), .035, .008, .12, 4, 5, .7)
    for i in range(n): d = nz(V3(p.r.gauss(0, 1), p.r.gauss(0, 1), abs(p.r.gauss(.3, .8)))); c = d*V3(r*.8, r*.8, h*.78)*p.R(.7, 1.05)+V3(0, 0, h*.14); o = nz(d+V3(p.R(-.5, .5), p.R(-.5, .5), .2)); u = nz(np.cross(o, V3(p.R(-1, 1), p.R(-1, 1), .2))); p.card(c, u*s, np.cross(o, u)*s, tile, V3(0, 0, 0), .50+.58*min(1, c[2]/h), .3, p.R(.3, .7))
def tuftm(p, tile, w=.55, h=.62, n=3, tint=.5):
    for i in range(n): q = math.pi*i/n+.2; u = V3(math.cos(q), math.sin(q), 0)*w; p.card(V3(0, 0, h*.98), u, V3(p.R(-.12, .12), p.R(-.12, .12), 1)*h, tile, None, 1, .5, tint)
# slot, name, bark kind, builder. Slots 0-15 also get a card.
KINDS = [
 ('forest_a', lambda p: broad(p, 19, 5.2, .40, .92, 0, 430, .80, .34, 6)), ('forest_b', lambda p: broad(p, 24, 4.6, .46, 1.35, 1, 400, .84, .36, 6)),
 ('shade', lambda p: broad(p, 14, 7.0, .60, .30, 2, 170, 1.45, .26, 8, .05, 1, .55)), ('bamboo', bamboo),
 ('areca', lambda p: palm(p, 11, .085, 11, 2.3, 4, .05, 1.05, .8)), ('banana', banana),
 ('teak', lambda p: broad(p, 21, 3.6, .40, 1.6, 1, 340, .74, .28, 6, .02, tint=(.55, .9))), ('hijal', lambda p: broad(p, 8.5, 4.4, .28, .78, 0, 400, .66, .30, 7, .10, 0, .40)),
 ('acacia', lambda p: broad(p, 7.6, 5.4, .66, .17, 15, 230, .95, .22, 9, .10, 1, .58)), ('euphorbia', euphorbia),
 ('eucalyptus', lambda p: broad(p, 21, 3.1, .34, 2.1, 6, 190, 1.0, .22, 9, .03, 0, .55)), ('erica', lambda p: broad(p, 5.6, 2.3, .22, 1.0, 7, 230, .62, .16, 8, .08, 0, .45)),
 ('prosopis', lambda p: broad(p, 4.6, 3.1, .22, .58, 15, 200, .72, .13, 9, .12, 0, .5)), ('lobelia', lobelia),
 ('coconut', lambda p: palm(p, 13, .15, 19, 4.1, 4, .16, 1.15, 0)), ('fever', lambda p: broad(p, 14, 6.4, .52, .42, 15, 260, 1.1, .30, 9, .06, 1, .62, 1.25)),
 ('tea', tea), ('fern', lambda p: [p.card(V3(math.cos(q)*.10, math.sin(q)*.10, .40), V3(-math.sin(q), math.cos(q), 0)*.52, nz(V3(math.cos(q)*.55, math.sin(q)*.55, 1))*.42, 9, None, .95, .3, .5) for q in (0.2, 1.7, 3.3, 4.8)]),
 ('shrub', lambda p: bush(p, 0, .95, 1.3, 26, .40)), ('thorn', lambda p: bush(p, 15, 1.0, 1.5, 28, .50)), ('grass', lambda p: tuftm(p, 10, .34, .185)), ('drygrass', lambda p: tuftm(p, 11, .36, .26)), ('paddy', lambda p: tuftm(p, 12, .36, .36)), ('hyacinth', lambda p: tuftm(p, 13, .55, .20, 3)), ('heath', lambda p: bush(p, 7, .7, .7, 18, .40))]
def grow():
    G = {}
    for i, (n, f) in enumerate(KINDS):
        p = P(100+i); f(p); v = np.array(p.v, np.float32); G[n] = dict(v=v, n=np.array(p.n, np.float32), t=np.array(p.t, np.float32), c=np.array(p.c, np.float32), f=np.array(p.f, np.uint32)); g = G[n]; e = g['v'][g['f']]; gn = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]); bad = (gn*g['n'][g['f']].mean(1)).sum(1) < 0; g['f'][bad] = g['f'][bad][:, ::-1]; print(n, len(p.f), 'triangles', [round(float(x), 1) for x in v.max(0)-v.min(0)], flush=True)
    return G
def glb(G, path):
    B = b''; views = []; acc = []; meshes = []; nodes = []
    def put(a, ct, ty, target, mm=False, norm=False):
        nonlocal B; B += b'\0'*(-len(B) % 4); views.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=target)); B += a.tobytes(); d = dict(bufferView=len(views)-1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=ty)
        if mm: d.update(min=[float(x) for x in a.min(0)], max=[float(x) for x in a.max(0)])
        if norm: d['normalized'] = True
        acc.append(d); return len(acc)-1
    for n, g in G.items():
        y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); v = y(g['v']).astype(np.float32); nn = np.clip(np.hstack([y(g['n']), np.zeros((len(v), 1))])*127, -127, 127).astype(np.int8)
        at = dict(POSITION=put(v, 5126, 'VEC3', 34962, True), NORMAL=None, TEXCOORD_0=put(g['t'].astype(np.float32), 5126, 'VEC2', 34962), COLOR_0=put(np.clip(g['c']*V3n, 0, 255).astype(np.uint8), 5121, 'VEC4', 34962, norm=True)); B += b'\0'*(-len(B) % 4); views.append(dict(buffer=0, byteOffset=len(B), byteLength=nn.nbytes, byteStride=4, target=34962)); B += nn.tobytes(); acc.append(dict(bufferView=len(views)-1, componentType=5120, count=len(v), type='VEC3', normalized=True)); at['NORMAL'] = len(acc)-1
        idx = g['f'].reshape(-1); idx = idx.astype(np.uint16) if len(v) < 65535 else idx; ii = put(idx, 5123 if idx.dtype == np.uint16 else 5125, 'SCALAR', 34963); meshes.append(dict(name=n, primitives=[dict(attributes=at, indices=ii)])); nodes.append(dict(name=n, mesh=len(meshes)-1))
    B += b'\0'*(-len(B) % 4); J = json.dumps(dict(asset=dict(version='2.0', generator='three wheels trees.py'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B))])).encode(); J += b' '*(-len(J) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(J)+len(B))+struct.pack('<II', len(J), 0x4E4F534A)+J+struct.pack('<II', len(B), 0x004E4942)+B); print(path, round(os.path.getsize(path)/1e6, 2), 'MB')
V3n = np.array([200, 255, 255, 255])   # shade is stored x200 so 1.25 fits
BARK = dict(bamboo=(.40, .47, .22), areca=(.46, .44, .38), coconut=(.42, .38, .33), banana=(.42, .47, .25), euphorbia=(.27, .37, .20), lobelia=(.40, .46, .30), eucalyptus=(.62, .56, .48), fever=(.50, .50, .30), acacia=(.27, .22, .18), prosopis=(.30, .25, .21), teak=(.50, .44, .37))
if __name__ == '__main__':
    fol, out = sys.argv[1:3]; G = grow(); glb(G, out+'/plants.glb')
    if '--cards' in sys.argv:
        import bpy, cv2
        from mathutils import Vector
        N = 512; A = np.zeros((N*4, N*4, 4), np.uint8); meta = {}
        for i, (n, _) in enumerate(KINDS[:16]):
            g = G[n]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; me = bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in g['v']], [], g['f'].tolist()); uv = me.uv_layers.new(); li = g['f'].reshape(-1); uv.data.foreach_set('uv', np.stack([g['t'][li, 0], 1-g['t'][li, 1]], 1).ravel()); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', g['c'].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices([tuple(x) for x in g['n']])
            o = bpy.data.objects.new(n, me); S.collection.objects.link(o); leaf = g['c'][g['f'][:, 0], 2] > .5; me.polygons.foreach_set('material_index', leaf.astype(np.int32)); img = bpy.data.images.load(os.path.abspath(fol))
            for k in (0, 1):
                m = bpy.data.materials.new(str(k)); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .2; vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'c'; sp = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(vc.outputs[0], sp.inputs[0]); mx = t.nodes.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; t.links.new(sp.outputs[0], mx.inputs['Scale'])
                if k: tx = t.nodes.new('ShaderNodeTexImage'); tx.image = img; t.links.new(tx.outputs[0], mx.inputs[0]); t.links.new(tx.outputs[1], b.inputs['Alpha']); b.inputs['Transmission Weight'].default_value = 0; tr = t.nodes.new('ShaderNodeBsdfTranslucent'); 
                else: mx.inputs[0].default_value = tuple(x**2.2 for x in BARK.get(n, (.33, .28, .24)))
                t.links.new(mx.outputs[0], b.inputs['Base Color']); me.materials.append(m)
            w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.25; L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.0; L.angle = .5; lo = bpy.data.objects.new('s', L); lo.rotation_euler = (.55, .25, 0); S.collection.objects.link(lo)
            hi, wd = g['v'][:, 2].max(), np.abs(g['v'][:, :2]).max(); size = max(hi, 2*wd)*1.02; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = size; co = bpy.data.objects.new('c', cam); co.location = (0, -60, size/2); co.rotation_euler = (math.pi/2, 0, 0); S.collection.objects.link(co); S.camera = co
            S.render.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 24; S.cycles.use_denoising = False; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = N; S.view_settings.view_transform = 'Standard'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = '/tmp/card.png'; bpy.ops.render.render(write_still=True); im = cv2.imread('/tmp/card.png', -1)
            m = im[..., 3] > 60; c = im[..., :3].astype(np.float32); bl = c*m[..., None]; ww = m.astype(np.float32)
            for q in (2, 6, 18, 60): b2 = cv2.GaussianBlur(bl, (0, 0), q); w2 = cv2.GaussianBlur(ww, (0, 0), q); c = np.where((im[..., 3:] > 90) | (w2[..., None] < 1e-3), c, np.where(im[..., 3:] > 90, c, b2/np.maximum(w2[..., None], 1e-3))) if q == 2 else np.where((c.sum(2, keepdims=True) > 6), c, b2/np.maximum(w2[..., None], 1e-4))
            A[(i//4)*N:(i//4+1)*N, (i % 4)*N:(i % 4+1)*N] = np.dstack([np.clip(c, 0, 255), im[..., 3]]); meta[n] = dict(slot=i, size=round(float(size), 2)); print('card', n, flush=True)
        cv2.imwrite(out+'/tree_cards.png', A); json.dump(meta, open(out+'/tree_cards.json', 'w'))
