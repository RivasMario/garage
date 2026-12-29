cd /root/w; export PATH=/root/v/bin:$PATH
[ -n "$SKIPW" ] || python b/x_wiring_wires.py > /tmp/bw.txt 2>&1 || tail -4 /tmp/bw.txt
rm -f ms3/jobs/wiring/*; python join.py | tail -3 | cut -c1-120; rm -f ms3/jobs/wiring/*.blend1
cp ms3/jobs/wiring/{x_wiring.blend,anchors.json} add3/; cp add3/x_wiring.blend ms5/work/; rm -rf ms5/jobs/wiring; cd ms5
(python3 model/export_area.py -- wiring - 24 0.0001 > work/exp.txt 2>&1; tail -1 work/exp.txt; cp out/wiring.glb.txt ../app5/model/; cp out/wiring.glb.txt ../add3/)& (sh ./b.sh model/joints.py -- --max 9999 --add /root/w/add3 > work/joints_new.txt 2>&1)& wait
grep "CUTTING\|APART\|MISAL" work/joints_new.txt; grep "pedal_\|TOO FAR\|gap -" /tmp/c.txt | grep -v "pedal_firewall\|pedal_carpet" | cut -c1-120
mkdir -p jobs/wiring; cp ../add3/{x_wiring.blend,anchors.json} jobs/wiring/; sh model/regen_joins.sh ../app5 >/dev/null
