"""Arbeiter fuer das Tal. Wird von szene.py geladen (nutzt mat, add, box, cyl, ball, snowmesh ... aus der Szene).
Koerper aus MakeHuman (CC0), siehe mensch/bauen.py. Kleidung, Werkzeug und Bewegung entstehen hier.
Masse in Metern eines echten Menschen, die Figur wird in der Szene auf GR verkleinert. Sie schaut nach -y, links ist +x."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix,noise
GR=.68;MD=np.load('/home/claude/blend/mensch/mensch.npz');NA=[str(n) for n in MD['namen']];IX={n:i for i,n in enumerate(NA)};ELT=[str(e) for e in MD['eltern']]
REIHE=[];_o=set(['Root',''])
while len(REIHE)<len(NA):
    for i,n in enumerate(NA):
        if i not in REIHE and ELT[i] in _o:REIHE.append(i);_o.add(n)
A=lambda *v:np.array(v,float)
nz=lambda v:v/max(1e-9,np.linalg.norm(v))
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def um_achse(k,a):K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def basis(d,n):d=nz(d);n=nz(n-d*np.dot(n,d));return np.stack([d,n,np.cross(d,n)],1)
g2=math.radians
class Mensch:
    def __init__(s,art,stoff,hut='muetze',bart=False,ort=(0,0,0),dreh=0,name='m'):
        s.v=MD['v_'+art].astype(float);s.k=MD['k_'+art].astype(float);s.e=MD['e_'+art].astype(float);b=s.v[:,2].min();s.v[:,2]-=b;s.k[:,2]-=b;s.e[:,2]-=b;s.w=MD['w'].astype(float);s.teile=[];s.starr=[]
        s.W=Matrix.Translation(ort)@Matrix.Rotation(dreh,4,'Z')@Matrix.Scale(GR,4);s.Wn=np.array(s.W);f=MD['f'];dom=s.w.argmax(1);dn=np.array(NA)[dom];v=s.v;z=v[:,2];H=z.max()
        # Normalen und Nachbarn
        n=np.zeros_like(v);fn=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]])
        for i in range(4):np.add.at(n,f[:,i],fn)
        s.n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        st=lambda *p:np.array([any(q.startswith(r) for r in p) for q in dn])
        hand=st('hand','thumb','index','middle','ring','pinky');arm=st('upperarm','lowerarm','clavicle');fuss=st('foot','ball');bein=st('calf','thigh');kopf=st('head');hals=st('neck');rumpf=st('spine','pelvis')
        kn=s.k[IX['calf_l'],2];hu=s.k[IX['thigh_l'],2];an=s.k[IX['foot_l'],2]
        s.kleid(rumpf|arm|(bein&(z>hu-.13))|(hals&(z<s.k[IX['neck_01'],2]+.035)),f,stoff['jacke'],14,.024,saum=(hu-.13,.028),falten=.010)
        s.kleid((bein|rumpf)&(z<hu+.0)&(z>an+.13),f,stoff['hose'],10,.028,falten=.009)
        s.kleid((bein&(z<an+.24))|fuss,f,stoff['stiefel'],5,.022,sohle=True)
        s.kleid(hand|(arm&(np.linalg.norm(v-s.k[IX['hand_l']],axis=1)<.05))|(arm&(np.linalg.norm(v-s.k[IX['hand_r']],axis=1)<.05)),f,stoff['handschuh'],2,.006)
        s.kleid(kopf|hals,f,stoff['haut'],0,0,dick=0)
        ko=s.k[IX['head']];ob=v[kopf];o=ob[:,2].max();my=(ob[ob[:,2]>o-.10][:,1].min()+ob[ob[:,2]>o-.10][:,1].max())/2;r=np.ptp(ob[ob[:,2]>o-.10][:,0])/2
        # Haare und Bart: angehobene Hautflaechen
        s.kleid(kopf&(z>o-.17)&(v[:,1]>my-.01),f,stoff['haar'],2,.008,dick=0)
        if bart:
            vo=v[:,1].min();ge=kopf&(z<o-.165)&(v[:,1]<my-.005)&(z>ko[2]-.02);nase=(abs(v[:,0])<.022)&(z>o-.185);s.kleid(ge&~nase,f,stoff['bart'],3,.014,dick=0,falten=.006)
        if hut=='muetze':
            s.rund([(r*1.17,-.115),(r*1.21,-.095),(r*1.20,-.062),(r*1.15,-.058),(r*1.13,-.02),(r*1.0,.028),(r*.72,.062),(r*.3,.080),(0,.084)],(0,my+.004,o-.012),stoff['hut'],1.18,rx(-.10))
        else:
            s.rund([(r*1.10,-.070),(r*1.85,-.078),(r*1.95,-.066),(r*1.90,-.060),(r*1.16,-.055),(r*1.12,.02),(r*1.0,.062),(r*.75,.072),(r*.45,.060),(0,.052)],(0,my+.006,o-.012),stoff['hut'],1.17,rx(-.06))
            s.rund([(r*1.165,-.056),(r*1.18,-.053),(r*1.165,-.024),(r*1.14,-.022)],(0,my+.006,o-.012),stoff['band'],1.17,rx(-.06))
        # Schal
        if 'schal' in stoff:
            N0=s.k[IX['neck_01']];s.rund([(.070,-.034),(.096,-.034),(.106,-.010),(.094,.014),(.088,.034),(.066,.038)],(0,N0[1]+.005,N0[2]+.050),stoff['schal'],1.12,rx(.18),'neck_01')
        s.hd={}
        for q in 'lr':
            h=s.k[IX['hand_'+q]];F=nz(s.k[IX['middle_01_'+q]]-h);T=s.k[IX['index_01_'+q]]-s.k[IX['pinky_01_'+q]];T=nz(T-F*np.dot(T,F));Q=np.cross(F,T);c=s.k[IX['middle_03_'+q]]-s.k[IX['middle_01_'+q]]
            if np.dot(Q,c)<0:Q=-Q
            s.hd[q]=(F,T,Q,h+F*np.linalg.norm(s.k[IX['middle_01_'+q]]-h)*.95+Q*.035)
    def kleid(s,mv,f,m,glatt,d,saum=None,falten=0,dick=.010,sohle=False):
        ff=f[mv[f].all(1)];ids,inv=np.unique(ff,return_inverse=True);ff=inv.reshape(-1,4);v=s.v[ids].copy();n=s.n[ids].copy();E=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,3]],ff[:,[3,0]]]);E=np.concatenate([E,E[:,::-1]]);E=E[E[:,0]!=E[:,1]]
        def g(x,k):
            c=np.bincount(E[:,0],minlength=len(x))[:,None]
            for _ in range(k):
                y=np.zeros_like(x);np.add.at(y,E[:,0],x[E[:,1]]);x=x*.4+.6*y/np.maximum(c,1)
            return x
        W=s.w[ids];a=v.copy();v=g(v,glatt);n=g(n,glatt+2);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        # Raender nicht einlaufen lassen
        ra=np.bincount(E[:,0],minlength=len(v));v=np.where((ra<8)[:,None],a*.6+v*.4,v)
        h=np.full(len(v),d,float)
        if saum:h+=saum[1]*np.clip(1-(v[:,2]-saum[0])/.22,0,1)
        if falten:
            q=np.array([noise.noise(Vector((p[0]*9,p[1]*9,p[2]*22+3.1)))+.5*noise.noise(Vector((p[0]*21,p[1]*21,p[2]*40))) for p in v]);h+=falten*q
        v=v+n*h[:,None]
        if sohle:v[:,2]=np.maximum(v[:,2],.0)
        me=bpy.data.meshes.new('kl');me.from_pydata(v.tolist(),[],[list(dict.fromkeys(q)) for q in ff.tolist()]);o=add(me,'kl',m)
        if dick:t=o.modifiers.new('d','SOLIDIFY');t.thickness=dick;t.offset=-1
        u=o.modifiers.new('u','SUBSURF');u.levels=u.render_levels=1
        o.matrix_world=s.W;s.teile.append((o,v,W))
    def rund(s,prof,ort,m,tief=1.,R=np.eye(3),kn='head',seg=28):
        V=[];F=[]
        for r,z in prof:
            for k in range(seg):a=k/seg*2*math.pi;V.append(R@A(math.cos(a)*r,math.sin(a)*r*tief,z)+A(*ort))
        for j in range(len(prof)-1):
            for k in range(seg):F.append((j*seg+k,j*seg+(k+1)%seg,(j+1)*seg+(k+1)%seg,(j+1)*seg+k))
        me=bpy.data.meshes.new('ru');me.from_pydata([tuple(v) for v in V],[],F);o=add(me,'ru',m);s.starr.append((o,kn));return o
    def stelle(s,p):
        """Reicht ein Arm nicht, gehen Becken und Ruecken ein Stueck mit"""
        p=dict(p)
        for _ in range(7):
            s.fehlt=0;s.zug=np.zeros(3);s._stelle(p)
            if s.fehlt<.004:break
            p['becken']=tuple(A(*p['becken'])+s.zug*A(.45,.35,.6));r=p.get('ruecken',(0,0,0));p['ruecken']=(r[0]+max(0,-s.zug[1])*.9,r[1],r[2])
        s.setze()
    def _stelle(s,p):
        """p: becken (x,y,z), beug, dreh, neig | ruecken (beug,dreh,neig) | kopf (beug,dreh) | fuss_l/_r (x,y,hoch,drehung) | hand_l/_r (Griffpunkt, Achse) | ell_l/_r Richtung des Ellbogens"""
        R=[None]*len(NA);P=[None]*len(NA);k=s.k
        def kind(n):
            i=IX[n];e=IX[ELT[i]];return P[e]+R[e]@(k[i]-k[e])
        i=IX['pelvis'];P[i]=k[i]+A(*p['becken']);R[i]=rz(p.get('dreh',0))@ry(p.get('neig',0))@rx(p.get('beug',0));ru=p.get('ruecken',(0,0,0))
        for n in('spine_01','spine_02','spine_03'):
            j=IX[n];P[j]=kind(n);R[j]=R[IX[ELT[j]]]@rz(ru[1]/3)@ry(ru[2]/3)@rx(ru[0]/3)
        kb=p.get('kopf',(0,0))
        for n in('neck_01','head'):j=IX[n];P[j]=kind(n);R[j]=R[IX[ELT[j]]]@rz(kb[1]/2)@rx(kb[0]/2)
        def zwei(a,b,Z,pol):
            """zwei Knochen a,b zum Ziel Z, Knick in Richtung pol"""
            ia,ib=IX[a],IX[b];ic=IX[{'calf':'foot','lowerarm':'hand'}[b[:-2]]+b[-2:]];S=P[ia];l1=np.linalg.norm(k[ib]-k[ia]);l2=np.linalg.norm(k[ic]-k[ib]);d=Z-S;L=np.linalg.norm(d)
            if L>(l1+l2)*.995:
                if 'arm' in a:s.fehlt=max(s.fehlt,L-l1-l2);s.zug=s.zug+d*(L-l1-l2)/L;s.wo=a
                d=d*(l1+l2)*.995/L;L=(l1+l2)*.995
            u=nz(d);c=(l1*l1+L*L-l2*l2)/(2*L);h=math.sqrt(max(0,l1*l1-c*c));q=nz(pol-u*np.dot(pol,u));K=S+u*c+q*h;Z=S+d
            nr=np.cross(k[ib]-k[ia],k[ic]-k[ib]);nn=np.cross(K-S,Z-K)
            if np.linalg.norm(nn)<1e-5:nn=np.cross(u,q)*-1
            R[ia]=basis(K-S,nn)@basis(k[ib]-k[ia],nr).T;P[ib]=K;R[ib]=basis(Z-K,nn)@basis(k[ic]-k[ib],nr).T;P[ic]=Z
        for q,vz in(('l',1),('r',-1)):
            j=IX['thigh_'+q];P[j]=kind('thigh_'+q);x,y,h,yaw=p['fuss_'+q];i=IX['foot_'+q];zwei('thigh_'+q,'calf_'+q,A(x,y,k[i,2]+h),rz(yaw)@A(0,-1,.05));R[i]=rz(yaw-vz*.20)@rx(p.get('ferse_'+q,0));j=IX['ball_'+q];P[j]=kind('ball_'+q);R[j]=R[i]
            j=IX['clavicle_'+q];P[j]=kind('clavicle_'+q);G,ax=p['hand_'+q];G=A(*G);ax=nz(A(*ax));R[j]=R[IX['spine_03']]
            S=P[j]+R[j]@(k[IX['upperarm_'+q]]-k[j]);heb=np.clip((G[2]-S[2])*.55,-.12,.5);R[j]=R[j]@ry(-vz*heb);j=IX['upperarm_'+q];P[j]=kind('upperarm_'+q)
            F,T,Q,M=s.hd[q];pol=A(*p.get('ell_'+q,(vz*.8,.3,-.8)));zu=G-(P[j]+pol*.18);zu=nz(zu-ax*np.dot(zu,ax));B0=np.stack([F,T,np.cross(F,T)],1);B1=np.stack([zu,ax,np.cross(zu,ax)],1);Rh=B1@B0.T;Z=G-Rh@(M-k[IX['hand_'+q]]);zwei('upperarm_'+q,'lowerarm_'+q,Z,pol);i=IX['hand_'+q];R[i]=Rh;s.gr=getattr(s,'gr',{});s.gr[q]=P[i]+Rh@(M-k[i])
            griff=p.get('griff_'+q,1);ach=np.cross(F,Q)
            for fi in('index','middle','ring','pinky'):
                for t,w in((1,58),(2,78),(3,50)):j=IX[f'{fi}_0{t}_{q}'];P[j]=kind(NA[j]);R[j]=R[IX[ELT[j]]]@um_achse(ach,g2(w)*griff)
            for t,w in((1,18),(2,30),(3,30)):j=IX[f'thumb_0{t}_{q}'];P[j]=kind(NA[j]);R[j]=R[IX[ELT[j]]]@um_achse(ach,g2(w)*griff)
        R=np.array(R);P=np.array(P);tr=P-np.einsum('bij,bj->bi',R,k);s.R,s.P,s.tr=R,P,tr
    def setze(s):
        R,tr=s.R,s.tr
        for o,v,W in s.teile:
            x=np.einsum('vb,bij,vj->vi',W,R,v)+W@tr;o.data.vertices.foreach_set('co',x.astype(np.float32).ravel());o.data.update()
        for o,n in s.starr:
            i=IX[n];M=np.eye(4);M[:3,:3]=R[i];M[:3,3]=tr[i];o.matrix_world=s.W@Matrix(M)
    def zeigen(s,an):
        for o in [t[0] for t in s.teile]+[t[0] for t in s.starr]:o.hide_render=not an
def lage(o,W,ort,x,y):
    """Gegenstand mit eigener x-Achse x und ungefaehrer y-Achse y an ort (in Metern der Figur)"""
    x=nz(x);y=nz(y-x*np.dot(x,y));M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=np.cross(x,y);M[:3,3]=ort;o.matrix_world=W@Matrix(M)
def profil(pts,dicke,m,schneide=None):
    """flaches Teil in der xz-Ebene, y ist die Dicke; schneide: x-Wert, ab dem es duenn zulaeuft"""
    bm=bmesh.new();f=[];g=[]
    for x,z,d in pts:f.append(bm.verts.new((x,-dicke*d/2,z)));g.append(bm.verts.new((x,dicke*d/2,z)))
    bm.faces.new(f);bm.faces.new(g[::-1])
    for i in range(len(pts)):k=(i+1)%len(pts);bm.faces.new((f[i],g[i],g[k],f[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return add(bm2(bm),'pr',m,smooth=False)
def gemisch(teile):
    """mehrere Objekte als Gruppe an einem leeren Objekt"""
    E=bpy.data.objects.new('gr',None);C.objects.link(E)
    for t in teile:t.parent=E
    return E
def axt():
    # x laeuft den Stiel entlang (0 = Ende), die Schneide zeigt nach -z
    st=cyl(.0155,.74,(.37,0,0),STIEL,rot=(0,math.pi/2,0),seg=10,wob=.010);kn=ball(.023,(.012,0,0),STIEL,sc=(1.1,.8,1.1));k=profil([(.665,.040,1),(.735,.040,1),(.735,-.03,.9),(.775,-.135,.06),(.635,-.135,.06),(.665,-.03,.9)],.034,EISEN);return gemisch([st,kn,k])
def hammer():
    return gemisch([cyl(.0145,.36,(.18,0,0),STIEL,rot=(0,math.pi/2,0),seg=10),box((.062,.062,.150),(.345,0,0),CUT,bev=.008),box((.066,.066,.018),(.345,0,.062),EISEN,bev=.004),box((.066,.066,.018),(.345,0,-.062),EISEN,bev=.004)])
def scheit(teil=0,r=.085,L=.32):
    """Holzklotz (0) oder halber Klotz (1 = rechts, -1 = links), steht auf z=0"""
    bm=bmesh.new();n=18;a=[i/n*2*math.pi for i in range(n)] if not teil else [(-math.pi/2+i/(n//2)*math.pi)+(0 if teil>0 else math.pi) for i in range(n//2+1)]
    R_=[r*(1+.05*math.sin(3*w+1)+.03*math.sin(7*w)) for w in a];u=[bm.verts.new((math.cos(w)*q,math.sin(w)*q,0)) for w,q in zip(a,R_)];o=[bm.verts.new((math.cos(w)*q*.97,math.sin(w)*q*.97,L)) for w,q in zip(a,R_)];bm.faces.new(u[::-1]);bm.faces.new(o)
    for i in range(len(a)):
        k=(i+1)%len(a);f=bm.faces.new((u[i],u[k],o[k],o[i]));f.material_index=0 if not teil or i<len(a)-1 else 1
    for f in bm.faces:
        if abs(f.normal.z)>.9 or len(f.verts)>4:f.material_index=1
    bm.normal_update()
    for f in bm.faces:
        if abs(f.normal.z)>.9:f.material_index=1
    me=bm2(bm);ob=add(me,'sch',RINDE2,smooth=False);me.materials.append(CUT);return ob
def misch(a,b,t):
    if isinstance(a,dict):return {k:misch(a[k],b.get(k,a[k]),t) for k in a}
    if isinstance(a,(tuple,list)):return tuple(misch(x,y,t) for x,y in zip(a,b))
    return a+(b-a)*t
KURVE={'w':lambda t:t*t*(3-2*t),'e':lambda t:t**1.9,'a':lambda t:1-(1-t)**2.2,'l':lambda t:t}
