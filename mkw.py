s=open('tal_g.py').read()
A="grid(-7,7,-16.5,4,330,480,gh,SN,'vorn')"
s=s.replace("grid(-34,-7,-14,4,50,50,gh,SN,'l');grid(7,34,-14,4,50,50,gh,SN,'r')","")
s=s.replace(A,"""
PX,PY,PRX,PRY=-6.1,-1.9,2.05,1.25
def pond(x,y):
    a=math.atan2((y-PY)/PRY,(x-PX)/PRX);q=math.hypot((x-PX)/PRX,(y-PY)/PRY);return q/(1+.10*math.sin(a*3+1)+.06*math.sin(a*5+2))
_gh=gh
PZ=_gh(PX,PY)-.10
def gh(x,y):
    h=_gh(x,y)
    if abs(x-PX)<4 and abs(y-PY)<3:
        q=pond(x,y);t=min(1,max(0,(q-.92)/.75));t=t*t*(3-2*t);h=(PZ-.10)*(1-t)+h*t
        if .95<q<1.6:h+=.05*math.sin((q-.95)/.65*math.pi)
    return h
"""+A+"""
grid(-34,-7,-14,4,330,240,gh,SN,'l');grid(7,34,-14,4,330,240,gh,SN,'r');grid(-70,-34,-14,60,60,80,gh,SN,'ll');grid(34,70,-14,60,60,80,gh,SN,'rr')
EIS=mat('seeeis',(.10,.17,.24),.16,bump=[(1.3,.05),(14,.06)],col2=(.42,.52,.62),noise_scale=1.1)
""")
s=s.replace("grid(-62,62,46,104,430,210,mh,MR,'berge')","grid(-104,104,46,104,720,210,mh,MR,'berge')")
i=s.index("# ---------- Kamera, Licht")
s=s[:i]+"""
# ---------- Panorama: See, Dorf, mehr Wald
R2=random.Random(77)
bm=bmesh.new();bmesh.ops.create_circle(bm,cap_ends=True,segments=96,radius=1);bmesh.ops.scale(bm,vec=(PRX*1.25,PRY*1.25,1),verts=bm.verts);add(bm2(bm),'eis',EIS,(PX,PY,PZ),smooth=False)
snowmesh([('s',(R2.uniform(.2,.6),R2.uniform(.06,.15),.02),(PX+R2.uniform(-1.4,1.4),PY+R2.uniform(-.8,.8),PZ),(0,0,R2.uniform(-.2,.2))) for _ in range(9)],.03,6,.012,dscale=.3)
# Steg
sz=PZ+.22
for k in range(11):box((.62,.115,.035),(PX+.9,PY+PRY+.35-k*.135,sz),LOG,rot=(0,R2.uniform(-.02,.02),R2.uniform(-.03,.03)))
for k in(2,6,10):
    for q in(-1,1):cyl(.04,.62,(PX+.9+q*.27,PY+PRY+.35-k*.135,sz-.08),LOG,seg=9,wob=.004);snowmesh([('s',(.062,.062,.05),(PX+.9+q*.27,PY+PRY+.35-k*.135,sz+.25),(0,0,0))],.014,3,0)
snowmesh([('b',(.5,1.25,.05),(PX+.9,PY+PRY-.28,sz+.045),(0,0,0))]+[('s',(.2,.2,.05),(PX+.9+R2.uniform(-.12,.12),PY+PRY+.2-k*.25,sz+.07),(0,0,0)) for k in range(5)],.02,6,.018,dscale=.25)
# Schilf
for k in range(46):
    a=R2.uniform(1.6,3.9);q=R2.uniform(1.03,1.16);x=PX+math.cos(a)*PRX*q;y=PY+math.sin(a)*PRY*q;L_=R2.uniform(.35,.7);cyl(.007,L_,(x,y,gh(x,y)+L_/2-.03),CUT,rot=(R2.uniform(-.18,.18),R2.uniform(-.18,.18),0),seg=4)
    if k%3==0:cyl(.018,.12,(x,y,gh(x,y)+L_*.92),BARK,seg=6)
VW=mat('dorffenster',(.05,.06,.08),.2,emit=(1,.45,.12))
WALL=mat('putz',(.30,.22,.16),.85,.2,col2=(.42,.32,.24),noise_scale=2)
def hut(x,y,rz,w,d,h,s=1):
    E=bpy.data.objects.new('hut',None);C.objects.link(E);E.location=(x,y,gh(x,y)-.1);E.rotation_euler=(0,0,rz);E.scale=(s,s,s)
    box((w,d,h),(0,0,h/2),WALL,E,bev=.01);p=.78;ry=(d/2+.28)/math.cos(p);t=h+d/2*math.tan(p)
    for sg in(-1,1):box((w+.5,ry,.08),(0,sg*(d/2+.28)/2,t-(d/2+.28)/2*math.tan(p)),ROOF,E,(-sg*p,0,0))
    snowmesh([('b',(w+.6,ry+.1,.24),(0,sg*((d/2+.28)/2+.1),t-(d/2+.28)/2*math.tan(p)+.14),(-sg*p,0,0)) for sg in(-1,1)]+[('s',(w/2+.25,.2,.16),(0,0,t+.14),(0,0,0))],.06,6,.05,E,dscale=.6)
    for q in(-1,1):
        me=bmesh.new();vs=[me.verts.new((q*w/2,-d/2,h)),me.verts.new((q*w/2,d/2,h)),me.verts.new((q*w/2,0,t))];me.faces.new(vs);add(bm2(me),'g',WALL,(0,0,0),(0,0,0),E,smooth=False)
    for k in range(int(w/1.0)):box((.36,.06,.46),(-w/2+.6+k*1.0,-d/2-.01,h*.55),VW,E,bev=0)
    for q in(-1,1):
        box((.06,.34,.46),(q*w/2,-.35,h*.55),VW,E,bev=0);box((.06,.3,.36),(q*w/2,0,h+.45),VW,E,bev=0)
    box((.34,.34,1.0),(w*.25,.2,t+.15),STONE,E);return E
DORF=[(-8.9,12.0,.45,3.2,2.4,1.7,.92),(-11.6,13.4,-.3,3.0,2.3,1.6,.95),(-14.2,11.4,.35,3.4,2.4,1.7,.9),(-10.2,17.2,.1,3.0,2.3,1.6,1.0),(-16.4,15.6,-.2,3.2,2.4,1.7,1.0)]
for q in DORF:hut(*q)
# Kapelle
kx,ky=-13.4,19.4;E=bpy.data.objects.new('kap',None);C.objects.link(E);E.location=(kx,ky,gh(kx,ky)-.1);E.rotation_euler=(0,0,.35)
box((1.5,1.5,4.6),(0,0,2.3),WALL,E);cyl(1.12,2.9,(0,0,6.0),ROOF,E,rot=(0,0,math.pi/4),r2=.02,seg=4);snowmesh([('s',(1.0,1.0,.16),(0,0,4.75),(0,0,0))]+[('s',(.95*(1-t),.95*(1-t),.2),(0,0,4.7+2.9*t),(0,0,0)) for t in np.linspace(.05,.95,12)],.06,4,.03,E)
for z_ in(1.6,3.6):box((.4,.06,.7),(0,-.76,z_),VW,E,bev=0);box((.06,.4,.7),(.76,0,z_),VW,E,bev=0)
hut(kx+1.9,ky+1.6,.35,3.6,2.4,2.0,1.05)
for x,y,rz in((-10.2,10.4,0),(-12.8,10.8,0),(-9.9,14.6,0)):
    z=gh(x,y);cyl(.05,1.5,(x,y,z+.7),IRON,seg=7);ball(.17,(x,y,z+1.5),VW)
P2=[]
for _ in range(30000):
    y=R2.uniform(-7.5,42);lim=.70*(y+17.2)+3;x=R2.uniform(-lim,lim)
    if abs(x)<4+max(y,1)*.52+(.9 if y<6 else 0):continue
    if y<3 and abs(x)<5.0:continue
    if pond(x,y)<1.45:continue
    wk=x/(y+17.2)
    if -.52<wk<-.265 and y<20.5:continue
    if y<-3.4 and abs(x)<8.5:continue
    if any((x-q[0])**2+(y-q[1])**2<(2.9*q[6])**2 for q in DORF) or math.hypot(x-kx,y-ky)<3.6:continue
    if fb(x*.12,y*.12,2,9)<-.10 and y>9:continue
    if any((x-a)**2+(y-b)**2<(1.55+.02*max(y,0))**2 for a,b in P2):continue
    P2.append((x,y))
    if len(P2)>430:break
for i,(x,y) in enumerate(P2):put(R2.randrange(4),x,y,R2.uniform(.75,1.4),R2.random()*6.3)
for x,y,s_ in((6.2,-3.9,.5),(7.6,-1.4,.95),(9.9,-3.0,.8),(5.6,.9,.9),(-9.6,-2.6,.9),(-10.4,1.2,1.0),(-8.6,4.6,.42),(-6.9,6.6,.36)):put(R2.randrange(4),x,y,s_,R2.random()*6)
print('Baeume extra',len(P2),flush=True)
"""+s[i:]
# Bildausschnitt: Handybild ist x 0..1, Panorama von A bis B
s=s.replace("S.render.resolution_x=int(1000*SC);S.render.resolution_y=int(1450*SC)","A_,B_=-.8,1.75;S.render.resolution_x=int(1000*SC*(B_-A_));S.render.resolution_y=int(1450*SC);cam.shift_x=((A_+B_)/2-.5)*1000/1450")
s=s.replace("'nacht-bewegt':((35,45),(.5,.62,.9),.10,","'nacht-aus':((35,38),(.45,.62,1),.42,(.055,.12,.27),(.010,.026,.085),.75,(.050,.105,.225),0.0),\n'nacht-bewegt':((35,45),(.5,.62,.9),.10,",1)
s=s.replace("for M_,st in((WIN,2.3),(LAMP,7),(BULB,13)):","for M_,st in((WIN,2.3),(LAMP,7),(BULB,13),(VW,5)):")
s=s.replace("/home/claude/blend/gross/{j}.png","/home/claude/blend/weit/{j}.png")
s=s.replace("for i,(x,y) in enumerate(P):put(random.randrange(4),x,y,random.uniform(.8,1.35),random.random()*6.3)","for i,(x,y) in enumerate(P):\n    q_=(random.randrange(4),x,y,random.uniform(.8,1.35),random.random()*6.3)\n    if x<-6.9 and y<21 and x/(y+17.2)>-.52:random.uniform(.93,1.1);random.uniform(-.03,.03);random.uniform(-.03,.03);continue\n    put(*q_)")
open('tal_w.py','w').write(s)
s=open('tal_w.py').read().replace("\n;grid(","\ngrid(");open('tal_w.py','w').write(s)
