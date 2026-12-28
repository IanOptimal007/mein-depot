"""Gemauerter Schornstein aus Naturstein. Ausgefuehrt mit exec in tal_w.py und tal_s.py, nutzt mat, add, box, snowmesh, STONE, SN und H (das Haus).
Kern aus Moertel, darum einzelne behauene Steine in Lagen, versetzte Eckquader, oben offene Zugluft unter einer Abdeckplatte. Schnee liegt nur im Winter darauf (tal_s.py blendet SN aus)."""
MOER_=mat('kaminmoertel',(.20,.185,.165),.97,.05,bump=[(55,.5)]);RUSS=mat('russ',(.012,.011,.010),.95)
KST=[mat('kaminstein%d'%i,c,.88,.12,bump=[(26,.55),(7,.45)],col2=d,noise_scale=7) for i,(c,d) in enumerate((((.215,.205,.19),(.33,.315,.29)),((.25,.205,.15),(.36,.295,.215)),((.105,.11,.118),(.20,.205,.205)),((.31,.29,.255),(.22,.205,.18)),((.17,.125,.09),(.27,.20,.145))))]
def quader(a,o,m,par,rot=(0,0,0),saat=0,eckig=.30,rau=.13):
    """behauener Stein: gerade Flaechen, gebrochene Kanten, leicht unruhig"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=2);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=9,use_grid_fill=True);k=Vector((saat*3.1,saat*1.7,saat*.9))
    for v in bm.verts:
        c=v.co.normalized();q=Vector([math.copysign(abs(t)**eckig,t) for t in c]);f=max(abs(t) for t in q);q=q/f*(1-.10*(1-min(1,.0+f)));d=1+rau*noise.noise(v.co*1.5+k)+rau*.5*noise.noise(v.co*4.2+k);v.co=Vector((q.x*a[0]/2*d,q.y*a[1]/2*d,q.z*a[2]/2*d))
    return add(bm2(bm),'kst',m,o,rot,par)
def schornstein(x,y,z0,z1,B=.50,T=.44,saat=5):
    """x, y Mitte, z0 Fuss unter dem Dach, z1 Oberkante der Mauer. Rueckgabe: Hoehe der Oeffnung"""
    rn=random.Random(saat);E=bpy.data.objects.new('kamin',None);C.objects.link(E);E.parent=H;E.location=(x,y,0)
    box((B-.045,T-.045,z1-z0),(0,0,(z0+z1)/2),MOER_,E,bev=.004);z=z0;l=0;n=0
    while z<z1-.02:
        h=min(rn.uniform(.075,.118),z1-z);h=z1-z if z1-z-h<.06 else h
        for s in(-1,1):      # vorn und hinten: abwechselnd lange und kurze Eckquader
            u=-B/2;e=(.17,.11) if (l+(s>0))%2 else (.10,.175)
            while u<B/2-.01:
                w=e[0] if u<-B/2+.01 else rn.uniform(.10,.17);r=B/2-u
                if r-w<.075:w=r
                elif r-w<e[1]+.03 and u>-B/2+.01:w=r-e[1] if r-e[1]>.07 else r
                n+=1;quader((w-.016,.086,h-.016),(u+w/2,s*(T/2-.032+rn.uniform(-.008,.010)),z+h/2),KST[rn.choice((0,0,1,1,2,2,3,4))],E,(0,rn.uniform(-.035,.035),rn.uniform(-.02,.02)),n);u+=w
        for s in(-1,1):      # Seiten
            v=-T/2+.062;t1=T/2-.062
            while v<t1-.01:
                w=rn.uniform(.10,.17);r=t1-v
                if r-w<.075:w=r
                n+=1;quader((.086,w-.016,h-.016),(s*(B/2-.032+rn.uniform(-.008,.010)),v+w/2,z+h/2),KST[rn.choice((0,0,1,1,2,2,3,4))],E,(rn.uniform(-.035,.035),0,rn.uniform(-.02,.02)),n);v+=w
        z+=h;l+=1
    # Kranz, vier Ecksteine mit dunkler Oeffnung dazwischen, Abdeckplatte
    quader((B+.075,T+.075,.052),(0,0,z1+.022),KST[3],E,(0,0,.008),91,.12,.018);box((B-.13,T-.13,.13),(0,0,z1+.08),RUSS,E,bev=0)
    for a in(-1,1):
        for b in(-1,1):n+=1;quader((.115,.105,.118),(a*(B/2-.052),b*(T/2-.048),z1+.102),KST[(0,1,3,2)[(a>0)*2+(b>0)]],E,(0,0,rn.uniform(-.05,.05)),n)
    zo=z1+.105;zp=z1+.186;quader((B+.125,T+.125,.056),(0,0,zp),KST[0],E,(.006,-.010,-.012),97,.12,.022)
    p=zp+.028   # Schneehaube, auf der Wetterseite etwas dicker, dazu Schnee auf dem Kranz und am Dach
    snowmesh([('b',(B+.085,T+.085,.07),(0,0,p+.028),(.006,-.010,-.012)),('s',(.25,.21,.080),(-.055,.0,p+.055),(0,0,0)),('s',(.17,.19,.075),(.12,-.02,p+.050),(0,0,0)),('s',(.10,.05,.05),(-.10,-T/2-.045,p+.012),(0,0,0)),('s',(.05,.10,.045),(-B/2-.045,.03,p+.010),(0,0,0))],.014,9,.012,E,dscale=.22)
    snowmesh([('s',(.075,.026,.016),(q,-T/2-.018,z1+.052),(0,0,0)) for q in(-.10,.02,.13)]+[('s',(.022,.09,.016),(-B/2-.018,.02,z1+.052),(0,0,0))],.008,4,.004,E)
    # Schneekeil am Dach, vorn und an den Seiten leicht hochgeweht
    snowmesh([('s',(.40,.13,.085),(.02,-T/2-.05,top+.285),(0,.03,0)),('s',(.20,.12,.085),(.20,-T/2-.03,top+.315),(0,.10,0)),('s',(.18,.11,.080),(-.20,-T/2-.04,top+.300),(0,-.10,0)),('s',(.20,.26,.12),(-B/2-.04,-.02,top+.20),(0,-.2,0)),('s',(.20,.26,.12),(B/2+.04,-.02,top+.20),(0,.2,0))],.018,16,.014,E,dscale=.2)
    return zo
