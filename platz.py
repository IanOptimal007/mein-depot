"""Stellt die Arbeiter und ihre Baustellen an ihren Platz und rechnet sie. Ausgefuehrt mit exec in teile.py.
hack, bau: Bilderfolgen an festem Platz. zug, frau: ein Gangzyklus auf durchsichtigem Grund mit Schatten, die App schiebt ihn auf der Bahn weiter."""
WAHL=ar[4] if len(ar)>4 else ''
exec(open('/home/claude/blend/laeufer.py').read())
hackplatz(-1.42,-2.50,g2(66));bauplatz();spuren()
BAHN=dict(zug=dict(name='schlitten',x=1.0,y=BAHN_ZUG,dreh=-math.pi/2,sinn=-1,weg=1.10*GR,n=24),frau=dict(name='frau_winter',x=-4.25,y=BAHN_FRAU,dreh=math.pi/2,sinn=1,weg=1.16*GR,n=20))
FIG,TUN,DING,BILDER=(M2,bau_bild,(HAM,),sum(zimmern(),[])) if TEIL=='bau' else (M1,hack_bild,(AXT,HL,HR,NEUS),sum(hacken(),[]))
def weg(o,ja):
    o.hide_render=ja
    for k in o.children:k.hide_render=ja
hack_bild(hacken()[0][0]);bau_bild(zimmern()[0][0])
if TEIL!='hack':
    M1.zeigen(False);[weg(o,True) for o in(AXT,HL,HR,NEUS)]
if TEIL!='bau':M2.zeigen(False);weg(HAM,True)
if TEIL in('post','licht'):exec(open('/home/claude/blend/kasten.py').read());ALLE=MB+FLZU+FLAUF
from bpy_extras.object_utils import world_to_camera_view as wcv
bpy.context.view_layer.update()
def bildort(p):q=wcv(S,co,Vector(p));return [round(q.x*(B_-A_)+A_,5),round(1-q.y,5)]
if TEIL in BAHN:
    BA=BAHN[TEIL];zb=gh(BA['x'],BA['y']);GEHT=laeufer(BA['name'],(BA['x'],BA['y'],zb),BA['dreh'],TEIL=='frau')
if TEIL not in('hof','teich','post','licht'):
    HOCH=JOBS==['mittag-ruhig'];FERN=9 if HOCH else 15   # Bei tiefer Sonne werfen auch ferne Baeume Schatten bis hierher
    if TEIL=='frau':FERN=28
    # Alles Ferne weglassen, das spart je Bild die halbe Zeit
    for o in list(bpy.data.objects):
        if o.type not in('MESH','EMPTY') or o.users_collection[0]!=C:continue
        p=o.matrix_world.translation
        if (o.name.split('.')[0] in('berge','ll','rr','l','r','eis','hinten') and not(TEIL=='frau' and o.name=='hinten')) or (o.instance_type=='COLLECTION' and (p.y>FERN or abs(p.x)>(9 if HOCH else 40))) or (o.type=='MESH' and p.y>FERN):bpy.data.objects.remove(o)
def arbeiter_rechnen(j,t):
    S.render.resolution_percentage=FEIN;cyc.samples=8
    nr=[int(q) for q in WAHL.split(',')] if WAHL else ([-1]+list(range(len(BILDER))));mund=[]
    for i in range(len(BILDER)):TUN(BILDER[i]);mund.append(bildort(FIG.ort('head',FIG.mund)))
    json.dump(mund,open(f'{Z_}{TEIL}/mund.json','w'))
    for i in nr:
        p=f'{Z_}{TEIL}/{j}-{"leer" if i<0 else f"{i:03d}"}.png'
        if os.path.exists(p) and not WAHL:continue
        FIG.zeigen(i>=0);[weg(o,i<0) for o in DING]
        if i>=0:TUN(BILDER[i])
        elif TEIL=='hack':SK.hide_render=False
        S.render.filepath=p;bpy.ops.render.render(write_still=True)
    print('FERTIG',TEIL,j,len(nr),round(time.time()-t),flush=True)
SONNE={'morgen-ruhig':.16,'abend-ruhig':.16}   # Dort liegen beide Bahnen im Schatten der Baeume
def geht_rechnen(j,t):
    """Nur Figur, Last und ihr Schatten auf einer ebenen Flaeche; der Rest der Landschaft wird weggelassen"""
    S.render.resolution_percentage=FEIN;cyc.samples=10;sl.energy*=SONNE.get(j,1);eigen={o for o,*_ in GEHT.M.teile}|{o for o,_ in GEHT.M.starr}
    for g in GEHT.teile:eigen|={g,*g.children}
    if not hasattr(GEHT,'flur'):
        for o in list(C.objects):
            if o.type in('MESH','EMPTY') and o not in eigen or (o.type=='LIGHT' and o.data.type=='POINT'):bpy.data.objects.remove(o)
        warm.clear();bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=30);GEHT.flur=add(bm2(bm),'flur',SN,(BA['x'],BA['y'],zb));GEHT.flur.is_shadow_catcher=True
    if GEHT.M and TEIL=='frau':
        an=J[j][7]>.5;la=GEHT.lampe;HLAMP.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9*(1 if an else 0)*(.55 if 'nacht' in j else 1)
        if not hasattr(GEHT,'li'):
            l=bpy.data.lights.new('hl','POINT');l.color=(1,.55,.22);l.shadow_soft_size=.05;GEHT.li=bpy.data.objects.new('hl',l);C.objects.link(GEHT.li)
        GEHT.li.data.energy=(5.5 if 'nacht' in j else 6)*(1 if an else 0)
    n=BA['n'];mund=[];lampe=[]
    for i in ([int(q) for q in WAHL.split(',')] if WAHL else range(n)):
        GEHT(i/n);bpy.context.view_layer.update()
        if TEIL=='frau':p=GEHT.lampe.matrix_world@Vector((0,0,-.17));GEHT.li.location=p+Vector((.0,-.07,0));lampe.append(bildort(p))
        mund.append(bildort(GEHT.M.ort('head',GEHT.M.mund)));S.render.filepath=f'{Z_}{TEIL}/{j}-{i:03d}.png'
        if not os.path.exists(S.render.filepath) or WAHL:bpy.ops.render.render(write_still=True)
    if not WAHL and not(TEIL=='frau' and os.path.exists(f'{Z_}frau/bahn.json')):   # Weg der Frau: danach frauweg.py
        xs=np.linspace(-14,9,47) if TEIL=='zug' else np.linspace(-17,9,53);json.dump(dict(mund=mund,lampe=lampe,anker=bildort((BA['x'],BA['y'],zb)),bahn=[[round(float(x),3),*bildort((x,BA['y'],float(np.mean([gh(x+q,BA['y']) for q in np.linspace(-.5,.5,11)]))))] for x in xs],weg=BA['weg']*BA['sinn'],n=n),open(f'{Z_}{TEIL}/bahn.json','w'))
    print('FERTIG',TEIL,j,n,round(time.time()-t),flush=True)
from frauweg import frau_y
def maske_rechnen():
    """Was vor der Bahn steht, verdeckt den Laeufer. Weiss = verdeckt"""
    y=BAHN[TEIL[1:]]['y'];wo_=lambda o:frau_y(sum((o.matrix_world@Vector(c)).x for c in o.bound_box)/8 if o.type=='MESH' else o.matrix_world.translation.x) if TEIL=='mfrau' else y;boden=('vorn','l','r','ll','rr','hinten','spur','eis','berge')
    for o in list(C.objects):
        if o.type not in('MESH','EMPTY'):continue
        if o.type=='MESH':m=min((o.matrix_world@Vector(c)).y for c in o.bound_box) if TEIL=='mzug' else sum((o.matrix_world@Vector(c)).y for c in o.bound_box)/8
        else:m=o.matrix_world.translation.y
        if o.name.split('.')[0] in boden or (o.instance_type!='COLLECTION' and o.type=='EMPTY') or m>wo_(o):o.hide_render=o.type=='MESH' or o.instance_type=='COLLECTION'
    S.cycles.samples=6;S.cycles.use_denoising=False;S.render.filepath=f'{Z_}{TEIL}.png';bpy.ops.render.render(write_still=True);print('FERTIG',TEIL,flush=True)
def hof_rechnen(j,t):
    """Abends und nachts steht an jeder Baustelle eine Laterne. Nachts ist Feierabend, die Axt steckt im Klotz"""
    if j[:5]=='nacht':
        weg(AXT,False);SK.hide_render=True;lage(AXT,W1,A(.13,-.42,.80),A(-.10,-.66,-.40),(1,0,0))
    else:weg(AXT,True);SK.hide_render=False
    if TEIL=='post':
        for n,l in(('leer',[]),('kasten',MB+FLZU),('brief',MB+FLAUF)):zeig(ALLE,False);zeig(l,True);S.render.filepath=f'{Z_}post/{j}-{n}.png';bpy.ops.render.render(write_still=True)
        zeig(ALLE,True)   # Umriss des Kastens, damit Laeufer dahinter verschwinden, sein Schatten aber unter ihnen liegt
        if not os.path.exists(Z_+'post/umriss.png'):
            nun={o:o.hide_render for o in C.objects}
            for o in C.objects:
                if o not in ALLE and o.type!='LIGHT' and o.type!='CAMERA':o.hide_render=True
            for k_,l in(('umriss',MB+FLZU),('umriss-brief',MB+FLAUF)):zeig(ALLE,False);zeig(l,True);S.render.filepath=f'{Z_}post/{k_}.png';bpy.ops.render.render(write_still=True)
            for o,v in nun.items():o.hide_render=v
        print('FERTIG post',j,flush=True);return
    if TEIL=='licht':   # Fensterlicht im Haus umgeschaltet
        zeig(ALLE,False);wm=J[j][7];an=.9 if wm==0 else 0
        for i_ in(0,1,3):warm[i_][0].energy=warm[i_][1]*an
        WIN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.3*an
    S.render.filepath=f'{Z_}{TEIL}/{j}.png';bpy.ops.render.render(write_still=True);print('FERTIG',TEIL,j,round(time.time()-t),flush=True)
# Zwei Laternen, ihr Licht folgt der Staerke der Hausbeleuchtung: eine am Hackplatz, eine am Schuppen
_z=random.getstate();_c,_s=math.cos(SD),math.sin(SD)
for (x,y,h),e in(((-1.17,-3.02,None),5),((SX+_c*-.27+_s*.70,SY+_s*-.27-_c*.70,.84),8)):
    z=gh(x,y);z=z+.10 if h is None else gh(SX,SY)+h;lantern((x,y,z),None);l=bpy.data.lights.new('w','POINT');l.color=(1,.55,.22);l.shadow_soft_size=.05;o=bpy.data.objects.new('w',l);C.objects.link(o);o.location=(x,y-.09,z+.02);warm.append((l,e))
random.setstate(_z)
if STUFE>1 and TEIL=='hof':   # Leute der spaeteren Stufen, stehend, nur fuer die Vorschau
    M1.zeigen(True);M2.zeigen(True);[weg(o,False) for o in(AXT,HL,HR,NEUS,HAM)];weg=lambda o,ja:None;laeufer('schlitten',(1.0,BAHN_ZUG,gh(1.0,BAHN_ZUG)),-math.pi/2)(.1)
    vor={}   # jede Rolle einmal, dann Kopien mit gemeinsamen Netzen, sonst reicht der Speicher nicht
    for i,(_,x,y,w_,r) in enumerate(bis(LEUTE)):
        r=r[0]
        if r not in vor:
            da=set(bpy.data.objects)
            if r=='axt':M=arbeiter('zimmermann',(0,0,0),0);M.stelle(sum(hacken(),[])[3])
            else:laeufer('frau_winter' if r=='korb' else 'schlitten',(0,0,0),0,False)(.12)
            bpy.context.view_layer.update();vor[r]=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o not in da and o.type=='MESH' and o.data.users>0]
            for o,_ in vor[r]:
                o.hide_render=True
                for m in list(o.modifiers):
                    if m.type=='SUBSURF':o.modifiers.remove(m)
        for o,m in vor[r]:
            k=o.copy();C.objects.link(k);k.parent=None;k.hide_render=False;k.matrix_world=Matrix.Translation((x,y,gh(x,y)))@Matrix.Rotation(g2(w_),4,'Z')@m
