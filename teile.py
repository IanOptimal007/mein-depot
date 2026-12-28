"""Rechnet nur Ausschnitte des Panoramas. Ausgefuehrt mit exec in tal_w.py, vor der Schleife ueber die Stimmungen.
hof: die untere Bildhaelfte ohne Arbeiter, zum Einsetzen in die fertigen Bilder. licht: Fensterlicht umgeschaltet. mzug, mfrau: was die Laeufer verdeckt. dorf: linker Teil mit Dorf, Berge weggelassen (kommen aus berg/). hack und bau: Bilderfolgen der Arbeiter."""
import json,os
def rahmen(x0,x1,y0,y1):   # in Handybild-Breiten und -Hoehen
    r=S.render;r.use_border=True;r.use_crop_to_border=True;f=lambda x:(x-A_)/(B_-A_);r.border_min_x=f(x0);r.border_max_x=f(x1);r.border_min_y=1-y1;r.border_max_y=1-y0
KASTEN=dict(kamin=(.46,.80,.36,.62),hack=(.225,.435,.690,.880),bau=(.135,.320,.665,.830),hof=(-.8,1.75,.44,1.0),teich=(-.8,.17,.60,.97),post=(.36,.60,.70,.90),dorf=(-.8,.36,.20,.80),licht=(.18,.92,.55,.86),zug=(.54,.96,.735,.900),frau=(.045,.265,.625,.735),mzug=(-.8,1.75,.66,.93),mfrau=(-.8,1.75,.53,.73));FEIN=115;Z_='/home/claude/blend/teile/'
if STUFE>1:KASTEN['hof']=eval(os.environ.get('BLICK','(-.8,.62,.22,1.0)'));Z_+='stufen/'   # Vorschau einer spaeteren Stufe, ueberschreibt nichts
if TEIL!='alles':
    for o in bpy.data.objects:
        if o.name.startswith('berge'):o.hide_render=True
    if TEIL in KASTEN:rahmen(*KASTEN[TEIL])
    if TEIL not in('dorf','kamin'):
        exec(open('/home/claude/blend/szene.py').read());exec(open('/home/claude/blend/platz.py').read())
def teil_rechnen(j):
    os.makedirs(Z_+TEIL,exist_ok=True);t=time.time()
    if TEIL in('dorf','kamin'):
        if TEIL=='kamin':from bpy_extras.object_utils import world_to_camera_view as wv;bpy.context.view_layer.update();q=wv(S,co,H.matrix_world@Vector((cx,cy,zo)));print('Oeffnung',round(q.x*(B_-A_)+A_,4),round(1-q.y,4),flush=True)
        S.render.filepath=f'{Z_}{TEIL}/{j}.png';bpy.ops.render.render(write_still=True);print('FERTIG',j,round(time.time()-t),flush=True);return
    if TEIL[0]=='m':return maske_rechnen()
    (hof_rechnen if TEIL in('hof','teich','post','licht') else geht_rechnen if TEIL in BAHN else arbeiter_rechnen)(j,t)
