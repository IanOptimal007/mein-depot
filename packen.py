"""Setzt Dorf, Hof und Arbeiter in die fertigen Winterbilder ein und schreibt alles nach bilder/winter/dorf.
Aufruf: python3 packen.py <mein-depot> [stimmungen] [--nur-bild | --nur-arbeiter]"""
import sys,os,glob,json,cv2,numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import sky,zusammen as Z,re,kamin
P=sys.argv[1].rstrip('/');A=P+'/bilder/winter/';O=A+'dorf/';T=D+'/teile/';arg=[a for a in sys.argv[2:] if a[0]!='-'];nur='--nur-bild' in sys.argv;ohne='--nur-arbeiter' in sys.argv
for q in('weit','leben','arbeiter'):os.makedirs(O+q,exist_ok=True)
KASTEN=eval('dict'+re.search(r'KASTEN=dict(\(.*?\));',open(D+'/teile.py').read()).group(1));W,H=2932,1667;PB=W/2.55
JQ=[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_OPTIMIZE,1,cv2.IMWRITE_JPEG_PROGRESSIVE,1]
def lies(p):
    i=cv2.imread(p,-1);assert i is not None,p;return i
def ecke(k,h,w):return round((KASTEN[k][0]+.8)*PB),round(KASTEN[k][2]*H)
def weich(h,w,r,links=True,unten=True):
    x=np.arange(w,dtype=np.float32);y=np.arange(h,dtype=np.float32);a=np.minimum(x if links else 1e9,w-1-x);b=np.minimum(y,h-1-y if unten else 1e9);m=np.clip(np.minimum(a[None],b[:,None])/r,0,1);return m*m*(3-2*m)
def ein(bild,k,teil,r,links=True,unten=True):
    h,w=teil.shape[:2];x,y=ecke(k,h,w);x=max(0,x);m=weich(h,w,r,links,unten)[...,None];q=bild[y:y+h,x:x+w];m=m[:q.shape[0],:q.shape[1]];bild[y:y+h,x:x+w]=q*(1-m)+teil[:q.shape[0],:q.shape[1]]*m
    d=np.zeros(bild.shape[:2],np.float32);d[y:y+h,x:x+w]=m[...,0];return d
def webp(p,bgr,a,q=86):Image.fromarray(np.dstack([bgr[...,::-1].clip(0,255).astype(np.uint8),(a*255).clip(0,255).astype(np.uint8)])).save(p,quality=q,method=6)
def teich(hq,j):
    """Der Teich liegt seit dem 28.12.2026 weiter links. Nur dieser Teil wurde neu gerechnet und mit weichem Rand in den Hof gesetzt"""
    t=lies(f'{T}teich/{j}.png').astype(np.float32);h,w=t.shape[:2];y=ecke('teich',h,w)[1]-ecke('hof',*hq.shape[:2])[1];m=weich(h,w,34,False)[...,None];hq[y:y+h,:w]=hq[y:y+h,:w]*(1-m)+t*m;return hq
himmel=None
for j in [] if ohne else arg or list(Z.DU)+['nacht-aus']:
    if not all(os.path.exists(f'{T}{q}.png') for q in(f'dorf/{j}',f'hof/{j}')):print('fehlt',j);continue
    st=.55 if j=='nacht-aus' else 1;alt=lies(A+f'weit/{j}.jpg').astype(np.float32);neu=alt.copy();bg,_=Z.hinten(j,'wi');d=lies(f'{T}dorf/{j}.png').astype(np.float32);h,w=d.shape[:2];x,y=ecke('dorf',h,w);a=d[...,3:]/255
    q=bg[y:y+h,x:x+w];M=ein(neu,'dorf',(d[:q.shape[0],:q.shape[1],:3]*a[:q.shape[0],:q.shape[1]]+q*(1-a[:q.shape[0],:q.shape[1]]))*st,30,False)
    hq=lies(f'{T}hof/{j}.png').astype(np.float32);hq=teich(hq,j);hh_,hw=hq.shape[:2];y_=ecke('hof',hh_,hw)[1];q=bg[y_:y_+hh_,:hw];hq=hq[:q.shape[0]];ha_=hq[...,3:]/255;M=np.maximum(M,ein(neu,'hof',(hq[...,:3]*ha_+q*(1-ha_))*st,30,False,False))
    M=np.maximum(M,kamin.setze(neu,j))
    cv2.imwrite(O+f'weit/{j}.jpg',Z.fein(neu),JQ)
    x0=round(.8*PB);k=lambda b:cv2.resize(b[:,x0:x0+round(PB)],(1000,1450),interpolation=cv2.INTER_AREA)
    ha=lies(A+f'{j}.jpg').astype(np.float32);m=k(M)[...,None];hn=ha*(1-m)+k(neu)*m;cv2.imwrite(O+f'{j}.jpg',Z.fein(hn),JQ)
    if j!='nacht-aus':      # Fensterlicht umgeschaltet: neue Bildteile im selben Verhaeltnis heller oder dunkler machen wie die alten
        for art,(X,Y,sc) in dict(licht=(180,round(.55*1450),1),kasten=(360,round(.70*1450),1),brief=(360,round(.70*1450),1)).items():
            if art=='licht':   # Fenster umgeschaltet: neu gerechnet, nur der Unterschied bleibt
                p=lies(f'{T}licht/{j}.png')[...,:3].astype(np.float32);lh,lw=p.shape[:2];X_,Y_=ecke('licht',lh,lw);o_=hq[Y_-y_:Y_-y_+lh,X_:X_+lw,:3];df=cv2.GaussianBlur(np.abs(p-o_).max(-1),(0,0),2);al=np.clip((df-1.6)/7,0,1);al=cv2.GaussianBlur(cv2.dilate(al,np.ones((3,3))),(0,0),1.5)*weich(lh,lw,16)
            else:   # Briefkasten neu gerechnet, sein Schatten gehoert dazu
                f=f'{T}post/{j}-'
                if not os.path.exists(f+art+'.png'):print('fehlt',f+art);continue
                p,le=[lies(f+q+'.png')[...,:3].astype(np.float32) for q in(art,'leer')];df=cv2.GaussianBlur(np.abs(p-le).max(-1),(0,0),1.5);al=np.clip((df-3)/7,0,1);al=cv2.GaussianBlur(cv2.dilate(al,np.ones((3,3))),(0,0),1.)*weich(*al.shape,10)
                u=lies(T+'post/umriss'+('-brief' if art=='brief' else '')+'.png')[...,3].astype(np.float32)/255;uw=cv2.dilate(cv2.GaussianBlur(u,(0,0),.7),np.ones((3,3)))
                rand=weich(*al.shape[:2],22);al=al*rand
                if art=='kasten':webp(O+f'leben/schatten-{j}.webp',p,al)   # liegt unter den Laeufern
                al=al*np.clip(uw*1.6,0,1);al=np.maximum(al,np.clip((u-.35)/.5,0,1)*rand)
            webp(O+f'leben/{art}-{j}.webp',p,al)
    if j=='mittag-ruhig':   # Himmelsmasken
        for g,wd in((A+'weit/himmel.webp',True),(A+'himmel.webp',False)):
            i=np.array(Image.open(g))[...,3].astype(np.float32)/255;b=lies(f'{D}/berg/wi-mittag-ruhig.png')[...,3].astype(np.float32)/255;f=np.ones((H,W),np.float32)*-1;f[y:y+h,x:x+w]=((1-b[y:y+h,x:x+w])*(1-a[...,0]))[:H-y,:W-x];mm=np.zeros((H,W),np.float32);mm[y:y+h,x:x+w]=weich(h,w,30,False)[:H-y,:W-x];f=np.maximum(f,0)
            if not wd:f,mm=[t[:,x0:x0+round(PB)] for t in(f,mm)]
            f,mm=[cv2.resize(t,i.shape[::-1],interpolation=cv2.INTER_AREA) for t in(f,mm)];o=np.zeros((*i.shape,4),np.uint8);o[...,3]=np.clip((i*(1-mm)+f*mm)*255,0,255);cv2.imwrite(O+('weit/' if wd else '')+'himmel.webp',o,[cv2.IMWRITE_WEBP_QUALITY,90])
    print('Bild',j,flush=True)
if nur:sys.exit()
plan={};FE=int(re.search(r'FEIN=(\d+)',open(D+'/teile.py').read()).group(1))/100;PF,HF=int(W*FE)/2.55,int(H*FE)
ms=json.load(open(D+'/ablauf.json'));sys.path.insert(0,D)
rund=lambda v,n=5:[round(float(q),n) for q in v]
def blatt(name,j,F,x1,y1,x2,y2,sp):
    """Alle Bilder eines Ablaufs auf ein Blatt. F: Liste (Farbe, Deckkraft)"""
    bw,bh=x2-x1,y2-y1;B=np.zeros((bh*-(-len(F)//sp),bw*sp,3),np.float32);Q=np.zeros(B.shape[:2],np.float32)
    for i,(p,a) in enumerate(F):u,v=i%sp*bw,i//sp*bh;B[v:v+bh,u:u+bw]=p[y1:y2,x1:x2]*(a[y1:y2,x1:x2]>0)[...,None];Q[v:v+bh,u:u+bw]=a[y1:y2,x1:x2]
    webp(O+f'arbeiter/{name}-{j}.webp',B,Q,82);print(name,j,B.shape,os.path.getsize(O+f'arbeiter/{name}-{j}.webp')//1000,'KB',flush=True)
EXTRA=dict(hack=dict(blick=1,treffer=ms['hack']['bis']-1,funke=[.3835,.8120]),bau=dict(blick=-1),
    zug=dict(blick=-1,takt=62,pause=[26,50],stand=.70,maske='zug-davor.webp'),frau=dict(blick=1,takt=60,pause=[14,30],stand=.10,halt=.42,maske='frau-davor.webp',licht=['morgen-bewegt','mittag-bewegt','abend-ruhig','abend-bewegt','nacht-ruhig','nacht-bewegt']))
for f in('frau','hack','bau','zug'):
    geht=f in('zug','frau');bd=json.load(open(f'{T}{f}/bahn.json')) if geht else None;n=bd['n'] if geht else len(ms[f]['ms']);ja=[j for j in Z.DU if all(os.path.exists(f'{T}{f}/{j}-{i:03d}.png') for i in range(n)) and (geht or os.path.exists(f'{T}{f}/{j}-leer.png'))]
    if not ja:continue
    al={};box=[9999,9999,0,0];X,Y=round((KASTEN[f][0]+.8)*PF),round(KASTEN[f][2]*HF)
    def bilder(j):
        S=[];le=None if geht else lies(f'{T}{f}/{j}-leer.png')[...,:3].astype(np.float32)
        for i in range(n):
            q=lies(f'{T}{f}/{j}-{i:03d}.png').astype(np.float32);p=q[...,:3];hh,ww=p.shape[:2]
            if geht:   # Der Schatten kommt schwarz aus der Rechnung. Im Schnee ist er blau
                a=np.clip((q[...,3]/255-.045)/.955,0,1)*weich(hh,ww,12);a[a<.03]=0;t=np.clip(1-p.max(-1)/12,0,1)[...,None];p=p*(1-t)+np.float32(dict(mittag=(158,98,62),morgen=(140,92,70),abend=(88,46,44),nacht=(52,28,16))[j.split('-')[0]])*t
            else:
                df=cv2.GaussianBlur(np.abs(p-le).max(-1),(0,0),1.1);lo,hi=(6,15) if 'bewegt' not in j else (5,13);kern=(df>hi*1.3).astype(np.uint8);nz_,lb,stt,_=cv2.connectedComponentsWithStats(kern);gr=1+stt[1:,4].argmax() if nz_>1 else 0;gx,gy,gw,gh_=stt[gr][:4]
                echt=lambda q:stt[q,4]>25 and (q==gr or stt[q,1]+stt[q,3]>gy+gh_*.62 or df[lb==q].max()>hi*4)   # schwaches Rauschen in Baeumen und Waenden zaehlt nicht
                gut=np.isin(lb,[q for q in range(1,nz_) if echt(q)]).astype(np.uint8);nahe=cv2.GaussianBlur(cv2.dilate(gut,np.ones((13,13))).astype(np.float32),(0,0),2)
                a=np.clip((df-lo)/(hi-lo),0,1)*nahe;a=cv2.GaussianBlur(cv2.dilate(a,np.ones((3,3))),(0,0),.8)*weich(hh,ww,6);a[a<.02]=0
            ys,xs=np.nonzero(a>.05);S.append((p.astype(np.uint8),a))
            if len(xs):box[:]=[min(box[0],xs.min()),min(box[1],ys.min()),max(box[2],xs.max()+1),max(box[3],ys.max()+1)]
        return S
    al={j:bilder(j) for j in ja};x1,y1,x2,y2=box;sp=6 if f=='zug' else 10
    for j,S in al.items():blatt(f,j,S,x1,y1,x2,y2,sp)
    lage=[(X+x1)/PF-.8,(Y+y1)/HF,(x2-x1)/PF,(y2-y1)/HF];r=dict(stimmungen=ja,raster=[int(sp),int(x2-x1),int(y2-y1)],**EXTRA[f])
    if geht:
        if f=='zug':   # kleiner Bogen: Der Schlitten faehrt hinter dem Briefkasten vorbei
            g=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));bd['bahn']=[[q[0],q[1],q[2]-.011*g((q[1]+.16)/.18)*g((.62-q[1])/.18)] for q in bd['bahn']]
        ax,ay=bd['anker'];G=bd.get('mass',1);kl=lambda v:[q*G for q in v];r.update(kasten=rund(kl([lage[0]-ax,lage[1]-ay,*lage[2:]])),ms=n,weg=round(bd['weg'],4),bahn=[rund(q,4) for q in bd['bahn']],mund=[rund(kl([a-ax,b-ay]),4) for a,b in bd['mund']],davor=rund([KASTEN['m'+f][0],KASTEN['m'+f][2],KASTEN['m'+f][1]-KASTEN['m'+f][0],KASTEN['m'+f][3]-KASTEN['m'+f][2]]))
        if bd['lampe']:r['lampe']=[rund(kl([a-ax,b-ay]),4) for a,b in bd['lampe']]
        m=cv2.resize(lies(f'{T}m{f}.png')[...,3],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);Image.fromarray(np.dstack([m*0]*3+[m])).save(O+f'arbeiter/{f}-davor.webp',quality=60,method=6)
    else:r.update(lage=rund(lage),mund=[rund(q,4) for q in json.load(open(f'{T}{f}/mund.json'))],**ms[f])
    plan[f]=r
l=json.load(open(P+'/landschaften.json'));w=l['jahreszeiten']['winter'].setdefault('ausbau',{});w['arbeiter']='@@'
t=json.dumps(l,ensure_ascii=False,indent=2).replace('"@@"',json.dumps(plan,ensure_ascii=False,separators=(',',':')));json.loads(t);open(P+'/landschaften.json','w').write(t);print({k:(v['raster'],v['stimmungen']) for k,v in plan.items()})
