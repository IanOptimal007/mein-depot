import numpy as np,sys,cv2
# Himmel getrennt berechnet und hinter das Bild gelegt
J={'morgen-ruhig':((62,122,190),(150,180,215),(250,200,170),(255,222,190),.98),'mittag-ruhig':((34,104,190),(84,152,220),(160,205,240),(255,250,240),-.4),
'abend-ruhig':((70,74,132),(158,112,146),(246,158,122),(255,206,150),.02),'nacht-ruhig':((9,17,44),(17,32,72),(42,70,122),(170,195,235),.8),
'morgen-bewegt':((84,98,122),(122,132,152),(182,176,182),(205,200,205),.9),'mittag-bewegt':((84,104,132),(120,140,164),(178,192,206),(206,214,222),.2),
'abend-bewegt':((62,58,92),(108,88,118),(176,130,140),(205,160,155),.1),'nacht-bewegt':((15,21,36),(24,33,54),(44,58,84),(64,78,106),.7)}
def fbm(h,w,sx,sy,o,seed):
    r=np.random.default_rng(seed);v=np.zeros((h,w),np.float32);a=1;s=0
    for i in range(o):
        gw=max(3,int(w/sx*2**i)+3);gh=max(3,int(h/sy*2**i)+3);n=cv2.resize(r.random((gh,gw),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);v+=a*n;s+=a;a*=.52
    return v/s
def comp(j,src,out,q=93):
    im=cv2.imread(src,cv2.IMREAD_UNCHANGED);h,w=im.shape[:2];o,m,u,sun,sx=J[j];k=w/1000
    y=np.linspace(0,1,h,dtype=np.float32)[:,None];t=np.clip(y/.56,0,1);A,B,C=[np.array(c[::-1],np.float32) for c in(o,m,u)]
    sk=np.where(t[...,None]<.5,A+(B-A)*(t[...,None]*2),B+(C-B)*(t[...,None]*2-1));sk=np.repeat(sk,w,1)
    xx,yy=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1.45,h));L=np.array(sun[::-1],np.float32)
    if 'ruhig' in j:
        d=np.hypot((xx-sx),(yy-(.66 if j[0]!='n' else .3))*1.25);g=np.exp(-(d/.42)**2)*(.62 if j[0] in'ma' and j!='mittag-ruhig' else .0);sk=sk*(1-g[...,None])+L*g[...,None]
        n=fbm(h,w,620*k,85*k,6,11);sh=fbm(h,w,900*k,260*k,3,5);c=np.clip((n-.50)*4.2,0,1)*np.clip((sh-.40)*4,0,1)*np.clip((yy-.34)*5,0,1)*np.clip((.86-yy)*5,0,1)
        cc=np.array({'morgen-ruhig':(255,226,208),'mittag-ruhig':(255,255,255),'abend-ruhig':(255,170,140),'nacht-ruhig':(70,92,140)}[j][::-1],np.float32);c=(c*(.75 if j[0]!='n' else .4))[...,None];sk=sk*(1-c)+cc*c
    else:
        n=fbm(h,w,420*k,190*k,7,21);n2=np.roll(n,(int(-16*k),int((14 if sx<.5 else -14)*k)),(0,1));c=np.clip((n-.40)*4.5,0,1);li=np.clip(.52+(n-n2)*5.5-(n-.5)*1.1,0,1)
        fade=np.clip((yy-.30)*3.4,.0,1);dk=np.array(o[::-1],np.float32)*.86;cc=dk+(L-dk)*li[...,None];c=(c*fade*.88)[...,None];sk=sk*(1-c)+cc*c
        hz=np.clip((yy-.62)*4,0,1)[...,None]*.55;sk=sk*(1-hz)+C*hz
    if j=='nacht-ruhig':
        r=np.random.default_rng(3);S=np.zeros((h,w),np.float32)
        for _ in range(260):
            x,y_,b=r.random()*w,r.random()**1.3*h*.55,r.random()**3;cv2.circle(S,(int(x*8),int(y_*8)),int((.55+b*1.0)*k*8),float(.25+.75*b),-1,cv2.LINE_AA,3)
        S=np.maximum(S,cv2.GaussianBlur(S,(0,0),2.2*k)*.8);sk=sk+S[...,None]*200
    a=im[...,3:].astype(np.float32)/255;f=sk*(1-a)+im[...,:3].astype(np.float32)*a if False else sk*(1-a)+im[...,:3].astype(np.float32)*a
    f+=np.random.default_rng(1).normal(0,.7,f.shape);cv2.imwrite(out,np.clip(f,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_OPTIMIZE,1])
if __name__=='__main__':
    for j in sys.argv[1:]:comp(j,f'r/{j}.png',f'r/{j}.jpg')
