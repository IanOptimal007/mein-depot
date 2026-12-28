"""Prueft Haltungen ohne zu rechnen: Geht ein Arm oder das Werkzeug durch Rumpf, Kopf oder Beine? Erreicht jede Hand ihren Griff?
Nach arbeiter.py laden. K=Koerper(M); K.tief(p,stange) gibt die groesste Tiefe je Teil in Metern der Figur, 0 = frei."""
class Koerper:
    def __init__(s,M,rock=0):
        s.M=M;v=M.v;dom=np.array(NA)[M.w.argmax(1)];r=np.array([q.startswith(('spine','pelvis')) for q in dom]);s.dick=M.form['jacke_dick']+.006;zs=np.linspace(M.k[IX['thigh_l'],2]-.10,M.k[IX['neck_01'],2]+.02,16);s.zs=zs;E=[]
        for z in zs:
            p=v[r&(abs(v[:,2]-z)<.035)]
            if len(p)<8:p=v[(abs(v[:,2]-z)<.035)&(abs(v[:,0])<.2)]
            a,b=np.percentile(p,2,0),np.percentile(p,98,0);E.append([(a[0]+b[0])/2,(a[1]+b[1])/2,min((b[0]-a[0])/2,.19),(b[1]-a[1])/2])
        s.E=np.array(E);s.rock=M.form['rock'];s.hu=M.k[IX['thigh_l'],2]
        kp=v[dom=='head'];s.ko=(kp.max(0)+kp.min(0))/2;s.kr=(kp.max(0)-kp.min(0))/2+.012
    def rumpf(s,P):
        """P: Punkte in Weltlage der Figur. Tiefe je Punkt"""
        M=s.M;best=np.zeros(len(P))
        for kn,z0,z1 in(('pelvis',s.zs[0],M.k[IX['spine_01'],2]+.03),('spine_01',M.k[IX['spine_01'],2]-.02,M.k[IX['spine_02'],2]+.03),('spine_02',M.k[IX['spine_02'],2]-.02,M.k[IX['spine_03'],2]+.03),('spine_03',M.k[IX['spine_03'],2]-.02,s.zs[-1])):
            i=IX[kn];q=(P-M.tr[i])@M.R[i];e=np.stack([np.interp(q[:,2],s.zs,s.E[:,c]) for c in range(4)],1);a=e[:,2]+s.dick;b=e[:,3]+s.dick
            if s.rock and kn=='pelvis':w=np.clip((s.hu+.10-q[:,2])/.6,0,1)*.075;a=a+w;b=b+w
            t=np.hypot((q[:,0]-e[:,0])/a,(q[:,1]-e[:,1])/b);d=(1-t)*np.minimum(a,b);d[(q[:,2]<z0)|(q[:,2]>z1)]=0;best=np.maximum(best,d)
        return best
    def kopf(s,P):
        i=IX['head'];q=(P-s.M.tr[i])@s.M.R[i];t=np.linalg.norm((q-s.ko)/s.kr,axis=1);return np.maximum(0,(1-t)*s.kr.min())
    def bein(s,P):
        M=s.M;b=np.full(len(P),-1.)
        for q in 'lr':
            for a,c,r0,r1 in(('thigh_','calf_',.092,.062),('calf_','foot_',.066,.055)):
                A0,B0=M.P[IX[a+q]],M.P[IX[c+q]];d=B0-A0;t=np.clip(((P-A0)@d)/(d@d),0,1);b=np.maximum(b,(r0+(r1-r0)*t)*(1.35 if s.rock and a=='thigh_' else 1)-np.linalg.norm(P-A0-t[:,None]*d,axis=1))
        return b
    def tief(s,p,stange=None,dicke=.014,frei=()):
        """stange: (Anfang, Ende) des Werkzeugs, dicke sein Radius. frei: Handseiten, die nicht geprueft werden"""
        M=s.M;M.stelle_nur(p) if hasattr(M,'stelle_nur') else M.stelle(p);D={};g=np.linspace(0,1,9)[:,None]
        for q in 'lr':
            S,E_,H=[M.P[IX[n+q]] for n in('upperarm_','lowerarm_','hand_')];G=M.gr[q];ob=S+(E_-S)*(.45+.55*g);un=E_+(H-E_)*g;ha=H+(G-H)*np.linspace(0,1.1,5)[:,None]
            for n,X,r in(('oberarm_',ob,.040),('unterarm_',un,.036),('hand_',ha,.034)):
                D[n+q]=max(0,float(np.max(np.maximum(s.innen(X,r),0))))
            D['griff_'+q]=float(np.linalg.norm(G-A(*p['hand_'+q][0])))
        if stange is not None:
            a,b=A(*stange[0]),A(*stange[1]);X=a+(b-a)*np.linspace(0,1,40)[:,None];D['stange']=float(np.max(s.innen(X,dicke)))
        return D
    def innen(s,X,r):
        f=lambda d:np.where(d>0,d+r,0)
        # Ein Rand der Dicke r zaehlt mit: Punkte leicht aussen sind schon Beruehrung
        s_=s.dick;s.dick=s_+r;k=s.kr;s.kr=k+r;x=np.maximum(np.maximum(s.rumpf(X),s.kopf(X)),s.bein(X)+r);s.dick=s_;s.kr=k;return np.maximum(x,0)
def ohne_netz(M):
    """stelle() ohne das Netz zu bewegen, viel schneller"""
    s_=M.setze;alt=M.stelle
    def f(p):M.setze=lambda:None;alt(p);M.setze=s_
    M.stelle_nur=f;return M

def winkel(a,b):return math.acos(max(-1,min(1,float(np.dot(nz(a),nz(b))))))
def kosten(M,K,p,stange,dicke=.014):
    D=K.tief(p,stange,dicke);c=0
    for k,v in D.items():
        if k[:5]=='griff':c+=(v/.012)**2
        elif k[:7]=='oberarm':c+=(max(0,v-.030)/.010)**2
        elif k[:5]=='stang':c+=3*(v/.006)**2
        else:c+=2*(v/.006)**2
    for q,vz in(('l',1),('r',-1)):
        S,E_,H=[M.P[IX[n+q]] for n in('upperarm_','lowerarm_','hand_')];G=M.gr[q];c+=4*max(0,winkel(H-E_,G-H)-.75)**2*4
        c+=60*max(0,E_[2]-S[2]+.04)**2*(8 if G[2]<S[2]-.1 else 0);c+=20*max(0,-(E_[0]-S[0])*vz-.02)**2*4   # Ellbogen nicht hoeher als die Schulter und nicht vor der Brust
        c+=3*max(0,2.6-np.linalg.norm(G-S)/.17*1.0)**2*.2
    return c,D
def loese(M,K,q,L,fest='spitze',n=1500,saat=0,vor=None,breit=1.,unten_max=.9):
    """Sucht zu einer Haltung mit Stiel die naechste, bei der nichts durch den Koerper geht. fest='spitze': das Ende des Stiels bleibt am Ort, fest='alles': Stiel bleibt ganz"""
    r=np.random.default_rng(saat);P0,d0=A(*q['zeug']),A(*q['zeugd']);Z=P0+d0*L;ob0=float((A(*q['hand_r'][0])-P0)@d0);un0=float((A(*q['hand_l'][0])-P0)@d0);sr,sl=[np.sign(float(A(*q['hand_'+h][1])@d0)) for h in 'rl']
    G=np.array([.20,.20,.16,.10,.16, .05,.06,.05,.14,.18,.25, .5,.5,.5,.5,.5,.5]);G[:3]*=(0 if fest=='alles' else 1);G=G*breit
    def bau(x):
        P=P0+x[:3];d=nz(Z-P) if fest!='alles' else d0;p=dict(q);ob,un=np.clip(ob0+x[3],.03,.6),np.clip(un0+x[4],.10,unten_max)
        if abs(un-ob)<.11:un=ob+.11*(1 if un0>ob0 else -1)
        p.update(zeug=tuple(P),zeugd=tuple(d),hand_r=(tuple(P+d*ob),tuple(d*sr)),hand_l=(tuple(P+d*un),tuple(d*sl)));b=q['becken'];p['becken']=(b[0]+x[5],b[1]+x[6],b[2]+x[7]);ru=q['ruecken'];p['ruecken']=(ru[0]+x[8],ru[1]+x[10],ru[2]);p['beug']=q['beug']+x[9]*.6
        for h,i in(('l',11),('r',14)):p['ell_'+h]=tuple(A(*q['ell_'+h])+x[i:i+3])
        return p
    def wert(x):p=bau(x);c,D=kosten(M,K,p,(p['zeug'],A(*p['zeug'])+A(*p['zeugd'])*L));c+=.5*float(np.sum((x/np.maximum(G,1e-9))[G>0]**2))*.25;c+=0 if vor is None else 1.2*float(np.sum(((x-vor)/np.maximum(G,1e-9))[G>0]**2))*.3;return c,D
    x=np.zeros(17) if vor is None else vor.copy();c,D=wert(x);s_=.6
    for i in range(n):
        m=r.random(17)<.35;y=x+r.normal(0,1,17)*G*s_*m;w,E_=wert(y)
        if w<c:x,c,D=y,w,E_;s_=min(.8,s_*1.12)
        else:s_=max(.02,s_*.985)
    return bau(x),x,c,D
