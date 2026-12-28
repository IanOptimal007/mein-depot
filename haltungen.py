"""Loest die Schluesselhaltungen aus jahr.py (Arme und Stiele frei vom Koerper, Haende am Griff) und schreibt haltungen.json.
v/bin/python haltungen.py [Namen]    danach steht je Bewegung, was im ganzen Ablauf noch beruehrt"""
import json,os,sys;arg=sys.argv[1:];q=open('/home/claude/blend/studio.py').read();sys.argv=['x','hack','0','x'];exec(q[q.index('import'):q.index("if a_[0]=='hack'")])
for f in('laeufer','jahr','koerperpruefung'):exec(open(f'/home/claude/blend/{f}.py').read())
ALLE_=dict(harken=('heumacherin',harken_k,harken,1.55,'spitze',''),laub=('laubharker',lambda:harken_k(.13),lambda:harken('laub'),1.55,'spitze',''),beet=('gaertnerin',hacken_k,hacken_beet,1.35,'spitze',''),maehen=('heumacher',maehen_k,maehen,1.5,'spitze',''),pfahl=('zaunbauer',pfahl_k,pfahl,.86,'alles',''))
PF_='/home/claude/blend/haltungen.json';import time
LAUF_=dict(bretter=('fr','bretter'),korb=('fr','korb'),heukarre=('so','heukarre'),kuerbiskarre=('he','kuerbiskarre'))
for n in arg or [*ALLE_,*LAUF_]:
    if n in LAUF_:
        f=ROLLEN[LAUF_[n][0]][LAUF_[n][1]]((0,0,0),0);ohne_netz(f.M);K=Koerper(f.M);W={}
        for i in range(24):
            for k,v in K.tief(f.haltung(i/24),f.stange(i/24) if hasattr(f,'stange') else None,.02).items():
                if v>W.get(k,(0,))[0]:W[k]=(round(v,3),i)
        print('ABLAUF',n,{k:v for k,v in W.items() if v[0]>.012},flush=True);continue
    rolle,K_,F_,L_,fest,_=ALLE_[n];t=time.time();M=ohne_netz(arbeiter(rolle,(0,0,0),0));K=Koerper(M);vor=None;neu={}
    for k,p in K_().items():
        p,x,c,D=loese(M,K,p,L_,fest,vor=vor,n=700,unten_max=.8);vor=x;neu[k]={a:p[a] for a in('zeug','zeugd','hand_l','hand_r','ell_l','ell_r','becken','ruecken','beug')};print(n,k,round(c,2),{a:round(v,3) for a,v in D.items() if v>.01},flush=True)
    alt=json.load(open(PF_)) if os.path.exists(PF_) else {}
    alt[n]=json.loads(json.dumps(neu,default=float));json.dump(alt,open(PF_,'w'));GELOEST.clear();GELOEST.update(alt);W={}
    for i,p in enumerate(F_()):
        for k,v in K.tief(p,(p['zeug'],A(*p['zeug'])+A(*p['zeugd'])*L_)).items():
            if v>W.get(k,(0,))[0]:W[k]=(round(v,3),i)
    print('ABLAUF',n,{k:v for k,v in W.items() if v[0]>.012},round(time.time()-t),flush=True)
