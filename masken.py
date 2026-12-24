"""Himmelsmasken fuer Polarlicht und Voegel: deckend, wo Himmel ist. Aufruf: python3 masken.py <wi|fr|so|he> <Bilderordner>"""
import sys,cv2,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__));sa,z=sys.argv[1:3]
b=cv2.imread(f'{D}/berg/{sa}-mittag-ruhig.png',-1)[...,3].astype(np.float32)/255;m=cv2.imread(f'{D}/berg/mattew.png' if sa=='wi' else f'{D}/saison/{sa}/mittag-ruhig.png',-1)[...,3];m=cv2.resize(m,b.shape[::-1]).astype(np.float32)/255;m[int(len(m)*.66):]=1
f=(1-b)*(1-m)
def w(a,p,g):
    a=cv2.resize(a,g,interpolation=cv2.INTER_AREA);o=np.zeros((*a.shape,4),np.uint8);o[...,3]=np.clip(a*255,0,255);cv2.imwrite(p,o,[cv2.IMWRITE_WEBP_QUALITY,90])
w(f,z+'/weit/himmel.webp',(1466,833));W=b.shape[1];x=round(.8*W/2.55);w(f[:,x:x+round(W/2.55)],z+'/himmel.webp',(575,833))
