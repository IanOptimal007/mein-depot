# Alles, was die Arbeiter und das Dorf im Winter brauchen. Fertige Bilder von hack und bau werden uebersprungen.
cd "$(dirname "$0")"; mkdir -p teile
ALLE=mittag-ruhig,nacht-ruhig,morgen-ruhig,abend-ruhig,nacht-bewegt,morgen-bewegt,mittag-bewegt,abend-bewegt,nacht-aus
REST=morgen-ruhig,abend-ruhig,mittag-bewegt,morgen-bewegt,abend-bewegt
for t in hof post; do v/bin/python tal_w.py 1.15 16 $ALLE $t; done > teile/A.log 2>&1
v/bin/python tal_w.py 1.15 20 $ALLE dorf >> teile/A.log 2>&1
# Mittag rechnet fuer sich: Dort duerfen mehr Baeume wegfallen als bei tiefer Sonne.
for t in hack bau; do
  ( v/bin/python tal_w.py 1.15 16 mittag-ruhig $t; v/bin/python tal_w.py 1.15 16 $REST $t ) > teile/$t.log 2>&1 &
done
wait
