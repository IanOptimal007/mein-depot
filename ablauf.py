"""Schreibt die Dauer jedes Bildes aus bewegung.py nach ablauf.json. Aufruf: python3 ablauf.py"""
import json,math,random
import numpy as np
src=open('/home/claude/blend/arbeiter.py').read()
A=lambda *v:np.array(v,float);nz=lambda v:v/max(1e-9,np.linalg.norm(v));g2=math.radians
exec(src[src.index('\ndef misch('):]);exec(open('/home/claude/blend/bewegung.py').read())
h,z=hacken(),zimmern()
o=dict(hack=dict(ms=[q['ms'] for q in sum(h,[])],schlag=len(h[0]),bis=16,rest=len(h[0]),runden=[1,3]),bau=dict(ms=[q['ms'] for q in sum(z,[])],schlag=len(z[0]),bis=len(z[0]),rest=len(z[0]),runden=[3,6]))
json.dump(o,open('/home/claude/blend/ablauf.json','w'));print({k:(len(v['ms']),v['schlag'],v['ms'][:20]) for k,v in o.items()})
