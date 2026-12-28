"""Weg der Frau mit dem Korb: vor dem ersten Dorfhaus vorbei und dann vor dem Haus entlang, das man am Handy ueber dem Schuppen sieht.
Aufruf: v/bin/python frauweg.py   schreibt den neuen Weg nach teile/frau/bahn.json. Die Bilder selbst (platz.py, y=7) bleiben, sie werden nur kleiner gezeigt."""
import math
def frau_y(x):t=min(1,max(0,(x+9.6)/3.4));return 9.9+2.8*t*t*(3-2*t)
if __name__=='__main__':
    import bpy,json,random
    from mathutils import Vector,noise
    D='/home/claude/blend/';g=dict(math=math,noise=noise,Vector=Vector,random=random);keep=[];an=False
    for l in open(D+'tal_w.py').read().split('\n')[60:145]:      # nur die Hoehe des Bodens aus tal_w.py
        if l.startswith('def '):an=l.startswith(('def fb','def path_x','def _gh','def gh','def pond','def tq'))
        elif l and l[0]!=' ':an=l.startswith(('HR=','PX,','PZ','_gh','STAPEL'))
        if an:keep.append(l)
    exec('\n'.join(keep),g);gh=g['gh'];d0=7+17.2
    c=Vector((-.1,-17.2,3.15));f=(Vector((0,0,3.55))-c).normalized();r=f.cross(Vector((0,0,1))).normalized();u=r.cross(f);k=33.5/24
    def bild(x,y,z):p=Vector((x,y,z))-c;d=p@f;return .5+(p@r)/d*k*1.45,.5-(p@u)/d*k
    P=[];w=0;x=-17.;alt=None
    while x<9:
        q=(x,frau_y(x))
        if alt:w+=math.hypot(q[0]-alt[0],q[1]-alt[1])
        P.append((w,*q));alt=q;x+=.02
    B=[];n=60;i=0
    for j in range(n):
        s=P[-1][0]*j/(n-1)
        while i<len(P)-2 and P[i+1][0]<s:i+=1
        _,x,y=P[i];h=sum(gh(x+o/10,y) for o in range(-5,6))/11;B.append([round(s,3),*[round(v,5) for v in bild(x,y,h)]])
    p=D+'teile/zug/bahn.json';b=json.load(open(p));alt=b['bahn'];b['bahn']=[[x,*[round(v,5) for v in bild(x,-3.72,sum(gh(x+o/10,-3.72) for o in range(-5,6))/11)]] for x,_,_ in alt];json.dump(b,open(p,'w'));print('Schlitten',max(abs(m[2]-n[2]) for m,n in zip(alt,b['bahn']) if m[0]>-4),[(m[0],m[2],n[2]) for m,n in zip(alt,b['bahn'])][::5])   # der Boden links hat sich mit dem Teich geaendert
    p=D+'teile/frau/bahn.json';b=json.load(open(p));b['bahn']=B;b['mass']=round((d0)/(12.7+17.2),4);json.dump(b,open(p,'w'));print(b['mass'],B[::6])
