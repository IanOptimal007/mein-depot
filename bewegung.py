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
    zu=[(H1,11,'w',62),(H1,1,'l',130),(H2,5,'e',36)]
    a=[dict(H0,ms=700)]+reihe(H0,*zu,(H2,1,'l',150),(H0,8,'w',66))
    b=[dict(H2,scheit=1.,fall=f,ms=46) for f in(.12,.32,.56,.80)]+[dict(H3,ms=260)]+reihe(H3,(H4,9,'w',66),(H5,7,'w',66),(H6,2,'l',70),(H7,9,'w',66),(H8,2,'l',70),(H0,10,'w',66))
    return a,b
# ---- Zimmern an der Holzwand. Oberkante der Wand WH_, Werkstueck bei y=-.60
WO=.70
def hau(P,w,hl=((.24,-.56,WO+.05),(1,0,0)),**k):
    d=ax_(w,4);q=dict(ham=tuple(P),hamw=float(w),hand_r=(tuple(A(*P)+d*.07),tuple(d)),hand_l=hl,becken=(0,.08,-.09),beug=.40,dreh=.06,ruecken=(.52,.04,0),kopf=(.12,-.08),griff_l=.7,scheit=0.,ell_l=(.8,.3,-.8),ell_r=(-.9,.5,-.3),**FU);q.update(k);return q
Z0=hau((-.10,-.30,.84),20)
Z1=hau((-.12,-.22,1.08),88,ruecken=(.46,-.02,0),beug=.38,kopf=(.20,-.02))
Z2=hau((-.09,-.30,.795),-4,ruecken=(.56,.06,0),beug=.41)
ST=((.23,-.05,1.02),(.55,-.8,.1))
Z3=hau((-.27,-.08,1.00),-64,((.14,-.205,1.53),(.95,.0,.35)),becken=(0,.02,0),beug=-.02,dreh=.0,ruecken=(-.06,.05,0),kopf=(.02,.25),griff_l=.5,ell_l=(.9,-.2,-.2),ell_r=(-.7,.6,-.6))
Z4=dict(Z3,hand_l=((-.02,-.20,1.54),(.95,.0,.35)),kopf=(-.02,.30))
Z5=dict(Z3,hand_l=((.30,-.30,1.05),(.5,-.6,.6)),kopf=(-.04,.62),dreh=.16,ruecken=(-.08,.16,0))
def zimmern():
    a=[dict(Z0,ms=420)]+reihe(Z0,(Z1,6,'w',58),(Z2,4,'e',36),(Z2,1,'l',90),(Z0,4,'w',60))
    b=reihe(Z0,(Z3,12,'w',66),(Z4,4,'w',90),(Z3,4,'w',90),(Z5,7,'w',66),(Z5,1,'l',1500),(Z0,13,'w',66));return a,b
