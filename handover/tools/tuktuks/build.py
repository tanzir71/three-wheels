"""python3 build.py --out <folder> [names]   Builds each tuktuk, bakes soft shade into its colours, writes one GLB per vehicle plus sizes.json."""
import sys, os, json
from kit import *
import tuktuks, numpy as np
a = sys.argv[1:]; out = a[a.index('--out')+1] if '--out' in a else '.'; names = [x for x in a if x in tuktuks.ALL] or list(tuktuks.ALL); os.makedirs(out, exist_ok=True)
info = json.load(open(out+'/sizes.json')) if os.path.exists(out+'/sizes.json') else {}
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7); V = Veh(); tuktuks.ALL[n](V); objs = {}
    keep = {o for L in V.groups.values() for o in L}
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    for g, L in V.groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = g; o.data.name = g; objs[g] = o
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
    # lettering is dropped onto the panel behind it, so it follows every curve
    from mathutils.bvhtree import BVHTree
    if 'decal' in objs:
        B = objs['body'].data; T = BVHTree.FromPolygons([v.co.copy() for v in B.vertices], [list(p.vertices) for p in B.polygons]); D = objs['decal'].data; D.update(); nn = {}
        for p in D.polygons:
            for i in p.vertices: nn.setdefault(i, Vector()); nn[i] += p.normal
        for i, v in enumerate(D.vertices):
            n0 = nn[i].normalized(); best = None
            for sg in (1, -1):
                hit = T.ray_cast(v.co+n0*sg*.16, -n0*sg, .34)
                out_ = sum(a*b for a, b in zip((v.co.x if abs(n0.x) > .5 else 0, v.co.y+.1 if abs(n0.y) > .5 else 0, 0), n0*sg))
                if hit[0] is not None and out_ > 0: best = hit[0]+n0*sg*.0035
            if best: v.co = best
    # soft shade: rays from every corner against the whole vehicle and the ground
    vs, fs = [], []
    for g, o in objs.items():
        if g in ('glass', 'decal'): continue
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[k+i for i in p.vertices] for p in o.data.polygons]
    k = len(vs); vs += [Vector((x, y, -.002)) for x, y in ((-4, -4), (4, -4), (4, 4), (-4, 4))]; fs.append([k, k+1, k+2, k+3]); T = BVHTree.FromPolygons(vs, fs)
    rng = np.random.default_rng(3); D = rng.normal(size=(26, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]
    for g, o in objs.items():
        if g in ('glass', 'decal'): continue
        me = o.data; N = [v.normal.copy() for v in me.vertices]; ao = np.ones(len(me.vertices))
        for i, v in enumerate(me.vertices):
            h = w = 0
            for d in D:
                e = (d+N[i]*1.02); 
                if e.length < .05: continue
                e.normalize(); w += 1; hit = T.ray_cast(v.co+N[i]*.004, e, .9)
                if hit[0] is not None: h += 1-(hit[3]/.9)**.7*.6
            ao[i] = max(.12, 1-h/max(1, w))
        c = me.color_attributes['Col']; buf = np.empty(len(me.loops)*4, np.float32); c.data.foreach_get('color', buf); buf = buf.reshape(-1, 4); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); buf[:, 3] = ao[li]; c.data.foreach_set('color', buf.ravel())
    lo = [min(min((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for g, o in objs.items()) for i in range(3)]; hi = [max(max((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for g, o in objs.items()) for i in range(3)]
    tris = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs.values())
    for g, p in V.pivot.items():   # origin at the joint, so the game can turn it
        o = objs[g]; o.data.transform(Matrix.Translation(-Vector(p))); o.location = p
    for o in objs.values():        # forward +y to Blender's -y, so glTF gets front = +Z
        o.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); o.location = Matrix.Rotation(math.pi, 4, 'Z') @ o.location
        for name in ('Mat',):
            if name in o.data.color_attributes: at = o.data.color_attributes[name]; at.name = '_MAT'
        m = bpy.data.materials.new(o.name); o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.export_scene.gltf(filepath=f'{out}/{n}.glb', export_format='GLB', export_yup=True, export_attributes=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_all_vertex_colors=False, export_apply=False, export_materials='EXPORT', export_normals=True, export_animations=False)
    info[n] = dict(size=[round(hi[i]-lo[i], 2) for i in range(3)], triangles=tris, pivots={k: [round(x, 3) for x in (-p[0], p[2], p[1])] for k, p in V.pivot.items()}, kb=round(os.path.getsize(f'{out}/{n}.glb')/1024)); print(n, info[n]['size'], tris, info[n]['kb'], 'KB', flush=True)
    json.dump(info, open(out+'/sizes.json', 'w'), indent=1)
