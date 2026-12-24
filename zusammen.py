"""Setzt Himmel, Berge (mit Dunst nach Entfernung) und Vordergrund zusammen.
Aufruf: python3 zusammen.py <wi|fr|so|he> <Zielordner> [stimmungen]   schreibt Handybilder und weit/*.jpg"""
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import sys,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import sky
fbm=sky.fbm
def himmel(j,h,w,pw,x0,J):
    base='nacht-ruhig' if j=='nacht-aus' else j;o,m,u,sun,sx=J[base];k=pw/1000
    y=np.linspace(0,1,h,dtype=np.float32)[:,None];t=np.clip(y/.56,0,1);A,B,C=[np.array(c[::-1],np.float32) for c in(o,m,u)]
    sk=np.where(t[...,None]<.5,A+(B-A)*(t[...,None]*2),B+(C-B)*(t[...,None]*2-1));sk=np.repeat(sk,w,1).astype(np.float32)
    xx=((np.arange(w,dtype=np.float32)-x0)/pw)[None].repeat(h,0);yy=(np.arange(h,dtype=np.float32)/pw)[:,None].repeat(w,1);L=np.array(sun[::-1],np.float32)
    if 'ruhig' in base:
        d=np.hypot((xx-sx),(yy-(.66 if j[0]!='n' else .3))*1.25);g=np.exp(-(d/.42)**2)*(.62 if j[0] in'ma' and j!='mittag-ruhig' else .0);sk=sk*(1-g[...,None])+L*g[...,None]
        n=fbm(h,w,620*k,85*k,6,11);sh=fbm(h,w,900*k,260*k,3,5);c=np.clip((n-.50)*4.2,0,1)*np.clip((sh-.40)*4,0,1)*np.clip((yy-.30)*5,0,1)*np.clip((.86-yy)*5,0,1)
        cc=np.array({'morgen-ruhig':(255,226,208),'mittag-ruhig':(255,255,255),'abend-ruhig':(255,170,140),'nacht-ruhig':(70,92,140)}[base][::-1],np.float32);c=(c*(.75 if j[0]!='n' else .4))[...,None];sk=sk*(1-c)+cc*c
    else:
        n=fbm(h,w,420*k,190*k,7,21);n2=np.roll(n,(int(-16*k),int((14 if sx<.5 else -14)*k)),(0,1));c=np.clip((n-.40)*4.5,0,1);df=n-n2;v=int(14*k)+2;df[:,-v:]=df[:,-v-1:-v];df[:,:v]=df[:,v:v+1];df[-int(16*k)-2:]=df[-int(16*k)-3]
        li=np.clip(.52+df*5.5-(n-.5)*1.1,0,1);fade=np.clip((yy-.22)*3.4,.0,1);dk=np.array(o[::-1],np.float32)*.86;cc=dk+(L-dk)*li[...,None];c=(c*fade*.88)[...,None];sk=sk*(1-c)+cc*c
        hz=np.clip((yy-.62)*4,0,1)[...,None]*.55;sk=sk*(1-hz)+C*hz
    if base=='nacht-ruhig':
        r=np.random.default_rng(3);S=np.zeros((h,w),np.float32)
        for _ in range(720):
            x,y_,b=r.random()*w,r.random()**1.1*h*.56,r.random()**3;cv2.circle(S,(int(x*8),int(y_*8)),int((.5+b*.95)*k*8),float(.25+.75*b),-1,cv2.LINE_AA,3)
        S=np.maximum(S,cv2.GaussianBlur(S,(0,0),2.2*k)*.8);sk=sk+S[...,None]*200*(.45 if j=='nacht-aus' else 1)
    return sk,C
# Dunst: (Reichweite, Talnebel, Farbe)  Farbe in RGB, wie der Nebel um die hinteren Baeume
DU={'morgen-ruhig':(620,.42,(226,196,190)),'mittag-ruhig':(760,.40,(176,200,226)),'abend-ruhig':(620,.42,(186,140,150)),'nacht-ruhig':(900,.40,(34,66,120)),
    'morgen-bewegt':(400,.58,(176,178,188)),'mittag-bewegt':(400,.58,(184,192,202)),'abend-bewegt':(400,.58,(150,128,146)),'nacht-bewegt':(400,.58,(34,50,78))}
def hinten(j,sa,J=None):
    """Himmel plus Berge, breit"""
    J=J or sky.J;base='nacht-ruhig' if j=='nacht-aus' else j
    b=cv2.imread(f'{D}/berg/{sa}-{base}.png',-1);h,w=b.shape[:2];pw=w/2.55;sk,C=himmel(j,h,w,pw,.8*pw,J)
    ex=np.load(f'{D}/berg/karte.npy').astype(np.float32);al=np.clip(ex[...,3],1e-4,1);dist=ex[...,0]/al*1000;hoch=ex[...,1]/al*100
    R,T,f=DU[base];f=np.array(f[::-1],np.float32);z=1-np.exp(-np.clip(dist-60,0,None)/R);z=1-(1-z)*(1-T*np.exp(-np.clip(hoch+4,0,None)/26))
    n=fbm(h,w,260*pw/1000,60*pw/1000,5,77);z=np.clip(z+(n-.5)*(.9 if 'bewegt' in base else .35)*np.exp(-np.clip(hoch,0,None)/45),0,.97)[...,None]
    lok=sk*.45+C*.55;q=np.exp(-np.clip(hoch,0,None)/55)[...,None];hf=f*q+lok*(1-q)
    if 'nacht' in base:b=b.copy();b[...,:3]=np.clip(b[...,:3].astype(np.float32)*(1.75 if 'ruhig' in base else 1.4),0,255)   # Schnee leuchtet im Mondlicht
    a=b[...,3:].astype(np.float32)/255;return sk*(1-a)+(b[...,:3].astype(np.float32)*(1-z)+hf*z)*a,sk
def vorne(raw,matte,bg):
    im=cv2.imread(raw,-1);h,w=im.shape[:2];m=cv2.imread(matte,-1) if os.path.exists(matte) else im;m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)[...,3:].astype(np.float32)/255;a=im[...,3:].astype(np.float32)/255
    m=np.minimum(m,a);m[int(h*.66):]=a[int(h*.66):];rest=np.clip(a-m,0,1);p=im[...,:3].astype(np.float32)
    rein=(rest[...,0]>.97).astype(np.float32);k=(0,0);W=cv2.GaussianBlur(rein,k,5)[...,None];M=cv2.GaussianBlur(p*rein[...,None],k,5)/np.maximum(W,1e-4);M=np.where(W>.01,M,p)
    nah=cv2.GaussianBlur(cv2.dilate((m>.02).astype(np.float32),np.ones((5,5))),(0,0),1)[...,None]
    F=np.clip(p*a-rest*M,0,255)*nah;return F+(1-m)*bg
def nacht_aus(raw,matte,bg):return vorne(raw,matte,bg/.55)*.55
def fein(im,seed=1):return np.clip(im+np.random.default_rng(seed).normal(0,.7,im.shape),0,255).astype(np.uint8)
if __name__=='__main__':
    sa,ziel=sys.argv[1:3];jobs=sys.argv[3:] or list(DU)+['nacht-aus'];os.makedirs(ziel+'/weit',exist_ok=True)
    if os.path.exists(f'{D}/himmel_{sa}.json'):
        import json;sky.J.update({k:tuple(tuple(q) if isinstance(q,list) else q for q in v) for k,v in json.load(open(f'{D}/himmel_{sa}.json')).items()})
    Q=[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_OPTIMIZE,1,cv2.IMWRITE_JPEG_PROGRESSIVE,1]
    for j in jobs:
        bg,_=hinten(j,sa);h,w=bg.shape[:2]
        if j=='nacht-aus':bg=bg*.55
        x=round(.8*w/2.55);pb=round(w/2.55);bh=cv2.resize(bg[:,x:x+pb],(1000,1450),interpolation=cv2.INTER_AREA)
        r=f'{D}/{"weit" if sa=="wi" else "saison/"+sa}/{j}.png';out=vorne(r,f'{D}/berg/matte{"w" if sa=="wi" else "w-"+sa}.png',bg) if j!='nacht-aus' else vorne(r,f'{D}/berg/matte{"w" if sa=="wi" else "w-"+sa}.png',bg/.55)*.55
        cv2.imwrite(f'{ziel}/weit/{j}.jpg',fein(out),Q)
        g=f'{D}/gross/{"nacht-ruhig" if j=="nacht-aus" else j}.png'
        if sa=='wi' and j!='nacht-aus':cv2.imwrite(f'{ziel}/{j}.jpg',fein(vorne(g,f'{D}/berg/matteh.png',bh)),Q)
        else:cv2.imwrite(f'{ziel}/{j}.jpg',cv2.resize(cv2.imread(f'{ziel}/weit/{j}.jpg')[:,x:x+pb],(1000,1450),interpolation=cv2.INTER_AREA),Q)   # Handybild = Ausschnitt des Panoramas
        print(j,flush=True)
