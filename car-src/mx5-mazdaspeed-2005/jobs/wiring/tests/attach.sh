cd /root/w/ms5; export PATH=/root/v/bin:$PATH; I=/mnt/project-files/garage-app/incoming
python - <<'P'
import json   # body, rear body joints as one folder
P
A="--add /mnt/project-files/garage-app/incoming/cabin"; for k in dash pedals locks windows cluster mirrors speakers; do A="$A --add jobs/$k"; done
timeout 118 sh ./b.sh model/attach.py -- $A --add /root/w/add3 --with $I/body/second/body.blend --with $I/rear-body/x_rear_floor.blend --with $I/rear-body/x_rear_trunk.blend > /tmp/at.txt 2>&1
grep "wire_" /tmp/at.txt | grep -v waiting | cut -c1-260; tail -1 /tmp/at.txt
