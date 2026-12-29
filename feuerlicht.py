"""Rechnet, wie das Feuerwerk Tal und Berge beleuchtet: je Lichtquelle ein Graubild, sonst ist es ueberall dunkel.
Aufruf: v/bin/python feuerlicht.py tal|berge [Breite in Handybildern x 1000, z. B. .575] [Strahlen]   schreibt feuer/<tal|berge>-<0..3>.exr
Danach: python3 feuerpacken.py <mein-depot>"""
import sys,math
WAS=sys.argv[1];SC_=sys.argv[2] if len(sys.argv)>2 else '.575';SP_=sys.argv[3] if len(sys.argv)>3 else '20'
ORTE=[-.5,.15,.85,1.45]   # wo die Lichter stehen, in Handybild-Breiten
D='/home/claude/blend/'
if WAS=='tal':
    sys.argv=['tal_w.py',SC_,SP_,'nacht-ruhig','hof'];q=open(D+'tal_w.py').read();exec(q[:q.index('\nfor j in JOBS:')])
    for em,m_ in FOG:em.inputs[1].default_value=0;m_.inputs[4].default_value=.35
    for l_,e_ in warm:l_.energy=0
    TIEFE,HOCH,E,R=20.2,13.,6000,1.1
else:
    sys.argv=['berg.py',SC_,SP_,'nacht-ruhig','wi'];q=open(D+'berg/berg.py').read();exec(q[:q.index('\nif \'karte\' in JOBS')]);sl=sl_
    TIEFE,HOCH,E,R=150.,88.,900000,6.
S.render.use_border=False;sl.energy=0;bg.inputs[1].default_value=0;S.render.resolution_percentage=100;S.cycles.use_adaptive_sampling=False
l=bpy.data.lights.new('feuer','POINT');l.energy=E;l.shadow_soft_size=R;o=bpy.data.objects.new('feuer',l);S.collection.objects.link(o)
S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA'
for i,u in enumerate(ORTE):
    o.location=(-.1+(u-.5)*24/33.5*1000/1450*TIEFE,-17.2+TIEFE,HOCH);S.render.filepath=f'{D}feuer/{WAS}-{i}.exr';bpy.ops.render.render(write_still=True);print('FERTIG',WAS,i,flush=True)
