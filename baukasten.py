"""Baukasten fuer das wachsende Dorf. Eine Stufe kommt erst, wenn Ian einen Kauf bestaetigt, die Jahreszeit wechselt unabhaengig davon mit dem Kalender.
dorf.py liest diese Datei. STUFE (Umgebungsvariable, sonst 1) legt fest, was steht. Stufe 1 ist das Dorf von heute, daran aendert der Baukasten nichts.
Jede Stufe behaelt alles aus den frueheren und legt mehr dazu als die davor. Betraege gehoeren nie hierher.

python3 baukasten.py                                       prueft die Plaetze: genug Abstand, Wege frei, was am Handy zu sehen ist
STUFE=3 v/bin/python tal_w.py .5 8 mittag-ruhig hof        Vorschau im Winter nach teile/stufen/. Fruehling bis Herbst: tal_s.py liest dorf.py genauso"""
import math,os
STUFE=int(os.environ.get('STUFE','1'))
# Haeuser: Stufe, dann wie in HAEUSER (x, y, Drehung, breit, tief, hoch, Massstab, Putz, Laeden)
BAUTEN=[(2,(-6.35,9.5,.25,2.8,2.2,1.6,.88,1,2)),
        (3,(-4.3,19.5,-.20,3.0,2.3,1.6,.95,2,0)),(3,(-13.7,24.2,.15,3.2,2.4,1.7,1.05,0,1)),
        (4,(-17.8,23.2,-.15,3.0,2.3,1.6,1.05,1,0)),(4,(-22.4,24.6,.25,3.2,2.4,1.7,1.05,2,2)),(4,(-12.2,29.6,-.1,3.0,2.3,1.6,1.15,0,1))]
# Vorn auf der Wiese steht mit Absicht kein Haus, es wuerde das ganze Dorf verdecken. Dort liegt der Dorfplatz.
# Kleineres: Stufe, was, x, y, Drehung
DINGE=[(2,'holzstoss',-4.55,9.3,.25),
       (3,'brunnen',-9.2,6.9,.2),(3,'bank',-10.55,7.2,.7),
       (4,'stand',-8.1,8.6,-.25),(4,'karren',-11.3,8.6,.8),(4,'holzstoss',-12.6,9.0,.3),
       (5,'stand',-9.75,9.0,.10),(5,'stand',-7.45,6.7,-.75),(5,'baum',-10.9,5.2,0.),(5,'bank',-8.6,4.3,2.8)]
# Leute an festen Plaetzen: Stufe, x, y, Drehung in Grad (0 = schaut zur Kamera), Rolle je Jahreszeit wi, fr, so, he
LEUTE=[(2,-7.0,7.75,35,('axt','zaunbauer','maeher','laubharker')),(2,-10.35,8.15,60,('korb','gaertnerin','korb','korb')),
       (3,-9.6,6.1,150,('korb','korb','korb','korb')),(3,-7.7,4.9,-80,('schlitten','bretter','heukarre','kuerbiskarre')),(3,-11.5,7.1,30,('axt','gaertnerin','harkerin','laubharker')),
       (4,-8.35,7.7,190,('korb','korb','korb','korb')),(4,-12.3,7.9,-30,('axt','zaunbauer','maeher','axt')),(4,-10.6,4.2,75,('schlitten','bretter','heukarre','kuerbiskarre')),(4,-3.2,16.6,10,('korb','gaertnerin','harkerin','laubharker')),
       (5,-9.2,8.0,180,('korb','korb','korb','korb')),(5,-8.2,6.35,110,('axt','bretter','maeher','axt')),(5,-9.3,5.1,-40,('korb','korb','korb','korb')),(5,-11.4,5.9,20,('korb','gaertnerin','harkerin','laubharker')),(5,-5.6,7.2,-70,('korb','korb','korb','korb'))]
PLATZ=(3,-9.4,6.6,2.7)   # Dorfplatz ab Stufe 3: hier steht kein Baum im Weg
bis=lambda L,s=None:[q for q in L if q[0]<=(STUFE if s is None else s)]
if __name__=='__main__':
    from frauweg import frau_y
    q=open('dorf.py').read();g={};exec('\n'.join(l for l in q.split('\n') if l.startswith(('HAEUSER=','KIRCHE='))),g);H=g['HAEUSER'];alle=[(1,h) for h in H]+BAUTEN;fehler=0
    def innen(x,y,h,rand):
        a,b=x-h[0],y-h[1];c,s=math.cos(h[2]),math.sin(h[2]);u,v=a*c+b*s,-a*s+b*c;return abs(u)<h[3]*h[6]/2+rand and abs(v)<h[4]*h[6]/2+rand
    def melde(*t):
        global fehler;fehler+=1;print('FEHLER',*t)
    ecken=lambda h:[(h[0]+math.cos(h[2])*u-math.sin(h[2])*v,h[1]+math.sin(h[2])*u+math.cos(h[2])*v) for u in[k*h[3]*h[6]/8 for k in range(-4,5)] for v in(-h[4]*h[6]/2,0,h[4]*h[6]/2)]
    for i,(s,h) in enumerate(alle):
        if s==1:continue
        for t,k in alle[:i]:
            if any(innen(x,y,k,.55) for x,y in ecken(h)):melde('Haeuser zu nah',h[:2],k[:2])
        if any(innen(x/10,frau_y(x/10),h,.35) for x in range(-190,60)):melde('Weg der Frau verbaut',h[:2])
    for n,L,r in(('Ding',[(q[0],q[2],q[3],q[1]) for q in DINGE],.45),('Mensch',[(q[0],q[1],q[2],q[4][0]) for q in LEUTE],.35)):
        for i,(s,x,y,w) in enumerate(L):
            for t,h in alle:
                if innen(x,y,h,r):melde(n,w,(x,y),'steht im Haus',h[:2])
            for t,a,b,v in L[:i]:
                if math.hypot(a-x,b-y)<.9:melde(n,w,(x,y),'zu nah an',v,(a,b))
            if n=='Mensch':
                for q in DINGE:
                    if math.hypot(q[2]-x,q[3]-y)<.6:melde('Mensch',w,(x,y),'steht in',q[1])
                if abs(y-frau_y(x))<.4:melde('Mensch',w,(x,y),'steht auf dem Weg der Frau')
    bild=lambda x,y:.5+2.024*(x+.1)/(y+17.2);handy=lambda x,y:0<bild(x,y)<.36
    for s in range(1,6):
        neu=[len([q for q in L if q[0]==s]) for L in(BAUTEN,DINGE,LEUTE)];print(f'Stufe {s}: neu {neu[0]} Haeuser, {neu[1]} Dinge, {neu[2]} Leute. Zusammen {6+len(bis(BAUTEN,s))} Haeuser und {4+len(bis(LEUTE,s))} Leute. Am Handy zu sehen:',sum(handy(*q[1][:2]) for q in bis(BAUTEN,s)),'neue Haeuser,',sum(handy(q[1],q[2]) for q in bis(LEUTE,s)),'neue Leute')
    print(fehler,'Fehler')
