"""python3 props.py <out.glb>   Roadside things for the six regions, built with the tuktuk kit. The scan each surface uses is in Mat.a: .04 thatch, .08 plaster, .12 rock, .16 wood."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tuktuks'))
from kit import *
SURF.update(thatch=(.95, 0, 0, .04), plaster=(.9, 0, 0, .08), rock=(.85, 0, .1, .12), plank=(.8, 0, 0, .16), tin=(.45, .6, 0, 0))
rnd = random.Random(4); R = rnd.uniform
def corr(V, w, l, at, col, tilt=0, surf='tin'):   # corrugated sheet
    S = []
    for j in range(2): S.append([Vector((x, (j-.5)*l, .012*math.cos(x*82))) for x in [-w/2+w*i/60 for i in range(61)]])
    o = loft(S); M = Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, 'X'); o.data.transform(M); V.add(solid(o, .004), col, surf, smooth=60)
def km_stone(V):
    pr = [(-.21, .0), (.21, .0), (.21, .50), (.17, .62), (.09, .70), (0, .725), (-.09, .70), (-.17, .62), (-.21, .50)]; V.add(bevel(poly([(x, -.07, z) for x, z in pr], .14, (0, 1, 0)), .012, 3), '#e9e6da', 'plaster'); V.add(bevel(poly([(x*1.004, -.0705, z) for x, z in pr if z > .49]+[(-.211, -.0705, .47), (.211, -.0705, .47)][::-1], .141, (0, 1, 0)), .012, 3), '#e2b21f', 'plaster'); V.add(rbox(.5, .22, .06, .01, 1, (0, 0, .02)), '#8d877a', 'plaster')
def guard(V):
    V.add(bevel(rbox(.15, .15, .82, .02, 2, (0, 0, .36))), '#ebe8dd', 'plaster')
    for z in (.18, .50): V.add(bevel(rbox(.154, .154, .16, .02, 2, (0, 0, z))), '#1d1e20', 'plaster')
def pole(V):
    V.add(tube([(0, 0, -.3), (0, 0, 7.6)], lambda t: .13-.045*t, 10), '#a09a8d', 'plaster')
    for z, w in ((7.25, 1.7), (6.75, 1.3)): V.add(rbox(w, .07, .09, .01, 1, (0, .10, z)), '#5b5148', 'plank'); [V.add(lathe([(0, .02), (.03, .045), (.06, .03), (.09, .045), (.12, .02), (.13, .0001)], (x, .10, z+.04), 'z', 10), '#7d8d8f', 'glass') for x in (-w/2+.08, 0 if w > 1.5 else .0, w/2-.08)]
    V.add(cyl(.16, .5, (.28, 0, 6.1), 'z', 16), '#6f7678', 'steel')
def chevron(V):
    V.add(tube([(0, 0, -.2), (0, 0, 1.0)], .03, 8), '#8f9498', 'steel'); V.add(bevel(rbox(.62, .03, .62, .02, 2, (0, -.03, 1.25))), '#e8b41c', 'worn')
    for i in (-1, 0, 1): V.add(poly([(-.02+i*.19, -.05, 1.52), (.09+i*.19, -.05, 1.52), (-.02+i*.19, -.05, 1.25), (.09+i*.19, -.05, .98), (-.02+i*.19, -.05, .98), (-.13+i*.19, -.05, 1.25)], .004, (0, 1, 0)), '#15171a', 'worn')
def stall(V):      # the tea stall: bamboo frame, tin roof, counter, kettle, jars, hanging packets, bench
    for x in (-1.25, 1.25):
        for y, h in ((-.85, 2.25), (.85, 1.95)): V.add(tube([(x, y, -.1), (x+R(-.03, .03), y, h)], .045, 8), '#a98d5a', 'plank')
    corr(V, 3.3, 2.5, (0, 0, 2.17), '#8f938f', .13); corr(V, 1.2, 1.1, (-.7, .3, 2.23), '#8a5136', .13)
    for i in range(16): V.add(tube([(-1.25+i*2.5/15, .86, 0), (-1.25+i*2.5/15, .86, 1.95)], .036, 6), ('#a58a58', '#937a4c', '#b39a68')[i % 3], 'plank')
    V.add(bevel(rbox(2.5, .62, .05, .01, 1, (0, -.72, .86))), '#6e4c2e', 'plank'); V.add(bevel(rbox(2.46, .04, .8, .01, 1, (0, -1.0, .44))), '#2f6f6a', 'worn'); [V.add(bevel(rbox(.05, .03, .76, .006, 1, (x, -1.03, .44))), '#e4d9b8', 'worn') for x in (-1.18, -.4, .4, 1.18)]
    V.add(lathe([(0, .02), (0, .14), (.12, .16), (.20, .11), (.24, .04), (.27, .02), (.28, .0001)], (.65, -.70, .98), 'z', 20), '#9fa3a4', 'steel'); V.add(tube([(.79, -.70, 1.05), (.89, -.70, 1.12), (.92, -.70, 1.20)], .016, 8), '#9fa3a4', 'steel'); V.add(cyl(.17, .10, (.65, -.70, .93), 'z', 18), '#2a2523', 'rock')
    for i in range(6): V.add(cyl(.075, .20, (-1.05+i*.19, -.68, .99), 'z', 14), ('#c98a3a', '#b9b08a', '#a8432c')[i % 3], 'glass'); V.add(cyl(.078, .03, (-1.05+i*.19, -.68, 1.10), 'z', 14), '#b3261f', 'worn')
    for i in range(13): x = -1.15+i*.19; V.add(rbox(.13, .02, .19, .01, 1, (x, -.92, 1.86-R(0, .05))), ('#c23a2a', '#2b6fae', '#e2b21f', '#2c8a4a')[i % 4], 'vinyl')
    for k in range(3):
        for i in range(9): q = i*.7; V.add(tube([(1.02-k*.27+.05*math.cos(q), -.86+.05*math.sin(q), 1.80-i*.018), (1.02-k*.27+.085*math.cos(q), -.86+.085*math.sin(q), 1.69-i*.018)], .016, 5), '#d9b02a', 'vinyl')
    V.add(bevel(rbox(2.1, .28, .045, .01, 1, (0, -1.75, .45))), '#7a5535', 'plank'); [V.add(tube([(x, y, 0), (x*.97, y, .44)], .025, 6), '#6c4a2d', 'plank') for x in (-.9, .9) for y in (-1.84, -1.66)]
def boat(V):       # nouka, moored
    n = 26; S = []; I = []
    for i in range(n):
        t = -1+2*i/(n-1); w = .62*(1-abs(t)**2.6)**.75+.015; z0 = .02+.62*abs(t)**2.7; z1 = .46+.62*abs(t)**2.4; y = 3.6*t; S.append([Vector((w*math.sin(q), y, z0+(z1-z0)*(1-math.cos(q))**1.0*.98)) for q in [-1.57+3.14*k/12 for k in range(13)]])
    V.add(solid(loft(S), .035), '#3a2a20', 'plank', smooth=60)
    for y in (-2.2, -1.3, 1.6, 2.4): V.add(bevel(rbox(1.0*(1-abs(y/3.6)**2.6)**.7, .22, .035, .008, 1, (0, y, .43+.3*abs(y/3.6)**2.4))), '#7b5a3a', 'plank')
    g = []
    for i in range(12): t = i/11; g.append([Vector((.60*math.sin(q), -1.0+2.2*t, .46+.72*math.cos(q))) for q in [-1.5+3.0*k/14 for k in range(15)]])
    V.add(solid(loft(g), .03), '#a3895a', 'thatch', smooth=60)
def hut(V):        # Thai rice-field hut
    for x in (-1.1, 1.1):
        for y in (-.9, .9): V.add(tube([(x, y, -.3), (x, y, 2.35)], .06, 8), '#8d7650', 'plank')
    V.add(bevel(rbox(2.7, 2.3, .08, .01, 1, (0, 0, .85))), '#9a7f52', 'plank'); [V.add(tube([(x, -1.1, z), (x, 1.1, z)], .03, 6), '#a58a58', 'plank') for x in (-1.15, 1.15) for z in (1.15, 1.4)]
    for sg in (-1, 1): S = [[Vector((-1.75+3.5*i/10, sg*(.02+1.65*f), 3.0-1.05*f+.02*math.sin(i*2+f*5))) for i in range(11)] for f in (0, .33, .66, 1)]; V.add(solid(loft(S), .11), '#8f7d58', 'thatch', smooth=60)
def bhunga(V):     # round mud house of Kutch
    V.add(lathe([(0, 2.45), (.45, 2.42), (.5, 2.2), (2.1, 2.12), (2.15, 1.9)], (0, 0, 0), 'z', 40), '#d6b58c', 'plaster', smooth=40); S = []
    V.add(lathe([(1.85, 2.75), (1.95, 2.80), (2.6, 1.95), (3.4, .95), (3.85, .18), (3.95, .0001)], (0, 0, 0), 'z', 36), '#a08a5e', 'thatch', smooth=50); V.add(bevel(rbox(.95, .3, 1.75, .03, 2, (0, -2.15, .95))), '#5d3b22', 'plank'); V.add(bevel(rbox(1.2, .2, .12, .02, 2, (0, -2.2, 1.86))), '#efe6d2', 'plaster')
    for i in range(30):
        q = -1.57+(.30+i*.09)*(1 if i % 2 else -1)*.95; 
        for z, c in ((1.55, '#b5291f'), (1.30, '#1f7a6a')): V.add(rbox(.13, .03, .13, .01, 1, (0, 0, 0)), c, 'worn'); o = V.groups['body'][-1]; o.data.transform(Matrix.Rotation(q+1.57, 4, 'Z') @ Matrix.Translation((0, -2.17, z)) @ Matrix.Rotation(.785, 4, 'Y'))
def duka(V):       # Kenyan roadside shop, painted tin
    V.add(bevel(rbox(3.0, 2.2, 2.3, .02, 1, (0, 0, 1.15))), '#2c7a57', 'worn'); corr(V, 3.6, 3.0, (0, -.25, 2.52), '#9c8a7a', -.12)
    for i in range(22): V.add(rbox(.02, .012, 2.25, .004, 1, (-1.48+i*.141, -1.105, 1.15)), '#276d4e', 'worn')
    V.add(bevel(rbox(1.5, .04, .85, .01, 1, (-.5, -1.11, 1.35))), '#1a1512', 'black'); V.add(bevel(rbox(1.6, .32, .05, .01, 1, (-.5, -1.28, .92))), '#8a6238', 'plank'); V.add(bevel(rbox(.75, .05, 1.75, .01, 1, (.95, -1.11, .9))), '#e2d6b4', 'worn'); V.add(bevel(rbox(3.0, .05, .42, .01, 1, (0, -1.16, 2.12))), '#e2b21f', 'worn')
    for i in range(7): V.add(bevel(rbox(.17, .15, .22, .02, 1, (-1.15+i*.2, -1.05, 1.08))), ('#c23a2a', '#e9e3d0', '#2b6fae')[i % 3], 'vinyl')
    V.add(bevel(rbox(1.3, .32, .05, .01, 1, (.7, -1.7, .42))), '#8a6238', 'plank'); [V.add(rbox(.05, .28, .42, .01, 1, (x, -1.7, .2)), '#6c4a2d', 'plank') for x in (.15, 1.25)]
def blob(V, r, col, surf, seed, sc=(1, 1, 1), amp=.28, sub=4, taper=0):
    from mathutils import noise as N
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); k = 1+amp*N.noise(d*1.3+Vector((seed, 0, 0)))*1.6+amp*.5*N.noise(d*3.1+Vector((0, seed, 0)))+amp*.16*abs(N.noise(d*7+Vector((0, 0, seed)))); p = d*k; f = 1-taper*max(0, p.z); v.co = Vector((p.x*sc[0]*f, p.y*sc[1]*f, p.z*sc[2]))*r
    V.add(new('blob', bm), col, surf, smooth=30)
def termite(V): blob(V, 1.0, '#a5532f', 'plaster', 3, (.75, .7, 1.9), .30, 4, .42)
def tukul(V):      # Ethiopian highland house, stone and thatch
    V.add(lathe([(-.3, 2.35), (1.95, 2.3), (2.0, 2.1)], (0, 0, 0), 'z', 36), '#8a8074', 'rock', smooth=40); V.add(lathe([(1.7, 2.85), (1.82, 2.92), (2.7, 1.9), (3.6, .8), (4.1, .12), (4.35, .05), (4.4, .0001)], (0, 0, 0), 'z', 36), '#8b7a58', 'thatch', smooth=50); V.add(bevel(rbox(.9, .3, 1.7, .02, 1, (0, -2.12, .9))), '#4d3524', 'plank')
def wall(V):       # three metres of dry-stone wall
    for j in range(4):
        x = -1.5
        while x < 1.45: w = R(.22, .46); V.add((warp(rbox(w*.97, .42-j*.035, .21, .05, 1, (x+w/2, R(-.02, .02), .08+j*.195)), lambda a, b, c: (a+.02*math.sin(b*19+c*13), b+.02*math.sin(a*17), c+.015*math.sin(a*23)))), ('#7d766c', '#6a645c', '#8c857a', '#716a60')[int(R(0, 4))], 'rock'); x += w
def haystack(V): V.add(lathe([(0, 1.1), (.6, 1.3), (1.3, 1.15), (2.1, .55), (2.6, .12), (2.9, .03), (3.0, .0001)], (0, 0, 0), 'z', 26), '#b39a5e', 'thatch', smooth=60)
def rock_a(V): blob(V, 1.0, '#8d8a84', 'rock', 1, (1.2, .9, .7), .34)
def rock_b(V): blob(V, 1.0, '#8d8a84', 'rock', 7, (1.0, 1.1, .9), .42)
def salt(V): blob(V, 1.0, '#f1ede4', 'plaster', 5, (1.6, 1.6, .9), .10, 4, .5)
def net(V):        # lift net of the haor
    V.add(tube([(0, 0, -1.5), (0, 0, 2.2)], .06, 8), '#7a6644', 'plank'); V.add(tube([(0, 2.4, .6), (0, 0, 2.2), (0, -3.4, 4.4)], .05, 8), '#9a8355', 'plank')
    for sx in (-1, 1):
        for sy in (-1, 1): V.add(tube([(0, -3.4, 4.4), (sx*1.2, -3.4+sy*1.2, 3.6), (sx*2.1, -3.4+sy*2.1, 2.1)], .025, 6, smooth=5), '#a58a58', 'plank')
    for i in range(-6, 7): a = i/6; V.add(tube([(a*2.1, -5.5, 2.1), (a*2.0, -3.4, 1.2+.5*a*a), (a*2.1, -1.3, 2.1)], .006, 4, smooth=6), '#5d6a5a', 'cloth'); V.add(tube([(-2.1, -3.4+a*2.1, 2.1), (0, -3.4+a*2.0, 1.2+.5*a*a), (2.1, -3.4+a*2.1, 2.1)], .006, 4, smooth=6), '#5d6a5a', 'cloth')
ALL = [km_stone, guard, pole, chevron, stall, boat, hut, bhunga, duka, termite, tukul, wall, haystack, rock_a, rock_b, salt, net]
bpy.ops.wm.read_factory_settings(use_empty=True); done = []
for f in ALL:
    V = Veh(); f(V); L = V.groups['body']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = f.__name__; o.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); o.data.color_attributes['Mat'].name = '_MAT'; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4]); bm.to_mesh(o.data); bm.free()
    c = o.data.color_attributes['Col']; hi = max(v.co.z for v in o.data.vertices); buf = [0.0]*(len(o.data.loops)*4); c.data.foreach_get('color', buf)
    for i, l in enumerate(o.data.loops): v = o.data.vertices[l.vertex_index]; buf[i*4+3] = max(.35, min(1, .55+.5*v.co.z/max(.5, min(hi, 1.6))))*(1 if v.normal.z > -.3 else .6)
    c.data.foreach_set('color', buf); m = bpy.data.materials.new(f.__name__); o.data.materials.clear(); o.data.materials.append(m); done.append((f.__name__, sum(len(p.vertices)-2 for p in o.data.polygons)))
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True, export_attributes=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_all_vertex_colors=False, export_normals=True, export_animations=False); print(done, os.path.getsize(sys.argv[1])//1024, 'KB')
