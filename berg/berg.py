import bpy,sys,math,numpy as np
from mathutils import Vector
ar=sys.argv[1:];SC=float(ar[0]);SPP=int(ar[1]);JOBS=ar[2].split(',');SA=ar[3] if len(ar)>3 else 'wi'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
h=np.load('/home/claude/blend/berg/h.npy');H,W=h.shape;X0,X1,Y0,Y1=-520,520,70,870
x=np.linspace(X0,X1,W,dtype=np.float32);y=np.linspace(Y0,Y1,H,dtype=np.float32);co_=np.empty((H*W,3),np.float32);co_[:,0]=np.tile(x,H);co_[:,1]=np.repeat(y,W);co_[:,2]=h.ravel()
i=(np.arange(H-1)[:,None]*W+np.arange(W-1)[None]).ravel();F=np.stack([i,i+1,i+W+1,i+W],1).astype(np.int32)
# nur was im Blickfeld liegt
cx=(co_[i,0]);cy=co_[i,1]+17;k=(cx/cy>-.72)&(cx/cy<.70);F=F[k];n=len(F)
me=bpy.data.meshes.new('b');me.vertices.add(H*W);me.vertices.foreach_set('co',co_.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(n,bool));me.update(calc_edges=True)
o=bpy.data.objects.new('b',me);C.objects.link(o)
m=bpy.data.materials.new('b');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];out=N['Material Output'];b.inputs['Roughness'].default_value=.92
g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],sp.inputs[0]);ps=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],ps.inputs[0])
def noi(sc,det=6,st=None):
    t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det
    if st:
        q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=st;L.new(g.outputs['Position'],q.inputs[0]);L.new(q.outputs[0],t.inputs[0])
    else:L.new(g.outputs['Position'],t.inputs[0])
    return t.outputs[0]
def M(op,a,b_=None,c=None):
    q=N.new('ShaderNodeMath');q.operation=op
    for i,v in enumerate((a,b_,c)):
        if v is None:continue
        if isinstance(v,(int,float)):q.inputs[i].default_value=v
        else:L.new(v,q.inputs[i])
    return q.outputs[0]
def sm(v,a,b_):
    q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L.new(v,q.inputs[0]);q.inputs[1].default_value=a;q.inputs[2].default_value=b_;return q.outputs[0]
def mix(f,a,b_):
    q=N.new('ShaderNodeMix');q.data_type='RGBA';L.new(f,q.inputs[0])
    for i,v in((6,a),(7,b_)):
        if isinstance(v,tuple):q.inputs[i].default_value=(*v,1)
        else:L.new(v,q.inputs[i])
    return q.outputs[2]
n1=noi(.10,8);n2=noi(.9,5);ban=noi(.05,6,(1,1,9))
fels=mix(ban,(.075,.082,.10),(.21,.205,.21))
SNL={'wi':0,'fr':52,'so':84,'he':58}[SA]
grund={'wi':(.55,.62,.72),'fr':(.10,.20,.05),'so':(.09,.18,.045),'he':(.20,.16,.06)}[SA]
if SA!='wi':
    gr=sm(M('ADD',M('MULTIPLY',ps.outputs[2],-1),M('MULTIPLY',n1,40)),-52,-22);fels=mix(M('MULTIPLY',gr,sm(sp.outputs[2],.45,.7)),fels,grund)
sl=M('ADD',sp.outputs[2],M('MULTIPLY',M('SUBTRACT',n1,.5),.55));sl=M('ADD',sl,M('MULTIPLY',M('SUBTRACT',n2,.5),.42))
sn=sm(sl,.45,.58)
if SNL:sn=M('MULTIPLY',sn,sm(M('ADD',ps.outputs[2],M('MULTIPLY',M('SUBTRACT',n1,.5),50)),SNL-8,SNL+10))
c=mix(sn,fels,(.86,.90,.96))
L.new(c,b.inputs['Base Color'])
bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.75;bp.inputs['Distance'].default_value=1.6;L.new(noi(.55,8),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
me.materials.append(m)
# Wald am Fuss der Berge: einfache Tannen aus zwei Kegeln
rg=np.random.default_rng(7);K=420000;px=rg.uniform(-420,420,K);py=70+560*rg.random(K)**1.35;ix=((px-X0)/(X1-X0)*(W-1)).astype(int);iy=((py-Y0)/(Y1-Y0)*(H-1)).astype(int);pz=h[iy,ix]
gy,gx=np.gradient(h,(Y1-Y0)/(H-1),(X1-X0)/(W-1));st=np.hypot(gx,gy)[iy,ix]
fl=np.sin(px*.045+2*np.sin(py*.021))*np.sin(py*.037+1.7*np.sin(px*.017))
q=(px/(py+17)>-.71)&(px/(py+17)<.69)&(pz>-5.5)&(pz<30+16*fl+rg.normal(0,5,K))&(st<1.25)&(rg.random(K)<np.clip(.75+.55*fl,.12,1));px,py,pz=px[q],py[q],pz[q];T=len(px);print('Tannen',T)
hh=rg.uniform(2.6,5.2,T)*(1+.0006*py);an=np.arange(7)/7*6.2832;V=[];FF=[];off=0
for z0,z1,r in((.08,.66,.27),(.36,1.0,.19)):
    ph=rg.random(T)*6.28;ring=np.stack([px[:,None]+np.cos(an+ph[:,None])*r*hh[:,None],py[:,None]+np.sin(an+ph[:,None])*r*hh[:,None],np.repeat((pz+z0*hh)[:,None],7,1)],2);sp_=np.stack([px,py,pz+z1*hh],1)[:,None]
    v=np.concatenate([ring,sp_],1).reshape(-1,3);k0=np.arange(T)[:,None]*8+off;a_=np.arange(7)[None];FF.append(np.stack([k0+a_,k0+(a_+1)%7,np.repeat(k0+7,7,1)],2).reshape(-1,3));V.append(v);off+=T*8
V=np.concatenate(V).astype(np.float32);FF=np.concatenate(FF).astype(np.int32);mt=bpy.data.meshes.new('t');mt.vertices.add(len(V));mt.vertices.foreach_set('co',V.ravel());mt.loops.add(FF.size);mt.loops.foreach_set('vertex_index',FF.ravel());mt.polygons.add(len(FF));mt.polygons.foreach_set('loop_start',np.arange(0,FF.size,3,dtype=np.int32));mt.update(calc_edges=True)
C.objects.link(bpy.data.objects.new('t',mt));m2=bpy.data.materials.new('t');m2.use_nodes=True;MB=m;outB=out;Nb,Lb=N,L
N=m2.node_tree.nodes;L=m2.node_tree.links;b2=N['Principled BSDF'];b2.inputs['Roughness'].default_value=.95;g=N.new('ShaderNodeNewGeometry');ps=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],ps.inputs[0]);out=N['Material Output']
gr_={'wi':((.022,.052,.046),(.05,.09,.085)),'fr':((.022,.070,.030),(.05,.12,.045)),'so':((.02,.062,.026),(.045,.105,.04)),'he':((.03,.06,.028),(.22,.13,.03))}[SA]
c=mix(sm(noi(.12,3),.45,.6),*gr_)
if SA=='wi':c=mix(sm(noi(1.6,3),.47,.60),c,(.74,.79,.86))
L.new(c,b2.inputs['Base Color']);mt.materials.append(m2)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;co.location=(-.1,-17.2,3.15);tgt=Vector((.0,0,3.55));co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler();cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=33.5;cam.clip_end=3000
sl_=bpy.data.lights.new('s','SUN');so=bpy.data.objects.new('s',sl_);C.objects.link(so)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;nn=wd.node_tree.nodes;ll=wd.node_tree.links;bg=nn['Background'];tc=nn.new('ShaderNodeTexCoord');s2=nn.new('ShaderNodeSeparateXYZ');ll.new(tc.outputs['Generated'],s2.inputs[0]);mr=nn.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.1;mr.inputs[2].default_value=.7;ll.new(s2.outputs[2],mr.inputs[0]);wr=nn.new('ShaderNodeValToRGB');ll.new(mr.outputs[0],wr.inputs[0]);ll.new(wr.outputs[0],bg.inputs[0])
S.render.engine='CYCLES';cy_=S.cycles;cy_.samples=SPP;cy_.use_adaptive_sampling=False;cy_.use_denoising=True;cy_.denoiser='OPENIMAGEDENOISE';cy_.max_bounces=2;cy_.diffuse_bounces=1
S.render.use_persistent_data=True;S.render.film_transparent=True;A_,B_=-.8,1.75;S.render.resolution_x=int(1000*SC*(B_-A_));S.render.resolution_y=int(1450*SC);cam.shift_x=((A_+B_)/2-.5)*1000/1450
S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x=0;S.render.border_max_x=1;S.render.border_min_y=.40;S.render.border_max_y=1
src=open('/home/claude/blend/tal_w.py').read();a=src.index("\nJ={")+1;exec(src[a:src.index("}\n",a)+1])
if 'karte' in JOBS:
    e=N.new('ShaderNodeEmission');cc=N.new('ShaderNodeCombineXYZ');cd=N.new('ShaderNodeCameraData');L.new(M('MULTIPLY',cd.outputs['View Distance'],.001),cc.inputs[0]);L.new(M('MULTIPLY',ps.outputs[2],.01),cc.inputs[1]);L.new(cc.outputs[0],e.inputs[0]);L.new(e.outputs[0],out.inputs[0]);me.materials.clear();me.materials.append(m2)
    cy_.samples=8;cy_.use_denoising=False;S.view_settings.view_transform='Raw';S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA';S.render.filepath='/home/claude/blend/berg/karte.exr';bpy.ops.render.render(write_still=True);sys.exit()
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
for j in JOBS:
    (az,el),sc_,ss_,lo,hi,ws,fg,wm=J[j];a=math.radians(az);e=math.radians(el);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    sl_.energy=ss_;sl_.color=sc_;sl_.angle=math.radians(12 if 'bewegt' in j else 1.6);wr.color_ramp.elements[0].color=(*lo,1);wr.color_ramp.elements[1].color=(*hi,1);bg.inputs[1].default_value=ws;S.view_settings.exposure=.9 if 'nacht' in j else .15
    S.render.filepath=f'/home/claude/blend/berg/{SA}-{j}.png';bpy.ops.render.render(write_still=True)
