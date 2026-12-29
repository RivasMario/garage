import sys;sys.argv=['x','--joined'];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open(''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pd_floor_check.py').read())
def T_(ax,deg):
    c_,s_=math.cos(math.radians(deg)),math.sin(math.radians(deg));return np.array([[1,0,0,0],[0,c_,s_,ax[0]-c_*ax[0]-s_*ax[1]],[0,-s_,c_,ax[1]+s_*ax[0]-c_*ax[1]]])
L=[n for n in S if n[:4]=='lock']
for ax,mv,D in (((67.45,-10.51),['pedal_clutch','pedal_pad','pedal_pad_nuts'],(0,12,23.5,28.4)),((67.67,-13.35),['pedal_brake','pedal_brake_pad'],(0,9,18))):
    for d in D:print(mv[0],d,min((round(S[x].transform(T_(ax,d)).min_gap(S[l],9),2),l) for x in mv for l in L),'to footrest',min(round(S[x].transform(T_(ax,d)).min_gap(S[l],9),2) for x in mv for l in S if 'footrest' in l))
