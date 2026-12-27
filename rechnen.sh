# Alles, was Arbeiter, Schuppen und Dorf im Winter brauchen. Fertige Bilder von hack, bau, zug und frau werden uebersprungen.
cd "$(dirname "$0")"; mkdir -p teile
ALLE=mittag-ruhig,abend-ruhig,nacht-ruhig,morgen-ruhig,nacht-bewegt,morgen-bewegt,mittag-bewegt,abend-bewegt,nacht-aus
TAG=mittag-ruhig,abend-ruhig,morgen-ruhig,mittag-bewegt,morgen-bewegt,abend-bewegt
NACHT=nacht-ruhig,nacht-bewegt
R="v/bin/python tal_w.py 1.15"
( $R 16 $ALLE hof; $R 16 $ALLE post; $R 16 ${ALLE%,nacht-aus} licht; $R 16 mittag-ruhig mzug; $R 16 mittag-ruhig mfrau; [ -s teile/dorf/nacht-aus.png ] || $R 20 $ALLE dorf ) > teile/A.log 2>&1 &
( $R 16 $TAG bau; $R 16 $TAG hack; $R 16 $TAG zug; $R 16 $TAG,$NACHT frau ) > teile/B.log 2>&1 &
wait
