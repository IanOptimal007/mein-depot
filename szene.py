"""Baustellen der Arbeiter: Hackplatz links, Holzwand rechts. Ausgefuehrt mit exec in tal_w.py (oder studio.py)."""
RINDE2=mat('rinde2',(.10,.062,.038),.9,.2,bump=[(22,.8)],col2=(.20,.135,.09),noise_scale=8,stretch=(1,1,.3))
STIEL=mat('stiel',(.36,.21,.10),.55,.1,col2=(.48,.30,.15),noise_scale=12,stretch=(.2,1,1));EISEN=mat('stahl',(.22,.23,.25),.5,.05);EISEN.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.5
def stoffe(j,j2,h,h2,hut,schal,bart=(.10,.065,.04)):
    w=[(60,.35),(9,.25)]
    r=dict(jacke=mat('jacke',j,.95,.0,bump=w,col2=j2,noise_scale=16),hose=mat('hose',h,.95,.0,bump=w,col2=h2,noise_scale=14),stiefel=mat('stiefel',(.040,.024,.015),.55,0,bump=[(30,.2)],col2=(.075,.045,.028),noise_scale=9),handschuh=mat('handschuh',(.17,.095,.045),.8,0,bump=[(40,.3)],col2=(.25,.15,.08),noise_scale=20),haut=mat('haut',(.50,.27,.19),.5,0,col2=(.58,.33,.24),noise_scale=9),haar=mat('haar',bart,.8,0,bump=[(90,.8)]),bart=mat('bart',bart,.85,0,bump=[(70,1.)],col2=tuple(min(1,v*1.9) for v in bart),noise_scale=40),hut=mat('hut',hut,.95,0,bump=[(55,.6)],col2=tuple(v*1.25 for v in hut),noise_scale=30),band=mat('band',(.03,.025,.02),.7),schal=mat('schal',schal,.95,0,bump=[(50,.6)],col2=tuple(v*.7 for v in schal),noise_scale=20))
    b=r['haut'].node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.02,.008,.004);return r
exec(open('/home/claude/blend/arbeiter.py').read());exec(open('/home/claude/blend/bewegung.py').read())
def hackplatz(x,y,dreh):
    global M1,AXT,SK,HL,HR,NEUS,W1
    z=gh(x,y)-.01;M1=Mensch('jung',stoffe((.50,.055,.038),(.36,.040,.030),(.13,.105,.075),(.19,.155,.11),(.10,.115,.13),(.42,.36,.28)),'muetze',False,(x,y,z),dreh);W1=M1.W
    def d(o,p,r=(0,0,0)):o.matrix_world=W1@Matrix.Translation(p)@Euler(r).to_matrix().to_4x4()
    b=cyl(.20,BH+.1,(0,0,0),RINDE2,seg=20,wob=.012,cap=CUT);d(b,(0,BY,BH/2-.05))
    AXT=axt();SK=scheit();HL=scheit(1);HR=scheit(-1);NEUS=scheit()
    rn=random.Random(5)
    for k in range(11):   # Haufen gespaltener Stuecke, in den die Haelften fallen
        s=-1 if k<6 else 1;h=scheit(rn.choice((1,-1)),rn.uniform(.075,.095));d(h,(s*rn.uniform(.30,.50),BY+rn.uniform(-.16,.20),rn.uniform(.06,.10)+(.10 if k in(4,5,10) else 0)),(math.pi/2+rn.uniform(-.2,.2),rn.uniform(-3,3),rn.uniform(-1.4,1.4)))
    for k,(a,c,e) in enumerate(((.50,-.62,0),(.68,-.64,0),(.59,-.62,.17),(.86,-.62,0),(.77,-.63,.17),(.68,-.62,.33))):   # Vorrat, liegt
        h=scheit(0,rn.uniform(.08,.092),.40);d(h,(a,c+.2,e+.085),(math.pi/2,rn.uniform(-3,3),rn.uniform(-.08,.08)))
    g=snowmesh([('s',(.34,.32,.045),(0,0,0),(0,0,0))],.02,4,.01);d(g,(0,BY,0))
def hack_bild(p):
    M1.stelle(p);d=ax_(p['axtw'])+A(p['axts'],0,0)
    # Die Axt liegt in der rechten Hand
    lage(AXT,W1,A(*p['axt']),d,(1,0,0));s=p['scheit'];T=lambda x,y,z,r=(0,0,0):W1@Matrix.Translation((x,y,z))@Euler(r).to_matrix().to_4x4()
    f=p.get('fall',1.);SK.matrix_world=T(0,BY,BH);SK.hide_render=s>=1;HL.hide_render=HR.hide_render=not 1<=s<2 or f>=1.;NEUS.hide_render=s!=2
    for o,v in((HL,1),(HR,-1)):o.matrix_world=T(v*(.02+.40*f),BY,BH+.30*f*(1-f)*1.6-(BH-.05)*f*f,(0,v*1.75*f,0))
    if s==2:g=M1.gr['l'];NEUS.matrix_world=T(g[0]-.085,g[1],g[2]-.20)
def baustelle(x,y,dreh):
    """M2 steht am Ende einer niedrigen Blockwand, die ein neues Haus werden soll"""
    global M2,HAM,W2
    z=gh(x,y)-.01;M2=Mensch('alt',stoffe((.050,.075,.115),(.075,.105,.15),(.13,.085,.050),(.17,.115,.07),(.085,.060,.038),(.30,.045,.03),(.34,.31,.28)),'filz',True,(x,y,z),dreh);W2=M2.W;HAM=hammer()
def bau_bild(p):M2.stelle(p);lage(HAM,W2,A(*p['ham']),ax_(p['hamw'],4),(1,0,0))
def blockwand(x,y,dreh,B=1.55,T=.95,lagen=4):
    """Grundmauer aus Staemmen, passend zum Haus. Oberkante etwa .37"""
    rn=random.Random(8);E=bpy.data.objects.new('bw',None);C.objects.link(E);E.location=(x,y,gh(x,y)-.03);E.rotation_euler=(0,0,dreh);r=.062;st=random.getstate();random.seed(3)
    for k in range(lagen):
        for s in(-1,1):cyl(r,B+.24+rn.uniform(-.04,.04),(rn.uniform(-.02,.02),s*T/2,.07+k*r*1.86),LOG,E,(0,math.pi/2,0),wob=.006,cap=CUT)
        for s in(-1,1):
            if k<lagen-1 or s<0:cyl(r,T+.24+rn.uniform(-.04,.04),(s*B/2,0,.07+(k+.5)*r*1.86),LOG,E,(math.pi/2,0,0),wob=.006,cap=CUT)
    random.setstate(st);snowmesh([('s',(.5,.10,.05),(-.1,-T/2-.07,.03),(0,0,0)),('s',(.4,.12,.05),(.5,-T/2-.06,.03),(0,0,0))],.02,5,.02,E,dscale=.2);return E
