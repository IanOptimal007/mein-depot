"""Stellt die Arbeiter und ihre Baustellen an ihren Platz und rechnet sie. Ausgefuehrt mit exec in teile.py."""
WAHL=ar[4] if len(ar)>4 else ''
hackplatz(-1.42,-2.50,g2(66));blockwand(2.06,-4.72,g2(-3),B=1.32);baustelle(1.28,-4.68,g2(68))
FIG,TUN,DING,BILDER=(M1,hack_bild,(AXT,HL,HR,NEUS),sum(hacken(),[])) if TEIL!='bau' else (M2,bau_bild,(HAM,),sum(zimmern(),[]))
def weg(o,ja):
    o.hide_render=ja
    for k in o.children:k.hide_render=ja
hack_bild(hacken()[0][0]);bau_bild(zimmern()[0][0])
if TEIL!='hack':
    M1.zeigen(False);[weg(o,True) for o in(AXT,HL,HR,NEUS)]
if TEIL!='bau':M2.zeigen(False);weg(HAM,True)
if TEIL=='post':exec(open('/home/claude/blend/kasten.py').read());ALLE=MB+FLZU+FLAUF
if TEIL not in('hof','post'):
    HOCH=JOBS==['mittag-ruhig'];FERN=9 if HOCH else 15   # Bei tiefer Sonne werfen auch ferne Baeume Schatten bis hierher
    # Alles Ferne weglassen, das spart je Bild die halbe Zeit
    for o in list(bpy.data.objects):
        if o.type not in('MESH','EMPTY') or o.users_collection[0]!=C:continue
        p=o.matrix_world.translation
        if o.name.split('.')[0] in('berge','hinten','ll','rr','l','r','eis') or (o.instance_type=='COLLECTION' and (p.y>FERN or abs(p.x)>(9 if HOCH else 40))) or (o.type=='MESH' and p.y>9):bpy.data.objects.remove(o)
def arbeiter_rechnen(j,t):
    nr=[int(q) for q in WAHL.split(',')] if WAHL else ([-1]+list(range(len(BILDER))))
    for i in nr:
        p=f'{Z_}{TEIL}/{j}-{"leer" if i<0 else f"{i:03d}"}.png'
        if os.path.exists(p) and not WAHL:continue
        FIG.zeigen(i>=0);[weg(o,i<0) for o in DING]
        if i>=0:TUN(BILDER[i])
        else:SK.hide_render=False
        S.render.filepath=p;bpy.ops.render.render(write_still=True)
    print('FERTIG',TEIL,j,len(nr),round(time.time()-t),flush=True)
def hof_rechnen(j,t):
    """Abends und nachts steht an jeder Baustelle eine Laterne. Nachts ist Feierabend, die Axt steckt im Klotz"""
    if j[:5]=='nacht':
        weg(AXT,False);SK.hide_render=True;lage(AXT,W1,A(.13,-.42,.80),A(-.10,-.66,-.40),(1,0,0))
    else:weg(AXT,True);SK.hide_render=False
    if TEIL=='post':
        for n,l in(('leer',[]),('kasten',MB+FLZU),('brief',MB+FLAUF)):zeig(ALLE,False);zeig(l,True);S.render.filepath=f'{Z_}post/{j}-{n}.png';bpy.ops.render.render(write_still=True)
        print('FERTIG post',j,flush=True);return
    S.render.filepath=f'{Z_}hof/{j}.png';bpy.ops.render.render(write_still=True)   # breit genug fuer die langen Schatten morgens und abends
    print('FERTIG hof',j,round(time.time()-t),flush=True)
# Zwei Laternen, ihr Licht folgt der Staerke der Hausbeleuchtung
for (x,y,h),e in(((-1.17,-3.02,None),5),((2.30,-5.42,None),5)):
    z=gh(x,y);o_=bpy.data.objects.new('lt',None);C.objects.link(o_)
    lantern((x,y,z+.10),None);l=bpy.data.lights.new('w','POINT');l.color=(1,.55,.22);l.shadow_soft_size=.05;o=bpy.data.objects.new('w',l);C.objects.link(o);o.location=(x,y-.02,z+.30);warm.append((l,e))
