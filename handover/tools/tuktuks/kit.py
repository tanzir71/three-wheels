"""Shape helpers for the tuktuks. Blender's Python module (pip install bpy==5.3.1).
Axes while modelling: x = side, y = FORWARD, z = up, metres, ground at z=0.
Every part is tagged with a colour and a surface (rough, metal, coat, glow) stored on the vertices,
so one vehicle is a handful of draw calls and needs no texture except the lettering sheet."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

SURF = {  # rough, metal, coat, glow-kind (0 none, .25 white lamp, .5 amber, .75 red, 1 screen)
 'paint': (.34, 0, 1, 0), 'worn': (.55, 0, .45, 0), 'chrome': (.12, 1, 0, 0), 'steel': (.38, 1, 0, 0),
 'black': (.62, 0, .15, 0), 'rubber': (.86, 0, 0, 0), 'canvas': (.74, 0, .06, 0), 'vinyl': (.46, 0, .25, 0),
 'wood': (.8, 0, .1, 0), 'cloth': (.92, 0, 0, 0), 'skin': (.55, 0, .12, 0), 'hair': (.6, 0, .1, 0),
 'lampw': (.15, 0, 1, .25), 'lampa': (.2, 0, 1, .5), 'lampr': (.2, 0, 1, .75), 'glass': (.05, 0, 1, 0), 'plate': (.5, 0, .3, 0),
}
def hexc(h):
    h = h.lstrip('#'); h = ''.join(c*2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))

class Veh:
    """Collects parts by group: body, fork (turns with the handlebar), wheel_f, wheel_l, wheel_r, glass, decal."""
    def __init__(s): s.groups = {}; s.pivot = {}
    def add(s, ob, col, surf='paint', group='body', smooth=40):
        me = ob.data
        for m in list(ob.modifiers):
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=m.name)
        me = ob.data
        c = hexc(col) if isinstance(col, str) else col
        for n in ('Col', '_mat'):
            if n in me.color_attributes: me.color_attributes.remove(me.color_attributes[n])
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); b = me.color_attributes.new('Mat', 'FLOAT_COLOR', 'CORNER')
        k = SURF[surf]
        a.data.foreach_set('color', [*c, 1.0]*len(me.loops)); b.data.foreach_set('color', [k[0], k[1], k[2], k[3]]*len(me.loops))
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth))
        s.groups.setdefault(group, []).append(ob); return ob

def new(name, bm):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob

def bevel(ob, w=.006, seg=2, ang=35):
    m = ob.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(ang); m.harden_normals = False; return ob
def solid(ob, t=.012, off=-1):
    m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = t; m.offset = off; m.use_even_offset = True; return ob
def subd(ob, n=1): m = ob.modifiers.new('d', 'SUBSURF'); m.levels = n; m.render_levels = n; return ob
def apply(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    return ob
def cut(ob, *tools):
    apply(ob)
    for t in tools:
        apply(t); m = ob.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = t; m.solver = 'EXACT'; apply(ob)
        bpy.data.objects.remove(t, do_unlink=True)
    return ob
def warp(ob, f):
    for v in ob.data.vertices: v.co = Vector(f(*v.co))
    return ob
def cull(ob, f):
    """Delete faces whose centre satisfies f(x,y,z)."""
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[p for p in bm.faces if f(*p.calc_center_median())], context='FACES'); bm.to_mesh(ob.data); bm.free(); return ob
def mirror(ob):
    """A copy on the other side."""
    o = ob.copy(); o.data = ob.data.copy(); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def rbox(x, y, z, r=.05, seg=4, at=(0, 0, 0), div=0, name='rbox'):
    """Rounded box of full size x,y,z."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*x, v.co.y*y, v.co.z*z))
    if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, x*.499, y*.499, z*.499), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    if div:
        for ax, size in ((0, x), (1, y), (2, z)):
            n = max(1, int(size/div))
            for i in range(1, n):
                co = Vector((0, 0, 0)); co[ax] = -size/2+size*i/n; no = Vector((0, 0, 0)); no[ax] = 1
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no)
    for v in bm.verts: v.co += Vector(at)
    return new(name, bm)

def tube(path, r=.012, seg=8, closed=False, name='tube', cap=True, smooth=0):
    """Round bar along points. smooth>0 rounds the corners with that many extra points."""
    P = [Vector(p) for p in path]
    if smooth:
        Q = []; n = len(P); rng = range(n) if closed else range(n-1)
        for i in rng:
            p0 = P[(i-1) % n] if closed or i > 0 else P[i]; p1 = P[i]; p2 = P[(i+1) % n]; p3 = P[(i+2) % n] if closed or i+2 < n else p2
            for k in range(smooth):
                t = k/smooth; Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        if not closed: Q.append(P[-1])
        P = Q
    bm = bmesh.new(); rings = []; n = len(P); up = None
    for i, p in enumerate(P):
        a = P[(i-1) % n] if closed or i else p; b = P[(i+1) % n] if closed or i < n-1 else p
        d = (b-a).normalized()
        if up is None: up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))
        s = d.cross(up).normalized(); up = s.cross(d).normalized(); rr = r(i/(n-1)) if callable(r) else r
        rings.append([bm.verts.new(p+(s*math.cos(q)+up*math.sin(q))*rr) for q in [2*math.pi*j/seg for j in range(seg)]])
    m = n if closed else n-1
    for i in range(m):
        A, B = rings[i], rings[(i+1) % n]
        for j in range(seg): bm.faces.new((A[j], A[(j+1) % seg], B[(j+1) % seg], B[j]))
    if cap and not closed: bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return new(name, bm)

def lathe(prof, at=(0, 0, 0), axis='x', seg=32, name='lathe', cap=True):
    """prof: list of (offset along axis, radius). cap=False leaves the ends open: rims, bowls and tyres need that, or a flat disc covers them."""
    bm = bmesh.new(); R = []
    for o, r in prof:
        ring = []
        for j in range(seg):
            q = 2*math.pi*j/seg; c, s = math.cos(q)*r, math.sin(q)*r
            v = {'x': (o, c, s), 'y': (c, o, s), 'z': (c, s, o)}[axis]; ring.append(bm.verts.new(Vector(v)+Vector(at)))
        R.append(ring)
    for i in range(len(R)-1):
        for j in range(seg): bm.faces.new((R[i][j], R[i][(j+1) % seg], R[i+1][(j+1) % seg], R[i+1][j]))
    for ring in (R[0], R[-1]) if cap else ():
        if (ring[0].co-ring[seg//2].co).length > 1e-4: bm.faces.new(ring)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return new(name, bm)

def outward(ob, d=(0, 1, 0)):
    """An open sheet has two sides. Make its front the one that faces d."""
    me = ob.data; me.update(); d = Vector(d)
    if sum(p.normal.dot(d)*p.area for p in me.polygons) < 0: me.flip_normals()
    return ob
def loft(sections, closed=False, cap=False, name='loft'):
    """Skin across sections, each a list of points with the same count."""
    bm = bmesh.new(); R = [[bm.verts.new(Vector(p)) for p in s] for s in sections]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for j in range(n if closed else n-1): bm.faces.new((a[j], a[(j+1) % n], b[(j+1) % n], b[j]))
    if cap: bm.faces.new(R[0]); bm.faces.new(list(reversed(R[-1])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return new(name, bm)

def poly(pts, thick=.01, axis=(1, 0, 0), name='poly'):
    """Flat outline given thickness along an axis."""
    bm = bmesh.new(); A = [bm.verts.new(Vector(p)) for p in pts]; f = bm.faces.new(A)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); d = Vector(axis)*thick
    for v in r['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co += d
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return new(name, bm)

def face_out(ob, sg):
    """Open dishes have no inside, so say which side is the outside: away from the axle."""
    me = ob.data; me.update()
    if sum(p.normal.x*p.area for p in me.polygons)*sg < 0: me.flip_normals()
    return ob
def words(t, size, at):
    """Flat letters facing +y, for a plate that turns with the steering. The lettering sheet only reaches the body."""
    c = bpy.data.curves.new('w', 'FONT'); c.body = t; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; c.fill_mode = 'FRONT'; o = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); ob = bpy.data.objects.new('w', me); bpy.context.collection.objects.link(ob); me.materials.clear()
    ob.data.transform(Matrix.Translation(at) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return outward(ob)
def cyl(r, depth, at=(0, 0, 0), axis='x', seg=32, name='cyl'): return lathe([(-depth/2, r), (depth/2, r)], at, axis, seg, name)

def spline(pts, n):
    """Catmull-Rom through 2D/3D control points, n samples."""
    P = [Vector(p) for p in pts]; out = []
    for k in range(n):
        t = k/(n-1)*(len(P)-1); i = min(int(t), len(P)-2); f = t-i
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        out.append(.5*((2*p1)+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
    return out

def wheel(V, group, x, y, r=.205, w=.095, rim='#c9ccd0', hub='#8d9094', side=0, spokes=0, a=.60):
    """Tyre with tread blocks, pressed-steel rim, nuts. Centre at (x,y,r)."""
    c = (x, y, r); h = w/2
    b = 1-a; prof = [(-h*.62, r*a), (-h*.9, r*(a+b*.15)), (-h, r*(a+b*.5)), (-h*.93, r*(a+b*.825)), (-h*.70, r*.985), (0, r), (h*.70, r*.985), (h*.93, r*(a+b*.825)), (h, r*(a+b*.5)), (h*.9, r*(a+b*.15)), (h*.62, r*a)]
    V.add(lathe(prof, c, 'x', 40, cap=False), '#17181a', 'rubber', group, 60)
    bm = bmesh.new()
    for k in range(26):  # tread
        q = 2*math.pi*k/26
        for sx in (-1, 0, 1):
            m = Matrix.Translation(c) @ Matrix.Rotation(q+(.12*sx), 4, 'X') @ Matrix.Translation((sx*w*.29, 0, r*(.992 if sx == 0 else .972))) @ Matrix.Rotation(sx*-.28, 4, 'Y') @ Matrix.Diagonal((w*.21, r*.155, r*.035, 1))
            bmesh.ops.create_cube(bm, size=1, matrix=m)
    V.add(new('tread', bm), '#141517', 'rubber', group, 30)
    if spokes == 'wire':   # motorcycle wheel: rim, hub, brake drum, 32 crossed spokes
        V.add(solid(lathe([(-h*.62, r*a), (-h*.74, r*(a+.03)), (-h*.60, r*(a-.03)), (-h*.2, r*(a-.055)), (h*.2, r*(a-.055)), (h*.60, r*(a-.03)), (h*.74, r*(a+.03)), (h*.62, r*a)], c, 'x', 40, cap=False), .004, 0), rim, 'worn', group, 40)
        V.add(lathe([(-h*.95, r*.05), (-h*.95, r*.11), (-h*.30, r*.12), (h*.10, r*.12), (h*.12, r*.24), (h*.72, r*.25), (h*.80, r*.05)], c, 'x', 24), rim, 'worn', group, 30); V.add(cyl(r*.035, w*1.5, c, 'x', 10), hub, 'steel', group)
        for i in range(32):
            q = 2*math.pi*i/32; sg = 1 if i % 2 else -1; t = q+(.42 if i % 4 < 2 else -.42); V.add(tube([(x+sg*h*(.62 if sg < 0 else .16), y+math.cos(t)*r*(.12 if sg < 0 else .24), r+math.sin(t)*r*(.12 if sg < 0 else .24)), (x, y+math.cos(q)*r*(a-.05), r+math.sin(q)*r*(a-.05))], .0026, 4, cap=False), rim, 'worn', group)
        V.pivot[group] = c; return
    for sg in ((-1, 1) if side == 0 else (side,)):
        d = [(sg*h*.62, r*.60), (sg*h*.80, r*.62), (sg*h*.78, r*.56), (sg*h*.30, r*.52), (sg*h*.22, r*.30), (sg*h*.45, r*.24), (sg*h*.55, r*.13), (sg*h*.95, r*.12), (sg*h*1.0, r*.07), (sg*h*1.0, .0001)]
        if spokes:   # cast wheel: rim ring, spokes that widen outwards, hub, dark behind
            V.add(face_out(lathe([(0, r*.60), (0, .0001)], (c[0]+sg*h*.05, c[1], c[2]), 'x', 32, cap=False), sg), '#1a1b1d', 'black', group, 30); V.add(face_out(lathe([(sg*h*.62, r*.60), (sg*h*.88, r*.63), (sg*h*.86, r*.56), (sg*h*.10, r*.53)], c, 'x', 32, cap=False), sg), rim, 'worn', group, 30); V.add(face_out(lathe([(sg*h*.10, r*.17), (sg*h*.80, r*.16), (sg*h*.90, r*.10), (sg*h*.90, .0001)], c, 'x', 20, cap=False), sg), hub, 'steel', group, 30)
            for k in range(spokes):
                b = bevel(poly([(0, -r*.035, r*.12), (0, r*.035, r*.12), (0, r*.095, r*.565), (0, -r*.095, r*.565)], sg*h*.34, (1, 0, 0)), .003); b.data.transform(Matrix.Translation((c[0]+sg*h*.36, c[1], c[2])) @ Matrix.Rotation(2*math.pi*k/spokes, 4, 'X')); V.add(b, rim, 'worn', group, 30)
            continue
        V.add(face_out(lathe(d, c, 'x', 32, cap=False), sg), rim, 'worn', group, 30)
        bm = bmesh.new()
        for k in range(4):
            q = 2*math.pi*k/4+.4; bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r*.045, radius2=r*.04, depth=w*.16, matrix=Matrix.Translation((c[0]+sg*h*.48, c[1]+math.cos(q)*r*.19, c[2]+math.sin(q)*r*.19)) @ Matrix.Rotation(math.pi/2, 4, 'Y'))
        V.add(new('nuts', bm), hub, 'steel', group, 30)
    V.pivot[group] = c

def lamp(V, at, r=.045, kind='lampr', ring='#2a2c2e', axis='y', d=.03, sgn=-1, group='body', seg=24):
    """Round lamp: bezel plus domed lens. sgn is the way it faces along the axis."""
    if kind == 'lampw' and r > .04:
        V.add(lathe([(sgn*-.02, r*1.02), (sgn*d*.5, r*1.13), (sgn*d*.9, r*1.10), (sgn*d*.8, r*.98), (sgn*d*.2, r*.80), (sgn*-d*.1, r*.52)], at, axis, seg, cap=False), ring, 'chrome', group); V.add(lathe([(sgn*-d*.1, r*.56), (sgn*d*.35, r*.42), (sgn*d*.5, r*.2), (sgn*d*.52, .0001)], at, axis, seg, cap=False), '#e9ecef', kind, group); return
    V.add(lathe([(sgn*-.02, r*1.02), (sgn*d*.5, r*1.16), (sgn*d*.75, r*1.12), (sgn*d*.7, r*.98)], at, axis, seg), ring, 'chrome' if ring in ('#dfe3e6',) else 'black', group)
    V.add(lathe([(sgn*d*.55, r), (sgn*d*.95, r*.92), (sgn*d*1.25, r*.62), (sgn*d*1.36, r*.25), (sgn*d*1.38, .0001)], at, axis, seg), {'lampr': '#b3150f', 'lampa': '#e07a12', 'lampw': '#e9ecef'}[kind], kind, group)

def decal(V, name, uv, corners, group='decal', nx=10, ny=3, bulge=None):
    """A lettered patch. corners: top-left, top-right, bottom-right, bottom-left as seen. uv: x0,y0,x1,y1 in the sheet, 0..1 from the top."""
    a, b, c, d = [Vector(p) for p in corners]; bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); G = []
    for j in range(ny+1):
        row = []
        for i in range(nx+1):
            s, t = i/nx, j/ny; p = (a*(1-s)+b*s)*(1-t)+(d*(1-s)+c*s)*t
            row.append(bm.verts.new(p))
        G.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((G[j][i], G[j+1][i], G[j+1][i+1], G[j][i+1]))
            for l, (s, t) in zip(f.loops, ((i/nx, j/ny), (i/nx, (j+1)/ny), ((i+1)/nx, (j+1)/ny), ((i+1)/nx, j/ny))):
                l[L].uv = (uv[0]+(uv[2]-uv[0])*s, 1-(uv[1]+(uv[3]-uv[1])*t))
    ob = new(name, bm); V.groups.setdefault(group, []).append(ob); return ob
