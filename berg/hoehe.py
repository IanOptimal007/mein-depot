import numpy as np,cv2,subprocess,time
W,H=2200,1700;X0,X1,Y0,Y1=-520,520,70,870
x=np.linspace(X0,X1,W,dtype=np.float32)[None].repeat(H,0);y=np.linspace(Y0,Y1,H,dtype=np.float32)[:,None].repeat(W,1)
R=np.random.default_rng(41)
O=[0]
def ns(x,y,f):
    O[0]+=1;th=O[0]*1.13;c,q=np.cos(th),np.sin(th);x,y=x*c-y*q,x*q+y*c
    an=R.random((256,256),np.float32)*6.2832;gx=np.cos(an);gy=np.sin(an);u=np.mod(x*f+37.3,256).astype(np.float32);v=np.mod(y*f+11.7,256).astype(np.float32)
    i=np.minimum(np.floor(u),255).astype(int);j=np.minimum(np.floor(v),255).astype(int);a=u-i;b=v-j;i1=(i+1)%256;j1=(j+1)%256
    A=a*a*a*(a*(a*6-15)+10);B=b*b*b*(b*(b*6-15)+10);D=lambda jj,ii,p,r:gx[jj,ii]*p+gy[jj,ii]*r
    n=(D(j,i,a,b)*(1-A)+D(j,i1,a-1,b)*A)*(1-B)+(D(j1,i,a,b-1)*(1-A)+D(j1,i1,a-1,b-1)*A)*B
    return np.clip(.5+n*.72,0,1).astype(np.float32)
wx=x+46*(ns(x,y,.011)-.5)+16*(ns(x,y,.035)-.5);wy=y+46*(ns(x,y,.011)-.5)+16*(ns(x,y,.035)-.5)
r=np.zeros_like(x);a=1;f=.0075;w=1;t=0
for i in range(8):
    n=1-np.abs(ns(wx,wy,f)*2-1)*1.25;n=n*np.abs(n);r+=a*n*w;t+=a;w=np.clip(n*1.7,0,1);a*=.5;f*=2.03
r/=t
def G(cx,cy,sx,sy,h,p=1.0):
    d=np.sqrt(((wx-cx)/sx)**2+((wy-cy)/sy)**2);return h*np.exp(-d**1.35*p)
# Talachse leicht nach rechts gebogen, Flanken links und rechts, Hauptmassiv hinten
ax=8+.10*(y-70)-18*np.sin((y-70)/150);d=np.abs(wx-ax);b=np.clip((y-90)/330,0,1)
fl=(1-np.exp(-(np.clip(d-26-.06*(y-70),0,None)/95)**1.35))*(26+66*b)
big=np.maximum.reduce([G(-62,560,95,80,128),G(38,690,80,90,142),G(-215,470,95,85,112),G(170,520,90,80,112),G(300,600,110,90,128),G(-360,620,120,90,125),G(120,800,70,60,118),G(-140,790,90,70,142)])
env=np.maximum(fl,big*.92)
h=env*(.52+.86*r)+3*r-4
h=h.astype(np.float32);h.tofile('a.raw');t0=time.time();run=lambda *a:subprocess.check_call([str(x) for x in a])
run('./ero',W,H,1500000,'a.raw','b.raw');run('./therm',W,H,200,'0.55','b.raw')
e=np.fromfile('b.raw',np.float32).reshape(H,W);st=np.clip((e-14)/50,0,1);zu=np.zeros_like(e);a=1
for f in(.021,.044,.09,.19):
    n=1-np.abs(ns(wx+.6*wy*0,wy,f)*2-1)*1.3;zu+=a*(n*np.abs(n)-.45);a*=.52
k=np.sin(e*.42+5*ns(x,y,.02))*.9;(e+st*(zu*13+k)).astype(np.float32).tofile('b.raw')
run('./ero',W,H,420000,'b.raw','b.raw');run('./therm',W,H,14,'0.85','b.raw')
print('Erosion',time.time()-t0)
e=np.fromfile('b.raw',np.float32).reshape(H,W);e=cv2.GaussianBlur(e,(0,0),.7);e=np.clip(e,-6,200);print(np.isnan(e).sum(),e.min(),e.max())
np.save('h.npy',e)
gy,gx=np.gradient(e,(Y1-Y0)/H,(X1-X0)/W);sh=np.clip((gx*.6-gy*.5+.75)/np.sqrt(1+gx*gx+gy*gy),0,1.3)/1.3
cv2.imwrite('/tmp/h.png',cv2.resize((sh*255).astype(np.uint8)[::-1],(1100,850),interpolation=cv2.INTER_AREA))
