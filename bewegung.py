"""Bewegungen der Arbeiter: Liste von Schluesselbildern -> Liste einzelner Bilder. Braucht arbeiter.py."""
def ax_(w,q=0):w=g2(w);return A(math.sin(g2(q)),-math.cos(w)*math.cos(g2(q)),math.sin(w))     # 0 = nach vorn, 90 = nach oben, ueber 90 = nach hinten
FU=dict(fuss_l=(.17,-.10,0,.30),fuss_r=(-.17,.10,0,-.38))
# ---- Holz hacken. Klotz steht bei y=-.93, Oberkante .40; das Scheit darauf ist .32 hoch
BY,BH=-.93,.40
def hack(P,w,li,re,**k):
    d=ax_(w);d2=dict(axt=tuple(P),axtw=float(w),hand_l=(tuple(A(*P)+d*li),tuple(d)),hand_r=(tuple(A(*P)+d*re),tuple(d)),scheit=0.,axts=0.,ell_l=(.8,.3,-.8),ell_r=(-.8,.3,-.8),griff_l=1.,**FU);d2.update(k);return d2
H0=hack((-.02,-.36,.92),-12,.05,.17,becken=(0,.0,-.04),beug=.14,dreh=-.06,ruecken=(.30,-.06,0),kopf=(.20,0))
H1=hack((-.03,-.20,1.47),128,.07,.30,becken=(0,.03,.0),beug=-.06,dreh=-.12,ruecken=(-.14,-.12,0),kopf=(.12,.10),ell_l=(.9,-.4,.1),ell_r=(-.9,-.4,.1))
H2=hack((-.02,-.40,.76),-27,.05,.16,becken=(0,.08,-.15),beug=.40,dreh=-.04,ruecken=(.60,-.02,0),kopf=(-.10,0))
H3=dict(H2,scheit=1.)
# Axt in der rechten Hand abstellen, links neues Scheit holen
def ablage(hl,**k):
    P=A(-.34,-.16,.74);d=nz(A(-.10,-.30,-.72));q=dict(H0,axt=tuple(P),axtw=-67.4,axts=-.127,hand_r=(tuple(P+d*.06),tuple(-d)),hand_l=hl,becken=(.02,.08,-.10),beug=.26,dreh=.05,ruecken=(.30,.10,0),kopf=(.10,.15),scheit=1.,ell_r=(-.8,.5,-.4),griff_l=.45);q.update(k);return q
HO=(0,.0,1)
H4=ablage(((.14,-.60,.72),HO))
H5=ablage(((.50,-.62,.42),HO),becken=(.14,.02,-.30),beug=.62,ruecken=(.62,.40,.10),kopf=(-.05,.2))
H6=ablage(((.50,-.62,.46),HO),becken=(.14,.02,-.30),beug=.62,ruecken=(.62,.40,.10),kopf=(-.05,.2),scheit=2.)
H7=ablage(((.09,BY+.02,BH+.20),HO),becken=(.0,.0,-.10),beug=.42,ruecken=(.50,-.10,0),kopf=(.0,.0),scheit=2.)
H8=dict(H7,scheit=0.)
def reihe(ab,*schritte):
    """schritte: (Ziel, Bilder, Kurve, Millisekunden je Bild)"""
    B=[];p=ab
    for z,n,k,ms in schritte:
        for i in range(1,n+1):
            t=KURVE[k](i/n);q=misch(p,z,t);q['ms']=ms;q['scheit']=z['scheit'] if i==n else p['scheit'];B.append(q)
        p=z
    return B
def hacken():
    """zuerst ein Schlag, bei dem das Scheit nur anreisst (0..n1), dann der Schlag, der es spaltet, dann ein neues Scheit"""
    zu=[(H1,9,'w',74),(H1,1,'l',130),(H2,5,'e',36)]
    a=[dict(H0,ms=700)]+reihe(H0,*zu,(H2,1,'l',150),(H0,6,'w',80))
    b=[dict(H2,scheit=1.,fall=f,ms=46) for f in(.12,.32,.56,.80)]+[dict(H3,ms=260)]+reihe(H3,(H4,7,'w',80),(H5,6,'w',78),(H6,1,'l',120),(H7,7,'w',80),(H8,1,'l',120),(H0,8,'w',80))
    return a,b
# ---- Zimmern: Er nagelt Bretter an die Seitenwand des Schuppens. Die Wand steht bei y=-WY, der Hammer ist in der linken Hand (der Kamera zugewandt)
WY,NH=.60,1.27
FZ=dict(fuss_l=(.17,.06,0,.42),fuss_r=(-.15,-.16,0,-.22))
def hau(P,w,hr=((-.20,-WY+.045,NH-.02),(-1,0,.1)),q=-4,**k):
    d=ax_(w,q);r=dict(ham=tuple(P),hamw=float(w),hamq=float(q),hand_l=(tuple(A(*P)+d*.055),tuple(d)),hand_r=hr,becken=(0,.0,-.015),beug=.03,dreh=.10,ruecken=(.10,.06,0),kopf=(.12,-.06),griff_r=.30,ell_l=(.8,.5,-.5),ell_r=(-.8,.2,-.7),scheit=0.,**FZ);r.update(k);return r
Z0=hau((.10,-.40,1.02),108)
Z1=hau((.17,-.17,1.17),158,ruecken=(.02,.24,-.04),dreh=.16,becken=(.015,.025,-.01),kopf=(.14,-.16),ell_l=(.8,.8,.1))
Z2=hau((.075,-WY+.085,.945),86,ruecken=(.15,-.02,0),becken=(-.01,-.012,-.02),kopf=(.13,-.02))
Z2b=hau((.080,-.485,.965),92,ruecken=(.14,.0,0),becken=(-.01,-.010,-.02),kopf=(.13,-.02))
# Pause: Schritt zurueck im Oberkoerper, Stirn wischen, das Werk ansehen
Z3=hau((.26,-.10,.92),-62,((-.13,-.215,1.60),(-.95,.0,.35)),0,becken=(.02,.045,-.01),beug=-.02,dreh=.22,ruecken=(-.05,.18,0),kopf=(.0,.10),griff_r=.55,ell_r=(-.9,-.1,-.2),ell_l=(.7,.6,-.6))
Z4=dict(Z3,hand_r=((.03,-.205,1.61),(-.95,.0,.35)),kopf=(-.02,.05))
Z5=dict(Z3,hand_r=((-.26,-.20,1.02),(-.3,-.6,.6)),kopf=(-.06,-.34),dreh=.10,ruecken=(-.07,-.05,0),becken=(.0,.05,-.01))
Z6=dict(Z3,hand_r=((-.27,-.16,.98),(-.3,-.6,.6)),kopf=(.02,.52),dreh=.26,ruecken=(-.04,.26,0),becken=(.03,.04,-.012))
def zimmern():
    a=[dict(Z0,ms=300)]+reihe(Z0,(Z1,6,'w',58),(Z2,4,'e',36),(Z2b,2,'a',44),(Z0,4,'w',56))
    b=reihe(Z0,(Z3,7,'w',82),(Z4,3,'w',100),(Z3,2,'w',110),(Z5,6,'w',80),(Z5,1,'l',1300),(Z6,6,'w',82),(Z6,1,'l',1100),(Z0,9,'w',80));return a,b
# ---- Gehen. t laeuft von 0 bis 1 ueber zwei Schritte, die Figur bleibt an der Stelle, der Boden zieht nach hinten (+y)
def bein_(t,sl,hub,stand=.62):
    """Fuss relativ zur Huefte: (y, Hoehe, Ferse, Zehen). Vorn ist -y"""
    t%=1
    if t<stand:
        u=t/stand;y=(-.5+u)*sl*stand;ab=max(0,(u-.66)/.34)**1.5;auf=max(0,1-u/.14)
        return y,.075*ab,.62*ab-.24*auf,.62*ab
    u=(t-stand)/(1-stand);y0=.5*sl*stand;s=u*u*(3-2*u);h=math.sin(math.pi*u**.85)
    return y0*(1-2*s),.075*(1-u)**2+hub*h,.62*(1-u)**1.6-.24*u**3,.62*(1-u)**4
def schritt(t,sl=1.30,hub=.075,vor=.05,schwer=0.,**k):
    """sl: Weg in zwei Schritten (Meter der Figur). schwer: 0 = locker, 1 = zieht eine Last"""
    p={};w=2*math.pi*t
    for q,vz,o in(('l',1,0.),('r',-1,.5)):
        y,h,f,z=bein_(t+o,sl,hub);p['fuss_'+q]=(vz*.085,y+.05*schwer,h,vz*.10);p['ferse_'+q]=f;p['zeh_'+q]=z
    # Becken: am tiefsten beim Aufsetzen, am hoechsten ueber dem Standbein, pendelt zur Standseite
    p['becken']=(.022*math.sin(w+.2),-.02-.05*schwer,-.040-.030*schwer-.018*math.cos(2*w));sw=math.cos(w)
    p.update(beug=vor*.6,dreh=.09*sw,neig=.030*math.sin(w),ruecken=(vor,-.17*sw*(1-.5*schwer),-.02*math.sin(w)),kopf=(-vor*.9-.02*math.cos(2*w),.08*sw),griff_l=.5,griff_r=.5)
    for q,vz in(('l',1),('r',-1)):
        a=vz*sw*.30-.06;p['hand_'+q]=((vz*(.27-.03*abs(sw)),-.06+.48*math.sin(-a),.90+.10*(1-math.cos(a))+.05*max(0,-a)),(vz*.15,-1,.25-a*.6));p['ell_'+q]=(vz*.55,.9,-.3)
    p.update(k);return p
