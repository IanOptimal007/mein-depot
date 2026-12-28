"""Das Dorf im Hintergrund. Ausgefuehrt mit exec in tal_w.py. Nutzt mat, box, cyl, ball, snowmesh, gh, C ...
HAEUSER sind die gebauten Haeuser, PLAETZE die freien Stellen fuer spaetere Haeuser (x, y, Drehung).
Ein neues Haus entsteht, indem eine Zeile aus PLAETZE nach HAEUSER wandert. Vom Handy aus sieht man nur, was links vom Haus liegt: x/(y+17.2) zwischen -.25 und -.12."""
#        x     y    dreh  breit tief  hoch  Massstab Putz Laeden
HAEUSER=[(-8.9,12.0,.45,3.2,2.4,1.7,.92,0,0),(-11.6,13.4,-.3,3.0,2.3,1.6,.95,1,1),(-14.2,11.4,.35,3.4,2.4,1.7,.90,2,2),(-10.2,17.2,.10,3.0,2.3,1.6,1.0,1,0),(-16.4,15.6,-.2,3.2,2.4,1.7,1.0,0,1),(-5.75,15.2,-.38,3.0,2.3,1.6,.92,2,1)]
KIRCHE=(-7.1,22.6,.42,1.12)
PLAETZE=[(-6.3,9.6,.25),(-4.4,19.4,-.2),(-11.9,8.6,.1),(-15.6,8.0,.3),(-13.4,19.4,.35),(-9.9,6.2,-.15)]
exec(open('/home/claude/blend/baukasten.py').read().split("if __name__")[0])   # was in welcher Stufe dazukommt
NEU_H=[q[1] for q in bis(BAUTEN)]
def im_dorf(x,y):return any(math.hypot(x-q[0],y-q[1])<2.7 for q in HAEUSER+PLAETZE+NEU_H) or any(math.hypot(x-q[2],y-q[3])<1.3 for q in bis(DINGE)) or any(math.hypot(x-q[1],y-q[2])<.9 for q in bis(LEUTE)) or (STUFE>=PLATZ[0] and math.hypot(x-PLATZ[1],y-PLATZ[2])<PLATZ[3]) or math.hypot(x-KIRCHE[0],y-KIRCHE[1])<4.6
VW=mat('dorffenster',(.05,.06,.08),.2,emit=(1,.45,.12))
WALLS=[mat('putz%d'%i,a,.88,.04,bump=[(26,.25),(4,.2)],col2=b,noise_scale=2.2) for i,(a,b) in enumerate((((.62,.57,.49),(.74,.70,.62)),((.60,.47,.31),(.70,.57,.40)),((.54,.50,.47),(.66,.62,.58))))]
KW=mat('kirchputz',(.68,.65,.59),.88,.0,bump=[(26,.25),(3,.2)],col2=(.80,.77,.71),noise_scale=1.6)
BRETT=mat('brett',(.115,.058,.030),.8,.18,bump=[(9,.5)],col2=(.21,.115,.06),noise_scale=4,stretch=(6,6,.7))
LAEDEN=[mat('laden%d'%i,c,.6,.1) for i,c in enumerate(((.05,.12,.075),(.24,.045,.030),(.06,.10,.17)))]
SPITZE=mat('turmdach',(.055,.050,.055),.7,.0,bump=[(18,.6)],col2=(.10,.085,.085),noise_scale=9)
GOLD=mat('gold',(.80,.52,.14),.28);GOLD.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1;UHR=mat('uhr',(.86,.84,.78),.5)
def verweht(E,x,y,rz,s,stellen):
    """Schneewehen an den Mauern, jede auf der Hoehe des Hangs an ihrer Stelle"""
    c,q=math.cos(rz)*s,math.sin(rz)*s;ob=[]
    for a,b,(u,v,w) in stellen:X=x+c*a-q*b;Y=y+q*a+c*b;ob.append(('s',(u*s,v*s,w*s),(X,Y,gh(X,Y)+.01),(0,0,rz)))
    snowmesh(ob,.05,5,.04)
def bogen(w,h,d,m,n=9):
    """stehendes Fenster mit rundem Bogen, Mitte unten bei 0, schaut nach -y"""
    p=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(t),h-w/2+w/2*math.sin(t)) for t in np.linspace(0,math.pi,n)];bm=bmesh.new();f=[bm.verts.new((x,-d/2,z)) for x,z in p];g=[bm.verts.new((x,d/2,z)) for x,z in p];bm.faces.new(f);bm.faces.new(g[::-1])
    for i in range(len(p)):k=(i+1)%len(p);bm.faces.new((f[i],g[i],g[k],f[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return add(bm2(bm),'bg',m,smooth=False)
def setz(o,p,rz,E):o.parent=E;o.location=p;o.rotation_euler=(0,0,rz);return o
def bogenfenster(E,p,rz,w=.30,h=.74,m=None):
    c,s=math.cos(rz),math.sin(rz);v=lambda t:(p[0]+s*t,p[1]-c*t,p[2])
    setz(bogen(w+.13,h+.11,.07,STONE),(v(.0)[0],v(.0)[1],p[2]-.045),rz,E);setz(bogen(w,h,.05,m or VW),v(.035),rz,E)
    if m is None:
        for dx,sz,z in((0,(.022,.03,h-.03),h/2),(0,(w,.03,.022),h*.38),(0,(w,.03,.022),h*.68)):box(sz,(v(.062)[0],v(.062)[1],p[2]+z),TRIM,E,(0,0,rz),bev=0)
    snowmesh([('b',(w+.14,.12,.05),(v(.05)[0],v(.05)[1],p[2]-.03),(0,0,rz))],.022,3,0,E)
def fenster(E,p,rz,w,h,lad):
    c,s=math.cos(rz),math.sin(rz);f=lambda u,t,z:(p[0]+c*u+s*t,p[1]+s*u-c*t,p[2]+z)
    box((w,.05,h),f(0,.0,0),VW,E,(0,0,rz),bev=0)
    for q in(-1,1):box((.05,.09,h+.10),f(q*(w/2+.02),.01,0),TRIM,E,(0,0,rz),bev=0);box((w+.10,.09,.05),f(0,.01,q*(h/2+.02)),TRIM,E,(0,0,rz),bev=0)
    box((.022,.03,h),f(0,.03,0),TRIM,E,(0,0,rz),bev=0);box((w,.03,.022),f(0,.03,.03),TRIM,E,(0,0,rz),bev=0)
    if lad:
        for q in(-1,1):box((w*.46,.03,h+.06),f(q*(w*.75+.05),.02,0),lad,E,(0,0,rz),bev=0)
    snowmesh([('s',(w/2+.08,.08,.045),f(0,.05,-h/2-.02),(0,0,rz))],.022,3,0,E)
def giebel(E,w,h,d,p,m,dick):
    """Dreieck an beiden Enden (x = +-w/2)"""
    for q in(-1,1):
        bm=bmesh.new();a=[(-d/2,h),(d/2,h),(0,h+d/2*math.tan(p))];f=[bm.verts.new((q*(w/2-.03),y,z)) for y,z in a];g=[bm.verts.new((q*(w/2+dick),y*1.02,z)) for y,z in a];bm.faces.new(f);bm.faces.new(g[::-1])
        for i in range(3):k=(i+1)%3;bm.faces.new((f[i],g[i],g[k],f[k]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);add(bm2(bm),'gi',m,par=E,smooth=False)
def dachschnee(E,w,h,d,p,ueb,dick,vox=.05):
    ry=(d/2+ueb)/math.cos(p);t=h+d/2*math.tan(p);ob=[]
    for sg in(-1,1):
        c=(0,sg*(d/2+ueb)/2,t-(d/2+ueb)/2*math.tan(p));box((w,ry,.07),c,ROOF,E,(-sg*p,0,0))
        for q in(-1,1):box((.05,ry+.02,.15),(q*w/2,c[1],c[2]-.02),BRETT,E,(-sg*p,0,0),bev=0)
        for k in range(7):box((.06,ry,.07),(-w/2+.12+k*(w-.24)/6,c[1],c[2]-.06),BRETT,E,(-sg*p,0,0),bev=0)
        n=Vector((0,sg*math.sin(p),math.cos(p)))*(dick/2+.03);ob.append(('b',(w+.05,ry+.06,dick),(0,c[1]+n.y,c[2]+n.z),(-sg*p,0,0)))
        for k in range(int(w*4)):ob.append(('s',(.17,.10,random.uniform(.07,.13)),(-w/2+.1+k*(w-.2)/(int(w*4)-1),sg*(d/2+ueb+.03),t-(d/2+ueb+.03)*math.tan(p)+.06),(0,0,0)))
        for k in range(6):
            u=random.uniform(.15,.85);ob.append(('s',(random.uniform(.25,.5),random.uniform(.2,.35),.07),(random.uniform(-.42,.42)*w,sg*u*(d/2+ueb),t-u*(d/2+ueb)*math.tan(p)+dick+.02),(-sg*p,0,0)))
    ob.append(('s',(w/2+.02,.2,.13),(0,0,t+dick*.8),(0,0,0)));snowmesh(ob,vox,7,.045,E,dscale=.5);return t
def dorfhaus(x,y,rz,w,d,h,s,pu,la):
    E=bpy.data.objects.new('dh',None);C.objects.link(E);E.location=(x,y,gh(x,y)-.12);E.rotation_euler=(0,0,rz);E.scale=(s,s,s);P=WALLS[pu];L=LAEDEN[la];eg=h*.62;p=.74
    box((w,d,eg),(0,0,eg/2),P,E,bev=.02);box((w+.05,d+.05,1.24),(0,0,-.38),STONE,E);box((w+.03,d+.03,h-eg+.04),(0,0,(h+eg)/2),BRETT,E,bev=0)
    n=int((w+.05)/.17)
    for k in range(n+1):box((.028,.02,h-eg),(-w/2+k*w/n,-d/2-.025,(h+eg)/2),BRETT,E,bev=0)
    box((w+.12,d+.12,.07),(0,0,eg),BRETT,E);giebel(E,w,h,d,p,BRETT,.02);t=dachschnee(E,w+.62,h,d,p,.34,.20)
    m=max(2,int(w/1.0));tu=m//2
    for k in range(m):
        u=-w/2+(k+.5)*w/m
        if k==tu:
            box((.42,.07,.82),(u,-d/2-.02,.52),L,E);box((.52,.05,.92),(u,-d/2-.005,.54),TRIM,E,bev=0);box((.75,.34,.05),(u,-d/2-.16,1.02),BRETT,E,(.25,0,0),bev=0);snowmesh([('b',(.78,.36,.08),(u,-d/2-.17,1.08),(.25,0,0))],.03,4,.01,E)
        else:fenster(E,(u,-d/2-.02,eg*.62),0,.36,.42,L)
        fenster(E,(u,-d/2-.05,eg+(h-eg)*.56),0,.30,.32,None)
    for q in(-1,1):
        fenster(E,(q*(w/2+.02),-.42,eg*.62),q*math.pi/2,.34,.42,L);fenster(E,(q*(w/2+.02),.42,eg*.62),q*math.pi/2,.34,.42,L);fenster(E,(q*(w/2+.05),0,h+.30),q*math.pi/2,.34,.36,L)
        # Balkon am Giebel
        X=q*(w/2+.20);box((.42,d*.86,.05),(X,0,h-.10),BRETT,E);box((.045,d*.86,.05),(X+q*.19,0,h+.22),BRETT,E,bev=0)
        for k in range(12):box((.022,.05,.28),(X+q*.19,-d*.42+k*d*.84/11,h+.07),BRETT,E,bev=0)
        snowmesh([('s',(.05,d*.43,.035),(X+q*.19,0,h+.26),(0,0,0))],.022,3,.008,E)
    cx=w*.25;box((.32,.32,1.0),(cx,.25,t-.02),STONE,E);box((.40,.40,.06),(cx,.25,t+.48),STONE,E);snowmesh([('s',(.21,.21,.10),(cx,.25,t+.53),(0,0,0))],.03,3,0,E)
    verweht(E,x,y,rz,s,[(q*w/3,-d/2-.08,(.5,.22,.16)) for q in(-1.3,-.7,1.3)]+[(q*(w/2+.08),u,(.22,.5,.16)) for q in(-1,1) for u in(-.7,.1,.8)])
def kirche(x,y,rz,s):
    """Dorfkirche: Turm vorn links, Schiff dahinter, runde Fenster, Uhr und Glockenstube"""
    E=bpy.data.objects.new('ki',None);C.objects.link(E);E.location=(x,y,gh(x,y)-.12);E.rotation_euler=(0,0,rz);E.scale=(s,s,s)
    # Schiff laeuft nach +x, Turm bei x=0
    L,B,Hh=3.3,2.15,1.95;F=bpy.data.objects.new('ks',None);C.objects.link(F);F.parent=E;F.location=(L/2+.45,0,0)
    box((L,B,Hh),(0,0,Hh/2),KW,F,bev=.02);box((L+.08,B+.08,1.32),(0,0,-.34),STONE,F);box((L+.08,B+.08,.08),(0,0,Hh-.03),STONE,F);giebel(F,L,Hh,B,.92,KW,.0);dachschnee(F,L+.34,Hh,B,.92,.24,.19)
    for k in range(3):bogenfenster(F,(-L/2+.72+k*.95,-B/2-.01,.70),0,.34,.92)
    for k in range(4):box((.17,.26,1.35),(-L/2+.25+k*.95,-B/2-.10,.67),STONE,F);snowmesh([('s',(.11,.17,.06),(-L/2+.25+k*.95,-B/2-.12,1.37),(0,0,0))],.028,3,0,F)
    bogenfenster(F,(L/2+.01,0,.85),math.pi/2,.40,1.05)
    T=1.34;h=4.35;box((T,T,h),(0,0,h/2),KW,E,bev=.02);box((T+.12,T+.12,1.40),(0,0,-.3),STONE,E)
    for z in(1.75,3.05,h):box((T+.12,T+.12,.09),(0,0,z),STONE,E)
    for a,b in((-1,-1),(1,-1),(-1,1),(1,1)):
        for k in range(14):box((.17 if k%2 else .24,.24 if k%2 else .17,.20),(a*(T/2-.06),b*(T/2-.06),.5+k*.27),STONE,E,bev=.01)
    for rz_,dx,dy in((0,0,-1),(math.pi/2,1,0),(-math.pi/2,-1,0)):
        O=lambda t,z:(dx*(T/2+t),dy*(T/2+t),z)
        for u in(-.25,.25):
            q=(dx*(T/2+.0)+abs(dy)*u,dy*(T/2+.0)+abs(dx)*u,3.28);bogenfenster(E,q,rz_,.27,.76,BLK)
            for k in range(5):box((.26,.035,.05),(q[0]+dx*.07,q[1]+dy*.07,3.36+k*.11),BRETT,E,(.5 if not dx else 0,0,rz_),bev=0)
        c=O(.03,2.42);R_=(math.pi/2,0,rz_);cyl(.40,.05,O(.01,2.42),STONE,E,R_,seg=32);cyl(.345,.05,c,UHR,E,R_,seg=32)
        for k in range(12):
            w=k*math.pi/6;p=.285;z=math.cos(w)*p;t=math.sin(w)*p;l=.075 if k%3==0 else .045;box((.018,.02,l),(c[0]+dx*.028+abs(dy)*t,c[1]+dy*.028+abs(dx)*t,c[2]+z),BLK,E,(0,w,0) if abs(dy) else (-w,0,rz_),bev=0)
        for w,l,b in((-1.0,.16,.030),(.95,.24,.020)):   # Zeiger, zehn nach zehn
            t=math.sin(w)*l/2;z=math.cos(w)*l/2;box((b,.02,l),(c[0]+dx*.040+abs(dy)*t,c[1]+dy*.040+abs(dx)*t,c[2]+z),BLK,E,(0,w,0) if abs(dy) else (-w,0,0),bev=0)
    bogenfenster(E,(0,-T/2,1.02),0,.24,.60);setz(bogen(.60,1.05,.10,STONE),(0,-T/2-.02,.0),0,E);setz(bogen(.46,.95,.06,DOOR),(0,-T/2-.07,.0),0,E)
    # Helm: unten viereckig ausschwingend, oben achteckig spitz
    bm=bmesh.new();ri=[];ST=((T/2+.17,0,0),(T/2-.02,.26,.25),(T/2-.16,.62,.75),(T/2-.30,1.20,1),(.17,2.35,1),(.02,3.05,1))
    for r,z,ac in ST:
        q=[]
        for k in range(8):
            a=math.pi/8+k*math.pi/4;ox,oy=math.cos(a)*r*1.08,math.sin(a)*r*1.08;qx=max(-r,min(r,ox*1.42));qy=max(-r,min(r,oy*1.42));q.append(bm.verts.new((qx*(1-ac)+ox*ac,qy*(1-ac)+oy*ac,z)))
        ri.append(q)
    for a,b in zip(ri,ri[1:]):
        for k in range(8):bm.faces.new((a[k],a[(k+1)%8],b[(k+1)%8],b[k]))
    bm.faces.new(ri[-1]);bm.faces.new(ri[0][::-1]);he=add(bm2(bm),'helm',SPITZE,(0,0,h+.04),par=E,smooth=False)
    # Schnee liegt nur stellenweise auf dem steilen Helm: Kopie der Flaechen, durch Rauschen ausgeduennt
    bm=bmesh.new();rr=random.Random(4);n=46;m=48
    def ru(z):
        for (r0,z0,_),(r1,z1,_) in zip(ST,ST[1:]):
            if z<=z1:return r0+(r1-r0)*(z-z0)/(z1-z0)
        return .02
    sn=[]
    for i in range(260):
        z=3.0*rr.random()**1.5+.03;a=rr.uniform(0,6.283);
        if noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,z*1.1+5)))<-.02 and z>.35:continue
        r=ru(z)*1.03;l=rr.uniform(.10,.20)*(1-.2*z);sn.append(('s',(l*.8,l*.8,l*.75),(math.cos(a)*(r-l*.42),math.sin(a)*(r-l*.42),z),(0,0,0)))
    sn+=[('b',(T+.30,.16,.10),(0,q*(T/2+.09),.09),(0,0,0)) for q in(-1,1)]+[('b',(.16,T+.30,.10),(q*(T/2+.09),0,.09),(0,0,0)) for q in(-1,1)]
    snowmesh([(k,a,(b[0],b[1],b[2]+h+.04),c) for k,a,b,c in sn],.032,5,.015,E,dscale=.15)
    z=h+3.06;ball(.085,(0,0,z),GOLD,E);box((.035,.035,.50),(0,0,z+.30),GOLD,E,bev=0);box((.25,.035,.035),(0,0,z+.36),GOLD,E,bev=0)
    verweht(E,x,y,rz,s,[(q,-T/2-.12,(.5,.25,.16)) for q in(-.7,.8)]+[(L*.35*k+.9,-B/2-.22,(.55,.24,.16)) for k in range(4)])
def laterne(x,y):
    z=gh(x,y);cyl(.035,1.45,(x,y,z+.68),IRON,seg=8,r2=.024);cyl(.07,.16,(x,y,z+.05),IRON,seg=8,r2=.04);box((.15,.15,.21),(x,y,z+1.52),VW,bev=.01)
    for a in(-1,1):
        for b in(-1,1):box((.02,.02,.24),(x+a*.08,y+b*.08,z+1.52),IRON,bev=0)
    cyl(.15,.10,(x,y,z+1.68),IRON,r2=.02,seg=4,rot=(0,0,math.pi/4));ball(.09,(x,y,z+1.72),SN,sc=(1,1,.5))
def dach_klein(E,b,t,z,m=None):
    """Kleines Satteldach auf zwei oder vier Pfosten, First laeuft nach x"""
    p=.62
    for q in(-1,1):
        L=(t/2+.12)/math.cos(p);c=(t/2+.12)/2;box((b+.24,L,.035),(0,q*c,z+(t/2)*math.tan(p)-c*math.tan(p)+.06),m or BRETT,E,(-q*p,0,0),bev=.004)
    f=z+(t/2)*math.tan(p)+.09;snowmesh([('b',(b+.24,L,.09),(0,q*c,f-c*math.tan(p)+.03),(-q*p,0,0)) for q in(-1,1)],.03,5,.02,E)
def ding(was,x,y,rz):
    """Kleine Dinge im Dorf, auf dem Boden und in jeder Jahreszeit brauchbar (Schnee liegt nur im Winter darauf)"""
    E=bpy.data.objects.new('di',None);C.objects.link(E);E.location=(x,y,gh(x,y));E.rotation_euler=(0,0,rz);r=random.Random(int(x*100+y*10))
    if was=='brunnen':
        for l in range(4):
            for k in range(11):a=(k+.5*(l%2))*6.283/11;box((.20,.13,.125),(.36*math.cos(a),.36*math.sin(a),-.02+l*.125),STONE,E,(r.uniform(-.05,.05),r.uniform(-.05,.05),a+math.pi/2),bev=.025)
        cyl(.29,.02,(0,0,.30),VW,E,seg=24)
        for q in(-1,1):box((.07,.07,1.25),(q*.42,0,.62),BRETT,E,bev=.01)
        cyl(.045,.80,(0,0,.98),LOG,E,(0,math.pi/2,0),seg=10,cap=CUT);cyl(.008,.38,(.06,0,.78),IRON,E,seg=6);cyl(.075,.13,(.06,0,.55),LOG,E,r2=.09,seg=12);dach_klein(E,.95,.75,1.20)
        snowmesh([('s',(.12,.07,.035),(.36*math.cos(a),.36*math.sin(a),.43),(0,0,a+1.57)) for a in np.linspace(0,5.7,10)],.02,3,.01,E)
    if was=='stand':
        for q in(-1,1):
            for v in(-1,1):box((.06,.06,1.30 if v<0 else 1.45),(q*.62,v*.34,.65),BRETT,E,bev=.008)
        box((1.36,.50,.05),(0,-.16,.70),BRETT,E);box((1.30,.03,.55),(0,-.38,.42),LAEDEN[r.randrange(3)],E)
        for i in range(7):   # Tuch aus gewebten Bahnen, haengt vorn leicht durch
            box((.20,.98,.022),(-.60+i*.20,-.02,1.42),LAEDEN[1] if i%2 else TRIM,E,(.16,0,0),bev=.004);box((.20,.018,.13),(-.60+i*.20,-.51,1.28),LAEDEN[1] if i%2 else TRIM,E,bev=.004)
        for i in range(4):
            X=-.48+i*.32;box((.26,.30,.09),(X,-.18,.77),LOG,E,bev=.01)
            for k in range(7):ball(r.uniform(.030,.042),(X+r.uniform(-.09,.09),-.18+r.uniform(-.10,.10),.84),LAEDEN[(1,0,1,2)[i]] if i<3 else CUT,E)
        snowmesh([('b',(1.42,.98,.06),(0,-.02,1.47),(.16,0,0))],.03,5,.02,E)
    if was=='holzstoss':
        for l in range(6):
            for k in range(11-(l%2)):cyl(r.uniform(.050,.062),.42,(-.62+k*.122+(l%2)*.06,0,.07+l*.105),LOG,E,(math.pi/2,0,r.uniform(-.03,.03)),cap=CUT,seg=11)
        for q in(-1,1):box((.06,.06,.80),(q*.74,0,.38),BRETT,E,bev=.008)
        dach_klein(E,1.45,.55,.74)
    if was=='bank':
        for z,v,a in((.36,-.07,0),(.36,.07,0),(.56,.17,1.35),(.70,.19,1.35)):box((1.05,.12,.035),(0,v,z),BRETT,E,(a,0,0),bev=.008)
        for q in(-1,1):box((.06,.32,.34),(q*.42,.02,.17),STONE,E);box((.045,.05,.42),(q*.42,.20,.55),BRETT,E,(-.12,0,0))
        snowmesh([('b',(1.0,.24,.05),(0,0,.41),(0,0,0))],.025,4,.015,E)
    if was=='karren':
        for q in(-1,1):
            cyl(.30,.05,(q*.36,0,.30),BRETT,E,(0,math.pi/2,0),seg=20);cyl(.07,.09,(q*.36,0,.30),IRON,E,(0,math.pi/2,0),seg=10);box((.06,1.75,.06),(q*.27,-.25,.42),BRETT,E);box((.03,1.05,.22),(q*.29,.10,.56),LOG,E)
        box((.56,1.05,.04),(0,.10,.46),BRETT,E)
        for k in range(9):cyl(.06,.85,(-.18+(k%4)*.125,.10,.54+(k//4)*.11),LOG,E,(math.pi/2,0,0),cap=CUT,seg=10)
    if was=='baum':   # Dorfbaum: im Winter Tanne mit Lichtern, sonst liest tal_s.py hier eine Linde ein
        o=bpy.data.objects.new('db',None);o.instance_type='COLLECTION';b=[q for q in bpy.data.objects if q.instance_type=='COLLECTION' and q.instance_collection];o.instance_collection=b[0].instance_collection if b else None;C.objects.link(o);o.location=E.location;o.scale=(.62,.62,.62)
def stufe_bauen():
    for _,h in bis(BAUTEN):dorfhaus(*h)
    for _,w,x,y,rz in bis(DINGE):ding(w,x,y,rz)
def dorf_bauen():
    for q in HAEUSER:dorfhaus(*q)
    stufe_bauen()
    kirche(*KIRCHE)
    for p in((-10.2,10.4),(-12.8,10.8),(-7.6,13.4),(-5.3,18.2),(-4.9,12.2)):laterne(*p)
    # Auf jedem freien Platz liegen erst ein paar Balken unter Schnee
    for i,(x,y,rz) in enumerate(PLAETZE):
        z=gh(x,y);c,s=math.cos(rz),math.sin(rz)
        if i in(0,2) and STUFE<2:
            for k in range(5):cyl(.075,1.6,(x-s*(k%3-1)*.17,y+c*(k%3-1)*.17,z+.08+(k//3)*.14),LOG,rot=(0,math.pi/2,rz),cap=CUT,seg=10)
            snowmesh([('s',(.75,.26,.06),(x,y,z+.30),(0,0,rz))],.03,5,.02)
