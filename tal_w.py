import bpy,bmesh,math,random,sys,time
import numpy as np
from mathutils import Vector,Matrix,Euler,noise
ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
SC=float(ar[0]);SPP=int(ar[1]);JOBS=ar[2].split(',');TEIL=ar[3] if len(ar)>3 else 'alles'   # alles | dorf | hof | hack | bau
OFFEN=True   # Links steht kein Zaun, dort liegen Hackplatz und Schuppen
random.seed(4);np.random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;C=bpy.data.collections.new('w');S.collection.children.link(C)
FOG=[]
def mat(name,col,rough=.8,var=0,sss=0,bump=None,emit=None,noise_scale=None,col2=None,stretch=None,fog=True):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    o=n.new('ShaderNodeOutputMaterial');b=n.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=rough
    c=b.inputs['Base Color'];c.default_value=(*col,1)
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');l.new(tc.outputs['Object'],mp.inputs[0])
    if stretch:mp.inputs['Scale'].default_value=stretch
    if col2:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=noise_scale;t.inputs['Detail'].default_value=5;l.new(mp.outputs[0],t.inputs[0])
        r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=(*col,1);r.color_ramp.elements[1].color=(*col2,1);l.new(t.outputs[0],r.inputs[0])
        h=n.new('ShaderNodeHueSaturation');l.new(r.outputs[0],h.inputs['Color']);oi=n.new('ShaderNodeObjectInfo');mr=n.new('ShaderNodeMapRange');l.new(oi.outputs['Random'],mr.inputs[0]);mr.inputs[3].default_value=1-var;mr.inputs[4].default_value=1+var;l.new(mr.outputs[0],h.inputs['Value']);l.new(h.outputs[0],c)
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.25,.35,.5);b.inputs['Subsurface Scale'].default_value=.12
    if bump:
        prev=None
        for sc,st in bump:
            t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=4;l.new(mp.outputs[0],t.inputs[0]);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.03;l.new(t.outputs[0],bp.inputs['Height'])
            if prev:l.new(prev.outputs[0],bp.inputs['Normal'])
            prev=bp
        l.new(prev.outputs[0],b.inputs['Normal'])
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=0;m['e']=1
    if fog:
        cd=n.new('ShaderNodeCameraData');mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=15;mr.inputs[2].default_value=95;mr.interpolation_type='SMOOTHERSTEP';l.new(cd.outputs['View Distance'],mr.inputs[0])
        em=n.new('ShaderNodeEmission');mx=n.new('ShaderNodeMixShader');l.new(mr.outputs[0],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);FOG.append((em,mr))
    else:l.new(b.outputs[0],o.inputs[0])
    return m
SN=mat('schnee',(.86,.90,.96),.6,bump=[(5,.25),(70,.18)])
LOG=mat('holz',(.17,.075,.032),.75,.28,bump=[(6,.5)],col2=(.36,.18,.085),noise_scale=2.5,stretch=(1.2,9,9))
CUT=mat('schnitt',(.50,.31,.16),.8,.15,col2=(.62,.42,.24),noise_scale=9)
TRIM=mat('rahmen',(.62,.55,.46),.6);DOOR=mat('tuer',(.20,.035,.022),.55,.05,bump=[(8,.3)],col2=(.27,.05,.03),noise_scale=4,stretch=(9,9,1))
STONE=mat('stein',(.17,.165,.165),.9,.4,bump=[(9,.6)],col2=(.33,.31,.30),noise_scale=5);ROOF=mat('dach',(.09,.055,.042),.8,.2)
WIN=mat('fenster',(.05,.06,.08),.12,emit=(1,.42,.10));LAMP=mat('lampe',(1,.8,.5),.4,emit=(1,.55,.2));BULB=mat('birne',(1,.8,.5),.4,emit=(1,.62,.28));IRON=mat('eisen',(.02,.02,.022),.5)
NEED=mat('nadel',(.018,.060,.036),.75,.35,bump=None,col2=(.045,.115,.062),noise_scale=3);BARK=mat('rinde',(.09,.055,.035),.9)
ICE=mat('eis',(.75,.88,1),.08);ICE.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.8
RED=mat('rot',(.5,.03,.025),.8);ORG=mat('karotte',(.8,.25,.03),.7);BLK=mat('kohle',(.015,.015,.015),.7)
def add(me,name='o',m=None,loc=(0,0,0),rot=(0,0,0),par=None,smooth=True):
    o=bpy.data.objects.new(name,me);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.parent=par
    if m:me.materials.clear();me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def bm2(bm,n='m'):
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();return me
def box(sz,loc,m,par=None,rot=(0,0,0),bev=.015):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=sz,verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(sz)*.4),segments=2,affect='EDGES')
    return add(bm2(bm),'b',m,loc,rot,par)
def cyl(r,L,loc,m,par=None,rot=(0,0,0),r2=None,seg=14,wob=0,cap=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=L)
    if wob:
        bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>L*.5],cuts=8)
        k=random.random()*50
        for v in bm.verts:
            d=noise.noise_vector(Vector((k,v.co.z*1.3,v.co.x*3)))*wob;v.co.x+=d.x;v.co.y+=d.y
    me=bm2(bm);o=add(me,'c',m,loc,rot,par)
    if cap:
        me.materials.append(cap)
        for p in me.polygons:
            if abs(p.normal.z)>.95:p.material_index=1;p.use_smooth=False
    return o
def ball(r,loc,m,par=None,sc=(1,1,1),sub=2):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);bmesh.ops.scale(bm,vec=sc,verts=bm.verts);return add(bm2(bm),'k',m,loc,(0,0,0),par)
def fb(x,y,o=4,s=0):
    v=0;a=1;f=1
    for _ in range(o):v+=a*noise.noise(Vector((x*f+s,y*f-s,s*.7)));a*=.5;f*=2
    return v
def snowmesh(parts,vox=.03,smooth=8,dis=.03,par=None,loc=(0,0,0),rot=(0,0,0),dscale=.35):
    """parts: (kind,size,loc,rot) werden zu einer weichen Schneeschicht verschmolzen"""
    bm=bmesh.new()
    for kd,sz,lc,rt in parts:
        M=Matrix.Translation(lc)@Euler(rt).to_matrix().to_4x4()@Matrix.Diagonal((*sz,1))
        if kd=='b':bmesh.ops.create_cube(bm,size=1,matrix=M)
        else:bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,matrix=M)
    o=add(bm2(bm),'s',SN,loc,rot,par)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True
    sm=o.modifiers.new('s','SMOOTH');sm.factor=.6;sm.iterations=smooth
    if dis:
        t=bpy.data.textures.new('t','CLOUDS');t.noise_scale=dscale;t.noise_depth=2;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=dis*2.4;d.mid_level=.5;d.texture_coords='LOCAL'
    return o
# ---------- Gelände
HR=math.radians(27);HX,HY=.42,.6
def path_x(y):return .15+.75*math.sin((-y-1.2)*.33)*min(1,max(0,(-y-1.2)/2))+.35
def gh(x,y):
    h=.55*fb(x*.11,y*.11,3,3.1)+.10*fb(x*.5,y*.5,2,7.7)
    d=math.hypot(x-HX,y-HY);k=min(1,max(0,(d-2.2)/3));k=k*k*(3-2*k);h*=k
    if y>5:t=min(1,(y-5)/28);h+=t*t*(3-2*t)*(3.0+2.6*fb(x*.05,y*.04,3,1.3))
    h+=.05*max(0,abs(x)-3)**1.25*(1 if y<8 else 1)
    if y<-1.35:
        dx=abs(x-path_x(y));w=.36+.05*math.sin(y*5);e=max(0,1-(dx/w)**4) if dx<w else 0
        h-=.17*e; h+=.07*math.exp(-((dx-w-.13)/.13)**2)*(1+.6*noise.noise(Vector((x*4,y*4,0))))
    return h
def grid(x0,x1,y0,y1,nx,ny,f,m,name):
    X=np.linspace(x0,x1,nx);Y=np.linspace(y0,y1,ny);V=[(x,y,f(x,y)) for y in Y for x in X]
    F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);return add(me,name,m)

PX,PY,PRX,PRY=-7.4,-1.9,1.75,1.2
def tq(x,y,X,Y,A_,B_):
    a=math.atan2((y-Y)/B_,(x-X)/A_);q=math.hypot((x-X)/A_,(y-Y)/B_);return q/(1+.10*math.sin(a*3+1)+.06*math.sin(a*5+2))
def pond(x,y):return tq(x,y,PX,PY,PRX,PRY)
def pond_alt(x,y):return tq(x,y,-6.1,-1.9,2.05,1.25)   # frueherer Platz, nur noch fuer die Verteilung der Baeume und den Boden am Schuppen
_gh=gh
PZA=_gh(-6.1,-1.9)-.10
# Der Boden ringsum wird auf die Hoehe des Ufers gezogen, so liegt das Eis eben im Schnee und nichts schwebt
PZ=sum(_gh(PX+math.cos(a/20*math.pi)*PRX*1.1,PY+math.sin(a/20*math.pi)*PRY*1.1) for a in range(40))/40-.13
STAPEL=0.
def gh(x,y):
    h=_gh(x,y);n=h
    if abs(x-PX)<4 and abs(y-PY)<3:
        q=pond(x,y);u=min(1,max(0,(q-1.25)/1.1));u=u*u*(3-2*u);m=(PZ+.05)*(1-u)+h*u
        t=min(1,max(0,(q-.88)/.24));t=t*t*(3-2*t);n=(PZ-.12)*(1-t)+m*t
        if .98<q<1.6:n+=.030*math.sin((q-.98)/.62*math.pi)*(1.+.5*math.sin(3*math.atan2(y-PY,x-PX)))
    if x>-5 and x<-2.1 and abs(y+1.9)<3:   # am Schuppen bleibt der Boden, wie er war
        q=pond_alt(x,y);t=min(1,max(0,(q-.92)/.75));t=t*t*(3-2*t);h=(PZA-.10)*(1-t)+h*t
        if .95<q<1.6:h+=.05*math.sin((q-.95)/.65*math.pi)
        k=min(1,(x+5)/.95);k=k*k*(3-2*k);n=n*(1-k)+h*k
    if x<-3.9 and x>-6.2 and -2.<y<.1:   # ebene Stelle fuer den Bretterstapel
        k=min(1,max(0,1.55-math.hypot((x+4.62)/.95,(y+1.12)/.85)));k=k*k*(3-2*k);k*=min(1,(-3.9-x)/.4);n=n*(1-k)+STAPEL*k
    return n
STAPEL=gh(-3.36+.940*.02-.342*1.32,-.42-.342*.02-.940*1.32)+.015   # Hoehe am Saegebock, siehe schuppen() in szene.py
print('Hoehen',PZ,PZA,STAPEL,_gh(-7.4,-3.6),flush=True)
grid(-7,7,-16.5,4,330,480,gh,SN,'vorn')
grid(-34,-7,-14,4,330,240,gh,SN,'l');grid(7,34,-14,4,330,240,gh,SN,'r');grid(-70,-34,-14,60,60,80,gh,SN,'ll');grid(34,70,-14,60,60,80,gh,SN,'rr')
EIS=mat('seeeis',(.10,.17,.24),.16,bump=[(1.3,.05),(14,.06)],col2=(.42,.52,.62),noise_scale=1.1)
grid(-34,34,4,44,190,120,gh,SN,'hinten')

# Berge
MR=mat('berg',(.13,.14,.17),.9,bump=[(1.2,.8)]);MF=FOG[-1][1];nt=MR.node_tree;b=nt.nodes['Principled BSDF'];g=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Normal'],sx.inputs[0])
tn=nt.nodes.new('ShaderNodeTexNoise');tn.inputs['Scale'].default_value=.55;tn.inputs['Detail'].default_value=8;nt.links.new(g.outputs['Position'],tn.inputs[0]);ad=nt.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';nt.links.new(tn.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.55;nt.links.new(sx.outputs[2],ad.inputs[2])
rr=nt.nodes.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.66;rr.color_ramp.elements[1].position=.80;rr.color_ramp.elements[0].color=(.12,.13,.165,1);rr.color_ramp.elements[1].color=(.84,.89,.96,1);nt.links.new(ad.outputs[0],rr.inputs[0]);nt.links.new(rr.outputs[0],b.inputs['Base Color'])
def mh(x,y):
    r=0;a=1;f=1
    for i in range(6):
        n=1-abs(noise.noise(Vector((x*.030*f+2.2,y*.034*f+5.1,i*3.3))))*1.75;r+=a*n*abs(n);a*=.46;f*=2.07
    env=math.exp(-((y-76)/19)**2)*(.62+.55*math.exp(-((x+7)/13)**2)+.28*math.exp(-((x-24)/11)**2))
    return -3+12.8*r*env*(1.12+.1*noise.noise(Vector((x*.3,y*.3,1))))
grid(-104,104,46,104,720,210,mh,MR,'berge')
# ---------- Tannen
def tree(seed,H=3.6,W=1.15,snow=1.0):
    rn=random.Random(seed);V=[];F=[];bl=[];nw=int(21*H/3.6)
    def leaf(p,d,up,l,w):
        s=d.cross(up).normalized()*w;i=len(V);dr=Vector((0,0,-.10*l));V.extend([p,p+d*l*.45+s+dr*.3,p+d*l+dr,p+d*l*.45-s+dr*.3]);F.append((i,i+1,i+2,i+3))
    for k in range(nw):
        t=k/(nw-1);z=H*(.12+.86*t);R=W*((1-t)**.82)*rn.uniform(.9,1.07)+.07;n=max(5,int(11*(1-t)+5));a0=rn.random()*6.3
        for j in range(n):
            a=a0+6.283*j/n+rn.uniform(-.18,.18);r=R*rn.uniform(.78,1.1);zz=z+rn.uniform(-.075,.075)*(1-t*.7);o=Vector((math.cos(a),math.sin(a),0));dr=.42-.62*t+rn.uniform(-.06,.06)
            P=lambda s:o*(r*s)+Vector((0,0,zz-dr*r*s+.30*r*s*s*s-.05*s))
            m=max(5,int(r*15))
            for q in range(m):
                s=(q+.6)/m;p=P(s);T=(P(min(1,s+.05))-P(s-.05)).normalized();sd=T.cross(Vector((0,0,1))).normalized();l=(.17+.20*r)*(1-.62*s)+.04
                for sg in(-1,1):
                    d=(T*.75+sd*sg*rn.uniform(.75,1.05)+Vector((0,0,rn.uniform(-.38,.02)))).normalized();leaf(p,d,Vector((0,0,1)),l,.021+.012*rn.random())
                    if rn.random()<.75:leaf(p,(T*.9+sd*sg*.5+Vector((0,0,-.55))).normalized(),sd,l*.75,.018)
            leaf(P(.93),(P(1)-P(.9)).normalized(),Vector((0,0,1)),.13,.022)
            if rn.random()<.80*snow:
                w=.045+.10*r;e1=rn.uniform(.55,.8);A_=P(e1-.33);B_=P(min(.98,e1+.26));dv=B_-A_;L_=dv.length/2+.03
                bl.append(('s',(L_,w*rn.uniform(.75,1.15),(.026+.022*r)*rn.uniform(.8,1.3)),(A_+B_)/2+Vector((0,0,.022)),(0,-math.atan2(dv.z,math.hypot(dv.x,dv.y)),a)))
                for s in(rn.uniform(.35,.6),rn.uniform(.65,.95)):
                    p=P(s)+Vector((rn.uniform(-.06,.06)*r,rn.uniform(-.06,.06)*r,.02));bl.append(('s',(w*.8,w*.8,.022+.018*r),p,(0,0,0)))
    for q in range(26):
        a=rn.random()*6.3;leaf(Vector((0,0,H*(.93+.06*rn.random()))),Vector((math.cos(a)*.5,math.sin(a)*.5,rn.uniform(.3,1.3))).normalized(),Vector((0,.1,1)),.13,.016)
    bl.append(('s',(.045,.045,.09),Vector((0,0,H*1.0)),(0,0,0)))
    col=bpy.data.collections.new(f'T{seed}');me=bpy.data.meshes.new('n');me.from_pydata(V,[],F);me.materials.append(NEED);o=bpy.data.objects.new('n',me);col.objects.link(o)
    global C;old=C;C=col;s=snowmesh(bl,.024,5,.012,dscale=.12);cyl(.085,H*.95,(0,0,H*.47),BARK,r2=.01,seg=8);C=old
    # Modifikatoren einbacken
    S.collection.children.link(col);dg=bpy.context.evaluated_depsgraph_get();e=bpy.data.meshes.new_from_object(s.evaluated_get(dg));s.modifiers.clear();s.data=e;S.collection.children.unlink(col);return col
TR=[tree(1),tree(2,3.9,1.05),tree(3,3.2,1.2),tree(5,4.3,1.25)]
def dorfblick(x,y):
    """Blickschneise zum Dorf, auch vom Handybild aus zu sehen (x 0 bis .27). Hier und auf den PLAETZEN (dorf.py) steht nie ein Baum"""
    q=x/(y+17.2);return .9<y<27 and -.262<q<-.113
WEG={(-3.75,-4.1),(-2.75,-5.0),(3.55,-1.2),(-4.2,.2)}   # Platz fuer Schuppen, Spuren und Lichterbaum
def put(i,x,y,s,rz):
    if (x,y) in WEG:[random.uniform(0,1) for _ in range(3)];return
    if dorfblick(x,y):[random.uniform(0,1) for _ in range(3)];return   # Zufall weiterzaehlen, damit alle anderen Baeume gleich bleiben
    o=bpy.data.objects.new('T',None);o.instance_type='COLLECTION';o.instance_collection=TR[i%4];o.location=(x,y,gh(x,y)-.12*s);o.scale=(s,s,s*random.uniform(.93,1.1));o.rotation_euler=(random.uniform(-.03,.03),random.uniform(-.03,.03),rz);C.objects.link(o)
for i,(x,y,s) in enumerate([(-3.1,1.9,.92),(-2.2,4.0,1.0),(3.75,2.4,1.0),(2.9,5.2,1.1),(4.5,.3,.7),(-4.2,.2,.72),(-4.6,4.4,1.15),(5.1,5.0,1.1),(-.6,7.4,1.05),(-3.75,-4.1,.92),(4.15,-4.6,.50),(-2.75,-5.0,.30),(3.55,-1.2,.40)]):put(i,x,y,s,i*1.7)
P=[]
for _ in range(9000):
    x=random.uniform(-26,26);y=random.uniform(6.5,41)
    if abs(x)>4+y*.52:continue
    if fb(x*.12,y*.12,2,9)<.02 and y>9:continue
    if any((x-a)**2+(y-b)**2<(1.5+.02*y)**2 for a,b in P):continue
    P.append((x,y))
    if len(P)>210:break
for i,(x,y) in enumerate(P):
    q_=(random.randrange(4),x,y,random.uniform(.8,1.35),random.random()*6.3)
    if x<-6.9 and y<21 and x/(y+17.2)>-.52:random.uniform(.93,1.1);random.uniform(-.03,.03);random.uniform(-.03,.03);continue
    put(*q_)
# ---------- Blockhaus
H=bpy.data.objects.new('haus',None);C.objects.link(H);H.location=(HX,HY,gh(HX,HY)-.02);H.rotation_euler=(0,0,HR)
W,Dp,WH=3.0,2.5,1.62;r=.092;pit=math.radians(41);OV=.42;rise=lambda y:(Dp/2-abs(y))*math.tan(pit)
for sgn in(-1,1):
    for k in range(15):
        a=k/15*W-W/2+.1;ball(.13,(a,sgn*Dp/2,.07),STONE,H,(1.0,.75,.8))
    for k in range(12):ball(.13,(sgn*W/2,k/12*Dp-Dp/2+.1,.07),STONE,H,(.75,1,.8))
n=int(WH/(2*r*.93))
for k in range(n+1):
    z=.2+k*2*r*.93
    for sg in(-1,1):cyl(r,W+.42+random.uniform(-.05,.05),(0,sg*Dp/2,z),LOG,H,(0,math.pi/2,0),wob=.008,cap=CUT)
    for sg in(-1,1):cyl(r,Dp+.42+random.uniform(-.05,.05),(sg*W/2,0,z+r*.93),LOG,H,(math.pi/2,0,0),wob=.008,cap=CUT)
z=.2+(n+1.5)*2*r*.93
while z<.2+WH+Dp/2*math.tan(pit)-.12:
    L=2*(Dp/2-(z-.2-WH)/math.tan(pit))+.02
    if L>.15:
        for sg in(-1,1):cyl(r,L,(sg*W/2,0,z),LOG,H,(math.pi/2,0,0),wob=.006,cap=CUT)
    z+=2*r*.93
box((W-.06,Dp-.06,WH+.1),(0,0,.2+WH/2),ROOF,H)
RZ=.2+WH+.10;RL=(Dp/2+OV)/math.cos(pit);RW=W+.85;top=RZ+Dp/2*math.tan(pit)
for sg in(-1,1):
    c=Vector((0,sg*(Dp/2+OV)/2,top-(Dp/2+OV)/2*math.tan(pit)));rx=-sg*pit
    box((RW,RL,.05),c,ROOF,H,(rx,0,0))
    for k in range(9):box((.07,RL,.09),c+Vector((-RW/2+.12+k*(RW-.24)/8,0,-.07)),LOG,H,(rx,0,0))
    for e in(-1,1):box((.05,RL+.02,.17),c+Vector((e*RW/2,0,-.01)),TRIM,H,(rx,0,0))
nrm=lambda sg:Vector((0,sg*math.sin(pit),math.cos(pit)))
pr=[]
for sg in(-1,1):
    c=Vector((0,sg*(Dp/2+OV)/2,top-(Dp/2+OV)/2*math.tan(pit)))+nrm(sg)*.155;pr.append(('b',(RW+.09,RL+.12,.26),c,(-sg*pit,0,0)))
    for k in range(17):
        x=-RW/2+.05+k*(RW-.1)/16;q=Vector((x,sg*(Dp/2+OV+.05),top-(Dp/2+OV+.05)*math.tan(pit)+.10));w=random.uniform(.10,.19);pr.append(('s',(.17,.12,w),q,(0,0,0)))
    for k in range(9):
        t=random.random();u=random.uniform(.1,.9);q=Vector(((t-.5)*RW*.9,sg*u*(Dp/2+OV),top-u*(Dp/2+OV)*math.tan(pit)))+nrm(sg)*.23;pr.append(('s',(random.uniform(.3,.6),random.uniform(.25,.4),.10),q,(-sg*pit,0,0)))
pr.append(('s',(RW/2+.03,.24,.17),Vector((0,0,top+.17)),(0,0,0)))
snowmesh(pr,.035,9,.045,H,dscale=.5)
def ice(x,y,z,L):cyl(.001,L,(x,y,z-L/2),ICE,H,r2=.017,seg=7)
for k in range(30):
    x=random.uniform(-RW/2+.05,RW/2-.05)
    if random.random()<.75:ice(x,-(Dp/2+OV+.09),top-(Dp/2+OV)*math.tan(pit)-.01,random.uniform(.06,.24))
# Fenster
def window(loc,rz,w=.56,h=.62,sh=True):
    E=bpy.data.objects.new('f',None);C.objects.link(E);E.parent=H;E.location=loc;E.rotation_euler=(0,0,rz)
    box((w,.05,h),(0,-.075,0),WIN,E,bev=0)
    for s in(-1,1):box((.07,.11,h+.14),(s*(w/2+.03),-.10,0),TRIM,E);box((w+.14,.11,.07),(0,-.10,s*(h/2+.03)),TRIM,E)
    box((.028,.03,h),(0,-.115,0),TRIM,E,bev=.005);box((w,.03,.028),(0,-.115,.03),TRIM,E,bev=.005)
    box((w+.26,.17,.045),(0,-.16,-h/2-.07),TRIM,E)
    snowmesh([('b',(w+.20,.14,.07),(0,-.17,-h/2-.02),(0,0,0))]+[('s',(.12,.075,.05),(random.uniform(-w/2,w/2),-.18,-h/2+.01),(0,0,0)) for _ in range(4)],.014,6,.012,E,dscale=.15)
    if sh:
        for s in(-1,1):
            box((.26,.035,h+.08),(s*(w/2+.21),-.115,0),DOOR,E)
            for q in(-1,1):box((.24,.02,.05),(s*(w/2+.21),-.14,q*h*.3),DOOR,E)
yf=-Dp/2-.02
window((-.93,yf,1.02),0);window((1.0,yf,1.02),0);window((-W/2-.02,-.05,1.02),-math.pi/2,.62,.62);window((-W/2-.02,0,2.12),-math.pi/2,.36,.38,False)
# Tür mit Vordach
box((.66,.08,1.36),(0.03,yf-.08,.80),DOOR,H)
for k in range(4):box((.012,.02,1.3),(-.17+k*.133,yf-.125,.80),BLK,H,bev=0)
for s in(-1,1):box((.08,.13,1.46),(.03+s*.37,yf-.09,.82),TRIM,H)
box((.84,.13,.09),(.03,yf-.09,1.54),TRIM,H);ball(.028,(.27,yf-.15,.78),IRON,H)
torus=[(math.cos(a)*.13,math.sin(a)*.13) for a in np.linspace(0,6.283,22)[:-1]]
for x,zz in torus:ball(.042,(.03+x,yf-.15,1.13+zz),NEED,H,(1,.7,1),1)
for i,(x,zz) in enumerate(torus):
    if i%4==0:ball(.017,(.03+x,yf-.19,1.13+zz),RED,H,sub=1)
for s in(-1,1):cyl(.045,1.62,(.03+s*.56,yf-.72,.86),LOG,H,wob=.006)
for sg in(-1,1):
    box((.52,.92,.04),(.03+sg*.27,yf-.44,1.86),ROOF,H,(0,sg*.52,0))
box((1.2,.06,.07),(.03,yf-.72,1.66),LOG,H)
for sg in(-1,1):box((.60,.05,.11),(.03+sg*.26,yf-.93,1.80),TRIM,H,(0,sg*.52,0))
snowmesh([('b',(.66,1.10,.19),(.03+sg*.27,yf-.47,1.97),(0,sg*.52,0)) for sg in(-1,1)]+[('s',(.20,.56,.14),(.03,yf-.47,2.11),(0,0,0))]+[('s',(.10,.09,.08),(.03+random.uniform(-.55,.55),yf-.93,1.90),(0,0,0)) for _ in range(5)],.022,7,.025,H,dscale=.25)
for k in range(2):box((1.0-.0*k,.34,.11),(.03,yf-.36-k*.30,.13-k*.09),STONE,H)
snowmesh([('b',(.2,.6,.10),(.03+s*.50,yf-.5,.17),(0,0,0)) for s in(-1,1)],.02,6,.02,H)
# Laterne, Lichterkette
def lantern(l,p=H):
    box((.10,.10,.15),l,LAMP,p,bev=.01);x,y,z=l
    for a in(-1,1):
        for b_ in(-1,1):box((.014,.014,.17),(x+a*.052,y+b_*.052,z),IRON,p,bev=0)
    box((.14,.14,.02),(x,y,z+.09),IRON,p);cyl(.09,.07,(x,y,z+.13),IRON,p,r2=.01,seg=4);box((.14,.14,.02),(x,y,z-.085),IRON,p);ball(.075,(x,y,z+.155),SN,p,(1,1,.45))
lantern((.57,yf-.17,1.30));BL=[]
ex=[-RW/2+.05+k*(RW-.1)/27 for k in range(28)]
for k,x in enumerate(ex):
    y=-(Dp/2+OV)+.0;zz=top-(Dp/2+OV)*math.tan(pit)-.13-.05*abs(math.sin(k*math.pi/4.5));BL.append(ball(.024,(x,y,zz),BULB,H,sub=1))
for k in range(17):
    t=k/16;y=-(Dp/2+OV)+t*(Dp+2*OV);BL.append(ball(.024,(-RW/2-.04,y,top-abs(y)*math.tan(pit)-.14),BULB,H,sub=1))
# Schornstein
cx,cy=.80,.30;zt=top+.78
for k in range(16):
    z=top-1.0+k*.115
    for a in range(10):
        w=a/10*6.283;ball(.082,(cx+math.cos(w)*.19,cy+math.sin(w)*.17,z+random.uniform(-.01,.01)),STONE,H,(1.05,1.0,.72),1)
cyl(.17,1.5,(cx,cy,top+.0),STONE,H);box((.52,.50,.07),(cx,cy,zt+.03),STONE,H);snowmesh([('b',(.50,.48,.10),(cx,cy,zt+.10),(0,0,0)),('s',(.24,.22,.10),(cx,cy,zt+.14),(0,0,0))],.02,8,.02,H,dscale=.2)
# Holzstapel
for rw in range(5):
    for k in range(9-rw%2):cyl(random.uniform(.052,.064),.42,(W/2+.34,-.85+k*.125+(rw%2)*.06,.10+rw*.108),LOG,H,(0,math.pi/2,0),seg=9,cap=CUT)
snowmesh([('b',(.46,1.18,.09),(W/2+.34,-.35,.68),(0,0,0))]+[('s',(.2,.2,.07),(W/2+.34,-.8+k*.3,.72),(0,0,0)) for k in range(4)],.022,7,.025,H,dscale=.25)
# Schnee an den Wänden
snowmesh([('s',(.34,.26,.17),(x,yf-.05+random.uniform(-.05,.02),.0),(0,0,0)) for x in np.linspace(-W/2-.1,-.62,7)]+[('s',(.34,.26,.18),(x,yf-.05,.0),(0,0,0)) for x in np.linspace(.75,W/2+.2,5)]+[('s',(.28,.34,.18),(-W/2-.08,y,.0),(0,0,0)) for y in np.linspace(-Dp/2,Dp/2+.2,8)],.03,8,.03,H,dscale=.4)
# Zaun
def fence(pts):
    for i,(x,y) in enumerate(pts):
        z=gh(x,y);cyl(.05,.72,(x,y,z+.28),LOG,rot=(random.uniform(-.06,.06),random.uniform(-.06,.06),0),seg=9,wob=.006);snowmesh([('s',(.085,.085,.075),(x,y,z+.68),(0,0,0))],.014,3,0)
        if i:
            a=Vector(pts[i-1]);b_=Vector((x,y));d=b_-a;an=math.atan2(d.y,d.x)
            for h in(.24,.48):
                za=gh(*a)+h;zb=z+h;L=d.length;pt=math.atan2(zb-za,L);c=((a.x+x)/2,(a.y+y)/2,(za+zb)/2);cyl(.030,L+.1,c,LOG,rot=(0,math.pi/2-pt,an),seg=8,wob=.008)
                snowmesh([('s',(L/2*.96,.04,.032),(c[0],c[1],c[2]+.042),(0,-pt,an))],.014,3,.012,dscale=.12)
_v=set(C.objects);fence([(-3.9,-2.75),(-3.1,-3.0),(-2.3,-3.2),(-1.5,-3.3)]+[(-.72,-3.35)][:0 if OFFEN else 1]);
if OFFEN:[bpy.data.objects.remove(o) for o in list(C.objects) if o not in _v]   # Der linke Zaun ist fuer die Baustelle abgebaut
fence([(1.35,-3.35),(2.1,-3.15),(2.9,-2.9),(3.7,-2.55)])
# kleiner Lichterbaum
bx,by=3.02,-1.62   # steht rechts, links wird gebaut
put(2,bx,by,.42,.4)
for k in range(46):
    t=k/46;a=k*2.4;R=.50*(1-t)**.85+.02;ball(.019,(bx+math.cos(a)*R,by+math.sin(a)*R,gh(bx,by)+.18+t*1.12),BULB,sub=1)
# Schneemann
sx_,sy_=2.35,-1.75;z=gh(sx_,sy_)
snowmesh([('s',(.27,.27,.25),(sx_,sy_,z+.2),(0,0,0))],.02,2,.012);snowmesh([('s',(.195,.195,.185),(sx_,sy_,z+.56),(0,0,0))],.016,2,.01);snowmesh([('s',(.14,.14,.135),(sx_,sy_,z+.83),(0,0,0))],.014,2,.008)
cyl(.026,.17,(sx_-.05,sy_-.20,z+.83),ORG,rot=(math.pi/2,0,-.25),r2=.003)
for a in(-.36,.0):ball(.016,(sx_+math.sin(a-.05)*.13,sy_-math.cos(a)*.13,z+.875),BLK,sub=1)
for h in(.5,.6):ball(.017,(sx_-.045,sy_-.19,z+h),BLK,sub=1)
for a in np.linspace(0,6.283,24):ball(.042,(sx_+math.cos(a)*.135,sy_+math.sin(a)*.135,z+.715),RED,sc=(1,1,.8),sub=1)
box((.075,.04,.24),(sx_+.07,sy_-.18,z+.60),RED,rot=(.05,.15,0));cyl(.13,.02,(sx_,sy_,z+.945),BLK);cyl(.09,.15,(sx_,sy_,z+1.02),BLK);ball(.09,(sx_,sy_,z+1.09),SN,sc=(1,1,.35))
for s in(-1,1):cyl(.011,.36,(sx_+s*.32,sy_,z+.68),BARK,rot=(0,s*.95,0),seg=5)
# Fußspuren

# ---------- Panorama: See, Dorf, mehr Wald
R2=random.Random(77)
bm=bmesh.new();bmesh.ops.create_circle(bm,cap_ends=True,segments=96,radius=1);bmesh.ops.scale(bm,vec=(PRX*1.18,PRY*1.18,1),verts=bm.verts);add(bm2(bm),'eis',EIS,(PX,PY,PZ),smooth=False)
snowmesh([('s',(R2.uniform(.2,.6),R2.uniform(.06,.15),.02),(PX+R2.uniform(-1.4,1.4),PY+R2.uniform(-.8,.8),PZ),(0,0,R2.uniform(-.2,.2))) for _ in range(9)],.03,6,.012,dscale=.3)
# Steg
sz=PZ+.22
for k in range(11):box((.62,.115,.035),(PX+.9,PY+PRY+.35-k*.135,sz),LOG,rot=(0,R2.uniform(-.02,.02),R2.uniform(-.03,.03)))
for k in(2,6,10):
    for q in(-1,1):cyl(.04,.62,(PX+.9+q*.27,PY+PRY+.35-k*.135,sz-.08),LOG,seg=9,wob=.004);snowmesh([('s',(.062,.062,.05),(PX+.9+q*.27,PY+PRY+.35-k*.135,sz+.25),(0,0,0))],.014,3,0)
snowmesh([('b',(.5,1.25,.05),(PX+.9,PY+PRY-.28,sz+.045),(0,0,0))]+[('s',(.2,.2,.05),(PX+.9+R2.uniform(-.12,.12),PY+PRY+.2-k*.25,sz+.07),(0,0,0)) for k in range(5)],.02,6,.018,dscale=.25)
# Schilf
for k in range(46):
    a=R2.uniform(1.6,3.9);q=R2.uniform(1.03,1.16);x=PX+math.cos(a)*PRX*q;y=PY+math.sin(a)*PRY*q;L_=R2.uniform(.35,.7);cyl(.007,L_,(x,y,gh(x,y)+L_/2-.03),CUT,rot=(R2.uniform(-.18,.18),R2.uniform(-.18,.18),0),seg=4)
    if k%3==0:cyl(.018,.12,(x,y,gh(x,y)+L_*.92),BARK,seg=6)
exec(open('/home/claude/blend/dorf.py').read())
DORF=[(-8.9,12.0,.45,3.2,2.4,1.7,.92),(-11.6,13.4,-.3,3.0,2.3,1.6,.95),(-14.2,11.4,.35,3.4,2.4,1.7,.9),(-10.2,17.2,.1,3.0,2.3,1.6,1.0),(-16.4,15.6,-.2,3.2,2.4,1.7,1.0)]
kx,ky=-13.4,19.4   # nur noch fuer die Verteilung der Baeume
_z=random.getstate();dorf_bauen();random.setstate(_z)
P2=[]
for _ in range(30000):
    y=R2.uniform(-7.5,42);lim=.70*(y+17.2)+3;x=R2.uniform(-lim,lim)
    if abs(x)<4+max(y,1)*.52+(.9 if y<6 else 0):continue
    if y<3 and abs(x)<5.0:continue
    if pond_alt(x,y)<1.45:continue
    wk=x/(y+17.2)
    if -.52<wk<-.265 and y<20.5:continue
    if y<-3.4 and abs(x)<8.5:continue
    if any((x-q[0])**2+(y-q[1])**2<(2.9*q[6])**2 for q in DORF) or math.hypot(x-kx,y-ky)<3.6:continue
    if fb(x*.12,y*.12,2,9)<-.10 and y>9:continue
    if any((x-a)**2+(y-b)**2<(1.55+.02*max(y,0))**2 for a,b in P2):continue
    P2.append((x,y))
    if len(P2)>430:break
for i,(x,y) in enumerate(P2):
    q_=(R2.randrange(4),x,y,R2.uniform(.75,1.4),R2.random()*6.3)
    if pond(x,y)<1.30:print('Baum im Teich',x,y,flush=True)
    if im_dorf(x,y) or pond(x,y)<1.30:[random.uniform(0,1) for _ in range(3)];continue
    put(*q_)
for x,y,s_ in((6.2,-3.9,.5),(7.6,-1.4,.95),(9.9,-3.0,.8),(5.6,.9,.9),(-9.6,-2.6,.9),(-10.4,1.2,1.0),(-8.6,4.6,.42),(-6.9,6.6,.36)):
    if s_<.45 and STUFE>=PLATZ[0]:continue   # hier liegt spaeter der Dorfplatz
    put(R2.randrange(4),x,y,s_,R2.random()*6)
print('Baeume extra',len(P2),flush=True)
# ---------- Kamera, Licht
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;co.location=(-.1,-17.2,3.15);tgt=Vector((.0,0,3.55));co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler();cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=33.5;cam.clip_end=300
sl=bpy.data.lights.new('sonne','SUN');so=bpy.data.objects.new('sonne',sl);C.objects.link(so)
warm=[]
def pl(loc,e,size,par=H):
    l=bpy.data.lights.new('w','POINT');l.color=(1,.50,.18);l.shadow_soft_size=size;o=bpy.data.objects.new('w',l);C.objects.link(o);o.parent=par;o.location=loc;warm.append((l,e))
pl((-.93,yf-.42,1.0),16,.2);pl((1.0,yf-.42,1.0),16,.2);pl((.50,yf-.42,1.32),13,.06);pl((-W/2-.45,-.05,1.0),14,.2);pl((bx-HX,by-HY,.0),.01,.2)
l=bpy.data.lights.new('w','POINT');l.color=(1,.55,.22);l.shadow_soft_size=.4;o=bpy.data.objects.new('w',l);C.objects.link(o);o.location=(bx+.1,by-.55,gh(bx,by)+.45);warm.append((l,7))
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;nn=wd.node_tree.nodes;ll=wd.node_tree.links;bg=nn['Background'];tc=nn.new('ShaderNodeTexCoord');sp=nn.new('ShaderNodeSeparateXYZ');ll.new(tc.outputs['Generated'],sp.inputs[0]);mr=nn.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.1;mr.inputs[2].default_value=.7;ll.new(sp.outputs[2],mr.inputs[0]);wr=nn.new('ShaderNodeValToRGB');ll.new(mr.outputs[0],wr.inputs[0]);ll.new(wr.outputs[0],bg.inputs[0])
S.render.engine='CYCLES';cyc=S.cycles;cyc.samples=SPP;cyc.use_adaptive_sampling=True;cyc.adaptive_threshold=.03;cyc.use_denoising=True;cyc.denoiser='OPENIMAGEDENOISE';cyc.max_bounces=5;cyc.diffuse_bounces=2;cyc.glossy_bounces=2;cyc.transmission_bounces=3;cyc.transparent_max_bounces=4;cyc.sample_clamp_indirect=3;cyc.caustics_reflective=False;cyc.caustics_refractive=False
S.render.use_persistent_data=True;S.render.film_transparent=True;A_,B_=-.8,1.75;S.render.resolution_x=int(1000*SC*(B_-A_));S.render.resolution_y=int(1450*SC);cam.shift_x=((A_+B_)/2-.5)*1000/1450;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
# Sonne: Azimut(0=hinten,rechts positiv), Höhe, Farbe, Stärke; Himmel unten/oben, Stärke; Nebelfarbe; Warmlicht
J={
'morgen-ruhig':((68,12),(1,.66,.42),3.6,(.95,.62,.50),(.20,.40,.78),.62,(.86,.63,.58),.45),
'mittag-ruhig':((-125,33),(1,.94,.84),3.5,(.55,.74,.95),(.13,.34,.78),.85,(.56,.74,.94),.0),
'abend-ruhig':((-72,9),(1,.47,.22),3.6,(1.0,.50,.36),(.26,.24,.50),.55,(.86,.47,.42),.85),
'nacht-ruhig':((35,38),(.45,.62,1),.42,(.055,.12,.27),(.010,.026,.085),.75,(.050,.105,.225),1.0),
'morgen-bewegt':((68,25),(1,.8,.65),.5,(.50,.48,.52),(.30,.36,.46),.72,(.50,.50,.56),.8),
'mittag-bewegt':((-125,45),(1,.96,.9),.6,(.52,.58,.66),(.30,.37,.47),.85,(.52,.59,.68),.6),
'abend-bewegt':((-72,14),(1,.55,.4),.6,(.46,.33,.38),(.17,.17,.29),.62,(.42,.32,.38),1.0),
'nacht-aus':((35,38),(.45,.62,1),.42,(.055,.12,.27),(.010,.026,.085),.75,(.050,.105,.225),0.0),
'nacht-bewegt':((35,45),(.5,.62,.9),.10,(.050,.075,.125),(.018,.028,.055),.80,(.042,.064,.108),1.1)}
exec(open('/home/claude/blend/teile.py').read())
for j in JOBS:
    (az,el),sc_,ss_,lo,hi,ws,fg,wm=J[j];a=math.radians(az);e=math.radians(el);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    sl.energy=ss_;sl.color=sc_;sl.angle=math.radians(12 if 'bewegt' in j else 1.6)
    wr.color_ramp.elements[0].color=(*lo,1);wr.color_ramp.elements[1].color=(*hi,1);bg.inputs[1].default_value=ws
    for em,m_ in FOG:em.inputs[0].default_value=(*fg,1);em.inputs[1].default_value=1;m_.inputs[2].default_value=62 if 'bewegt' in j else 105;m_.inputs[4].default_value=.97 if m_ is not MF else (.60 if "bewegt" in j else .36)
    for l_,e_ in warm:l_.energy=e_*wm*(.55 if 'nacht' in j else 1)
    for M_,st in((WIN,2.3),(LAMP,7),(BULB,13),(VW,5)):
        M_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=st*wm*(.55 if 'nacht' in j else 1)
    S.view_settings.exposure=.9 if 'nacht' in j else .15
    if TEIL!='alles':teil_rechnen(j);continue
    t=time.time();S.render.filepath=f'/home/claude/blend/weit/{j}.png';bpy.ops.render.render(write_still=True);from bpy_extras.object_utils import world_to_camera_view as wv
    print('Schornstein',tuple(round(q,4) for q in wv(S,co,H.matrix_world@Vector((cx,cy,zt+.2)))));print('FERTIG',j,round(time.time()-t),flush=True)
