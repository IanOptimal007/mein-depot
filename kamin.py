"""Setzt den Schornstein (teile/kamin/<stimmung>.png, gerechnet mit tal_w.py ... kamin) in fertige Winterbilder ein.
python3 kamin.py <mein-depot>     aendert bilder/winter und bilder/winter/dorf, jeweils breit und Handy, sonst bleibt das Bild gleich.
packen.py nutzt setze() ebenfalls, damit neue Dorfbilder den richtigen Schornstein haben."""
import sys,os,re,cv2,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import zusammen as Z
W,H=2932,1667;PB=W/2.55;K=eval('dict'+re.search(r'KASTEN=dict(\(.*?\));',open(D+'/teile.py').read()).group(1))['kamin'];JQ=[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_OPTIMIZE,1,cv2.IMWRITE_JPEG_PROGRESSIVE,1]
STIMMUNGEN=list(Z.DU)+['nacht-aus']
def setze(bild,j):
    """bild: breites Winterbild (float32), wird geaendert. Rueckgabe: Maske der geaenderten Stelle"""
    p=cv2.imread(f'{D}/teile/kamin/{j}.png',-1).astype(np.float32);h,w=p.shape[:2];x,y=round((K[0]+.8)*PB),round(K[2]*H);bg,_=Z.hinten(j,'wi');a=p[...,3:]/255;neu=(p[...,:3]*a+bg[y:y+h,x:x+w]*(1-a))*(.55 if j=='nacht-aus' else 1)
    alt=bild[y:y+h,x:x+w];df=cv2.GaussianBlur(np.abs(neu-alt).max(-1),(0,0),2.2);u=np.arange(w)[None]/w;v=np.arange(h)[:,None]/h
    m=np.clip((df-(2.5 if 'nacht' in j else 5))/5,0,1).astype(np.float32);m=cv2.dilate(m,np.ones((9,9)));m*=(v>.58)&(v<.84)&(u<.64)&(u>.08)   # Schatten auf dem Dach
    k=np.zeros((h,w),np.float32);k[int(h*.37):int(h*.63),int(w*.27):int(w*.62)]=1;m=np.maximum(m,k);m=cv2.GaussianBlur(m,(0,0),3)
    r=np.minimum(np.minimum(np.arange(w),w-1-np.arange(w))[None],np.minimum(np.arange(h),h-1-np.arange(h))[:,None]);m*=np.clip(r/24,0,1)
    alt[:]=alt*(1-m[...,None])+neu*m[...,None];M=np.zeros((H,W),np.float32);M[y:y+h,x:x+w]=m;return M
def handy(M):x0=round(.8*PB);return cv2.resize(M[:,x0:x0+round(PB)],(1000,1450),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    P=sys.argv[1].rstrip('/')+'/bilder/winter/'
    for O in(P,P+'dorf/'):
        for j in STIMMUNGEN:
            b=cv2.imread(O+f'weit/{j}.jpg').astype(np.float32);M=setze(b,j);f=O+f'{j}.jpg';s=cv2.imread(f).astype(np.float32);m=handy(M)[...,None];s=s*(1-m)+handy(b)*m
            cv2.imwrite(O+f'weit/{j}.jpg',b.clip(0,255).round().astype(np.uint8),JQ);cv2.imwrite(f,s.clip(0,255).round().astype(np.uint8),JQ)
            cv2.imwrite(f'/tmp/s/mk-{"dorf" if "dorf" in O else "alt"}-{j}.png',(M[round(K[2]*H):round(K[3]*H),round((K[0]+.8)*PB):round((K[1]+.8)*PB)]*255).astype(np.uint8)) if os.path.isdir('/tmp/s') else 0
        print(O,flush=True)
