# Handybilder mit versetztem Ausschnitt aus den weiten Winterbildern schneiden: python handyschnitt.py [schub]
# Der Ausschnitt beginnt um "schub" Handybreiten weiter links, damit der Schuppen ganz im Bild ist.
# Derselbe Wert steht in landschaften.json (winter.ausbau.handy.schub). Nach jeder Aenderung an den Bildern neu laufen lassen.
import os,sys
import numpy as np
from PIL import Image
S=float(sys.argv[1]) if len(sys.argv)>1 else .09
D='/home/user/mein-depot/bilder/winter/dorf/';Z=D+'handy/';os.makedirs(Z+'feuer',exist_ok=True)
def schnitt(i):
    p=i.width/2.55;return i.crop((round((.8-S)*p),0,round((.8-S)*p)+round(p),i.height))
for z in('morgen','mittag','abend','nacht'):
    for l in('ruhig','bewegt'):schnitt(Image.open(f'{D}weit/{z}-{l}.jpg')).resize((1000,1450),Image.LANCZOS).save(f'{Z}{z}-{l}.jpg',quality=86,optimize=True,progressive=True)
schnitt(Image.open(D+'weit/nacht-aus.jpg')).resize((1000,1450),Image.LANCZOS).save(Z+'nacht-aus.jpg',quality=84,optimize=True,progressive=True)
schnitt(Image.open(D+'weit/himmel.webp')).save(Z+'himmel.webp',quality=90,method=6)
def misch(nah,weit):          # rechts die feine Handyfassung, nur der neue Streifen links kommt aus der weiten; weicher Uebergang
    a=np.asarray(nah,float);b=np.asarray(schnitt(weit).resize(nah.size,Image.LANCZOS),float);W=nah.width;n=round(S*W);o=b.copy();k=20
    g=np.clip(np.arange(W-n)/k,0,1)[None,:];g=g[...,None] if a.ndim==3 else g
    o[:,n:]=b[:,n:]*(1-g)+a[:,:W-n]*g;return Image.fromarray(o.clip(0,255).round().astype('uint8'),nah.mode),abs(b[:,n:]-a[:,:W-n]).mean()
i,d=misch(Image.open(D+'feuer/vorn.webp'),Image.open(D+'feuer/weit/vorn.webp'));print('vorn',d);i.save(Z+'feuer/vorn.webp',quality=90,method=6)
n,w=(Image.open(D+'feuer/'+f) for f in('licht.jpg','weit/licht.jpg'));o=Image.new('L',n.size)
for y in(0,1):
    for x in range(4):
        q=lambda t:t.crop((x*t.width//4,y*t.height//2,(x+1)*t.width//4,(y+1)*t.height//2))
        i,d=misch(q(n),q(w));print('licht',x,y,round(d,2));o.paste(i,(x*n.width//4,y*n.height//2))
o.save(Z+'feuer/licht.jpg',quality=88,optimize=True)
