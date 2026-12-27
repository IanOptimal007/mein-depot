"""Rechnet nur Ausschnitte des Panoramas. Ausgefuehrt mit exec in tal_w.py, vor der Schleife ueber die Stimmungen.
hof: Hackplatz und Holzwand ohne Arbeiter, zum Einsetzen in die fertigen Bilder. dorf: linker Teil mit Dorf, Berge weggelassen (kommen aus berg/). hack und bau: Bilderfolgen der Arbeiter."""
import json,os
def rahmen(x0,x1,y0,y1):   # in Handybild-Breiten und -Hoehen
    r=S.render;r.use_border=True;r.use_crop_to_border=True;f=lambda x:(x-A_)/(B_-A_);r.border_min_x=f(x0);r.border_max_x=f(x1);r.border_min_y=1-y1;r.border_max_y=1-y0
KASTEN=dict(hack=(.235,.435,.665,.875),bau=(.63,.80,.745,.918),hof=(-.06,1.45,.70,1.0),post=(.36,.60,.70,.90),dorf=(-.8,.36,.20,.80));Z_='/home/claude/blend/teile/'
if TEIL!='alles':
    for o in bpy.data.objects:
        if o.name.startswith('berge'):o.hide_render=True
    if TEIL in KASTEN:rahmen(*KASTEN[TEIL])
    if TEIL in('hof','post','hack','bau'):
        exec(open('/home/claude/blend/szene.py').read());exec(open('/home/claude/blend/platz.py').read())
def teil_rechnen(j):
    os.makedirs(Z_+TEIL,exist_ok=True);t=time.time()
    if TEIL=='dorf':
        S.render.filepath=f'{Z_}dorf/{j}.png';bpy.ops.render.render(write_still=True);print('FERTIG',j,round(time.time()-t),flush=True);return
    (hof_rechnen if TEIL in('hof','post') else arbeiter_rechnen)(j,t)
