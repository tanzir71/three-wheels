"""python3 preview.py <glb folder> <out.png> [names]   Quick clay-and-colour check of the models from behind, side and front."""
import bpy, sys, math, os
from mathutils import Vector
d, out, *names = sys.argv[1:]; names = names or sorted(f[:-4] for f in os.listdir(d) if f.endswith('.glb')); shots = []
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{d}/{n}.glb'); S = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        m = bpy.data.materials.new('p'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; o.data.materials.clear(); o.data.materials.append(m)
        if o.name.startswith('glass'): b.inputs['Alpha'].default_value = .25; b.inputs['Roughness'].default_value = .05; continue
        if o.name.startswith('decal'): b.inputs['Base Color'].default_value = (.8, .75, .6, 1); continue
        ca = o.data.color_attributes; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = ca[0].name; g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; t.links.new(c.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], b.inputs['Base Color'])
        if '_MAT' in o.data.attributes:
            q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = '_MAT'; s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs['Color'], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Roughness']); t.links.new(s.outputs[1], b.inputs['Metallic']); t.links.new(s.outputs[2], b.inputs['Coat Weight'])
    bpy.ops.mesh.primitive_plane_add(size=40); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    L = bpy.data.lights.new('s', 'SUN'); L.energy = 3; L.angle = .1; lo = bpy.data.objects.new('s', L); lo.rotation_euler = (.8, .3, .6); S.collection.objects.link(lo)
    cam = bpy.data.cameras.new('c'); cam.lens = 45; co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co; S.render.engine = 'CYCLES'; S.cycles.samples = 14; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 460, 400; S.view_settings.view_transform = 'AgX'
    for i, p in enumerate(((1.3, 5.0, 2.0), (5.3, 1.1, 1.5), (-2.6, -4.6, 1.7))):
        co.location = p; co.rotation_euler = (Vector((0, .1, .85))-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); f = f'/tmp/pv_{n}_{i}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); shots.append(f)
import cv2, numpy as np
R = [np.hstack([cv2.imread(f) for f in shots[i:i+3]]) for i in range(0, len(shots), 3)]; cols = 2 if len(R) > 2 else 1; R += [R[-1]*0]*((-len(R)) % cols); cv2.imwrite(out, np.vstack([np.hstack(R[i:i+cols]) for i in range(0, len(R), cols)]))
