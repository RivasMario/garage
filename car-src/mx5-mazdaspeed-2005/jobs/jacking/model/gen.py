"""gen.py POSES.json OUT.js: writes procedures.js. Jack poses are computed from the model's own numbers (poses.json), so a new place needs no hand work."""
import json,math,sys
P=json.load(open(sys.argv[1]));L=57.5
A=lambda y,z,x=0:[round(x/10,4),round(z/10,4),round(-y/10,4)]
def jack(k,s):
    q=P[k];pv=q['arm']['pivot'];h=q['arm_angle_home'];r=q['arm_angle_raised'];mv=q['frame']['move'];S=1 if q['arm']['angle']>0 else -1
    pin=lambda a:(S*L*math.cos(math.radians(a)),L*math.sin(math.radians(a)))
    def at(a,m):   # arm at angle a, frame moved by m
        c,c0=pin(a),pin(h);sm=(c[0]-c0[0]+m[1],c[1]-c0[1]+m[2]);f=lambda v:'['+', '.join(f'{x:g}' for x in v)+']';J=f'jack{s}'
        return '['+', '.join([f"{{ parts: ['{J}', '{J}Handle'], move: {f(A(m[1],m[2]))} }}",f"{{ parts: ['{J}Arm'], pivot: {f(A(pv[1],pv[2]))}, axis: [1, 0, 0], deg: {S*(a-h):.2f}, move: {f(A(m[1],m[2]))} }}",f"{{ parts: ['{J}Saddle'], move: {f(A(*sm))} }}"])+']'
    down=lambda a,d:math.degrees(math.asin(math.sin(math.radians(a))-d/L))
    z=[0,0,0];lo=down(h,3.6 if s=='Front' else 6.5)
    return dict(under=at(lo,z),touch=at(h,z),up=at(r,mv),free=at(down(r,12),mv))
J={s:jack(k,s) for k,s in(('jack_front','Front'),('jack_rear','Rear'))}
js='// Raise the car and set it on stands. Written by gen.py from the model\'s poses.json: change the places there.\n// Jack poses: rolled under, touching, car raised, let down while the car stands on the stands. The car stays still, the ground moves.\nconst jackAt = {\n'
for s in J:js+=f'  {s}: {{\n'+''.join(f'    {k}: {v},\n' for k,v in J[s].items())+'  },\n'
js+='};\n'+open('/tmp/w/jack/body.js').read()
open(sys.argv[2],'w').write(js)
