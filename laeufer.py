"""Arbeiter, die durchs Bild laufen. laeufer(name, ort, dreh, licht) baut Figur und Last und gibt eine Funktion t -> Haltung zurueck."""
def flechtkorb(r=.13,h=.17):
    KO=mat('korb',(.20,.105,.040),.8,.1,bump=[(60,1.)],col2=(.36,.21,.09),noise_scale=26,stretch=(.6,.6,3));t=[]
    for k in range(9):z=k/8*h;t.append(ring_(r*(.80+.20*z/h),.011,z,KO,seg=36,wel=.006*(-1)**k))
    t.append(ring_(r*1.04,.014,h+.004,KO));t.append(cyl(r*.8,.012,(0,0,.004),KO,seg=24))
    for k in range(13):a=k/12*math.pi;t.append(ball(.011,(math.cos(a)*r,0,h+math.sin(a)*.17),KO,sub=1))
    for k in range(7):a=k*2.4;t.append(ball(.036,(math.cos(a)*.055*(k>0),math.sin(a)*.055*(k>0),h-.005+.012*(k%2)),mat('apfel',((.42,.035,.022),(.40,.22,.05))[k%2],.4),sub=2))
    return gemisch(t)
def ring_(R,r,z,m,seg=32,wel=0,ax='z'):
    V=[];F=[];n=7
    for i in range(seg):
        a=i/seg*2*math.pi;Q=R+wel*math.cos(a*seg/2)
        for j in range(n):b=j/n*2*math.pi;q=Q+r*math.cos(b);V.append((math.cos(a)*q,math.sin(a)*q,z+r*math.sin(b)))
    for i in range(seg):
        for j in range(n):F.append((i*n+j,(i+1)%seg*n+j,(i+1)%seg*n+(j+1)%n,i*n+(j+1)%n))
    me=bpy.data.meshes.new('ri');me.from_pydata(V,[],F);return add(me,'ri',m)
def handlaterne():
    g=[box((.085,.085,.125),(0,0,-.17),HLAMP,bev=.01)]
    for a in(-1,1):
        for b in(-1,1):g.append(box((.012,.012,.145),(a*.045,b*.045,-.17),IRON,bev=0))
    g+=[box((.118,.118,.016),(0,0,-.095),IRON),box((.118,.118,.016),(0,0,-.245),IRON),cyl(.075,.055,(0,0,-.062),IRON,r2=.012,seg=4),ring_(.032,.005,0,IRON,20)];g[-1].data.transform(Matrix.Translation((0,0,-.02))@Matrix.Rotation(math.pi/2,4,'X'));return gemisch(g)
HLAMP=mat('hlampe',(1,.8,.5),.4,emit=(1,.55,.2))
def schlitten(last=True):
    """Holzschlitten, Laenge 1.15 m, faehrt nach -y, Ursprung vorn unten"""
    HO=mat('schlittenholz',(.27,.145,.062),.6,.12,bump=[(12,.4)],col2=(.40,.23,.11),noise_scale=6,stretch=(6,.6,6));t=[];r_=random.Random(3)
    for q in(-1,1):
        P=[(0,.30),(-.05,.20),(-.03,.09),(.06,.022),(.20,.012),(1.12,.012)]
        for (y0,z0),(y1,z1) in zip(P,P[1:]):
            L=math.hypot(y1-y0,z1-z0);t.append(box((.032,L+.02,.028),(q*.215,(y0+y1)/2,(z0+z1)/2),HO,rot=(math.atan2(z1-z0,y1-y0),0,0),bev=.006))
        for y in(.25,.62,.98):t.append(box((.034,.045,.19),(q*.215,y,.11),HO,bev=.005))
        t.append(box((.034,1.02,.030),(q*.215,.60,.205),HO,bev=.005))
    for k in range(6):t.append(box((.50,.085,.018),(0,.14+k*.185,.226),HO,bev=.004))
    t.append(cyl(.013,.47,(0,.0,.30),HO,rot=(0,math.pi/2,0),seg=10))
    if last:
        for z,n in((.30,4),(.425,3),(.55,2)):
            for i in range(n):t.append(cyl(r_.uniform(.060,.072),r_.uniform(.86,.98),((i-(n-1)/2)*.135,.62+r_.uniform(-.03,.03),z),RINDE2,rot=(math.pi/2,0,r_.uniform(-.03,.03)),seg=14,wob=.008,cap=CUT))
        SE=mat('seil',(.36,.27,.15),.9,bump=[(90,1.)])
        for y in(.36,.86):
            for a,b_ in(((-.27,.24),(-.21,.46)),((-.21,.46),(-.08,.63)),((-.08,.63),(.08,.63)),((.08,.63),(.21,.46)),((.21,.46),(.27,.24))):L=math.hypot(b_[0]-a[0],b_[1]-a[1]);t.append(cyl(.009,L+.01,((a[0]+b_[0])/2,y,(a[1]+b_[1])/2),SE,rot=(0,math.atan2(b_[0]-a[0],b_[1]-a[1]),0),seg=7))
    for o in t[:]:
        pass
    return gemisch(t)
def seil_(a,b,o,h=.0):
    """Seil als duenner Zylinder von a nach b (Welt)"""
    d=b-a;o.matrix_world=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,d.length,1))
def laeufer(n,ort,dreh,licht=False):
    M=arbeiter(n,ort,dreh);W=M.W;teile=[]
    if n=='schlitten':
        s=schlitten();SE=mat('seil2',(.36,.27,.15),.9);R_=[cyl(.0085,1,(0,0,0),SE,seg=7) for _ in range(3)]
        def f(t):
            p=schritt(t,1.10,.065,.20,1.,kopf=(-.16,.10));w=2*math.pi*t;r=.012*math.sin(2*w)
            H=(-.05,-.16+r,1.13);p['hand_r']=(H,(.35,.75,.55));p['ell_r']=(-.9,-.1,-.7);p['griff_r']=1.;M.stelle(p)
            v=.012*math.cos(2*w);s.matrix_world=W@Matrix.Translation((0,1.02+v,.0));g=W@Vector(tuple(M.gr['r']));sch=M.ort('clavicle_r',M.k[IX['upperarm_r']]+A(.05,.05,.085));vo=[W@Vector((q*.19,1.02+v,.30)) for q in(-1,1)]
            seil_(g,sch,R_[0]);kn=sch+(vo[0]+vo[1]-2*sch)*.5*.62;seil_(sch,vo[0],R_[1]);seil_(sch,vo[1],R_[2])
        f.teile=[s]+R_
    else:
        ko=flechtkorb() if n.startswith('frau') else None;la=handlaterne() if licht else None
        def f(t):
            w=2*math.pi*t;p=schritt(t,1.16,.060,.045)
            p['hand_r']=((-.245,-.20+.012*math.cos(w),1.02+.008*math.cos(2*w)),(0,-1,.05));p['ell_r']=(-.8,.8,-.5);p['griff_r']=1.
            if licht:p['hand_l']=((.27,-.24+.03*math.cos(w),1.04+.01*math.cos(2*w)),(0,-1,.0));p['ell_l']=(.8,.8,-.5);p['griff_l']=1.
            M.stelle(p);g=M.gr['r']
            if ko:ko.matrix_world=W@Matrix.Translation((g[0]-.045,g[1],g[2]-.345))@Matrix.Rotation(.05*math.sin(w-.6),4,'X')
            if la:g=M.gr['l'];la.matrix_world=W@Matrix.Translation(tuple(g))@Matrix.Rotation(.10*math.sin(w-.8),4,'X')
        f.teile=[q for q in(ko,la) if q];f.lampe=la
    f.M=M;return f
