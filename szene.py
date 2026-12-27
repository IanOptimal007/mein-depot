"""Baustellen der Arbeiter: Hackplatz links, Holzwand rechts. Ausgefuehrt mit exec in tal_w.py (oder studio.py)."""
RINDE2=mat('rinde2',(.10,.062,.038),.9,.2,bump=[(22,.8)],col2=(.20,.135,.09),noise_scale=8,stretch=(1,1,.3))
STIEL=mat('stiel',(.36,.21,.10),.55,.1,col2=(.48,.30,.15),noise_scale=12,stretch=(.2,1,1));EISEN=mat('stahl',(.22,.23,.25),.5,.05);EISEN.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.5
exec(open('/home/claude/blend/arbeiter.py').read());exec(open('/home/claude/blend/tracht.py').read());exec(open('/home/claude/blend/bewegung.py').read())
def hackplatz(x,y,dreh,wer='holzfaeller',schnee=True):
    global M1,AXT,SK,HL,HR,NEUS,W1
    z=gh(x,y)-.01;M1=arbeiter(wer,(x,y,z),dreh);W1=M1.W
    def d(o,p,r=(0,0,0)):o.matrix_world=W1@Matrix.Translation(p)@Euler(r).to_matrix().to_4x4()
    b=cyl(.20,BH+.1,(0,0,0),RINDE2,seg=20,wob=.012,cap=CUT);d(b,(0,BY,BH/2-.05))
    AXT=axt();SK=scheit();HL=scheit(1);HR=scheit(-1);NEUS=scheit()
    rn=random.Random(5)
    for k in range(11):   # Haufen gespaltener Stuecke, in den die Haelften fallen
        s=-1 if k<6 else 1;h=scheit(rn.choice((1,-1)),rn.uniform(.075,.095));d(h,(s*rn.uniform(.30,.50),BY+rn.uniform(-.16,.20),rn.uniform(.06,.10)+(.10 if k in(4,5,10) else 0)),(math.pi/2+rn.uniform(-.2,.2),rn.uniform(-3,3),rn.uniform(-1.4,1.4)))
    for k,(a,c,e) in enumerate(((.50,-.62,0),(.68,-.64,0),(.59,-.62,.17),(.86,-.62,0),(.77,-.63,.17),(.68,-.62,.33))):   # Vorrat, liegt
        h=scheit(0,rn.uniform(.08,.092),.40);d(h,(a,c+.2,e+.085),(math.pi/2,rn.uniform(-3,3),rn.uniform(-.08,.08)))
    if not schnee:return
    g=snowmesh([('s',(.34,.32,.045),(0,0,0),(0,0,0))],.02,4,.01);d(g,(0,BY,0))
def hack_bild(p):
    M1.stelle(p);d=ax_(p['axtw'])+A(p['axts'],0,0)
    # Die Axt liegt in der rechten Hand
    lage(AXT,W1,A(*p['axt']),d,(1,0,0));s=p['scheit'];T=lambda x,y,z,r=(0,0,0):W1@Matrix.Translation((x,y,z))@Euler(r).to_matrix().to_4x4()
    f=p.get('fall',1.);SK.matrix_world=T(0,BY,BH);SK.hide_render=s>=1;HL.hide_render=HR.hide_render=not 1<=s<2 or f>=1.;NEUS.hide_render=s!=2
    for o,v in((HL,1),(HR,-1)):o.matrix_world=T(v*(.02+.40*f),BY,BH+.30*f*(1-f)*1.6-(BH-.05)*f*f,(0,v*1.75*f,0))
    if s==2:g=M1.gr['l'];NEUS.matrix_world=T(g[0]-.085,g[1],g[2]-.20)
def baustelle(x,y,dreh):
    """M2 steht am Ende einer niedrigen Blockwand, die ein neues Haus werden soll"""
    global M2,HAM,W2
    z=gh(x,y)-.01;M2=arbeiter('zimmermann',(x,y,z),dreh);W2=M2.W;HAM=hammer()
def bau_bild(p):M2.stelle(p);lage(HAM,W2,A(*p['ham']),ax_(p['hamw'],p['hamq']),(1,0,0))
# ---- Schuppen im Rohbau. Eigene Achsen: Front -y, rechte Wand +x. Am First haengt das Richtbaeumchen
NEU=mat('neuholz',(.40,.235,.115),.75,.16,bump=[(9,.4)],col2=(.56,.37,.20),noise_scale=3,stretch=(1.2,8,8));NEUZ=mat('neuholzz',(.40,.235,.115),.75,.16,bump=[(9,.4)],col2=(.56,.37,.20),noise_scale=3,stretch=(8,8,1.2));NAGEL=mat('nagel',(.05,.05,.055),.4)
SX,SY,SD=-3.36,-.42,g2(-20)
def schuppen(x,y,dreh,B=1.50,T=1.20,H_=1.24,p=g2(41)):
    """Stand im Winter: Geruest, Rueckwand und halbe Seitenwand. stand=... fuer die anderen Jahreszeiten siehe jahr.py"""
    rn=random.Random(12);st=random.getstate();random.seed(9);E=bpy.data.objects.new('sch',None);C.objects.link(E);E.location=(x,y,gh(x,y)+.02);E.rotation_euler=(0,0,dreh);b=.082;k_=lambda sz,l,r=(0,0,0),m=NEU:box(sz,l,m,E,r,bev=.008)
    for a in(-1,1):
        for c in(-1,0,1):ball(.12,(a*B/2,c*T/2,.0),STONE,E,(1.1,1.0,.75))
        k_((B+.12,b,b),(0,a*T/2,.12));k_((b,T,b),(a*B/2,0,.12))
        for c in(-1,1):k_((b,b,H_),(a*B/2,c*T/2,.12+H_/2),m=NEUZ)
        k_((B+.34,b,b),(0,a*T/2,H_+.14));k_((b,T,b),(a*B/2,0,H_+.14));k_((b*.8,T,b*.8),(a*B/2,0,.70))
        for c in(-1,1):   # Kopfbaender
            k_((.36,.05,.06),(a*(B/2-.15),c*T/2,H_-.03),(0,a*g2(45),0));k_((.05,.36,.06),(a*B/2,c*(T/2-.15),H_-.03),(-c*g2(45),0,0))
    for c in(-1,1):k_((b,b,H_),(c*.27,-T/2,.12+H_/2),m=NEUZ)
    k_((.54,b,b),(0,-T/2,1.06))
    fi=H_+.18+T/2*math.tan(p);k_((B+.42,.07,.10),(0,0,fi-.03));L=(T/2+.20)/math.cos(p)
    for i in range(6):
        X=-B/2-.06+i*(B+.12)/5
        for a in(-1,1):c=T/2+.20;k_((.055,L,.075),(X,a*c/2,fi+.035-c/2*math.tan(p)),(-a*p,0,0))
    for a in(-1,1):k_((.06,.06,fi-H_-.16),(a*B/2,0,(fi+H_+.12)/2),m=NEUZ)
    n=lambda a,u,h:(a*u*math.cos(p)-(-a)*0+a*h*math.sin(p),fi+.035-u*math.sin(p)+h*math.cos(p))
    for a,us in((1,(.10,.25,.40,.55,.70,.85,1.0)),(-1,(.62,.80,.98))):   # Dachlatten: hinten fertig, vorn erst unten
        for u in us:Y,Z=n(a,u,.055);k_((B+.36+rn.uniform(-.05,.05),.045,.030),(rn.uniform(-.02,.02),Y,Z),(-a*p,0,0))
    for i in range(5):Y,Z=n(1,.16+i*.155,.085);k_((B+.40,.165,.020),(rn.uniform(-.02,.02),Y,Z),(-p+.05,0,0))
    for i in range(12):w=B/12;k_((w-.008,.026,H_-.05+rn.uniform(-.015,.015)),(-B/2+(i+.5)*w,T/2+.05,.14+H_/2),m=NEUZ)
    for i in range(6):k_((.026,T+.10+rn.uniform(-.02,.03),.118),(B/2+.055,rn.uniform(-.01,.01),.20+i*.126),(rn.uniform(-.006,.006),0,0),mat('b%d'%i,((c1:=rn.uniform(.8,1.12))*.40,.235*c1,.115*c1),.75,0,bump=[(9,.4)],col2=(.56*c1,.37*c1,.20*c1),noise_scale=3,stretch=(8,1.2,8)))
    for i in range(6):
        for c in(-1,1):
            for q in(-.025,.03):ball(.008,(B/2+.070,c*T/2,.20+i*.126+q),NAGEL,E,sub=1)
    for i in range(4):k_((.026,T+.08,.118),(-B/2-.055,rn.uniform(-.02,.02),.20+i*.126))
    # Leiter vorn links, lehnt am Rahmen
    LX=-.52;l0=Vector((LX,-T/2-.52,.03));l1=Vector((LX,-T/2-.07,1.62));d=l1-l0;w=math.atan2(-(l1.y-l0.y),d.z)
    for q in(-1,1):cyl(.019,d.length,(LX+q*.15,(l0.y+l1.y)/2,(l0.z+l1.z)/2),STIEL,E,(w,0,0),seg=8)
    for i in range(7):t=(i+.7)/7.4;cyl(.013,.31,(LX,l0.y+d.y*t,l0.z+d.z*t),STIEL,E,(0,math.pi/2,0),seg=8)
    # Saegebock mit Balken und Fuchsschwanz vor der Tuer
    bx_,by_=.02,-T/2-.72;zb=gh(*(E.matrix_basis@Vector((bx_,by_,0))).xy)-E.location.z
    for q in(-1,1):
        for s in(-1,1):k_((.045,.045,.52),(bx_+q*.34,by_+s*.10,zb+.21),(s*.42,0,0),NEUZ)
        k_((.04,.30,.04),(bx_+q*.34,by_,zb+.13))
    k_((1.18,.085,.085),(bx_-.06,by_,zb+.47));o=profil([(-.02,.0,1),(.30,.030,1),(.30,.045,1),(0,.095,1)],.004,EISEN);o.parent=E;o.location=(bx_+.05,by_-.02,zb+.50);o.rotation_euler=(0,-.30,1.45);o=box((.10,.022,.085),(0,0,0),STIEL,E,bev=.01);o.location=(bx_+.045,by_-.055,zb+.545);o.rotation_euler=(0,-.30,1.45)
    # Bretterstapel, Hobelspaene, Nagelkiste, Schnee an den Schwellen
    for j in range(4):
        for i in range(4):k_((1.05+rn.uniform(-.05,.05),.115,.024),(-1.00+rn.uniform(-.02,.02),-T/2-.72+i*.122,zb+.075+j*.030),(0,0,rn.uniform(-.015,.015)+.10))
    for q in(-1,1):k_((.05,.50,.05),(-1.0+q*.36,-T/2-.54,zb+.035))
    snowmesh([('s',(.42,.16,.022),(-1.08,-T/2-.50,zb+.185),(0,0,.1))],.014,4,.008,E,dscale=.15)
    k_((.20,.12,.09),(B/2+.30,.52,.02),m=LOG);snowmesh([('s',(rn.uniform(.25,.4),.10,.055),(q*.5,s*(T/2+.09),.015),(0,0,0)) for q in(-1,1) for s in(1,)]+[('s',(.09,.30,.055),(-B/2-.10,q*.3,.015),(0,0,0)) for q in(-1,1)],.022,5,.02,E,dscale=.2)
    SP=mat('spaene',(.60,.42,.24),.9)
    for cx_,cy_,m_,rad in((bx_,by_-.02,60,.36),(B/2+.32,-.1,34,.28)):
        for _ in range(m_):
            a=rn.uniform(0,6.283);q=rad*rn.random()**.6;X,Y=cx_+math.cos(a)*q*1.4,cy_+math.sin(a)*q;W_=E.matrix_basis@Vector((X,Y,0));z=gh(W_.x,W_.y)-E.location.z;box((rn.uniform(.012,.034),.011,.005),(X,Y,z+.008),SP,E,(rn.uniform(-.4,.4),rn.uniform(-.4,.4),rn.uniform(0,3)),bev=0)
    # Richtbaeumchen
    o=bpy.data.objects.new('T',None);o.instance_type='COLLECTION';o.instance_collection=TR[0];o.location=(B/2+.10,0,fi-.0);o.scale=(.115,.115,.105);o.parent=E;C.objects.link(o)
    for i in range(5):a=i*1.26;box((.014,.004,.13),(B/2+.10+math.cos(a)*.075,math.sin(a)*.075,fi+.14-.02*(i%2)),RED if i%2 else GELB,E,(.25*math.sin(a),.25*math.cos(a),a),bev=0)
    random.setstate(st);return E
GELB=mat('band2',(.62,.42,.08),.7)
def bauplatz():
    """Zimmermann an der rechten Seitenwand, Gesicht halb zur Kamera"""
    c,s=math.cos(SD),math.sin(SD);l=(.75+.068+WY*GR,.02);X,Y=SX+c*l[0]-s*l[1],SY+s*l[0]+c*l[1];schuppen(SX,SY,SD);baustelle(X,Y,SD-math.pi/2)
# ---- Spuren im Schnee: feines Stueck Boden mit eingedrueckten Tritten und Kufen
def spurfeld(x0,x1,y0,y1,h,tritte,rillen=()):
    X=np.arange(x0,x1+h,h);Y=np.arange(y0,y1+h,h);Z=np.array([[gh(x,y) for x in X] for y in Y]);XX,YY=np.meshgrid(X,Y);D_=np.zeros_like(Z)
    for tx,ty,a in tritte:
        m=(abs(XX-tx)<.2)&(abs(YY-ty)<.2);u=(XX[m]-tx)*math.cos(a)+(YY[m]-ty)*math.sin(a);v=-(XX[m]-tx)*math.sin(a)+(YY[m]-ty)*math.cos(a);q=np.sqrt((u/.105)**2+(v/.046)**2);D_[m]=np.minimum(D_[m],-.045*np.clip((1.12-q)/.3,0,1))+.012*np.exp(-((q-1.35)/.22)**2)
    for f in rillen:q=abs(YY-f(XX));D_+=-.028*np.clip((.028-q)/.012,0,1)+.009*np.exp(-((q-.042)/.014)**2)
    r=np.minimum(np.minimum(XX-x0,x1-XX),np.minimum(YY-y0,y1-YY));D_*=np.clip(r/.06,0,1)
    n=np.random.default_rng(2).normal(0,.0016,Z.shape);V=np.stack([XX,YY,Z+D_+n+.0015],-1).reshape(-1,3);nx,ny=len(X),len(Y);F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    me=bpy.data.meshes.new('spur');me.from_pydata(V.tolist(),[],F);add(me,'spur',SN)
    for o in C.objects:   # Boden darunter absenken
        if o.name=='vorn':
            P=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);m=(P[:,0]>x0+.05)&(P[:,0]<x1-.05)&(P[:,1]>y0+.05)&(P[:,1]<y1-.05);P[m,2]-=.12;o.data.vertices.foreach_set('co',P.ravel());o.data.update()
def spuren():
    rn=random.Random(21);t=[];s=.5*1.10*GR
    for i in range(int(13.6/s)):t.append((-6.8+i*s+rn.uniform(-.015,.015),BAHN_ZUG+(.058 if i%2 else -.058)+rn.uniform(-.01,.01),math.pi+rn.uniform(-.12,.12)))
    spurfeld(-6.9,6.9,BAHN_ZUG-.24,BAHN_ZUG+.24,.0165,t,[lambda x,q=q:BAHN_ZUG+q*.146+.006*np.sin(x*2.3) for q in(-1,1)])
    t=[];W_=[(-1.25,-2.62),(-1.75,-2.10),(-2.15,-1.35),(-2.05,-.55),(-1.98,.02)];k=0
    for (a,b),(c,d) in zip(W_,W_[1:]):
        L=math.hypot(c-a,d-b);w=math.atan2(d-b,c-a)
        for i in range(int(L/.24)):
            for r in(0,1):q=(i+.5*r)*.24/L;v=(.06 if k%2 else -.06)+(.15 if r else -.05);k+=1;t.append((a+(c-a)*q-math.sin(w)*v+rn.uniform(-.02,.02),b+(d-b)*q+math.cos(w)*v+rn.uniform(-.02,.02),w+math.pi*r+rn.uniform(-.2,.2)))
    for cx_,cy_,n,rd in((-1.42,-2.50,16,.40),(-2.14,.0,16,.34)):
        for _ in range(n):a=rn.uniform(0,6.28);q=rd*rn.random()**.5;t.append((cx_+math.cos(a)*q,cy_+math.sin(a)*q,rn.uniform(0,6.28)))
    spurfeld(-2.75,-.80,-3.02,.50,.018,t)
BAHN_ZUG=-3.72;BAHN_FRAU=7.0
