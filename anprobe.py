"""Anprobe: zeigt Arbeiter in Ruhe von vorn und von der Seite. Aufruf: v/bin/python anprobe.py <Ziel> <Name,Name,...>"""
import sys;a_=sys.argv[1:];q=open('/home/claude/blend/studio.py').read();sys.argv=['x','hack','0',a_[0]];exec(q[q.index('import'):q.index("if a_[0]=='hack'")].replace('a_=sys.argv[1:]','pass',1))
def steh(q):return dict(becken=(0,0,-.012),beug=.02,ruecken=(.02,0,0),kopf=(.02,.12),fuss_l=(.12,-.03,0,.12),fuss_r=(-.12,.03,0,-.12),hand_l=((.30,-.10,.90),(0,-1,.25)),hand_r=((-.30,-.12,.90),(0,-1,.25)),griff_l=.35,griff_r=.35)
N_=a_[1].split(',');k=0
for n in N_:
    for w in((-.45,1.1) if len(N_)>2 else (-.45,.95,math.pi-.5)):M=arbeiter(n,(k*.78,0,0),w);M.stelle(steh(k));k+=1
S.render.resolution_x=330*k;S.render.resolution_y=640;cam.lens=85;co.location=((k-1)*.39,-9,1.0);t_=Vector(((k-1)*.39,0,.64));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler();cam.sensor_width=36;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=150
S.cycles.samples=16;S.render.filepath=a_[0];bpy.ops.render.render(write_still=True)
