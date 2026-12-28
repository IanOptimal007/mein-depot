"""Arbeiter fuer Fruehling, Sommer und Herbst: Bewegungen, Werkzeug, Lasten und der Schuppen in seinem Bauzustand.
Laden nach szene.py und laeufer.py. ROLLEN sagt, wer in welcher Jahreszeit was tut; der Plan dazu steht in JAHRESPLAN.md.
Fest am Platz: f(k) zeigt Bild k von f.n, Dauer je Bild in f.ms. Laeufer: f(t) mit t von 0 bis 1."""
HOLZGR=mat('griff',(.34,.20,.095),.55,.1,bump=[(14,.3)],col2=(.46,.29,.15),noise_scale=10,stretch=(.2,1,1))
HEU=mat('heu',(.42,.31,.10),.95,.1,bump=[(40,1.)],col2=(.60,.48,.20),noise_scale=22);HALM=mat('halm',(.50,.38,.14),.9,.35);LAUB=[mat('laub%d'%i,c,.75,.25) for i,c in enumerate(((.42,.10,.020),(.50,.22,.030),(.28,.070,.020),(.55,.34,.060)))]
KUERB=mat('kuerbis',(.60,.17,.015),.5,.15,col2=(.70,.26,.035),noise_scale=5);ERDE=mat('erde',(.055,.033,.020),.95,.1,bump=[(18,1.),(5,.6)],col2=(.10,.062,.038),noise_scale=9);SCHIND=mat('schindel',(.21,.115,.058),.85,.22,bump=[(12,.6)],col2=(.33,.20,.11),noise_scale=5,stretch=(7,1,1));GRUEN=mat('kraut',(.055,.15,.030),.7,.3)
# ---------- Schuppen in allen Zustaenden
BRETT=[mat('brett%d'%i,c,.62,.10,bump=[(70,.18),(9,.12)],col2=d,noise_scale=9,stretch=(9,9,.7)) for i,(c,d) in enumerate((((.33,.20,.105),(.42,.27,.15)),((.28,.165,.085),(.37,.23,.12)),((.38,.245,.135),(.30,.18,.095)),((.24,.14,.072),(.33,.20,.105))))]
QUER=[mat('quer%d'%i,c,.62,.10,bump=[(70,.18),(9,.12)],col2=d,noise_scale=9,stretch=(9,.7,9)) for i,(c,d) in enumerate((((.33,.20,.105),(.42,.27,.15)),((.28,.165,.085),(.37,.23,.12)),((.38,.245,.135),(.30,.18,.095))))]
BALK=mat('balken',(.125,.066,.032),.6,.12,bump=[(40,.25),(6,.2)],col2=(.19,.105,.052),noise_scale=7,stretch=(4,4,1));FUGE=mat('fuge',(.030,.019,.012),.95);MOER=mat('moertel',(.34,.31,.26),.95,.05,bump=[(60,.5)]);GLAS=mat('glas_s',(.05,.07,.09),.10)
FELS=[mat('fels%d'%i,c,.85,.10,bump=[(22,.7),(6,.5)],col2=d,noise_scale=6) for i,(c,d) in enumerate((((.24,.235,.22),(.36,.35,.32)),((.30,.27,.225),(.40,.365,.30)),((.17,.175,.18),(.28,.28,.275)),((.33,.31,.27),(.25,.235,.20))))]
def stein(a,o,m,par,rot=(0,0,0),saat=0,eckig=.38):
    """Behauener Naturstein: ein weicher Quader mit unruhiger Oberflaeche"""
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1);k=Vector((saat*3.1,saat*1.7,saat*.9))
    for v in bm.verts:
        c=v.co;q=Vector([math.copysign(abs(t)**eckig,t) for t in c]);d=1+.10*noise.noise(c*1.6+k)+.04*noise.noise(c*4+k);v.co=Vector((q.x*a[0]/2*d,q.y*a[1]/2*d,q.z*a[2]/2*d))
    return add(bm2(bm),'stein',m,o,rot,par)
def mauer(E,B,T,h=.24,tuer=.36,saat=3):
    """Trockenmauer aus zwei Lagen rund um den Schuppen, vor der Tuer eine Stufe aus einer Platte"""
    rn=random.Random(saat);box((B-.05,T-.05,h+.20),(0,0,h/2-.11),MOER,E,bev=.0);n=0
    for lage_ in range(3):
        z0=-.20+lage_*.146;hh=.150
        for achse,L,ab in(('x',B+.04,T/2),('y',T+.04,B/2)):
            for s_ in(-1,1):
                x=-L/2-(.03 if lage_%2 else 0)
                while x<L/2-.02:
                    l=min(rn.uniform(.13,.29),L/2+.03-x)
                    if L/2+.03-x-l<.08:l=L/2+.03-x
                    n+=1;c=x+l/2;x+=l;t=rn.uniform(.13,.17);dz=rn.uniform(-.006,.006);m=FELS[rn.randrange(4)]
                    stein((l+.004,t,hh+rn.uniform(-.012,.010)) if achse=='x' else (t,l+.004,hh+rn.uniform(-.012,.010)),(c,s_*ab,z0+hh/2+dz) if achse=='x' else (s_*ab,c,z0+hh/2+dz),m,E,(0,0,rn.uniform(-.03,.03)),n)
    stein((2*tuer+.16,.30,.15),(0,-T/2-.22,.055),FELS[1],E,(0,0,.02),77,.30);stein((.22,.20,.12),(tuer+.30,-T/2-.19,.02),FELS[0],E,(0,0,.4),78)
def schuppen_jahr(x,y,dreh,stand,B=1.50,T=1.20,H_=1.24,p=g2(41)):
    """stand: dach = Waende fertig, vorn wird gedeckt | fertig = gedeckt mit Tor | heu = Tor offen, Heu | holz = Tor offen, Brennholz und Ernte
    Steht auf einer Natursteinmauer. Rahmen aus dunklen Balken, Bretter mit Fugen, Fenster an der Seite, Beschlaege"""
    rn=random.Random(12);st=random.getstate();random.seed(9);E=bpy.data.objects.new('sch',None);C.objects.link(E);E.location=(x,y,gh(x,y)+.02);E.rotation_euler=(0,0,dreh);b=.088;F0=.24
    k_=lambda sz,l,r=(0,0,0),m=None,bev=.006:box(sz,l,m or BALK,E,r,bev=bev)
    mauer(E,B,T,F0);tor=.30;fi=H_+.18+T/2*math.tan(p);L=(T/2+.20)/math.cos(p);zT=H_+.14
    # Rahmen: Schwelle, Staender, Raehm, Kopfbaender
    for a in(-1,1):
        k_((B+.13,b+.02,b),(0,a*T/2,F0+.04));k_((b+.02,T+.13,b),(a*B/2,0,F0+.041))
        for c in(-1,1):
            k_((b+.012,b+.012,H_-F0+.06),(a*B/2,c*T/2,(F0+H_)/2+.05))
            k_((b*.62,b*.62,.36),(a*(B/2-.15),c*T/2-c*-.030,H_-.05),(0,a*.785,0))
        k_((B+.40,b+.02,b+.01),(0,a*T/2,zT))
    # dunkle Rueckwand hinter den Fugen, davor einzelne Bretter
    for a in(-1,1):k_((.012,T-.05,H_-F0),(a*(B/2-.022),0,(F0+H_)/2+.05),m=FUGE,bev=0)
    if True:k_((B-.05,.012,H_-F0),(0,T/2-.022,(F0+H_)/2+.05),m=FUGE,bev=0)
    fen=(.0,.80)   # Fenster in der rechten Seitenwand
    for a in(-1,1):
        z=F0+.13;i=0
        while z<fi-.10:
            h=rn.uniform(.086,.112);br=T-.09 if z<H_+.08 else T+.04-2*(z+h/2-H_-.12)/math.tan(p)
            if br>.10:
                for u0,u1 in(((-br/2,br/2),) if not(a>0 and abs(z-fen[1])<.20) else ((-br/2,-.20),(.20,br/2))):
                    k_((.022,u1-u0,h-.006),(a*(B/2+rn.uniform(.004,.010)),(u0+u1)/2,z),(rn.uniform(-.003,.003),a*-.05,0),QUER[rn.randrange(3)],.004)
            z+=h
    # Fenster mit Rahmen, Sprossen und Laden
    X=B/2+.012;k_((.010,.36,.36),(B/2-.01,0,fen[1]),m=GLAS,bev=0)
    for u,v,w,h in((0,.19,.44,.045),(0,-.19,.48,.05),(-.19,0,.045,.36),(.19,0,.045,.36),(0,0,.020,.36),(0,0,.36,.020)):k_((.045,w,h),(X,u,fen[1]+v),m=BALK,bev=.004)
    for q in(-1,1):
        for i in range(3):k_((.020,.066,.40),(X+.012,q*(.235+.069*i+.02),fen[1]),m=BRETT[1],bev=.003)
        for v in(-.12,.12):k_((.014,.20,.030),(X+.028,q*.325,fen[1]+v),m=BALK,bev=.003)
    # vorn und hinten senkrecht, Fugen mit Deckleisten
    x_=-B/2+.05
    while x_<B/2-.05:
        w=min(rn.uniform(.10,.135),B/2-.045-x_);c=x_+w/2;x_+=w;m=BRETT[rn.randrange(4)]
        k_((w-.006,.022,H_-F0-.02),(c,T/2+.004,(F0+H_)/2+.05),m=m,bev=.004)
        if abs(c)>tor+.02:k_((w-.006,.022,H_-F0-.02),(c,-T/2-.004,(F0+H_)/2+.05),m=m,bev=.004)
    for q in(-1,1):k_((.060,.075,H_-F0),(q*(tor+.01),-T/2-.012,(F0+H_)/2+.03))
    k_((2*tor+.24,.075,.075),(0,-T/2-.014,H_-.02))
    # Torfluegel mit Z-Verstrebung und geschmiedeten Baendern
    auf=2.0 if stand in('heu','holz') else 0
    for q in(-1,1):
        G=bpy.data.objects.new('tor',None);C.objects.link(G);G.parent=E;G.location=(q*(tor-.02),-T/2-.045,F0+.09);G.rotation_euler=(0,0,q*auf);h=H_-F0-.16
        for i in range(3):box((.090,.020,h),(-q*(.046+i*.092),0,h/2),BRETT[(i*2+(q>0))%4],G,bev=.004)
        for z in(.12,h-.12):box((.27,.018,.060),(-q*.14,-.020,z),BALK,G,bev=.004);box((.20,.007,.020),(-q*.085,-.033,z),IRON,G,bev=.002);cyl(.012,.05,(0,-.030,z),IRON,G,seg=10)
        box((.040,.016,h-.30),(-q*.14,-.019,h/2),BALK,G,(0,q*.32,0),bev=.004)
        if q>0:cyl(.008,.09,(-.25,-.045,h*.52),IRON,G,seg=8)
    if stand=='dach':k_((2*tor-.05,.03,H_-F0-.14),(0,-T/2+.03,(F0+H_)/2),m=FUGE,bev=0)
    # Dach: Schalung, Sparrenkoepfe, Schindeln, Ortgang
    for a in(-1,1):
        c=T/2+.20;k_((B+.40,L,.022),(0,a*c/2,fi+.055-c/2*math.tan(p)),(-a*p,0,0),BRETT[2])
        for i in range(7):k_((.050,.16,.062),(-(B+.2)/2+i*(B+.2)/6,a*(c-.075),fi+.012-(c-.075)*math.tan(p)),(-a*p,0,0))
        for q in(-1,1):k_((.030,L+.02,.095),(q*(B/2+.215),a*c/2,fi+.045-c/2*math.tan(p)),(-a*p,0,0))
        n=9;voll=n if a>0 or stand!='dach' else 4
        for r in range(voll):
            u=1-(r+.35)/n;m=17
            for i in range(m):
                if a<0 and stand=='dach' and r==voll-1 and i>9:continue
                X_=-(B+.42)/2+(i+.5+(.5 if r%2 else 0)*.8)*(B+.42)/m;h=.075+.004*(r%2);k_(((B+.42)/m-.005+rn.uniform(-.004,.002),L/n*1.75,.012),(min(X_,(B+.42)/2-.03),a*(u*c),fi+h-u*c*math.tan(p)+rn.uniform(-.003,.003)),(-a*(p-.07)+rn.uniform(-.012,.012),rn.uniform(-.02,.02),rn.uniform(-.025,.025)),SCHIND,.003)
    if stand!='dach':
        for a in(-1,1):k_((B+.46,.13,.020),(0,a*.045,fi+.100),(-a*p,0,0))
    if stand=='heu':heuhaufen(E,(0,-.05,F0),.33,.62);heuhaufen(E,(.12,-T/2-.36,-.02),.20,.10,260,9)
    if stand=='holz':
        for r in range(6):
            for i in range(6):cyl(rn.uniform(.040,.049),.34,(-.24+i*.096+(r%2)*.040,-.40+rn.uniform(-.015,.015),F0+.12+r*.084),RINDE2,E,(math.pi/2,0,0),seg=11,cap=CUT)
    E['fi']=fi;random.setstate(st);return E
def streu(n,dichte,x0,x1,y0,y1,saat=2,m=None,l=(.05,.10),hoch=.012):
    """Lose Halme auf dem Boden. dichte(x,y) von 0 bis 1 laesst sie nach aussen auslaufen, kein Rand und keine Ecke"""
    rn=random.Random(saat);V=[];F=[];k=0;v_=0
    while k<n and v_<n*30:
        v_+=1;x,y=rn.uniform(x0,x1),rn.uniform(y0,y1)
        if rn.random()>dichte(x,y):continue
        k+=1;a=rn.uniform(0,6.283);d=Vector((math.cos(a),math.sin(a),rn.uniform(-.12,.12)))*rn.uniform(*l)/2;s_=Vector((-math.sin(a),math.cos(a),0))*.0024;q=Vector((x,y,gh(x,y)+hoch*rn.uniform(.5,1.6)));i=len(V);V+=[q-d+s_,q-d-s_,q+d-s_,q+d+s_];F.append((i,i+1,i+2,i+3))
    me=bpy.data.meshes.new('streu');me.from_pydata(V,[],F);return add(me,'streu',m or HALM)
def schwaden(x,y,mitte,breite=.17,saat=0):
    """Dichte fuer zusammengerechtes Heu: geschwungene Reihe, ungleich breit, franst aus"""
    c=mitte(x);w=breite*(1+.55*noise.noise(Vector((x*1.3,saat,0))));d=abs(y-c)/w;return max(0,1-d*d*.55)**2*(.55+.65*max(0,.5+noise.noise(Vector((x*2.2,y*3,saat+5)))))
def beet(x,y,L,b,dreh=0,saat=1,reihe=7):
    """Beet mit krummem Rand, lockerer Erde und Kluempchen, die ins Gras auslaufen. Die Pflanzen sind verschieden gross"""
    rn=random.Random(saat);nx,ny=90,26;V=[];c,s=math.cos(dreh),math.sin(dreh);W_=lambda u,v:(x+c*u-s*v,y+s*u+c*v)
    for j in range(ny+1):
        for i in range(nx+1):
            u=(i/nx*2-1)*L*.62;v=(j/ny*2-1)*b*1.7;X,Y=W_(u,v);r=max(abs(u)/(L/2)+.10*noise.noise(Vector((v*6,saat,0))),0);q=abs(v)/(b*(1+.42*noise.noise(Vector((u*2.1,saat*3,1)))+.18*noise.noise(Vector((u*7,saat,4)))));t=max(r**5,q**3);h=(.062*max(0,1-t)**.7+.020*noise.noise(Vector((u*13,v*13,saat)))+.012*noise.noise(Vector((u*31,v*31,saat)))) if t<1 else -.03*min(1,(t-1)*4)-.004;V.append((X,Y,gh(X,Y)+h))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];me=bpy.data.meshes.new('beet');me.from_pydata(V,[],F);add(me,'beet',ERDE)
    for _ in range(70):
        u=rn.uniform(-.56,.56)*L;v=rn.choice((-1,1))*b*rn.gauss(1.0,.22);X,Y=W_(u,v);r=rn.uniform(.006,.017);ball(r,(X,Y,gh(X,Y)+r*.4),ERDE,None,(1.2,1,.75))
    for i in range(reihe):
        u=-L/2+(i+.6)*L/(reihe+.2)+rn.uniform(-.02,.02);X,Y=W_(u,rn.uniform(-.012,.012));g=rn.uniform(.6,1.25);n=rn.randint(5,8)
        for k in range(n):a=k*6.283/n+rn.uniform(-.3,.3);l=.045*g*rn.uniform(.8,1.2);box((l,.017*g,.003),(X+.42*l*math.cos(a),Y+.42*l*math.sin(a),gh(X,Y)+.062+.012*g),GRUEN,rot=(rn.uniform(-.2,.2),-rn.uniform(.35,.9),a),bev=0)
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
            a=rn.uniform(0,6.283);w_=1+.34*noise.noise(Vector((math.cos(a)*1.4,math.sin(a)*1.4,saat)));t=rn.random()**.55*1.1 if rn.random()<.86 else 1+abs(rn.gauss(0,.45));z=h*max(0,1-t*t)*rn.uniform(.7,1.05)+.006;q=Vector((math.cos(a)*r*t*w_,math.sin(a)*r*t*w_,z));u=Vector((rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-.5,.5))).normalized();w=u.cross(Vector((rn.uniform(-.6,.6),rn.uniform(-.6,.6),1))).normalized();l=rn.uniform(.016,.028);i=len(V);V+=[q-u*l,q-w*l*.6,q+u*l,q+w*l*.6+Vector((0,0,.006))];F.append((i,i+1,i+2,i+3))
        me=bpy.data.meshes.new('lb');me.from_pydata(V,[],F);g.append(add(me,'laub',m,o,par=E))
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for v in bm.verts:w_=1+.34*noise.noise(Vector((v.co.x*1.4,v.co.y*1.4,saat)));v.co=Vector((v.co.x*r*.82*w_,v.co.y*r*.82*w_,max(0,v.co.z)*h*.70))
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
    t=[cyl(.0145,1.50,(.75,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),cyl(.012,.15,(.10,0,-.07),HOLZGR,seg=8),cyl(.012,.13,(.56,.055,0),HOLZGR,rot=(math.pi/2,0,0),seg=8)];V=[];F=[];n=18
    for i in range(n+1):u=i/n;y=.02+u*.74;x=1.50+.10*math.sin(u*2.0)-.16*u*u;w=.060*(1-u)**.7+.006;V+=[(x,y,0),(x+w,y+.01,.004),(x+.004,y,.012)]
    for i in range(n):a=i*3;F+=[(a,a+1,a+4,a+3),(a+2,a+5,a+3,a),(a+1,a+2,a+5,a+4)]
    me=bpy.data.meshes.new('se');me.from_pydata(V,[],F);t.append(add(me,'se',EISEN));return gemisch(t)
def schlegel():return gemisch([cyl(.0165,.86,(.43,0,0),HOLZGR,rot=(0,math.pi/2,0),seg=9),cyl(.075,.26,(.86,0,0),LOG,seg=18,cap=CUT),cyl(.078,.022,(.86,0,.095),IRON,seg=18),cyl(.078,.022,(.86,0,-.095),IRON,seg=18)])
# ---------- Bewegungen am Platz. Rueckgabe: Liste der Haltungen, jede mit ms; 'zug' ist die Lage des Werkzeugs
FB=dict(fuss_l=(.16,-.20,0,.22),fuss_r=(-.17,.16,0,-.55))
def stiel(P,Z,oben,unten,r=(1,0,0),**k):
    """Werkzeug von P (oberes Ende) nach Z (Boden). Die Haende greifen bei oben und unten (Meter ab P)"""
    P,Z=A(*P),A(*Z);d=nz(Z-P);q=dict(zeug=tuple(P),zeugd=tuple(d),zeugr=r,hand_r=(tuple(P+d*oben),tuple(-d)),hand_l=(tuple(P+d*unten),tuple(-d)),griff_l=1.,griff_r=1.,ell_l=(.8,.3,-.6),ell_r=(-.8,.5,-.4),scheit=0.,**FB);q.update(k);return q
# Die Schluesselhaltungen werden von haltungen.py so verschoben, dass kein Arm und kein Stiel durch den Koerper geht. Ergebnis: haltungen.json
import json as _js,os as _os
GELOEST=_js.load(open('/home/claude/blend/haltungen.json')) if _os.path.exists('/home/claude/blend/haltungen.json') else {}
def folge(name,K,S,start,ms):
    """K: Schluesselhaltungen, S: (Name, Bilder, Kurve, ms). Nimmt geloeste Haltungen, wenn es sie gibt"""
    K={k:{**q,**{a:(tuple(tuple(c) if isinstance(c,list) else c for c in b) if isinstance(b,list) else b) for a,b in GELOEST.get(name,{}).get(k,{}).items()}} for k,q in K.items()};B=[dict(K[start],ms=ms)]+reihe(K[start],*[(K[k],n,c,m) for k,n,c,m in S]);return B
stiel_=stiel
def harken_k(ab=0.):
    """Rechen nach vorn setzen, heranziehen, anheben. Laub oder Heu. ab: Haende tiefer, Rechen weiter vor dem Koerper"""
    stiel=lambda P,Z,*q,**k:stiel_((P[0],P[1]-ab*.9,P[2]-ab),(Z[0],Z[1]-ab*1.1,Z[2]),*q,**k)
    a=stiel((-.26,-.12,1.16),(.10,-1.30,.05),.10,.52,becken=(0,-.07,-.07),beug=.16,dreh=.05,ruecken=(.22,.05,0),kopf=(.10,0));m=stiel((-.29,.02,1.14),(.05,-1.00,.05),.10,.52,becken=(0,.0,-.05),beug=.12,dreh=.0,ruecken=(.18,-.02,0),kopf=(.16,0));z=stiel((-.31,.14,1.10),(.0,-.74,.05),.10,.52,becken=(0,.07,-.045),beug=.08,dreh=-.05,ruecken=(.16,-.10,0),kopf=(.24,0));h=stiel((-.29,.04,1.12),(.06,-.98,.22),.10,.52,becken=(0,.02,-.04),beug=.10,dreh=.0,ruecken=(.14,-.02,0),kopf=(.18,0));return dict(a=a,m=m,z=z,h=h)
def harken(name='harken'):return folge(name,harken_k(),(('m',7,'l',62),('z',6,'a',62),('z',1,'l',140),('h',5,'w',66),('a',7,'w',66)),'a',120)
def hacken_k():
    o=stiel((-.26,-.14,1.10),(.08,-1.02,.86),.10,.52,becken=(0,.02,-.03),beug=.06,ruecken=(.06,-.05,0),kopf=(.16,0));u=stiel((-.26,-.10,1.06),(.06,-1.08,.02),.10,.52,becken=(0,-.05,-.08),beug=.22,ruecken=(.30,.05,0),kopf=(.08,0));z=stiel((-.28,.02,1.04),(.04,-.90,.03),.10,.52,becken=(0,.03,-.07),beug=.18,ruecken=(.26,-.04,0),kopf=(.16,0));return dict(u=u,z=z,o=o)
def hacken_beet():return folge('beet',hacken_k(),(('z',6,'a',66),('o',10,'w',66),('o',1,'l',110),('u',5,'e',44)),'u',110)
def maehen_k():
    """Sense: weiter Schwung aus der Huefte von rechts nach links, Blatt immer dicht am Boden"""
    B=[];n=30;ms=[60]*n
    for i in range(n):
        t=i/n;s=-math.cos(2*math.pi*(t/.44)/2) if t<.44 else math.cos(math.pi*(t-.44)/.56);w=s*.95;heb=.05 if t<.44 else .05+.10*math.sin(math.pi*(t-.44)/.56);Rz=rz(w*.62);P=Rz@A(.17,-.25,1.08);Z=Rz@A(-.14,-1.30,heb+.02);d=nz(Z-P);r=Rz@A(1,.08,0)
        g=dict(zeug=tuple(P),zeugd=tuple(d),zeugr=tuple(r),hand_l=(tuple(P+d*.42+nz(np.cross(d,r))*-.0),tuple(-d)),hand_r=(tuple(P+d*.86),tuple(-d)),griff_l=1.,griff_r=1.,ell_l=(.7,.6,-.3),ell_r=(-.7,.6,-.3),becken=(.03*s,.03,-.045),beug=.12,dreh=.30*w,neig=.03*s,ruecken=(.24,.34*w,0),kopf=(.20,-.30*w),scheit=0.,ms=ms[i],fuss_l=(.20,-.10,0,.30),fuss_r=(-.20,.06,0,-.35))
        g['hand_l'],g['hand_r']=(tuple(P+d*.10),tuple(-d)),(tuple(P+d*.56),tuple(-d));B.append(g)
    return {str(i):B[i] for i in range(0,30,3)}
def maehen():return folge('maehen',maehen_k(),[(str(i%30),3,'l',60) for i in range(3,33,3)],'0',60)[1:]
PF=.80   # Hoehe des Zaunpfahls
def pfahl_k():
    """Zaunpfahl mit dem Schlegel einschlagen"""
    v=lambda P,w,**k:hack(P,w,.06,.26,**k);K=dict(a=v((-.02,-.32,1.02),4,becken=(0,.02,-.03),beug=.08,dreh=-.05,ruecken=(.16,-.05,0),kopf=(.16,0)),o=v((-.03,-.22,1.52),112,becken=(0,.03,0),beug=-.05,dreh=-.12,ruecken=(-.10,-.12,0),kopf=(.06,.08),ell_l=(.9,-.4,.1),ell_r=(-.9,-.4,.1)),u=v((-.02,-.30,.985),-5,becken=(0,.05,-.09),beug=.20,dreh=-.04,ruecken=(.32,-.02,0),kopf=(.02,0)))
    for q in K.values():q.update(zeug=q['axt'],zeugd=tuple(ax_(q['axtw'])),zeugr=(1,0,0))
    return K
def pfahl():return folge('pfahl',pfahl_k(),(('o',9,'w',70),('o',1,'l',120),('u',5,'e',36),('u',1,'l',140),('a',5,'w',72)),'a',500)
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
    def f(t,nur=False):
        w=2*math.pi*t;b_=.006*math.sin(2*w);p=schritt(t,1.14,.060,.10,.10,kopf=(-.04,0));V=W@Matrix.Translation((0,-1.42,0))@Matrix.Rotation(-.10,4,'X');Q=V@Matrix.Translation((0,0,b_));K.matrix_world=Q;Rd.matrix_world=V@Matrix.Translation((0,0,.21))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(-t*2*1.14/.205*.0-t*2*math.pi*1,4,'Z')
        for q,v in(('l',1),('r',-1)):h=Matrix.Translation((0,-1.42,0))@Matrix.Rotation(-.10,4,'X')@Vector((v*.262,1.18,.785+b_));p['hand_'+q]=(tuple(h),(-v*.10,-1,-.30));p['ell_'+q]=(v*.5,1.,-.1);p['griff_'+q]=1.
        if nur:return p
        M.stelle(p)
    f.haltung=lambda t:f(t,True);f.teile=[K,Rd];f.M=M;return f
def traegt_brett(n,ort,dreh):
    """Bretter auf der rechten Schulter, neben dem Kopf. Die rechte Hand haelt sie vorn fest"""
    M=arbeiter(n,ort,dreh);W=M.W;E=gemisch([box((.105,2.0,.022),(.004*k,.03*k,.024*k),NEU,rot=(0,0,.006*k),bev=.004) for k in range(3)]);X=.238
    def lage_(t):
        w=2*math.pi*t;p=schritt(t,1.14,.060,.05);p['ruecken']=(p['ruecken'][0],p['ruecken'][1]*.4,-.03);p['kopf']=(p['kopf'][0],p['kopf'][1]*.4+.06);z=.006*math.cos(2*w);M.stelle(p) if not hasattr(M,'stelle_nur') else M.stelle_nur(p)
        s=M.R[IX['spine_03']]@(M.k[IX['upperarm_r']])+M.tr[IX['spine_03']];B=A(-X,s[1]-.06,s[2]+.098+z);d=nz(A(-.045,-1,-.05));v=B+d*.40;p['hand_r']=((v[0]-.062,v[1],v[2]+.016),tuple(d));p['ell_r']=(-.75,-.35,-.75);p['griff_r']=.62;return p,B,d
    def f(t):
        p,B,d=lage_(t);M.stelle(p);lage(E,W@Matrix.Rotation(0,4,'X'),B,nz(np.cross(d,A(0,0,1))),d)
    f.haltung=lambda t:lage_(t)[0];f.stange=lambda t:(lambda q:(q[1]-q[2]*1.0+A(0,0,.03),q[1]+q[2]*1.0+A(0,0,.03)))(lage_(t));f.teile=[E];f.M=M;return f
def korbfrau(n,ort,dreh):
    """Frau mit Henkelkorb: Der Korb haengt am gestreckten rechten Arm neben dem Rock, der linke Arm schwingt locker"""
    M=arbeiter(n,ort,dreh);W=M.W;ko=flechtkorb()
    def halt(t):
        w=2*math.pi*t;p=schritt(t,1.10,.055,.035);p['ruecken']=(p['ruecken'][0],p['ruecken'][1]*.6,.035);p['hand_r']=((-.375,-.055+.022*math.cos(w),.835+.006*math.cos(2*w)),(0,-1,.05));p['ell_r']=(-.75,.75,-.2);p['griff_r']=1.
        a=math.cos(w)*.26-.03;p['hand_l']=((.285,-.02+.46*math.sin(-a),.815+.09*(1-math.cos(a))+.05*max(0,-a)),(.12,-1,.2-a*.5));p['ell_l']=(.6,.85,-.3);p['griff_l']=.45;return p
    def f(t):
        M.stelle(halt(t));g=M.gr['r'];ko.matrix_world=W@Matrix.Translation((g[0],g[1],g[2]-.345))@Matrix.Rotation(.05*math.sin(2*math.pi*t-.6),4,'X')
    f.haltung=halt;f.teile=[ko];f.M=M;return f
# ---------- Rollen
def platz(n,ort,dreh,B,zeug,neben=None):
    M=arbeiter(n,ort,dreh);W=M.W;Z=zeug()
    def f(k):q=B[k%len(B)];M.stelle(q);lage(Z,W,A(*q['zeug']),A(*q['zeugd']),A(*q['zeugr']))
    f.n=len(B);f.ms=[q['ms'] for q in B];f.M=M;f.teile=[Z];f(0);return f
ROLLEN=dict(
 fr=dict(dachdecker=lambda o,d:platz('dachdecker',o,d,decken(),hammer),zaunbauer=lambda o,d:platz('zaunbauer',o,d,pfahl(),schlegel),gaertnerin=lambda o,d:platz('gaertnerin',o,d,hacken_beet(),hacke),bretter=lambda o,d:traegt_brett('zaunbauer',o,d)),
 so=dict(maeher=lambda o,d:platz('heumacher',o,d,maehen(),sense),harkerin=lambda o,d:platz('heumacherin',o,d,harken(),harke),heukarre=lambda o,d:karrenlaeufer('heumacher',o,d,'heu')),
 he=dict(laubharker=lambda o,d:platz('laubharker',o,d,harken('laub'),harke),kuerbiskarre=lambda o,d:karrenlaeufer('erntehelfer',o,d,'kuerbis'),korb=lambda o,d:korbfrau('frau_herbst',o,d)))
ROLLEN['fr']['korb']=lambda o,d:korbfrau('frau_fruehling',o,d);ROLLEN['so']['korb']=lambda o,d:korbfrau('frau_sommer',o,d)
LAEUFT=('bretter','heukarre','kuerbiskarre','korb')   # Holz hacken im Herbst: hackplatz(x,y,dreh,'erntehelfer') aus szene.py
