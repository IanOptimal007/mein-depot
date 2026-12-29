"""Macht aus feuer/*.exr die Lichtbilder und die Maske fuer feuerwerk.js. Aufruf: python3 feuerpacken.py <mein-depot>
licht.jpg: 2 x 4 Graubilder (oben Tal, unten Berge, je vier Lichter von links nach rechts), hell = dort kommt Licht an.
vorn.webp: deckend, wo Raketen vor den Bergen zu sehen sind, also nicht hinter Baeumen, Dorf und Haus."""
import sys,os,cv2,numpy as np,OpenEXR
D=os.path.dirname(os.path.abspath(__file__))+'/feuer/';O=sys.argv[1].rstrip('/')+'/bilder/winter/dorf/';M=.8/2.55
L=lambda n:OpenEXR.File(D+n).channels()['RGBA'].pixels.astype(np.float32)
tal=[L(f'tal-{i}.exr') for i in range(4)];berg=[L(f'berge-{i}.exr') for i in range(4)];a=np.clip(tal[0][...,3],0,1);h,w=a.shape
def ton(p,maske,weiss):
    g=p[...,:3]@np.float32([.3,.5,.2])*maske;g=np.nan_to_num(g);s=np.percentile(np.concatenate([q[...,:3].max(-1)[maske>.5] for q in weiss]),99.0);v=g/s*1.5;return np.clip((v/(1+v*.55))**(1/1.35)*1.03-.03,0,1)
ORTE=[-.5,.15,.85,1.45];X=np.linspace(-.8,1.75,w,dtype=np.float32)[None];Y=np.linspace(0,1,h,dtype=np.float32)[:,None]
nah=lambda u,b,rest:rest+(1-rest)*np.exp(-((X-u)/b)**2)                     # am hellsten dort, wo es gerade knallt
B=[ton(p,np.ones_like(a),tal)*nah(u,.8,.35)*(1-.5*np.clip((Y-.72)/.25,0,1)) for p,u in zip(tal,ORTE)]
G=[ton(p*nah(u,.5,.10)[...,None],1-a,[p*nah(u,.5,.10)[...,None]]) for p,u in zip(berg,ORTE)]
N=cv2.resize(cv2.imread(O+'weit/nacht-ruhig.jpg'),(w,h),interpolation=cv2.INTER_AREA).max(-1).astype(np.float32)/255   # was nachts schon leuchtet (Fenster, Laternen), behaelt seine Farbe
B=[q*(1-np.clip(N*1.15-.12,0,1)) for q in B]
def schreib(bilder,ziel,x0,x1,gr):
    s=[cv2.resize(cv2.GaussianBlur(q,(0,0),.5)[:,x0:x1],gr,interpolation=cv2.INTER_AREA) for q in bilder];cv2.imwrite(ziel+'licht.jpg',(np.vstack([np.hstack(s[:4]),np.hstack(s[4:])])*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,80,cv2.IMWRITE_JPEG_OPTIMIZE,1])
    m=cv2.resize((1-a)[:,x0:x1],gr,interpolation=cv2.INTER_AREA);o=np.zeros((*m.shape,4),np.uint8);o[...,3]=m*255;cv2.imwrite(ziel+'vorn.webp',o,[cv2.IMWRITE_WEBP_QUALITY,88]);print(ziel,gr,os.path.getsize(ziel+'licht.jpg')//1000,os.path.getsize(ziel+'vorn.webp')//1000,'KB')
os.makedirs(O+'feuer/weit',exist_ok=True);x=round(M*w);p=round(w/2.55)
schreib(B+G,O+'feuer/weit/',0,w,(1200,682));schreib(B+G,O+'feuer/',x,x+p,(p,h))
