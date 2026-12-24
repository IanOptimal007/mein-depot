import cv2,sky,numpy as np,os,sys
from PIL import Image
O='/mnt/user-data/outputs/leben/';os.makedirs(O,exist_ok=True);A='/home/claude/app4/bilder/winter/leben/'
R={'licht':(180,740,.55,.86),'kasten':(360,240,.70,.90),'brief':(360,240,.70,.90)};F={'licht':'licht','kasten':'box','brief':'brief'}
for j in sky.J:
  if not all(os.path.exists(f'extra/{F[k]}-{j}.png') for k in R):continue
  g=cv2.imread(f'gross/{j}.png',-1);ref=cv2.imread(f'/home/claude/app4/bilder/winter/{j}.jpg')
  sky.comp(j,f'gross/{j}.png','/tmp/r.jpg',99);base=cv2.imread('/tmp/r.jpg')
  for k,(x0,w,y0,y1) in R.items():
    d=cv2.imread(f'extra/{F[k]}-{j}.png',-1);h=d.shape[0];Y=round(y0*1450);assert d.shape[1]==w,(d.shape,w)
    b=g.copy();b[Y:Y+h,x0:x0+w]=d;cv2.imwrite('/tmp/v.png',b);sky.comp(j,'/tmp/v.png','/tmp/v.jpg',99);v=cv2.imread('/tmp/v.jpg')
    p,q=v[Y:Y+h,x0:x0+w].astype(np.float32),base[Y:Y+h,x0:x0+w].astype(np.float32)
    df=cv2.GaussianBlur(np.abs(p-q).max(-1),(0,0),1.6);lo,hi=(2.2,8) if k=='licht' else (6,16);a=np.clip((df-lo)/(hi-lo),0,1);a=cv2.dilate(a,np.ones((3,3)));a=cv2.GaussianBlur(a,(0,0),1.3)
    e=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None])/14.;a*=np.clip(e,0,1)
    im=Image.fromarray(np.dstack([p[...,::-1].clip(0,255).astype('uint8'),(a*255).astype('uint8')]))
    for z in(O,A):im.save(f'{z}{k}-{j}.webp',quality=86)
  print(j)
