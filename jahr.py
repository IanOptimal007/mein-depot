"""Arbeiter fuer Fruehling, Sommer und Herbst: Bewegungen, Werkzeug, Lasten und der Schuppen in seinem Bauzustand.
Laden nach szene.py und laeufer.py. ROLLEN sagt, wer in welcher Jahreszeit was tut; der Plan dazu steht in JAHRESPLAN.md.
Fest am Platz: f(k) zeigt Bild k von f.n, Dauer je Bild in f.ms. Laeufer: f(t) mit t von 0 bis 1."""
HOLZGR=mat('griff',(.34,.20,.095),.55,.1,bump=[(14,.3)],col2=(.46,.29,.15),noise_scale=10,stretch=(.2,1,1))
HEU=mat('heu',(.42,.31,.10),.95,.1,bump=[(40,1.)],col2=(.60,.48,.20),noise_scale=22);HALM=mat('halm',(.50,.38,.14),.9,.35);LAUB=[mat('laub%d'%i,c,.75,.25) for i,c in enumerate(((.42,.10,.020),(.50,.22,.030),(.28,.070,.020),(.55,.34,.060)))]
KUERB=mat('kuerbis',(.60,.17,.015),.5,.15,col2=(.70,.26,.035),noise_scale=5);ERDE=mat('erde',(.055,.033,.020),.95,.1,bump=[(18,1.),(5,.6)],col2=(.10,.062,.038),noise_scale=9);SCHIND=mat('schindel',(.21,.115,.058),.85,.22,bump=[(12,.6)],col2=(.33,.20,.11),noise_scale=5,stretch=(7,1,1));GRUEN=mat('kraut',(.055,.15,.030),.7,.3)
# ---------- Schuppen in allen Zustaenden
def schuppen_jahr(x,y,dreh,stand,B=1.50,T=1.20,H_=1.24,p=g2(41)):
    """stand: dach = Waende fertig, vorn wird gedeckt | fertig = gedeckt mit Tor | heu = Tor offen, Heu | holz = Tor offen, Brennholz und Ernte"""
    rn=random.Random(12);st=random.getstate();random.seed(9);E=bpy.data.objects.new('sch',None);C.objects.link(E);E.location=(x,y,gh(x,y)+.02);E.rotation_euler=(0,0,dreh);b=.082;k_=lambda sz,l,r=(0,0,0),m=NEU:box(sz,l,m,E,r,bev=.008)
    for a in(-1,1):
        for c in(-1,0,1):ball(.12,(a*B/2,c*T/2,.0),STONE,E,(1.1,1.0,.75))
        k_((B+.12,b,b),(0,a*T/2,.12));k_((b,T,b),(a*B/2,0,.12))
        for c in(-1,1):k_((b,b,H_),(a*B/2,c*T/2,.12+H_/2),m=NEUZ)
        k_((B+.34,b,b),(0,a*T/2,H_+.14))
    fi=H_+.18+T/2*math.tan(p);L=(T/2+.20)/math.cos(p);tor=.30
    # Waende: Seiten waagerecht verbrettert bis in den Giebel, vorn und hinten senkrecht
    for a in(-1,1):
        for i in range(16):
            z=.20+i*.118;br=T+.06 if z<H_+.12 else T+.06-2*(z-H_-.12)/math.tan(p)
            if br>.1:k_((.026,br,.112),(a*(B/2+.055),0,z))
    for i in range(12):
        w=B/12;X=-B/2+(i+.5)*w;k_((w-.008,.026,H_-.03),(X,T/2+.05,.14+H_/2),m=NEUZ)
        if abs(X)>tor:k_((w-.008,.026,H_-.03),(X,-T/2-.05,.14+H_/2),m=NEUZ)
    k_((2*tor+.10,.05,.09),(0,-T/2-.06,1.18))
    if stand in('dach','fertig'):k_((2*tor-.02,.03,1.0),(0,-T/2-.02,.66),m=BLK if stand=='dach' else NEUZ)
    if stand!='dach':
        w=-1.9 if stand in('heu','holz') else 0
        for q in(-1,1):   # Torfluegel
            G=bpy.data.objects.new('tor',None);C.objects.link(G);G.parent=E;G.location=(q*tor,-T/2-.085,.16);G.rotation_euler=(0,0,q*-w if q<0 else -w*-1)
            for i in range(3):box((.092,.022,1.00),(-q*(.05+i*.098),0,.50),NEUZ,G,bev=.005)
            for z in(.18,.80):box((.28,.018,.07),(-q*.145,-.020,z),NEU,G,bev=.005);box((.16,.008,.022),(-q*.07,-.032,z),IRON,G,bev=0)
    for a in(-1,1):
        c=T/2+.20;k_((B+.40,L,.022),(0,a*c/2,fi+.055-c/2*math.tan(p)),(-a*p,0,0),NEU)
        n=9;voll=n if a>0 or stand!='dach' else 4   # Schindelreihen von der Traufe nach oben
        for r in range(voll):
            u=1-(r+.35)/n;m=17
            for i in range(m):
                if a<0 and stand=='dach' and r==voll-1 and i>9:continue
                X=-(B+.42)/2+(i+.5+(.5 if r%2 else 0)*.8)*(B+.42)/m;h=.075+.004*(r%2);Y=a*(u*c);Z=fi+h-u*c*math.tan(p);k_(((B+.42)/m-.006,L/n*1.75,.013),(min(X,(B+.42)/2-.03),Y,Z+rn.uniform(-.002,.002)),(-a*(p-.07),rn.uniform(-.015,.015),rn.uniform(-.02,.02)),SCHIND)
    if stand!='dach':
        for a in(-1,1):k_((B+.46,.13,.020),(0,a*.045,fi+.100),(-a*p,0,0))
    if stand=='heu':
        heuhaufen(E,(0,-.10,.12),.34,.62);heuhaufen(E,(.02,-T/2-.18,.0),.30,.20)
    if stand=='holz':
        for r in range(6):
            for i in range(5):cyl(rn.uniform(.040,.050),.34,(-.20+i*.098+(r%2)*.045,-.42,.21+r*.088),RINDE2,E,(math.pi/2,0,0),seg=9,cap=CUT)
    E['fi']=fi;random.setstate(st);return E
def heuhaufen(E,o,r,h,n=420,saat=3):
    """Heu: weicher Kern und viele Halme in einem Netz"""
    rn=random.Random(saat);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts:
        d=1+.16*noise.noise(v.co*2.3+Vector((saat,0,0)))+.07*noise.noise(v.co*7);e=max(0,v.co.z);q_=(1-.42*e)*d;v.co=Vector((v.co.x*r*q_,v.co.y*r*q_,e**1.15*h*d))
    K=add(bm2(bm),'heu',HEU,o,par=E);V=[];F=[]
    for _ in range(n):
        a=rn.uniform(0,6.283);t=rn.random()**.7;z=h*(1-t)**.85*rn.uniform(.80,1.08);q=Vector((math.cos(a)*r*t*1.05,math.sin(a)*r*t*1.05,max(.004,z)));d=Vector((rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-.55,.35))).normalized();l=rn.uniform(.03,.075);s=d.cross(Vector((rn.random(),rn.random(),1))).normalized()*.0022;i=len(V);V+=[q-d*l+s,q-d*l-s,q+d*l-s,q+d*l+s];F.append((i,i+1,i+2,i+3))
    me=bpy.data.meshes.new('ha');me.from_pydata(V,[],F);return [K,add(me,'halm',HALM,o,par=E)]
def laubhaufen(E,o,r,h,n=2600,saat=5):
    rn=random.Random(saat);g=[]
    for m in LAUB:
        V=[];F=[]
        for _ in range(n//4):
            a=rn.uniform(0,6.283);t=rn.random()**.55*1.15;z=h*max(0,1-t*t)*rn.uniform(.7,1.05)+.006;q=Vector((math.cos(a)*r*t,math.sin(a)*r*t,z));u=Vector((rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-.5,.5))).normalized();w=u.cross(Vector((rn.uniform(-.6,.6),rn.uniform(-.6,.6),1))).normalized();l=rn.uniform(.016,.028);i=len(V);V+=[q-u*l,q-w*l*.6,q+u*l,q+w*l*.6+Vector((0,0,.006))];F.append((i,i+1,i+2,i+3))
        me=bpy.data.meshes.new('lb');me.from_pydata(V,[],F);g.append(add(me,'laub',m,o,par=E))
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for v in bm.verts:v.co=Vector((v.co.x*r*.86,v.co.y*r*.86,max(0,v.co.z)*h*.72))
    return g+[add(bm2(bm),'lk',LAUB[2],o,par=E)]
def kuerbis(r,o,E=None):
    V=[];F=[];n=40;m=14
    for j in range(m+1):
        t=j/m*math.pi
        for i in range(n):a=i/n*2*math.pi;q=r*math.sin(t)*(1-.09*abs(math.cos(a*5))**.6);V.append((math.cos(a)*q,math.sin(a)*q,math.cos(t)*r*.76*(1-.16*math.exp(-(math.sin(t)/.3)**2))+r*.70))
    for j in range(m):
        for i in range(n):F.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    me=bpy.data.meshes.new('ku');me.from_pydata(V,[],F);return [add(me,'ku',KUERB,o,par=E),cyl(r*.10,r*.42,(o[0]+r*.04,o[1],o[2]+r*1.42),GRUEN,E,(.2,.25,0),r2=r*.06,seg=7)]
# ---------- Werkzeug: x laeuft den Stiel entlang, 0 = oberes Ende
def harke(b=.46,L=1.55,zaehne=11,holz=True):
    m=HOLZGR if holz else EISEN;return gemisch([cyl(.0135,L,(L/2,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),box((.030,b,.026),(L,0,0),m,bev=.005)]+[cyl(.005,.075,(L+.006,-b/2+.02+i*(b-.04)/(zaehne-1),-.042),m,seg=6) for i in range(zaehne)]+[cyl(.006,.34,(L-.13,q*.075,0),HOLZGR,rot=(0,math.pi/2,q*.52),seg=6) for q in(-1,1)])
def hacke():return gemisch([cyl(.0145,1.35,(.675,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),box((.030,.036,.05),(1.34,0,-.01),EISEN,bev=.006),box((.012,.155,.13),(1.355,0,-.085),EISEN,rot=(0,.30,0),bev=.003)])
def sense():
    t=[cyl(.0145,1.50,(.75,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),cyl(.012,.15,(.42,0,-.07),HOLZGR,seg=8),cyl(.012,.13,(.86,.055,0),HOLZGR,rot=(math.pi/2,0,0),seg=8)];V=[];F=[];n=18
    for i in range(n+1):u=i/n;y=.02+u*.74;x=1.50+.10*math.sin(u*2.0)-.16*u*u;w=.060*(1-u)**.7+.006;V+=[(x,y,0),(x+w,y+.01,.004),(x+.004,y,.012)]
    for i in range(n):a=i*3;F+=[(a,a+1,a+4,a+3),(a+2,a+5,a+3,a),(a+1,a+2,a+5,a+4)]
    me=bpy.data.meshes.new('se');me.from_pydata(V,[],F);t.append(add(me,'se',EISEN));return gemisch(t)
def schlegel():return gemisch([cyl(.0165,.86,(.43,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),cyl(.075,.26,(.86,0,0),LOG,seg=18,cap=CUT),cyl(.078,.022,(.86,0,.095),IRON,seg=18),cyl(.078,.022,(.86,0,-.095),IRON,seg=18)])
# ---------- Bewegungen am Platz. Rueckgabe: Liste der Haltungen, jede mit ms; 'zug' ist die Lage des Werkzeugs
FB=dict(fuss_l=(.16,-.20,0,.22),fuss_r=(-.17,.16,0,-.55))
def stiel(P,Z,oben,unten,r=(1,0,0),**k):
    """Werkzeug von P (oberes Ende) nach Z (Boden). Die Haende greifen bei oben und unten (Meter ab P)"""
    P,Z=A(*P),A(*Z);d=nz(Z-P);q=dict(zeug=tuple(P),zeugd=tuple(d),zeugr=r,hand_r=(tuple(P+d*oben),tuple(-d)),hand_l=(tuple(P+d*unten),tuple(-d)),griff_l=1.,griff_r=1.,ell_l=(.8,.3,-.6),ell_r=(-.8,.5,-.4),scheit=0.,**FB);q.update(k);return q
def harken():
    """Rechen nach vorn setzen, heranziehen, anheben. Laub, Heu oder Beet"""
    a=stiel((-.14,-.02,1.18),(.10,-1.36,.05),.12,.60,becken=(0,-.09,-.08),beug=.20,dreh=.05,ruecken=(.26,.10,0),kopf=(.10,0));m=stiel((-.18,.10,1.16),(.04,-.98,.05),.12,.60,becken=(0,.0,-.05),beug=.12,dreh=.0,ruecken=(.18,-.02,0),kopf=(.16,0));z=stiel((-.22,.22,1.13),(.0,-.66,.05),.12,.60,becken=(0,.09,-.045),beug=.06,dreh=-.05,ruecken=(.14,-.12,0),kopf=(.26,0));h=stiel((-.18,.14,1.10),(.06,-.92,.24),.12,.60,becken=(0,.03,-.04),beug=.10,dreh=.0,ruecken=(.14,-.02,0),kopf=(.18,0))
    return [dict(a,ms=120)]+reihe(a,(m,7,'l',62),(z,6,'a',62),(z,1,'l',140),(h,5,'w',66),(a,7,'w',66))
def hacken_beet():
    o=stiel((-.10,-.10,1.12),(.08,-.98,1.02),.12,.62,becken=(0,.02,-.03),beug=.06,ruecken=(.06,-.05,0),kopf=(.16,0));u=stiel((-.16,-.04,1.06),(.06,-1.10,.02),.12,.62,becken=(0,-.05,-.10),beug=.26,ruecken=(.34,.05,0),kopf=(.08,0));z=stiel((-.18,.08,1.04),(.04,-.86,.03),.12,.62,becken=(0,.03,-.09),beug=.20,ruecken=(.28,-.04,0),kopf=(.16,0))
    return [dict(u,ms=110)]+reihe(u,(z,6,'a',66),(o,10,'w',66),(o,1,'l',110),(u,5,'e',44))
def maehen():
    """Sense: weiter Schwung aus der Huefte von rechts nach links, Blatt immer dicht am Boden"""
    B=[];n=30;ms=[60]*n
    for i in range(n):
        t=i/n;s=-math.cos(2*math.pi*(t/.44)/2) if t<.44 else math.cos(math.pi*(t-.44)/.56);w=s*.95;heb=.05 if t<.44 else .05+.10*math.sin(math.pi*(t-.44)/.56);Rz=rz(w*.62);P=Rz@A(-.30,-.10,1.24);Z=Rz@A(.18,-.98,heb);d=nz(Z-P);r=Rz@A(1,.08,0)
        g=dict(zeug=tuple(P),zeugd=tuple(d),zeugr=tuple(r),hand_l=(tuple(P+d*.42+nz(np.cross(d,r))*-.0),tuple(-d)),hand_r=(tuple(P+d*.86),tuple(-d)),griff_l=1.,griff_r=1.,ell_l=(.7,.6,-.3),ell_r=(-.7,.6,-.3),becken=(.03*s,.02,-.075),beug=.16,dreh=.30*w,neig=.03*s,ruecken=(.24,.34*w,0),kopf=(.20,-.30*w),scheit=0.,ms=ms[i],fuss_l=(.20,-.10,0,.30),fuss_r=(-.20,.06,0,-.35))
        g['hand_l'],g['hand_r']=(tuple(P+d*.20),tuple(-d)),(tuple(P+d*.74),tuple(-d));B.append(g)
    return B
PF=.80   # Hoehe des Zaunpfahls
def pfahl():
    """Zaunpfahl mit dem Schlegel einschlagen"""
    v=lambda P,w,**k:hack(P,w,.06,.26,**k);a=v((-.02,-.24,1.02),4,becken=(0,.02,-.03),beug=.08,dreh=-.05,ruecken=(.16,-.05,0),kopf=(.16,0));o=v((-.03,-.14,1.50),118,becken=(0,.03,0),beug=-.05,dreh=-.12,ruecken=(-.12,-.12,0),kopf=(.12,.08),ell_l=(.9,-.4,.1),ell_r=(-.9,-.4,.1));u=v((-.02,-.20,.985),-5,becken=(0,.05,-.09),beug=.20,dreh=-.04,ruecken=(.32,-.02,0),kopf=(.02,0))
    B=[dict(a,ms=500)]+reihe(a,(o,9,'w',70),(o,1,'l',120),(u,5,'e',36),(u,1,'l',140),(a,5,'w',72))
    for q in B:q.update(zeug=q['axt'],zeugd=tuple(ax_(q['axtw'])),zeugr=(1,0,0))
    return B
def decken():
    """Auf der Leiter: Schindel anlegen, festnageln. Dachflaeche vor ihm in Hoehe 1.05 bis 1.5, 41 Grad"""
    F_=dict(fuss_l=(.10,-.20,.0,.05),fuss_r=(-.10,-.27,.30,-.05));k_=dict(becken=(0,.02,-.03),beug=.10,ruecken=(.20,.0,0),kopf=(.12,0),griff_l=.35,scheit=0.,ell_l=(.8,.4,-.5),ell_r=(-.9,.5,-.1),**F_)
    def v(P,w,hl=((.17,-.62,1.23),(1,0,0)),**k):d=ax_(w,4);q=dict(k_,zeug=tuple(P),zeugd=tuple(d),zeugr=(1,0,0),hand_r=(tuple(A(*P)+d*.055),tuple(d)),hand_l=hl);q.update(k);return q
    a=v((-.12,-.36,1.36),42);o=v((-.16,-.20,1.50),104,ruecken=(.10,-.10,0),kopf=(.16,-.05));u=v((-.10,-.40,1.26),26,ruecken=(.24,.03,0));n1=v((-.24,-.20,1.14),-40,((.30,-.16,1.00),(.3,-.8,.4)),ruecken=(.12,.22,0),kopf=(.24,.40),griff_l=.8);n2=v((-.20,-.28,1.24),10,((.12,-.60,1.22),(1,0,0)))
    s=[dict(a,ms=260)]+reihe(a,(o,6,'w',58),(u,4,'e',38),(u,1,'l',90),(a,4,'w',60));return s+s[1:]+reihe(a,(n1,8,'w',74),(n1,1,'l',420),(n2,8,'w',74),(a,5,'w',70))
# ---------- Laufende Lasten
def schubkarre(last):
    """Holzkarre, faehrt nach -y. Ursprung: Radachse am Boden; Griffe bei y=1.22, z=.60"""
    t=[];HK=HOLZGR
    for q in(-1,1):
        a,b_=Vector((q*.13,-.02,.21)),Vector((q*.27,1.26,.80));t.append(cyl(.019,(b_-a).length,tuple((a+b_)/2),HK,rot=(b_-a).to_track_quat('Z','Y').to_euler(),seg=9));t.append(cyl(.018,.36,(q*.22,.80,.24),HK,rot=(.12,0,0),seg=8))
    t+=[box((.44,.62,.022),(0,.50,.37),HK,rot=(.10,0,0),bev=.004),box((.42,.022,.24),(0,.18,.50),HK,rot=(-.35,0,0),bev=.004)]+[box((.022,.62,.18),(q*.225,.50,.46),HK,rot=(.10,q*.22,0),bev=.004) for q in(-1,1)]
    rad=[ring_(.185,.020,0,HK,28)]+[box((.33,.030,.022),(0,0,0),HK,rot=(0,0,k*math.pi/3),bev=.003) for k in range(3)]+[cyl(.034,.09,(0,0,0),HK,seg=12)]
    Rd=gemisch(rad)
    if last=='heu':t+=heuhaufen(None,(0,.50,.42),.33,.46,520)
    else:
        for r,x,y,z in((.115,-.09,.38,.40),(.10,.11,.44,.41),(.12,.0,.64,.42),(.085,-.13,.60,.42),(.080,.13,.66,.43),(.085,.0,.47,.56)):t+=kuerbis(r,(x,y,z))
    return gemisch(t),Rd
def karrenlaeufer(n,ort,dreh,last):
    M=arbeiter(n,ort,dreh);W=M.W;K,Rd=schubkarre(last)
    def f(t):
        w=2*math.pi*t;b_=.006*math.sin(2*w);p=schritt(t,1.14,.060,.10,.10,kopf=(-.04,0));V=W@Matrix.Translation((0,-1.42,0))@Matrix.Rotation(-.10,4,'X');Q=V@Matrix.Translation((0,0,b_));K.matrix_world=Q;Rd.matrix_world=V@Matrix.Translation((0,0,.21))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(-t*2*1.14/.205*.0-t*2*math.pi*1,4,'Z')
        for q,v in(('l',1),('r',-1)):h=Matrix.Translation((0,-1.42,0))@Matrix.Rotation(-.10,4,'X')@Vector((v*.262,1.18,.785+b_));p['hand_'+q]=(tuple(h),(-v*.10,-1,-.30));p['ell_'+q]=(v*.5,1.,-.1);p['griff_'+q]=1.
        M.stelle(p)
    f.teile=[K,Rd];f.M=M;return f
def traegt_brett(n,ort,dreh):
    """Bretter auf der rechten Schulter"""
    M=arbeiter(n,ort,dreh);W=M.W;E=gemisch([box((.115,2.1,.022),(.004*k,.03*k,.024*k),NEU,rot=(0,0,.01*k),bev=.004) for k in range(3)])
    def f(t):
        w=2*math.pi*t;p=schritt(t,1.14,.060,.06);z=.006*math.cos(2*w);p['hand_r']=((-.215,-.42,1.405+z),(0,-1,.05));p['ell_r']=(-.9,-.1,-.7);p['griff_r']=.7;M.stelle(p);s=M.R[IX['spine_03']]@(M.k[IX['upperarm_r']]+A(.035,.0,.080))+M.tr[IX['spine_03']];E.matrix_world=W@Matrix.Translation((s[0]-.01,s[1]-.12,s[2]+.02))@Matrix.Rotation(-.05+.012*math.sin(2*w),4,'X')
    f.teile=[E];f.M=M;return f
# ---------- Rollen
def platz(n,ort,dreh,B,zeug,neben=None):
    M=arbeiter(n,ort,dreh);W=M.W;Z=zeug()
    def f(k):q=B[k%len(B)];M.stelle(q);lage(Z,W,A(*q['zeug']),A(*q['zeugd']),A(*q['zeugr']))
    f.n=len(B);f.ms=[q['ms'] for q in B];f.M=M;f.teile=[Z];f(0);return f
ROLLEN=dict(
 fr=dict(dachdecker=lambda o,d:platz('dachdecker',o,d,decken(),hammer),zaunbauer=lambda o,d:platz('zaunbauer',o,d,pfahl(),schlegel),gaertnerin=lambda o,d:platz('gaertnerin',o,d,hacken_beet(),hacke),bretter=lambda o,d:traegt_brett('zaunbauer',o,d)),
 so=dict(maeher=lambda o,d:platz('heumacher',o,d,maehen(),sense),harkerin=lambda o,d:platz('heumacherin',o,d,harken(),harke),heukarre=lambda o,d:karrenlaeufer('heumacher',o,d,'heu')),
 he=dict(laubharker=lambda o,d:platz('laubharker',o,d,harken(),harke),kuerbiskarre=lambda o,d:karrenlaeufer('erntehelfer',o,d,'kuerbis'),korb=lambda o,d:laeufer('frau_herbst',o,d)))
ROLLEN['fr']['korb']=lambda o,d:laeufer('frau_fruehling',o,d);ROLLEN['so']['korb']=lambda o,d:laeufer('frau_sommer',o,d)
LAEUFT=('bretter','heukarre','kuerbiskarre','korb')   # Holz hacken im Herbst: hackplatz(x,y,dreh,'erntehelfer') aus szene.py
