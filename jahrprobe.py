"""Probe der Arbeiter fuer die anderen Jahreszeiten im Studio.
v/bin/python jahrprobe.py <fr|so|he> <Rolle> <Bilder,...> <Ziel>          einzelne Haltungen
v/bin/python jahrprobe.py <fr|so|he> szene <Ziel> [Breite]                kleine Szene mit Schuppen, Wiese und allen Rollen"""
import sys;a_=sys.argv[1:];q=open('/home/claude/blend/studio.py').read();sys.argv=['x','hack','0','x'];exec(q[q.index('import'):q.index("if a_[0]=='hack'")].replace('a_=sys.argv[1:]','pass',1))
exec(open('/home/claude/blend/laeufer.py').read());exec(open('/home/claude/blend/jahr.py').read())
SA=a_[0];wiese=mat('wiese',*dict(fr=((.075,.17,.035),),so=((.11,.17,.040),),he=((.13,.125,.045),))[SA],.95,0,bump=[(60,1.),(8,.5)],col2=dict(fr=(.13,.26,.055),so=(.20,.26,.075),he=(.24,.19,.075))[SA],noise_scale=5)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==SN:o.data.materials[0]=wiese
w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.62,.85,1)
def schau(x,z,L,bx,by):S.render.resolution_x=bx;S.render.resolution_y=by;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=L;co.location=(x,-9,2.0);t_=Vector((x,0,z));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler()
if a_[1]!='szene':
    r=a_[1];geht=r in LAEUFT;f=ROLLEN[SA][r]((0,0,0),(-math.pi/2 if geht else g2(62)) if len(a_)<5 else 0);schau(-.55 if geht else .30,.62,120,420,360)
    if r=='zaunbauer':cyl(.055,PF*GR+.1,(math.sin(g2(62))*.86*GR*1.2,-math.cos(g2(62))*.86*GR*1.2,PF*GR/2-.05),LOG,seg=12,wob=.006,cap=CUT)
    print('BILDER',getattr(f,'n','Lauf'))
    if len(a_)>4:   # rundum: jede Haltung aus mehreren Winkeln
        S.render.resolution_x=300;S.render.resolution_y=330;cam.sensor_height=24;cam.lens=105;cyc=S.cycles;cyc.samples=8
        for i in a_[2].split(','):
            f(int(i)/8 if geht else int(i))
            for w_ in a_[4].split(','):
                v=g2(float(w_));co.location=(9*math.sin(v),-9*math.cos(v),2.6);t_=Vector((0,-.15,.66));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'{a_[3]}-{int(i):02d}-{w_}.png';bpy.ops.render.render(write_still=True)
        sys.exit()
    for i in a_[2].split(','):f(int(i)/8 if geht else int(i));S.render.filepath=f'{a_[3]}-{int(i):02d}.png';bpy.ops.render.render(write_still=True)
else:
    def pf(x,y,h=.62):cyl(.045,h,(x,y,h/2-.04),LOG,seg=12,wob=.005,cap=CUT)
    def wo(x,y,d,r):f=ROLLEN[SA][r]((x,y,0),g2(d));return f
    rn=random.Random(4);D=g2(-20);E=schuppen_jahr(-1.5,1.3,D,dict(fr='dach',so='heu',he='holz')[SA]);ort_=lambda x,y,z=0:tuple(Matrix.Translation(E.location)@Matrix.Rotation(D,4,'Z')@Vector((x,y,z)))
    if SA=='fr':
        # Leiter an der vorderen Traufe, der Dachdecker steht darauf
        x,y,_=ort_(.28,-1.22);h=.60;f=ROLLEN['fr']['dachdecker']((x,y,h),D+math.pi);f(4)
        for q in(-.15,.15):
            a,b_=Vector(ort_(.28+q,-1.62,0)),Vector(ort_(.28+q,-.72,1.62));cyl(.020,(b_-a).length,tuple((a+b_)/2),NEUZ,rot=(b_-a).to_track_quat('Z','Y').to_euler(),seg=9)
        for i in range(8):t=(i+.6)/8;p_=Vector(ort_(.28,-1.62+.90*t,1.62*t));cyl(.013,.32,tuple(p_),NEUZ,rot=(0,math.pi/2,D),seg=8)
        for i in range(5):box((.34,.09,.012),(-.35+.01*i,-.35,.02+.014*i),SCHIND,rot=(0,0,.4+.1*rn.random()),bev=.002)
        for i in range(4):pf(.75+i*.62,.15)
        for i in range(2):
            for z in(.24,.44):cyl(.022,.64,(1.06+i*.62,.10,z),LOG,rot=(0,math.pi/2,0),seg=9,cap=CUT)
        wo(2.61-.86*GR*1.25,.15,90,'zaunbauer')(14)
        for j in range(3):beet(.35+.06*j,-1.12-.36*j,1.25,.125,.03*(j-1),j+1,7 if j<2 else 3)
        wo(1.45,-1.55,-80,'gaertnerin')(3);wo(-1.6,-1.35,-90,'bretter')(.1);wo(3.1,-1.1,80,'korb')(.6)
    if SA=='so':
        for x,y,r in((1.5,1.0,.42),(2.5,1.6,.42),(.6,2.2,.42),(3.2,.6,.42)):heuhaufen(None,(x,y,0),r,.55,900,int(x*10))
        for k_,(mi,n_) in enumerate(((lambda x:-.98+.10*math.sin(x*1.5),1900),(lambda x:-1.62+.12*math.sin(x*1.1+1),1500),(lambda x:.12+.10*math.sin(x*1.3+2),1000))):streu(n_,lambda x,y,mi=mi,k_=k_:schwaden(x,y,mi,.15,k_),.1,4.6,mi(0)-.7,mi(0)+.7,k_)
        streu(1100,lambda x,y:.4+.6*noise.noise(Vector((x*.9,y*.9,3))),-1.2,5.5,-2.3,2.4,9,l=(.03,.07))
        wo(2.5,-1.0,-62,'maeher')(10);wo(1.0,-.55,60,'harkerin')(4);heuhaufen(None,(1.0+.95,-1.0,0),.24,.16,500,7);wo(-.1,-1.35,-80,'heukarre')(.12);wo(-2.35,-1.35,80,'korb')(.12)
    if SA=='he':
        laubhaufen(None,(2.0,-.75,0),.42,.26,5200);k=[]
        for m in LAUB:
            V=[];F=[]
            for _ in range(5200):
                x,y=rn.uniform(-4,5.5),rn.uniform(-2.8,4)
                if rn.random()>.10+.9*math.exp(-((x-2.0)**2+(y+.75)**2)/.9)*.55+.75*max(0,noise.noise(Vector((x*.7,y*.9,4)))+.05)**1.3:continue
                a=rn.uniform(0,6.28);l=rn.uniform(.016,.030);i=len(V);u=Vector((math.cos(a),math.sin(a),rn.uniform(-.3,.3)));w_=Vector((-math.sin(a),math.cos(a),rn.uniform(-.3,.3)));q=Vector((x,y,.014));V+=[q-u*l,q-w_*l*.6,q+u*l,q+w_*l*.6];F.append((i,i+1,i+2,i+3))
            me=bpy.data.meshes.new('l');me.from_pydata(V,[],F);add(me,'l',m)
        wo(1.25,-.25,62,'laubharker')(5);wo(-.2,-1.35,-80,'kuerbiskarre')(.12)
        for r,x,y in((.13,-.55,.35),(.10,-.32,.22),(.085,-.62,.12),(.12,3.0,.2)):kuerbis(r,(x,y,0))
        hackplatz(2.9,1.0,g2(66),'erntehelfer',False);hack_bild(hacken()[0][11]);wo(-2.35,-1.35,80,'korb')(.12)
    BR=int(a_[3]) if len(a_)>3 else 900
    S.render.resolution_x=BR;S.render.resolution_y=int(BR*.52);S.render.resolution_percentage=100;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.lens=58;co.location=(.5,-10.6,3.1);t_=Vector((.5,0,.72));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=a_[2];bpy.ops.render.render(write_still=True)
