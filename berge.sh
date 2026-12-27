cd /home/claude/blend/berg
for j in mittag-ruhig nacht-ruhig morgen-ruhig abend-ruhig morgen-bewegt mittag-bewegt abend-bewegt nacht-bewegt; do [ -s wi-$j.png ] || ../v/bin/python berg.py 1.15 32 $j wi >> /tmp/s/berg.log 2>&1; echo "$j $(date +%T)" >> /tmp/s/berg.stat; done
