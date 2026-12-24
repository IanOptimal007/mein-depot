import bpy,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.import_scene.gltf(filepath='/home/claude/blend/tier/Fox.glb')
arm=[o for o in S.objects if o.type=='ARMATURE'][0];m=[o for o in S.objects if o.type=='MESH' and len(o.data.vertices)>200][0]
for o in S.objects:
    if o.type=='MESH' and o!=m:o.hide_render=True
import bmesh
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.02);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m.data);bm.free();m.data.update()
def fell(x):
    n=x.node_tree.nodes;l=x.node_tree.links;b=n['Principled BSDF'];b.inputs['Roughness'].default_value=1
    k=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.22;t.inputs['Detail'].default_value=6;tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,3,.8);l.new(tc.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],t.inputs[0])
    r=n.new('ShaderNodeMapRange');l.new(t.outputs[0],r.inputs[0]);r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.45;r.inputs[4].default_value=1.0
    h=n.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value=.485;h.inputs['Saturation'].default_value=1.02
    if k:l.new(k,h.inputs['Color'])
    l.new(r.outputs[0],h.inputs['Value']);l.new(h.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=3;l.new(t.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal'])
sb=m.modifiers.new('s','SUBSURF');sb.levels=sb.render_levels=1
for p in m.data.polygons:p.use_smooth=True
for x in m.data.materials:fell(x)
bb=[m.matrix_world@Vector(c) for c in m.bound_box];lo=[min(v[i] for v in bb) for i in range(3)];hi=[max(v[i] for v in bb) for i in range(3)];print('BB',lo,hi,[a.name+str(tuple(a.frame_range)) for a in bpy.data.actions],S.render.fps)
L=max(hi[0]-lo[0],hi[1]-lo[1]);cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2;lang=1 if hi[1]-lo[1]>hi[0]-lo[0] else 0
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=L*1.30;c.clip_end=L*50;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
z=(lo[2]+hi[2])/2;d=Vector((1,-.10,.10)) if lang else Vector((.10,-1,.10))
ce=Vector((cx,cy,lo[2]+L*.40));co.location=ce+d*L*6;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('s','SUN');l.energy=2.7;l.angle=.3;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(math.radians(42),0,math.radians(50))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.resolution_x=210;S.render.resolution_y=150;S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='Standard'
if not arm.animation_data:arm.animation_data_create()
for t in list(arm.animation_data.nla_tracks):arm.animation_data.nla_tracks.remove(t)
for nm,n in(('Walk',12),('Survey',18)):
    a=[x for x in bpy.data.actions if x.name.startswith(nm)][0];arm.animation_data.action=a
    try:arm.animation_data.action_slot=a.slots[0]
    except Exception as e:print(e)
    f0,f1=a.frame_range
    for i in range(n):
        f=f0+(f1-f0)*i/n;S.frame_set(int(f),subframe=f-int(f));S.render.filepath=f'/home/claude/blend/tier/{nm}-{i:02d}.png';bpy.ops.render.render(write_still=True)
