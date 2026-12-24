for j in nacht-ruhig morgen-ruhig mittag-ruhig abend-ruhig nacht-aus morgen-bewegt mittag-bewegt abend-bewegt nacht-bewegt; do
 [ -s weit/$j.png ] && continue
 v/bin/python tal_w.py 1.15 24 $j >> w.log 2>&1; echo "ENDE $j code $? $(date +%T)" >> w.stat
done
