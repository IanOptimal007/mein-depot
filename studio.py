"""Probe der Figuren ohne Tal. Aufruf: v/bin/python studio.py <hack|bau> <Nummern,...> <Ziel>"""
import sys,re;a_=sys.argv[1:];q=open('/home/claude/blend/tal_w.py').read();sys.argv=['x','--','1','16','mittag-ruhig'];exec(q[:q.index('# ---------- Gel')])
gh=lambda x,y:0
exec(open('/home/claude/blend/szene.py').read())
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=9);add(bm2(bm),'b',SN)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;co.location=(-.6,-7,1.3);cam.lens=95;t_=Vector((.35,0,.55));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler()
sl=bpy.data.lights.new('s','SUN');so=bpy.data.objects.new('s',sl);C.objects.link(so);sl.energy=3.5;sl.angle=.03;so.rotation_euler=Vector((-.7,-.5,.65)).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
for em,m_ in FOG:m_.inputs[3].default_value=0;m_.inputs[4].default_value=0
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x=460;S.render.resolution_y=480;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
if a_[0]=='hack':hackplatz(0,0,g2(62));a,b=hacken();F=a+b;bild=hack_bild
else:blockwand(.95,-.12,0);baustelle(-.05,-.05,g2(68));a,b=zimmern();F=a+b;bild=bau_bild
if len(a_)>3:cam.lens=float(a_[3]);S.render.resolution_x=700;S.render.resolution_y=700
print('Bilder',len(a),len(b))
for i in map(int,a_[1].split(',')):bild(F[i]);m_=M1 if a_[0]=='hack' else M2;print('Bild',i,'fehlt',round(m_.fehlt,3),getattr(m_,'wo',''),(m_.P[IX['pelvis']]-m_.k[IX['pelvis']]).round(2));S.render.filepath=f'{a_[2]}-{i:02d}.png';bpy.ops.render.render(write_still=True)
