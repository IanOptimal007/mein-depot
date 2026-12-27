# Alles, was die Arbeiter und das Dorf im Winter brauchen. Fertige Bilder von hack und bau werden uebersprungen.
cd /home/claude/blend
( v/bin/python tal_w.py 1.15 16 mittag-ruhig,nacht-ruhig,morgen-ruhig,abend-ruhig,nacht-bewegt,morgen-bewegt,mittag-bewegt,abend-bewegt,nacht-aus hof; v/bin/python tal_w.py 1.15 20 mittag-ruhig,nacht-ruhig,morgen-ruhig,abend-ruhig,nacht-bewegt,morgen-bewegt,mittag-bewegt,abend-bewegt,nacht-aus dorf ) > A.log 2>&1 &
( v/bin/python tal_w.py 1.15 16 mittag-ruhig,morgen-ruhig,abend-ruhig,mittag-bewegt,morgen-bewegt,abend-bewegt hack ) > B.log 2>&1 &
wait
v/bin/python tal_w.py 1.15 16 mittag-ruhig,morgen-ruhig,abend-ruhig,mittag-bewegt,morgen-bewegt,abend-bewegt bau > C.log 2>&1
