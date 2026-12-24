import bpy,math,sys
from mathutils import Vector
R=int(sys.argv[1]);SP=int(sys.argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def poly(pts,d,bev,m,y=0,name='p'):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,0,1)
    s.use_cyclic_u=True;cu.extrude=d;cu.bevel_depth=bev;cu.bevel_resolution=8;cu.offset=-bev;o=bpy.data.objects.new(name,cu);C.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location.y=y;cu.materials.append(m);return o
def rnd(pts,r,n=10):
    o=[];N=len(pts)
    for i,p in enumerate(pts):
        p=Vector(p);a=Vector(pts[i-1])-p;b=Vector(pts[(i+1)%N])-p;an=a.angle(b);t=min(r/math.tan(an/2),a.length*.45,b.length*.45);A=p+a.normalized()*t;B=p+b.normalized()*t
        for k in range(n+1):
            u=k/n;o.append(tuple(A*(1-u)**2+p*2*u*(1-u)+B*u*u))
    return o
def tube(pts,r,m,y):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(p[0],y,p[1],1)
    cu.bevel_depth=r;cu.bevel_resolution=10;cu.use_fill_caps=True;o=bpy.data.objects.new('t',cu);C.objects.link(o);cu.materials.append(m)
    for p in(pts[0],pts[-1]):bpy.ops.mesh.primitive_uv_sphere_add(radius=r*.999,location=(p[0],y,p[1]),segments=32,ring_count=16);q=bpy.context.object;q.data.materials.append(m);q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
def mt(n,c,rough,tr,ior=1.45,em=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Transmission Weight'].default_value=tr;b.inputs['IOR'].default_value=ior;b.inputs['Coat Weight'].default_value=.6;b.inputs['Coat Roughness'].default_value=.03
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    return m
G=mt('g',(.13,.62,.35),.10,.80,1.30);D=mt('d',(.015,.27,.12),.08,.55,1.4);W=mt('w',(.95,.97,.95),.18,0,em=.12)
poly(rnd([(-.98,-1.05),(.98,-1.05),(.98,.28),(0,1.10),(-.98,.28)],.24),.20,.12,G)
poly(rnd([(.50,.5),(.84,.5),(.84,1.30),(.50,1.30)],.09),.11,.07,D,.06)
q=rnd([(-1.30,.06),(0,1.20),(1.30,.06)],.0001)[11:22] if 0 else None
a=[(-1.24,.16)]+[tuple(Vector((-.16,1.07))*(1-u)**2+Vector((0,1.21))*2*u*(1-u)+Vector((.16,1.07))*u*u) for u in[i/12 for i in range(13)]]+[(1.24,.16)]
tube(a,.185,D,-.04)
E=[(.02+.42*math.cos(t),-.32+.42*math.sin(t)) for t in[math.radians(48+i*(264/40)) for i in range(41)]]
tube(E,.082,W,-.40);tube([(-.60,-.22),(.08,-.22)],.072,W,-.40);tube([(-.60,-.44),(.03,-.44)],.072,W,-.40)
wm=mt('b',(1,1,1),.9,0);bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-1.13));bpy.context.object.is_shadow_catcher=True
P=bpy.data.objects.new('c',bpy.data.cameras.new('c'));C.objects.link(P);S.camera=P;P.location=(-1.75,-8.2,1.75);P.rotation_euler=(Vector((-.03,0,.07))-P.location).to_track_quat('-Z','Y').to_euler();P.data.lens=84
def ar(l,e,sz,c=(1,1,1)):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=sz;d.color=c;o=bpy.data.objects.new('a',d);C.objects.link(o);o.location=l;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
ar((-4,-4,5),150,2.2);ar((4,-3,2.5),35,1.4);ar((1.5,4,3),110,3,(.9,1,.94));ar((0,2.4,-.2),14,2.2,(.75,1,.85))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.62
S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=14;S.cycles.transmission_bounces=12;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=R;S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='Standard';S.render.filepath='/home/claude/blend/ic.png';bpy.ops.render.render(write_still=True)
