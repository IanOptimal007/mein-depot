"""Macht aus den MakeHuman-Daten (CC0, im Paket "anny" von PyPI unter anny/data/mpfb2) kleine Dateien fuer arbeiter.py.
Aufruf: python3 mensch/bauen.py <Pfad zu mpfb2>   schreibt mensch/mensch.npz"""
import sys,json,gzip,os,glob,numpy as np
Q=sys.argv[1]+'/';Z=os.path.dirname(os.path.abspath(__file__))
V=[];F=[];G=[];g=''
for l in open(Q+'3dobjs/base.obj'):
    t=l.split()
    if not t:continue
    if t[0]=='v':V.append([float(q) for q in t[1:4]])
    elif t[0]=='g':g=t[1]
    elif t[0]=='f':
        f=[int(q.split('/')[0])-1 for q in t[1:]];F.append(f if len(f)==4 else f+[f[-1]]);G.append(g)
V=np.array(V,np.float32);F=np.array(F,np.int32);G=np.array(G)
def ziel(n):
    d=np.zeros_like(V)
    with gzip.open(glob.glob(f'{Q}targets/**/{n}.target.gz',recursive=True)[0],'rt') as h:
        for l in h:
            t=l.split()
            if len(t)==4 and t[0][0]!='#':d[int(t[0])]=[float(q) for q in t[1:]]
    return d
um=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)*.1            # Meter, z nach oben, schaut nach -y
jung=ziel('universal-male-young-averagemuscle-averageweight')+ziel('caucasian-male-young')
alt=ziel('universal-male-old-averagemuscle-maxweight')*.5+ziel('universal-male-old-averagemuscle-averageweight')*.5+ziel('caucasian-male-old')
stark=ziel('universal-male-young-maxmuscle-averageweight')*.45+ziel('universal-male-young-averagemuscle-averageweight')*.35+ziel('universal-male-young-averagemuscle-maxweight')*.2+ziel('caucasian-male-young')
frau=ziel('universal-female-young-averagemuscle-averageweight')+ziel('caucasian-female-young')
R=json.load(open(Q+'rigs/standard/rig.game_engine.json'));R=R.get('bones',R);W=json.load(open(Q+'rigs/standard/weights.game_engine.json'))['weights'];vg=json.load(open(Q+'mesh_metadata/basemesh_vertex_groups.json'))
N=[b for b in R if b!='Root'];w=np.zeros((len(V),len(N)),np.float32)
for i,b in enumerate(N):
    for v,x in W.get(b,[]):w[int(v),i]=x
w/=np.maximum(w.sum(1,keepdims=True),1e-6)
def idx(n):return np.concatenate([np.arange(a,b+1) for a,b in vg[n]])
def kn(P,e):
    s=R[b][e];st=s.get('strategy')
    if st=='CUBE':return P[idx(s['cube_name'])].mean(0)
    if st=='VERTEX':return P[s['vertex_index']]
    if st=='MEAN':return P[s['vertex_indices']].mean(0)
    return np.array(s['default_position'])
o={}
for n,z in(('jung',jung),('alt',alt),('stark',stark),('frau',frau)):
    P=um(V+z);K=[];E=[]
    for b in N:K.append(kn(P,'head'));E.append(kn(P,'tail'))
    o['v_'+n]=P[:13380];o['k_'+n]=np.array(K,np.float32);o['e_'+n]=np.array(E,np.float32);o['a_'+n]=np.array([[*(P[i].min(0)+P[i].max(0))/2,np.ptp(P[i][:,0])/2] for i in(np.unique(F[G==f'helper-{q}-eye']) for q in 'lr')],np.float32);o['h_'+n]=P[np.unique(F[G=='helper-hair'])];print(n,'Hoehe',np.ptp(P[:13380,2]),P[:13380,2].min())
b=G=='body';hf=F[G=='helper-hair'];o['hf']=np.unique(hf,return_inverse=True)[1].reshape(hf.shape);o.update(f=F[b],w=w[:13380],namen=np.array(N),eltern=np.array([R[q]['parent'] for q in N]))
np.savez_compressed(Z+'/mensch.npz',**{k:(v.astype(np.float16) if k=='w' else v) for k,v in o.items()})
print({b:o['k_jung'][i].round(2).tolist() for i,b in enumerate(N) if '0' not in b or 'spine' in b})
