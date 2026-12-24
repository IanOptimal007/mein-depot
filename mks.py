import re
s=open('tal_w.py').read();d=open('tal_d.py').read()
s=s.replace("JOBS=ar[2].split(',')","JOBS=ar[2].split(',');SA=ar[3]",1)
# Weihnachten und Schneemann weglassen
a=s.index("# kleiner Lichterbaum");z=s.index("# Fußspuren");s=s[:a]+"bx,by=-1.95,-1.55\n"+s[z:]
s=s.replace("warm.append((l,7))","warm.append((l,.01))")
a=s.index("torus=[(math.cos(a)*.13");z=s.index("for s in(-1,1):cyl(.045,1.62",a);s=s[:a]+s[z:]
# Laubbaeume statt einiger Tannen
s=s.replace("TR=[tree(1),","""PAL={'fr':[(.93,.50,.62),(.97,.78,.84),(.30,.46,.10)],'so':[(.10,.24,.035),(.20,.36,.06),(.32,.44,.09)],'he':[(.72,.16,.02),(.85,.38,.03),(.80,.58,.07)]}[SA]
LB=[mat('laub%d'%i,c,.6,.25,col2=tuple(min(1,v*1.25) for v in c),noise_scale=3) for i,c in enumerate(PAL)]
GR=[(.08,.20,.03),(.22,.36,.07),(.36,.46,.11)]
LG=[mat('gruen%d'%i,c,.6,.25,col2=tuple(min(1,v*1.2) for v in c),noise_scale=3) for i,c in enumerate(GR)]
def laub(seed,H=4.2,W=1.7,ms=None,n=15000,gr=.062):
    rn=random.Random(seed);ms=ms or LB;global C;old=C;col=bpy.data.collections.new(f'L{seed}');C=col;tip=[]
    def ast(p,d,L,r,t):
        k=5;q=p
        for i in range(k):
            d=(d+Vector((rn.uniform(-.16,.16),rn.uniform(-.16,.16),rn.uniform(-.02,.10)))).normalized();e=q+d*L/k;m=(q+e)/2;o=cyl(r*(1-.45*i/k),L/k*1.12,m,BARK,r2=r*(1-.45*(i+1)/k),seg=7);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');q=e
            if t>=1 and i>=1:tip.append((e.copy(),L*.42))
        if t<3:
            for j in range(4 if t==0 else 3):
                a=rn.random()*6.3;s_=rn.uniform(.55,.95) if t else rn.uniform(.7,1.0);nd=(d*.55+Vector((math.cos(a),math.sin(a),rn.uniform(.05,.55)))*.75).normalized();ast(p+(q-p)*s_,nd,L*rn.uniform(.56,.74),r*.52,t+1)
    ast(Vector((0,0,-.05)),Vector((.04,.02,1)),H*.42,.10*H/4,0)
    V=[[],[],[]];F=[[],[],[]]
    for _ in range(n):
        p,L=rn.choice(tip);v=Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,.8)))*L*.52;c=p+v
        if c.z<H*.22:continue
        i=min(2,int(rn.random()*3)) if SA!='fr' else (0 if rn.random()<.45 else 1 if rn.random()<.75 else 2);g=gr*rn.uniform(.7,1.4);u=Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1))).normalized();w=u.cross(Vector((rn.gauss(0,1),rn.gauss(0,1),1))).normalized();b_=len(V[i]);V[i]+=[c-u*g,c+w*g*.62,c+u*g,c-w*g*.62];F[i].append((b_,b_+1,b_+2,b_+3))
    for i in range(3):
        me=bpy.data.meshes.new('b');me.from_pydata(V[i],[],F[i]);add(me,'b',ms[i],smooth=False)
    C=old;return col
TR=[tree(1),""",1)
s=s.replace("VORN=[]\n","").replace("put(random.randrange(4),x,y,random.uniform(.8,1.35),random.random()*6.3)","put(random.randrange(4),x,y,random.uniform(.8,1.35),random.random()*6.3)")
s=s.replace("for i,(x,y,s) in enumerate([(-3.1,1.9,.92)","LT=[laub(11),laub(12,3.8,1.6),laub(13,4.6,1.9)]+([laub(14,4.2,1.7,LG),laub(15,4.4,1.7,LG)] if SA!='he' else [laub(14,4.0),laub(15,4.4)])\ndef putl(i,x,y,s,rz):\n    o=bpy.data.objects.new('T',None);o.instance_type='COLLECTION';o.instance_collection=LT[i%5];o.location=(x,y,gh(x,y)-.08*s);o.scale=(s,s,s);o.rotation_euler=(0,0,rz);C.objects.link(o)\nfor i,(x,y,s) in enumerate([(-3.1,1.9,.92)",1)
s=s.replace("(-3.75,-4.1,.92),(4.15,-4.6,.50),(-2.75,-5.0,.30),(3.55,-1.2,.40)]):put(i,x,y,s,i*1.7)","(3.55,-1.2,.40)]):put(i,x,y,s,i*1.7)\nfor i,(x,y,s) in enumerate([(-3.9,-3.6,.86),(3.5,1.0,.80),(-3.0,3.0,.95),(4.9,-2.2,.62)]):putl(i,x,y,s,i*2.1+.5)")
s=s.replace("for i,(x,y) in enumerate(P2):put(R2.randrange(4),x,y,R2.uniform(.75,1.4),R2.random()*6.3)","for i,(x,y) in enumerate(P2):(putl if R2.random()<.42 else put)(R2.randrange(5),x,y,R2.uniform(.75,1.3),R2.random()*6.3)")
s=s.replace("for x,y,s_ in((6.2,-3.9,.5),","for x,y,s_ in((9.2,-3.9,.6),")
# freies Dach mit Schindeln
a=d.index("# Schindeln nur fuer");z=d.index("# duenne Schneereste");i=s.index("# ---------- Kamera, Licht")
s=s[:i]+d[a:z]+"""
# ---------- Jahreszeit
W_=mat('gras',{'fr':(.085,.20,.030),'so':(.075,.165,.028),'he':(.135,.135,.035)}[SA],.95,0,bump=[(9,.6),(60,.5)],col2={'fr':(.20,.33,.06),'so':(.20,.27,.055),'he':(.30,.21,.06)}[SA],noise_scale=.55)
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.data.materials:continue
    m=o.data.materials[0]
    if m==SN:
        if o.name.split('.')[0] in('vorn','hinten','l','r','ll','rr'):o.data.materials[0]=W_
        else:o.hide_render=True
    elif m in(ICE,BULB):o.hide_render=True
b=EIS.node_tree.nodes['Principled BSDF']
for l_ in list(b.inputs['Base Color'].links):EIS.node_tree.links.remove(l_)
b.inputs['Base Color'].default_value=(.015,.055,.065,1);b.inputs['Roughness'].default_value=.045
rr.color_ramp.elements[0].position=.92 if SA!='so' else 1.12;rr.color_ramp.elements[1].position=1.06 if SA!='so' else 1.24
R3=random.Random(5)
ERDE=mat('erde',(.17,.105,.06),.95,bump=[(16,.7)],col2=(.30,.21,.13),noise_scale=4)
V=[];F=[]
for k in range(150):
    y=-16.4+k*.1005;w=.33+.05*math.sin(k*.9)+.03*math.sin(k*2.3);c=path_x(y)
    for q in range(5):x=c+(q/4-.5)*2*w;V.append((x,y,gh(x,y)+(.012 if 0<q<4 else -.02)))
    if k:
        for q in range(4):a=(k-1)*5+q;F.append((a,a+1,a+6,a+5))
me=bpy.data.meshes.new('weg');me.from_pydata(V,[],F);add(me,'weg',ERDE)
def frei(x,y):
    hx,hy=x-HX,y-HY;c,s_=math.cos(-HR),math.sin(-HR);u=hx*c-hy*s_;v=hx*s_+hy*c
    return not(abs(u)<1.75 and abs(v)<1.55) and pond(x,y)>1.04 and not(y<-1.3 and abs(x-path_x(y))<.40)
HALM=[mat('halm%d'%i,c,.7,.3,col2=tuple(v*1.4 for v in c),noise_scale=2) for i,c in enumerate({'fr':[(.10,.25,.03),(.17,.34,.05)],'so':[(.10,.21,.03),(.24,.30,.07)],'he':[(.20,.18,.04),(.36,.25,.08)]}[SA])]
BU=[]
for q in range(6):
    V=[];F=[]
    for _ in range(34):
        a=R3.random()*6.3;r_=R3.random()**.6*.13;h=R3.uniform(.07,.20)*(1.25 if SA=='so' else 1);b0=Vector((math.cos(a)*r_,math.sin(a)*r_,0));t=Vector((math.cos(a+1.5),math.sin(a+1.5),0))*.006;l_=Vector((math.cos(a),math.sin(a),0))*h*R3.uniform(.1,.6);i=len(V);V+=[b0-t,b0+t,b0+l_*.4+Vector((0,0,h*.62))+t*.7,b0+l_+Vector((0,0,h))];F+=[(i,i+1,i+2),(i,i+2,i+3)]
    me=bpy.data.meshes.new('bu');me.from_pydata(V,[],F);me.materials.append(HALM[q%2]);BU.append(me)
n=0
while n<7800:
    y=-13+17*R3.random()**1.25;l_=(y+17.2)*.62+.6;x=R3.uniform(-l_,l_)
    if not frei(x,y):continue
    o=bpy.data.objects.new('g',BU[R3.randrange(6)]);z_=R3.uniform(.65,1.45);o.location=(x,y,gh(x,y)-.01);o.scale=(z_*1.2,z_*1.2,z_);o.rotation_euler=(0,0,R3.random()*6.3);C.objects.link(o);n+=1
def bluete(col,N,gr,hmin,hmax,ber=None):
    m=mat('bl',col,.6);bm=bmesh.new();k=0
    while k<N:
        if ber:x,y=ber()
        else:y=-12+16*R3.random()**1.2;l_=(y+17.2)*.5;x=R3.uniform(-l_,l_)
        if not frei(x,y) or (not ber and fb(x*.5,y*.5,2,4+gr*50)<.02):continue
        h=R3.uniform(hmin,hmax);bmesh.ops.create_icosphere(bm,subdivisions=1,radius=gr*R3.uniform(.75,1.2),matrix=Matrix.Translation((x,y,gh(x,y)+h))@Matrix.Diagonal((1,1,.6,1)));k+=1
    add(bm2(bm),'bl',m)
beet=lambda:(lambda u,v:(HX+u*math.cos(HR)-v*math.sin(HR),HY+u*math.sin(HR)+v*math.cos(HR)))(R3.choice([R3.uniform(-1.5,-.45),R3.uniform(.6,1.6)]),R3.uniform(-1.86,-1.60))
if SA=='fr':
    bluete((.95,.80,.10),260,.030,.10,.17);bluete((.55,.30,.80),200,.026,.05,.10);bluete((.97,.96,.94),240,.022,.06,.12);bluete((.85,.06,.10),46,.050,.22,.32,beet);bluete((.97,.70,.08),46,.050,.22,.32,beet)
if SA=='so':
    bluete((.97,.96,.92),420,.030,.14,.24);bluete((.82,.05,.03),170,.036,.18,.28);bluete((.18,.25,.80),130,.026,.16,.25)
    GE=mat('sonnenbl',(.95,.60,.02),.6);KE=mat('kern',(.10,.05,.02),.9)
    for u in(-1.35,-1.12,-.62,.72,1.38,1.58):
        x,y=HX+u*math.cos(HR)+1.78*math.sin(HR),HY+u*math.sin(HR)-1.78*math.cos(HR);h=R3.uniform(.95,1.35);z_=gh(x,y);cyl(.016,h,(x,y,z_+h/2),HALM[0],seg=6)
        for q in range(4):ball(.10,(x+R3.uniform(-.10,.10),y-.03,z_+h*(.25+.17*q)),HALM[0],sc=(1,.5,.16),sub=1)
        for q in range(15):
            a=q/15*6.283;ball(.052,(x+math.cos(a)*.115,y-.05,z_+h+math.sin(a)*.115),GE,sc=(1 if abs(math.cos(a))>.5 else .55,.25,1 if abs(math.sin(a))>.5 else .55),sub=1)
        cyl(.082,.035,(x,y-.06,z_+h),KE,rot=(math.pi/2,0,0))
if SA=='he':
    for i,c in enumerate(PAL):
        V=[];F=[];k=0
        while k<2300:
            y=-13+17*R3.random()**1.2;l_=(y+17.2)*.55;x=R3.uniform(-l_,l_)
            if R3.random()<.35:x,y=R3.choice([(-3.9,-3.6),(3.5,1.0),(4.9,-2.2)]);x+=R3.gauss(0,1.0);y+=R3.gauss(0,.8)
            if pond(x,y)<1.0:continue
            z_=gh(x,y)+R3.uniform(.015,.05);g=R3.uniform(.03,.058);a=R3.random()*6.3;u=Vector((math.cos(a),math.sin(a),R3.uniform(-.35,.35)))*g;w=Vector((-math.sin(a),math.cos(a),R3.uniform(-.35,.35)))*g*.66;p=Vector((x,y,z_));j_=len(V);V+=[p-u,p+w,p+u,p-w];F.append((j_,j_+1,j_+2,j_+3));k+=1
        me=bpy.data.meshes.new('lb');me.from_pydata(V,[],F);add(me,'lb',LB[i],smooth=False)
        V=[];F=[]
        for k in range(130):                                    # Blaetter auf dem Dach
            u_=R3.uniform(.05,1.0)**.8;q=Vector((R3.uniform(-.49,.49)*RW,-u_*(Dp/2+OV),top-u_*(Dp/2+OV)*math.tan(pit)))+nrm(-1)*.075;g=R3.uniform(.035,.06);a=R3.random()*6.3;e1=Vector((1,0,0));e2=Vector((0,-math.cos(pit),-math.sin(pit)));u=(e1*math.cos(a)+e2*math.sin(a)+nrm(-1)*R3.uniform(-.2,.2))*g;w=(e2*math.cos(a)-e1*math.sin(a))*g*.66;j_=len(V);V+=[q-u,q+w,q+u,q-w];F.append((j_,j_+1,j_+2,j_+3))
        me=bpy.data.meshes.new('ld');me.from_pydata(V,[],F);add(me,'ld',LB[i],par=H,smooth=False)
    KU=mat('kuerbis',(.80,.24,.02),.5,col2=(.90,.36,.04),noise_scale=5)
    for u,v,g in((.62,-2.02,.17),(.88,-2.12,.125),(-.52,-2.05,.14),(-.75,-2.16,.10),(.72,-2.30,.09)):
        x,y=HX+u*math.cos(HR)-v*math.sin(HR),HY+u*math.sin(HR)+v*math.cos(HR);z_=gh(x,y)
        for q in range(8):a=q/8*6.283;ball(g*.62,(x+math.cos(a)*g*.52,y+math.sin(a)*g*.52,z_+g*.62),KU,sc=(1,1,1.15))
        cyl(.018,.09,(x,y,z_+g*1.42),BARK,rot=(.25,.15,0),seg=6)
"""+s[i:]
s=s.replace("/home/claude/blend/weit/{j}.png","/home/claude/blend/saison/{SA}-{j}.png")
# Licht je Jahreszeit
s=s.replace("for j in JOBS:\n","if SA=='he':J['mittag-ruhig']=((-118,24),(1,.84,.62),3.4,(.70,.76,.84),(.22,.42,.76),.80,(.74,.76,.80),.0)\nif SA=='so':J['mittag-ruhig']=((-125,48),(1,.95,.85),3.9,(.60,.78,.95),(.10,.32,.80),.90,(.62,.77,.90),.0)\nif SA=='fr':J['mittag-ruhig']=((-125,38),(1,.93,.82),3.6,(.62,.78,.95),(.15,.38,.80),.90,(.66,.78,.92),.0)\nfor j in JOBS:\n",1)
open('tal_s.py','w').write(s)
s=open('tal_s.py').read()
s=s.replace("h=R3.uniform(.07,.20)*(1.25 if SA=='so' else 1)","h=R3.uniform(.045,.125)*(1.2 if SA=='so' else 1)")
s=s.replace("W_=mat('gras',","""for m_,f_ in((NEED,2.6),):
    for n_ in m_.node_tree.nodes:
        if n_.type=='VALTORGB':
            for e_ in n_.color_ramp.elements:e_.color=(e_.color[0]*f_*(1.25 if SA!='he' else 1.4),e_.color[1]*f_*.92,e_.color[2]*f_*.62,1)
DZ=mat('ziegel',(.30,.10,.055),.8,.25,bump=[(12,.4)],col2=(.42,.17,.09),noise_scale=3)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==ROOF and o.matrix_world.translation.y>9:o.data.materials[0]=DZ
W_=mat('gras',""",1)
s=s.replace("bpy.context.view_layer.update()","",0).replace("# ---------- Jahreszeit\n","# ---------- Jahreszeit\nbpy.context.view_layer.update()\n",1)
s=s.replace("'fr':[(.93,.50,.62),(.97,.78,.84),(.30,.46,.10)]","'fr':[(.95,.42,.58),(.98,.74,.82),(.30,.48,.10)]")
s=s.replace("'he':(.135,.135,.035)}[SA]","'he':(.13,.165,.035)}[SA]").replace("'he':(.30,.21,.06)}[SA],noise","'he':(.26,.22,.06)}[SA],noise").replace("'he':[(.20,.18,.04),(.36,.25,.08)]","'he':[(.17,.21,.04),(.34,.27,.08)]")
s=s.replace("(.95,.80,.10),260,.030,.10,.17","(.97,.80,.08),420,.036,.09,.14").replace("(.55,.30,.80),200,.026,.05,.10","(.50,.24,.82),340,.032,.07,.12").replace("(.97,.96,.94),240,.022,.06,.12","(.97,.96,.94),420,.028,.08,.13")
s=s.replace("(.97,.96,.92),420,.030,.14,.24","(.97,.96,.92),620,.034,.12,.19").replace("(.82,.05,.03),170,.036,.18,.28","(.85,.05,.03),300,.042,.14,.21").replace("(.18,.25,.80),130,.026,.16,.25","(.18,.25,.85),240,.032,.13,.19")
s=s.replace("(.74,.76,.80),.0)","(.80,.80,.80),.0)")
open('tal_s.py','w').write(s)
