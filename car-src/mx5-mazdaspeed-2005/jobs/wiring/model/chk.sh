cd /root/w; export PATH=/root/v/bin:$PATH
timeout 118 python b/check_wires.py > /tmp/c.txt 2>&1; grep "gap -" /tmp/c.txt | grep -v "f_lock" | cut -c1-150; sed -n '/^3/,$p' /tmp/c.txt | grep -v "dash_radio_plug\|grommet x\|mirror_switch_c\|window_switch_c\|speaker_\|x lock_module_plug\|sill_left\|rear_floor\|wire_x03 x wire\|wire_r_. x rear\|x rear_b\|x rear_q" |cut -c1-140
python n/pc.py | grep " x "
