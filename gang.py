"""Probe des Gangs. v/bin/python gang.py <schlitten|frau_winter> <Ziel>"""
import sys;a_=sys.argv[1:];q=open('/home/claude/blend/studio.py').read();sys.argv=['x','hack','0',a_[1]];exec(q[q.index('import'):q.index("if a_[0]=='hack'")].replace('a_=sys.argv[1:]','pass',1));exec(open('/home/claude/blend/laeufer.py').read())
n=8;S.render.resolution_x=250;S.render.resolution_y=360;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=130;x_=.35 if a_[0]=='schlitten' else 0;co.location=(x_,-9,1.2);t_=Vector((x_,0,.58));co.rotation_euler=(t_-co.location).to_track_quat('-Z','Y').to_euler();import time
L=laeufer(a_[0],(0,0,0),-math.pi/2 if a_[0]=='schlitten' else math.pi/2,True)
for k in range(n):t0=time.time();L(k/n);t1=time.time();S.render.filepath=f'{a_[1]}-{k}.png';bpy.ops.render.render(write_still=True);print('ZEIT',round(t1-t0,2),round(time.time()-t1,2))
