"""Setzt Dorf, Hof und Arbeiter in die fertigen Winterbilder ein und schreibt alles nach bilder/winter/dorf.
Aufruf: python3 packen.py <mein-depot> [stimmungen] [--nur-bild | --nur-arbeiter]"""
import sys,os,glob,json,cv2,numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import sky,zusammen as Z,re
P=sys.argv[1].rstrip('/');A=P+'/bilder/winter/';O=A+'dorf/';T=D+'/teile/';arg=[a for a in sys.argv[2:] if a[0]!='-'];nur='--nur-bild' in sys.argv;ohne='--nur-arbeiter' in sys.argv
for q in('weit','leben','arbeiter'):os.makedirs(O+q,exist_ok=True)
KASTEN=eval('dict'+re.search(r'KASTEN=dict(\(.*?\));Z_',open(D+'/teile.py').read()).group(1));W,H=2932,1667;PB=W/2.55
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
himmel=None
for j in [] if ohne else arg or list(Z.DU)+['nacht-aus']:
    if not all(os.path.exists(f'{T}{q}.png') for q in(f'dorf/{j}',f'hof/{j}')):print('fehlt',j);continue
    st=.55 if j=='nacht-aus' else 1;alt=lies(A+f'weit/{j}.jpg').astype(np.float32);neu=alt.copy();bg,_=Z.hinten(j,'wi');d=lies(f'{T}dorf/{j}.png').astype(np.float32);h,w=d.shape[:2];x,y=ecke('dorf',h,w);a=d[...,3:]/255
    q=bg[y:y+h,x:x+w];M=ein(neu,'dorf',(d[:q.shape[0],:q.shape[1],:3]*a[:q.shape[0],:q.shape[1]]+q*(1-a[:q.shape[0],:q.shape[1]]))*st,30,False)
    M=np.maximum(M,ein(neu,'hof',lies(f'{T}hof/{j}.png')[...,:3].astype(np.float32)*st,30,unten=False))
    cv2.imwrite(O+f'weit/{j}.jpg',Z.fein(neu),JQ)
    x0=round(.8*PB);k=lambda b:cv2.resize(b[:,x0:x0+round(PB)],(1000,1450),interpolation=cv2.INTER_AREA)
    ha=lies(A+f'{j}.jpg').astype(np.float32);m=k(M)[...,None];hn=ha*(1-m)+k(neu)*m;cv2.imwrite(O+f'{j}.jpg',Z.fein(hn),JQ)
    if j!='nacht-aus':      # Fensterlicht umgeschaltet: neue Bildteile im selben Verhaeltnis heller oder dunkler machen wie die alten
        for art,(X,Y,sc) in dict(licht=(180,round(.55*1450),1),kasten=(360,round(.70*1450),1),brief=(360,round(.70*1450),1)).items():
            i=np.array(Image.open(A+f'leben/{art}-{j}.webp').convert('RGBA')).astype(np.float32);p=i[...,2::-1];al=i[...,3]/255;hh,ww=al.shape;o_=ha[Y:Y+hh,X:X+ww];n_=hn[Y:Y+hh,X:X+ww]
            an=np.clip((cv2.GaussianBlur(np.abs(o_-n_).max(-1),(0,0),2)-7)/12,0,1)[...,None];an=cv2.GaussianBlur(cv2.dilate(an,np.ones((5,5))),(0,0),2)[...,None]
            if art=='licht':v=cv2.GaussianBlur(p+6,(0,0),4)/cv2.GaussianBlur(o_+6,(0,0),4);p=p*(1-an)+np.clip(n_*np.clip(v,.1,6),0,255)*an
            else:   # Briefkasten neu gerechnet, sein Schatten gehoert dazu
                f=f'{T}post/{j}-'
                if not os.path.exists(f+art+'.png'):print('fehlt',f+art);continue
                p,le=[lies(f+q+'.png')[...,:3].astype(np.float32) for q in(art,'leer')];df=cv2.GaussianBlur(np.abs(p-le).max(-1),(0,0),1.5);al=np.clip((df-3)/7,0,1);al=cv2.GaussianBlur(cv2.dilate(al,np.ones((3,3))),(0,0),1.)*weich(*al.shape,10)
            webp(O+f'leben/{art}-{j}.webp',p,al)
    if j=='mittag-ruhig':   # Himmelsmasken
        for g,wd in((A+'weit/himmel.webp',True),(A+'himmel.webp',False)):
            i=np.array(Image.open(g))[...,3].astype(np.float32)/255;b=lies(f'{D}/berg/wi-mittag-ruhig.png')[...,3].astype(np.float32)/255;f=np.ones((H,W),np.float32)*-1;f[y:y+h,x:x+w]=((1-b[y:y+h,x:x+w])*(1-a[...,0]))[:H-y,:W-x];mm=np.zeros((H,W),np.float32);mm[y:y+h,x:x+w]=weich(h,w,30,False)[:H-y,:W-x];f=np.maximum(f,0)
            if not wd:f,mm=[t[:,x0:x0+round(PB)] for t in(f,mm)]
            f,mm=[cv2.resize(t,i.shape[::-1],interpolation=cv2.INTER_AREA) for t in(f,mm)];o=np.zeros((*i.shape,4),np.uint8);o[...,3]=np.clip((i*(1-mm)+f*mm)*255,0,255);cv2.imwrite(O+('weit/' if wd else '')+'himmel.webp',o,[cv2.IMWRITE_WEBP_QUALITY,90])
    print('Bild',j,flush=True)
if nur:sys.exit()
plan={}
ms=json.load(open(D+'/ablauf.json'))
for f in('hack','bau'):
    n=len(ms[f]['ms']);ja=[j for j in Z.DU if all(os.path.exists(f'{T}{f}/{j}-{i:03d}.png') for i in range(n)) and os.path.exists(f'{T}{f}/{j}-leer.png')]
    if not ja:continue
    # gemeinsamer Ausschnitt fuer alle Stimmungen
    al={};box=[9999,9999,0,0]
    for j in ja:
        le=lies(f'{T}{f}/{j}-leer.png')[...,:3].astype(np.float32);S=[]
        for i in range(n):
            p=lies(f'{T}{f}/{j}-{i:03d}.png')[...,:3].astype(np.float32);hh,ww=p.shape[:2];df=cv2.GaussianBlur(np.abs(p-le).max(-1),(0,0),1.1)
            lo,hi=(6,15) if 'bewegt' not in j else (5,13);kern=(df>hi*1.3).astype(np.uint8);nz_,lb,stt,_=cv2.connectedComponentsWithStats(kern);echt=lambda q:stt[q,1]+stt[q,3]>.28*hh or df[lb==q].max()>hi*4  # schwaches Rauschen oben in den Baeumen zaehlt nicht
            gut=np.isin(lb,[q for q in range(1,nz_) if stt[q,4]>25 and echt(q)]).astype(np.uint8);nahe=cv2.GaussianBlur(cv2.dilate(gut,np.ones((13,13))).astype(np.float32),(0,0),2)
            a=np.clip((df-lo)/(hi-lo),0,1)*nahe;a=cv2.GaussianBlur(cv2.dilate(a,np.ones((3,3))),(0,0),.8)*weich(hh,ww,6);a[a<.02]=0;S.append((p,a));ys,xs=np.nonzero(a>.05)
            if len(xs):box=[min(box[0],xs.min()),min(box[1],ys.min()),max(box[2],xs.max()+1),max(box[3],ys.max()+1)]
        al[j]=S
    x1,y1,x2,y2=box;bw,bh=x2-x1,y2-y1;sp=10;ze=-(-n//sp);X,Y=ecke(f,0,0)
    for j,S in al.items():
        B=np.zeros((bh*ze,bw*sp,3),np.float32);Q=np.zeros((bh*ze,bw*sp),np.float32)
        for i,(p,a) in enumerate(S):u,v=i%sp*bw,i//sp*bh;B[v:v+bh,u:u+bw]=p[y1:y2,x1:x2]*(a[y1:y2,x1:x2]>0)[...,None];Q[v:v+bh,u:u+bw]=a[y1:y2,x1:x2]
        webp(O+f'arbeiter/{f}-{j}.webp',B,Q,80);print(f,j,B.shape,os.path.getsize(O+f'arbeiter/{f}-{j}.webp')//1000,'KB',flush=True)
    plan[f]=dict(stimmungen=ja,lage=[round(float(v),5) for v in((X+x1)/PB-.8,(Y+y1)/H,bw/PB,bh/H)],raster=[int(sp),int(bw),int(bh)],**ms[f])
l=json.load(open(P+'/landschaften.json'));l['jahreszeiten']['winter'].setdefault('ausbau',{})['arbeiter']=plan;t=json.dumps(l,ensure_ascii=False,indent=2);open(P+'/landschaften.json','w').write(t);print({k:(v['lage'],v['raster'],v['stimmungen']) for k,v in plan.items()})
