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
# ---- Gemalte Stoffe: Farbe und Relief liegen als Bild auf der Ruhehaltung, vorn und hinten getrennt
BX,BZ,BP=.66,1.84,.002
class Stoff:
    """Leinwand in Metern der Figur: s.X nach links, s.Z nach oben, s.v = 1 auf der Vorderseite"""
    def __init__(s,farbe,farbe2=None,rau=.95,fein=.0):
        w,h=int(2*BX/BP),int(BZ/BP);x=(np.arange(w)+.5)*BP-BX;z=(np.arange(h)+.5)*BP;s.X,s.Z=[np.concatenate([q,q],1).astype(np.float32) for q in np.meshgrid(x,z)];s.v=np.zeros_like(s.X);s.v[:,:w]=1
        s.f=np.ones((*s.X.shape,3),np.float32)*A(*farbe).astype(np.float32);s.h=np.zeros_like(s.X);s.rau=rau;s.farbe2=farbe2 or farbe;s.fein=fein
    def misch(s,m,farbe=None,h=None):
        if farbe is not None:s.f+=(np.array(farbe,np.float32)-s.f)*m[...,None]
        if h is not None:s.h+=h*m
        return s
    def recht(s,x0,x1,z0,z1,seite=1,w=.003):
        k=lambda t:np.clip(t/w+.5,0,1);return k(s.X-x0)*k(x1-s.X)*k(s.Z-z0)*k(z1-s.Z)*(1 if seite is None else (s.v if seite else 1-s.v))
    def rund(s,x,z,r,seite=1,w=.002):return np.clip((r-np.hypot(s.X-x,s.Z-z))/w+.5,0,1)*(s.v if seite else 1-s.v)
    def karo(s,dunkel,hell,g=.062):
        """Holzfaellerkaro: zwei Streifenrichtungen, ueberlagert, dazu ein feiner heller Faden"""
        p=lambda t,o,b:(np.abs(((t/g+o)%1)-.5)<b/2).astype(np.float32);q=np.array(dunkel,np.float32)
        for t in(s.X+s.Z*.04,s.Z):s.misch(p(t,0,.46)*.62,q);s.misch(p(t,.5,.05)*.45,hell)
        return s
    def naht(s,x0,x1,z0,z1,seite=1,tief=-.0016,farbe=None,ton=.55):
        m=s.recht(x0,x1,z0,z1,seite,.002);s.h+=m*tief
        s.f*=1-(1-ton)*m[...,None]
        return s
    def tasche(s,x,z,b,h,farbe=None,klappe=True,knopf=None,seite=1):
        for u in(-1,1):
            m=s.recht(u*x-b/2,u*x+b/2,z-h,z,seite);r=s.recht(u*x-b/2-.004,u*x+b/2+.004,z-h-.004,z+.004,seite)-m;s.misch(m,farbe,.004);s.f*=1-.45*np.clip(r,0,1)[...,None]
            if klappe:
                k=s.recht(u*x-b/2-.003,u*x+b/2+.003,z-h*.32,z+.006,seite);s.h+=k*.004;s.naht(u*x-b/2-.003,u*x+b/2+.003,z-h*.32-.005,z-h*.32,seite)
                if knopf:s.misch(s.rund(u*x,z-h*.22,.009,seite),knopf,.004)
        return s
    def fleck(s,x,z,r,farbe,staerke,saat=0):
        n=sum(np.sin(s.X*q*a+saat*i)*np.sin(s.Z*q*b+i*2.1+saat) for i,(q,a,b) in enumerate(((31,1,1.2),(57,1.3,.8),(93,.9,1.1))))/3;s.misch(np.clip(1.2-np.hypot(s.X-x,s.Z-z)/r+n*.5,0,1)*staerke*s.v,farbe);return s
    def stoff(s,name='st'):
        h,w=s.h.shape;R=np.random.default_rng(1);k=1+(R.random((h,w,1),np.float32)-.5)*.10
        def bild(n,q,farbe):
            i=bpy.data.images.new(n,w,h,float_buffer=False);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(np.concatenate([q,np.ones((h,w,1),np.float32)],2).ravel());i.update();return i
        m=mat(name,(.5,.5,.5),s.rau,.0);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];uv=n.new('ShaderNodeUVMap');uv.uv_map='bild'
        t=n.new('ShaderNodeTexImage');t.image=bild(name+'f',np.clip(s.f*k,0,1),1);t.extension='EXTEND';l.new(uv.outputs[0],t.inputs[0])
        at=n.new('ShaderNodeAttribute');at.attribute_name='ruhe';no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=7;no.inputs['Detail'].default_value=5;l.new(at.outputs['Vector'],no.inputs[0]);r=n.new('ShaderNodeMapRange');l.new(no.outputs[0],r.inputs[0]);r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.72;r.inputs[4].default_value=1.22
        mu=n.new('ShaderNodeVectorMath');mu.operation='SCALE';l.new(t.outputs[0],mu.inputs[0]);l.new(r.outputs[0],mu.inputs['Scale']);l.new(mu.outputs[0],b.inputs['Base Color'])
        u=n.new('ShaderNodeTexImage');u.image=bild(name+'h',np.repeat(s.h[...,None]*100+.5,3,2),0);u.extension='EXTEND';l.new(uv.outputs[0],u.inputs[0])
        b1=n.new('ShaderNodeBump');b1.inputs['Strength'].default_value=1;b1.inputs['Distance'].default_value=.010*GR;l.new(u.outputs[0],b1.inputs['Height'])
        f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=34;f.inputs['Detail'].default_value=4;l.new(at.outputs['Vector'],f.inputs[0]);b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.55;b2.inputs['Distance'].default_value=.006;l.new(f.outputs[0],b2.inputs['Height']);l.new(b1.outputs[0],b2.inputs['Normal']);l.new(b2.outputs[0],b.inputs['Normal'])
        b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Roughness'].default_value=.6;return m
def fertig(m):return m.stoff() if isinstance(m,Stoff) else m
class Mensch:
    """art: jung, alt, stark, frau (mensch/bauen.py). stoff: Materialien oder Stoff-Leinwaende. form: Schnitt der Kleidung, siehe TRACHT in szene.py"""
    def __init__(s,art,stoff,hut='muetze',bart=False,ort=(0,0,0),dreh=0,name='m',form=None):
        q_=dict(jacke_dick=.030,jacke_lang=.13,weit=.030,hose_dick=.031,aermel=1.,rock=0,kragen=True,schuh=.24,handschuh=True);q_.update(form or {});s.form=q_;stoff={k:fertig(v) for k,v in stoff.items()}
        s.v=MD['v_'+art].astype(float);s.k=MD['k_'+art].astype(float);s.e=MD['e_'+art].astype(float);b=s.v[:,2].min();s.v[:,2]-=b;s.k[:,2]-=b;s.e[:,2]-=b;s.w=MD['w'].astype(float);s.teile=[];s.starr=[]
        s.W=Matrix.Translation(ort)@Matrix.Rotation(dreh,4,'Z')@Matrix.Scale(GR,4);s.Wn=np.array(s.W);f=MD['f'];dom=s.w.argmax(1);dn=np.array(NA)[dom];v=s.v;z=v[:,2]
        n=np.zeros_like(v);fn=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]])
        for i in range(4):np.add.at(n,f[:,i],fn)
        s.n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        st=lambda *p:np.array([any(q.startswith(r) for r in p) for q in dn])
        hand=st('hand','thumb','index','middle','ring','pinky');arm=st('upperarm','lowerarm','clavicle');fuss=st('foot','ball');bein=st('calf','thigh');kopf=st('head');hals=st('neck');rumpf=st('spine','pelvis')
        hu=s.k[IX['thigh_l'],2];an=s.k[IX['foot_l'],2];nk=s.k[IX['neck_01'],2]
        # Wie weit ein Punkt den Arm hinunter liegt: 0 Schulter, 1 Ellbogen, 2 Handgelenk
        at=np.zeros(len(v))
        for q in 'lr':
            S_,L_,H_=[s.k[IX[t+q]] for t in('upperarm_','lowerarm_','hand_')];m=(v[:,0]>0)==(q=='l');g=lambda a,b_:np.clip(((v-a)@(b_-a))/((b_-a)@(b_-a)),0,1);at=np.where(m,g(S_,L_)+g(L_,H_),at)
        s.at=at;ae=q_['aermel']*2.02;am=arm&(at<ae)
        s.kleid((rumpf&(z>hu+.055))|am|(hals&(z<nk+.035)),f,stoff['jacke'],14,q_['jacke_dick'],falten=.013,sack=.7)
        if not q_['rock']:s.rockteil(stoff['jacke'] if 'weste' not in stoff else stoff['weste'],q_['jacke_lang'],hu,dict(q_,jacke_dick=q_['jacke_dick']+(.014 if 'weste' in stoff else 0)),.42)
        if 'weste' in stoff:s.kleid((rumpf&(z<nk-.02)&(z>hu+.05))|(st('clavicle')&(abs(v[:,0])<abs(s.k[IX['upperarm_l'],0])-.02)),f,stoff['weste'],16,q_['jacke_dick']+.022,falten=.006,dick=.014)
        if q_['aermel']>=1:s.kleid(arm&(at>1.74),f,stoff.get('buendchen',stoff['jacke']),6,q_['jacke_dick']+.006,falten=.004,dick=.014)
        else:
            s.kleid(arm&(at>ae-.16)&(at<ae+.02),f,stoff.get('buendchen',stoff['jacke']),8,q_['jacke_dick']+.010,falten=.005,dick=.016);s.kleid(arm&(at>ae-.2),f,stoff['haut'],0,0,dick=0)
        s.kleid((bein|rumpf)&(z<hu+.10)&(z>an+q_['schuh']-.11),f,stoff['hose'],10,q_['hose_dick'],falten=.017)
        for q in 'lr':s.stiefel(q,stoff,q_['schuh'])
        if q_['handschuh']:s.kleid(hand|(arm&(at>1.86)),f,stoff['handschuh'],2,.008);s.kleid(arm&(at>1.72)&(at<1.93),f,stoff['handschuh'],4,.024,dick=.006) if q_['aermel']<1 else None
        else:s.kleid(hand|(arm&(at>1.7)),f,stoff['haut'],0,0,dick=0)
        s.kleid(kopf|hals,f,stoff['haut'],0,0,dick=0)
        ko=s.k[IX['head']];ob=v[kopf];o=ob[:,2].max();my=(ob[ob[:,2]>o-.10][:,1].min()+ob[ob[:,2]>o-.10][:,1].max())/2;r=np.ptp(ob[ob[:,2]>o-.10][:,0])/2;s.kopfmass=(o,my,r)
        s.mund=A(0,v[kopf][:,1].min()+.005,ko[2]+.0)
        # Augen und Brauen
        for x,y,h_,ra in MD['a_'+art].astype(float):
            h_-=b;s.fest(ball(ra*1.0,(x,y+.001,h_),AUGW,sub=3),'head');s.fest(ball(ra*.62,(x,y-ra*.56,h_),AUGI,sc=(1,.72,1),sub=3),'head')
            i=np.where(kopf&(abs(v[:,0]-x*1.12)<.027)&(abs(z-h_-.0245)<.0075+.12*abs(v[:,0]-x))&(v[:,1]<my))[0]
            for p in v[i][::1]:s.fest(ball(.0048,tuple(p+A(0,-.001,0)),stoff['haar'],sc=(1.5,.7,.62),sub=1),'head')
        s.kleid(kopf&(z>o-.17)&(v[:,1]>my-.01),f,stoff['haar'],2,.010,dick=0,falten=.004)
        if bart:
            ge=kopf&(z<o-.158)&(v[:,1]<my+.005)&(z>ko[2]-.115);nase=(abs(v[:,0])<.020)&(z>o-.178);mund=(abs(v[:,0])<.022)&(abs(z-s.mundz(v,kopf,my))<.006);s.kleid(ge&~nase&~mund,f,stoff['bart'],2,.019,dick=0,falten=.012)
        if hut=='muetze':
            s.rund([(r*1.13,-.098),(r*1.25,-.092),(r*1.27,-.070),(r*1.25,-.044),(r*1.16,-.040),(r*1.15,-.01),(r*1.06,.034),(r*.80,.072),(r*.42,.094),(0,.100)],(0,my+.004,o-.012),stoff['hut'],1.16,rx(-.12),seg=96,rippe=.0032)
            s.fest(ball(.036,(0,my+.016,o+.098),stoff.get('bommel',stoff['hut']),sub=3),'head')
        elif hut=='filz':
            s.rund([(r*1.10,-.070),(r*1.75,-.084),(r*1.98,-.070),(r*1.93,-.062),(r*1.18,-.052),(r*1.15,.01),(r*1.05,.056),(r*.86,.074),(r*.5,.058),(0,.050)],(0,my+.006,o-.012),stoff['hut'],1.17,rx(-.06),seg=56,welle=.012)
            s.rund([(r*1.19,-.054),(r*1.215,-.050),(r*1.20,-.022),(r*1.17,-.020)],(0,my+.006,o-.012),stoff['band'],1.17,rx(-.06),seg=56)
        elif hut=='stroh':
            s.rund([(r*1.08,-.055),(r*1.9,-.078),(r*2.35,-.074),(r*2.33,-.064),(r*1.9,-.066),(r*1.16,-.044),(r*1.13,.02),(r*1.0,.060),(r*.7,.074),(0,.076)],(0,my+.006,o-.012),stoff['hut'],1.12,rx(-.05),seg=72,welle=.016)
            s.rund([(r*1.17,-.046),(r*1.20,-.042),(r*1.18,-.012),(r*1.15,-.010)],(0,my+.006,o-.012),stoff['band'],1.14,rx(-.05),seg=56)
        elif hut=='kappe':
            s.rund([(r*1.12,-.070),(r*1.22,-.066),(r*1.21,-.036),(r*1.32,-.020),(r*1.30,.012),(r*1.05,.044),(r*.6,.058),(0,.060)],(0,my+.004,o-.012),stoff['hut'],1.17,rx(-.10),seg=48,welle=.004)
            s.fest(schirm(r,my,o,stoff['hut']),'head')
        elif hut=='tuch':     # Kopftuch: liegt auf der Haarform, im Nacken geknotet
            s.kleid((kopf|hals)&(z>nk+.02)&~((v[:,1]<my-.028)&(z<o-.052+.0*z)&(abs(v[:,0])<r*.99)),f,stoff['hut'],7,.024,falten=.006);s.tuch(stoff['hut'],o,my)
        if 'zopf' in stoff:
            for q in(-1,1):
                for k in range(9):s.fest(ball(.021-.0009*k,(q*(.066+.006*k),my+.045-.020*k+.0016*k*k,o-.185-.026*k),stoff['zopf'],sc=(1,.9,.95),sub=2),'spine_03' if k>2 else 'head')
        N0=s.k[IX['neck_01']]
        if q_['kragen']:s.rund([(.074,-.050),(.110,-.052),(.124,-.034),(.114,-.006),(.094,.012),(.078,.008)],(0,N0[1]+.010,N0[2]+.040),stoff.get('kragen',stoff['jacke']),1.12,rx(.24),'spine_03',seg=40,welle=.006)
        if 'schal' in stoff:
            s.rund([(.070,-.034),(.098,-.036),(.110,-.014),(.104,.004),(.109,.018),(.094,.040),(.066,.042)],(0,N0[1]+.004,N0[2]+.058),stoff['schal'],1.12,rx(.20),'neck_01',seg=40,welle=.005)
            E_=[box((.052,.018,.20-.03*q),(-.030+.046*q,N0[1]-.128-.012*q,N0[2]-.090+.012*q),stoff['schal'],rot=(-.10,.10-.24*q,0),bev=.006) for q in(0,1)]
            for e_ in E_:s.fest(e_,'spine_03')
        if 'guertel' in stoff:
            s.kleid((rumpf|bein)&(abs(z-hu-.075)<.030),f,stoff['guertel'],12,q_['jacke_dick']+.018,dick=.008);y=v[rumpf&(abs(z-hu-.07)<.03)][:,1].min()-q_['jacke_dick']-.026
            s.fest(box((.050,.012,.044),(0,y,hu+.072),EISEN,bev=.004),'pelvis')
            for q,(w_,h_) in((1,(.085,.13)),(-1,(.07,.10))):
                s.fest(box((.045,w_,h_),(q*(.185+q_['jacke_dick']),-.01,hu+.015),stoff['guertel'],bev=.012),'pelvis');s.fest(box((.050,w_+.006,.040),(q*(.187+q_['jacke_dick']),-.01,hu+.066),stoff['guertel'],bev=.010),'pelvis')
        if q_['rock']:s.rockteil(stoff['rock'],q_['rock'],hu,q_)
        if 'schuerze' in stoff:s.schuerze(stoff['schuerze'],hu,q_)
        s.hd={}
        for q in 'lr':
            h=s.k[IX['hand_'+q]];F=nz(s.k[IX['middle_01_'+q]]-h);T=s.k[IX['index_01_'+q]]-s.k[IX['pinky_01_'+q]];T=nz(T-F*np.dot(T,F));Q=np.cross(F,T);c=s.k[IX['middle_03_'+q]]-s.k[IX['middle_01_'+q]]
            if np.dot(Q,c)<0:Q=-Q
            s.hd[q]=(F,T,Q,h+F*np.linalg.norm(s.k[IX['middle_01_'+q]]-h)*.95+Q*.035)
    def mundz(s,v,kopf,my):
        """Mundhoehe: Einschnitt im Profil unter der Nase"""
        m=np.where(kopf&(abs(v[:,0])<.004)&(v[:,1]<my))[0];q=v[m];n=q[q[:,1].argmin(),2];u=q[(q[:,2]<n-.030)&(q[:,2]>n-.062)];return u[u[:,1].argmax(),2] if len(u) else n-.045
    def fest(s,o,kn):
        """Fertiges Teil in Ruhehaltung starr an einen Knochen haengen"""
        o.data.transform(o.matrix_basis);o.matrix_basis=Matrix.Identity(4);s.starr.append((o,kn));return o
    def kleid(s,mv,f,m,glatt,d,saum=None,falten=0,dick=.010,sack=0):
        ff=f[mv[f].all(1)]
        if not len(ff):return
        ids,inv=np.unique(ff,return_inverse=True);ff=inv.reshape(-1,4);v=s.v[ids].copy();n=s.n[ids].copy();E=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,3]],ff[:,[3,0]]]);E=np.concatenate([E,E[:,::-1]]);E=E[E[:,0]!=E[:,1]]
        def g(x,k):
            c=np.bincount(E[:,0],minlength=len(x))[:,None]
            for _ in range(k):
                y=np.zeros_like(x);np.add.at(y,E[:,0],x[E[:,1]]);x=x*.4+.6*y/np.maximum(c,1)
            return x
        W=s.w[ids];a=v.copy();v=g(v,glatt);n=g(n,glatt+2);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        ra=np.bincount(E[:,0],minlength=len(v));v=np.where((ra<8)[:,None],a*.6+v*.4,v);h=np.full(len(v),d,float)
        if sack:   # Jacke haengt gerade: Bauch und Ruecken unter der Brust auffuellen
            ru=1-np.clip((s.at[ids]-.02)/.15,0,1);zz=v[:,2];h+=ru*sack*.034*np.exp(-((zz-(s.k[IX['spine_01'],2]+.03))/.13)**2)
        if saum:h+=saum[1]*np.clip(1-(v[:,2]-saum[0])/.22,0,1)
        if falten:
            q=np.array([noise.noise(Vector((p[0]*7,p[1]*7,p[2]*17+3.1)))+.6*noise.noise(Vector((p[0]*17+p[2]*8,p[1]*17,p[2]*31))) for p in v]);h+=falten*q
        v=v+n*h[:,None];me=bpy.data.meshes.new('kl');fl=[list(dict.fromkeys(q)) for q in ff.tolist()];me.from_pydata(v.tolist(),[],fl);o=add(me,'kl',m);s.bild(me,v,a)
        if dick:t=o.modifiers.new('d','SOLIDIFY');t.thickness=dick;t.offset=-1
        u=o.modifiers.new('u','SUBSURF');u.levels=u.render_levels=1;o.matrix_world=s.W;s.teile.append((o,v,W,s.knitter(v,W) if falten else None,n))
    def bild(s,me,v,a=None):
        """Ruhelage als Attribut und das Bild von vorn und hinten als UV"""
        at=me.attributes.new('ruhe','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',v.astype(np.float32).ravel());uv=me.uv_layers.new(name='bild');L=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',L)
        N=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',N);N=N.reshape(-1,3);t=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',t);hi=np.repeat(N[:,1]>0,t);q=v[L]
        uv.data.foreach_set('uv',np.stack([(np.clip(q[:,0],-BX+.01,BX-.01)+BX)/(2*BX)/2+hi*.5,q[:,2]/BZ],1).astype(np.float32).ravel())
    def knitter(s,v,W):
        """Falten, die erst beim Beugen entstehen: an Ellbogen, Knie und Huefte"""
        r=[]
        for a,b_,gr in(('upperarm','lowerarm',.085),('thigh','calf',.10),('pelvis','thigh',.10),('spine_01','spine_03',.13)):
            for q in('_l','_r') if a[0]!='s' else('',):
                e=a+q if a not in('pelvis','spine_01') else a;j=s.k[IX[b_+q]];kd=s.k[IX[{'lowerarm':'hand','calf':'foot','thigh':'calf','spine_03':'neck_01'}[b_]+q]];x=nz(kd-j);t=(v-j)@x;w=np.exp(-(t/gr)**2);nah=np.linalg.norm(v-j-t[:,None]*x,axis=1)<.17 if b_!='spine_03' else np.ones(len(v),bool)
                w=w*nah*np.clip(W[:,IX[e]]+W[:,IX[b_+q]]+(W[:,IX['spine_02']] if b_=='spine_03' else 0),0,1)
                if w.max()<.1:continue
                ph=(v-j)@nz(np.cross(x,A(.3,.2,.9)))*22;r.append((IX[e],IX[b_+q],w,np.sin(t/.0125*(.42 if b_!='lowerarm' else .5)+ph)))
        return r
    def stiefel(s,q,stoff,hoch):
        """Stiefel aus waagerechten Schnitten: Sohle, Absatz, Kappe, Schaft mit Umschlag"""
        v=s.v[(s.v[:,0]>0)==(q=='l')];an=s.k[IX['foot_'+q],2];T=np.linspace(0,2*math.pi,33)[:-1];D=np.stack([np.cos(T),np.sin(T)],1);bk=s.k[IX['ball_'+q]];ft=s.k[IX['foot_'+q]];ks=s.k[IX['calf_'+q]]
        def ring(z,auf):
            p=v[abs(v[:,2]-z)<max(.016,np.sort(abs(v[:,2]-z))[24])][:,:2]
            if z<an:p=v[(v[:,2]>z-.012)&(v[:,2]<z+.10-max(0,z)*.4)&(v[:,2]<an+.05)][:,:2]
            c=(p.min(0)+p.max(0))/2;h=((p-c)@D.T).max(0)+auf
            # Stuetzfunktion -> Punkte der Huelle
            dh=(np.roll(h,-1)-np.roll(h,1))/(2*(T[1]-T[0]));return c+D*h[:,None]+np.stack([-D[:,1],D[:,0]],1)*dh[:,None]
        def koerper(st,m,sub=1):
            V=[];
            for z,auf in st:V.append(np.concatenate([ring(max(.004,z),auf),np.full((32,1),z)],1))
            F=[(j*32+i,j*32+(i+1)%32,(j+1)*32+(i+1)%32,(j+1)*32+i) for j in range(len(st)-1) for i in range(32)];V=np.concatenate(V);V=np.concatenate([V,V[:32].mean(0)[None]]);F+=[(len(V)-1,(i+1)%32,i) for i in range(32)]
            me=bpy.data.meshes.new('sb');me.from_pydata(V.tolist(),[],F);o=add(me,'sb',m);s.bild(me,V);W=np.zeros((len(V),len(NA)));t=np.clip((V[:,2]-an+.015)/.05,0,1);b_=np.clip((bk[1]+.012-V[:,1])/.03+.5,0,1)*(V[:,2]<an+.02);W[:,IX['calf_'+q]]=t;W[:,IX['foot_'+q]]=(1-t)*(1-b_);W[:,IX['ball_'+q]]=(1-t)*b_
            u=o.modifiers.new('u','SUBSURF');u.levels=u.render_levels=sub;o.matrix_world=s.W;s.teile.append((o,V,W,None,V*0))
        top=an+hoch
        koerper([(-.004,.012),(.0,.017),(.020,.018),(.0215,.011)],stoff['sohle'])
        st=[(.018,.010),(.030,.013),(.045,.011),(.060,.009),(.078,.010),(an+.015,.014),(an+.05,.017)]+[(z,.020+.010*(z-an-.05)/max(.05,hoch)) for z in np.arange(an+.085,top,.035)];koerper(st,stoff['stiefel'])
        if hoch>.15:koerper([(top-.045,.030),(top-.040,.040),(top-.012,.043),(top+.004,.036),(top+.002,.018)],stoff.get('umschlag',stoff['stiefel']))
        # Schnuersenkel vorn am Schaft
        if hoch<.2:
            for i in range(5):
                z=an-.004+.026*i;p=v[abs(v[:,2]-z)<.014];y=p[:,1].min()-(.018+.002*i);s.fest(cyl(.0032,.050,(ft[0],y,z),stoff['sohle'],rot=(0,math.pi/2,.12*(-1)**i),seg=6),'calf_'+q if i>1 else 'foot_'+q)
    def rockteil(s,m,lang,hu,q_,weit=1.):
        """Rock oder Mantelschoss: haengt am Becken und schwingt mit beiden Oberschenkeln"""
        T=np.linspace(0,2*math.pi,49)[:-1];V=[];W=[];kn=s.k[IX['calf_l'],2];p=s.v[abs(s.v[:,2]-hu-.06)<.03];p=p[abs(p[:,0])<.25];c=(p.min(0)+p.max(0))/2;a,b_=np.ptp(p[:,0])/2+q_['jacke_dick'],np.ptp(p[:,1])/2+q_['jacke_dick'];zs=np.linspace(hu+.10,hu-lang,13)
        for j,z in enumerate(zs):
            t=j/(len(zs)-1);auf=.006+.085*weit*t**.8;w=weit**.5*(.016*t*np.sin(T*11+1)+.010*t*np.sin(T*7+.4));V.append(np.stack([c[0]+np.cos(T)*(a+auf+w),c[1]+np.sin(T)*(b_+auf*1.05+w),np.full(48,z)+.010*t*np.sin(T*3)],1));g=np.zeros((48,len(NA)));li=np.clip(.5+np.cos(T)*1.15,0,1);k=np.clip((hu+.05-z)/.22,0,1)*.80;u=np.clip((kn+.08-z)/.2,0,1)*.45
            g[:,IX['pelvis']]=1-k;g[:,IX['thigh_l']]=k*li*(1-u);g[:,IX['thigh_r']]=k*(1-li)*(1-u);g[:,IX['calf_l']]=k*li*u;g[:,IX['calf_r']]=k*(1-li)*u;W.append(g)
        V=np.concatenate(V);W=np.concatenate(W);F=[(j*48+i,(j+1)*48+i,(j+1)*48+(i+1)%48,j*48+(i+1)%48) for j in range(len(zs)-1) for i in range(48)];me=bpy.data.meshes.new('ro');me.from_pydata(V.tolist(),[],F);o=add(me,'ro',m);s.bild(me,V);t=o.modifiers.new('d','SOLIDIFY');t.thickness=.008;u=o.modifiers.new('u','SUBSURF');u.levels=u.render_levels=1;o.matrix_world=s.W;s.teile.append((o,V,W,None,V*0))
    def schuerze(s,m,hu,q_):
        """Lederschuerze vorn, von der Brust bis ueber die Knie"""
        zs=np.linspace(s.k[IX['spine_03'],2]+.10,hu-.36,16);V=[];W=[];n=13
        for z in zs:
            b_=.13 if z>hu+.16 else .19;x=np.linspace(-b_,b_,n);y=[]
            for u in x:
                p=next(p for t in(.03,.05,.08,.14,.25) for p in[s.v[(abs(s.v[:,0]-u)<t)&(abs(s.v[:,2]-max(z,hu-.02))<max(.03,t*.5))]] if len(p));y.append(p[:,1].min())
            y=np.array(y);y=np.convolve(np.pad(y,2,'edge'),np.ones(5)/5,'valid')-q_['jacke_dick']-(.030 if z>hu else .050)-(.018+.10*max(0,hu+.05-z)/.45 if q_['rock'] else 0)+(.9*x*x if q_['rock'] else 0);V.append(np.stack([x,y,np.full(n,z)],1));g=np.zeros((n,len(NA)));k=np.clip((hu+.04-z)/.2,0,1)*.6;o3=np.clip((z-hu-.08)/.2,0,1);li=np.clip(.5+x*3,0,1);g[:,IX['pelvis']]=(1-k)*(1-o3);g[:,IX['spine_03']]=o3*(1-k);g[:,IX['thigh_l']]=k*li;g[:,IX['thigh_r']]=k*(1-li);W.append(g)
        V=np.concatenate(V);V[:,1]=np.minimum(V[:,1],np.repeat([V[max(0,j-1)*n:(j+2)*n,1].mean() for j in range(len(zs))],n)+.03);W=np.concatenate(W);F=[(j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1) for j in range(len(zs)-1) for i in range(n-1)];me=bpy.data.meshes.new('su');me.from_pydata(V.tolist(),[],F);o=add(me,'su',m);s.bild(me,V);t=o.modifiers.new('d','SOLIDIFY');t.thickness=.007;u=o.modifiers.new('u','SUBSURF');u.levels=u.render_levels=1;o.matrix_world=s.W;s.teile.append((o,V,W,None,V*0))
    def tuch(s,m,o,my):
        s.fest(ball(.024,(0,my+.118,o-.215),m,sc=(1.3,.8,.9)),'head')
        for q in(-1,1):s.fest(box((.045,.010,.12),(q*.030,my+.128,o-.275),m,rot=(.15,q*-.28,0),bev=.004),'head')
    def rund(s,prof,ort,m,tief=1.,R=np.eye(3),kn='head',seg=28,rippe=0,welle=0):
        V=[];F=[]
        for r,z in prof:
            for k in range(seg):a=k/seg*2*math.pi;r_=r+(rippe*math.sin(a*24) if r>.03 else 0);V.append(R@A(math.cos(a)*r_,math.sin(a)*r_*tief,z+welle*(r/.1)*math.sin(a*2+.6)*(.5+.5*math.cos(a*3)))+A(*ort))
        for j in range(len(prof)-1):
            for k in range(seg):F.append((j*seg+k,j*seg+(k+1)%seg,(j+1)*seg+(k+1)%seg,(j+1)*seg+k))
        me=bpy.data.meshes.new('ru');me.from_pydata([tuple(v) for v in V],[],F);o=add(me,'ru',m);s.bild(me,np.array(V));s.starr.append((o,kn));return o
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
            j=IX['thigh_'+q];P[j]=kind('thigh_'+q);x,y,h,yaw=p['fuss_'+q];i=IX['foot_'+q];zwei('thigh_'+q,'calf_'+q,A(x,y,k[i,2]+h),rz(yaw)@A(0,-1,.05));R[i]=rz(yaw-vz*.20)@rx(p.get('ferse_'+q,0));j=IX['ball_'+q];P[j]=kind('ball_'+q);R[j]=R[i]@rx(-p.get('zeh_'+q,0))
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
        for o,v,W,kn,n in s.teile:
            if kn:   # Knitterfalten nach dem Beugewinkel
                h=np.zeros(len(v))
                for a,b,w,q in kn:
                    c=(np.trace(R[a].T@R[b])-1)/2;h+=w*(q*.0095+.004)*min(1.25,math.acos(max(-1,min(1,c)))*.95)
                v=v+n*h[:,None]
            x=np.einsum('vb,bij,vj->vi',W,R,v,optimize=True)+W@tr;o.data.vertices.foreach_set('co',x.astype(np.float32).ravel());o.data.update()
        for o,n in s.starr:
            i=IX[n];M=np.eye(4);M[:3,:3]=R[i];M[:3,3]=tr[i];o.matrix_world=s.W@Matrix(M)
    def ort(s,kn,p):
        """Punkt der Ruhehaltung am Knochen kn in Weltkoordinaten"""
        i=IX[kn];return s.W@Vector(s.R[i]@A(*p)+s.tr[i])
    def zeigen(s,an):
        for o in [t[0] for t in s.teile]+[t[0] for t in s.starr]:o.hide_render=not an
def schirm(r,my,o,m):
    V=[];F=[];n=13
    for j,(t,h) in enumerate(((0,0),(.5,-.010),(1,-.026))):
        for k in range(n):a=-math.pi/2+(k/(n-1)-.5)*2.0;q=r*1.16+t*.055*math.cos((k/(n-1)-.5)*2.6);V.append((math.cos(a)*q,my+math.sin(a)*q*1.17,o-.070+h+.006*math.cos((k/(n-1)-.5)*3)))
    for j in range(2):
        for k in range(n-1):F.append((j*n+k,j*n+k+1,(j+1)*n+k+1,(j+1)*n+k))
    me=bpy.data.meshes.new('si');me.from_pydata(V,[],F);ob=add(me,'si',m);t=ob.modifiers.new('d','SOLIDIFY');t.thickness=.007;return ob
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
    return gemisch([cyl((.0155),.36,(.18,0,0),STIEL,rot=(0,math.pi/2,0),seg=10),box((.046,.044,.150),(.352,0,.0),EISEN,bev=.006),cyl(.027,.036,(.352,0,.084),EISEN,seg=14),box((.036,.036,.06),(.358,0,-.092),EISEN,rot=(0,.35,0),bev=.008)])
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
