"""Joins the three parts of the dash: work/dash_shell.blend, dash_panel.blend, dash_console.blend -> work/x_dash.blend
Checks: every name once, all named dash_*, and no closed solid runs into another one (exact, manifold3d). Prints objects and triangles."""
import os,sys,itertools,collections,bpy,numpy as np,manifold3d as m3
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LIM=.05;TINY=.002
THREAD=('screw','lever','knob')                                        # parts that bite into their neighbour
# the car is never in both states at once: as it is now (transceiver, cut panel) or with the factory panel
NOW={'dash_center_panel_cut','dash_transceiver','dash_transceiver_bracket','dash_transceiver_screws','dash_transceiver_cable'}
NEW={'dash_center_panel','dash_airbag_switch','dash_airbag_switch_key','dash_lighter_socket','dash_lighter_plug','dash_heater_covers'}
# parts that rest on or in each other: skins that graze up to SEAT cm3 are the seat, not a fault. Any other pair, or more than that, still fails
SEAT=.02;SEATED={frozenset(p) for p in(('dash_airbag_door','dash_upper'),('dash_center_frame','dash_upper'),('dash_glovebox','dash_lower'),('dash_lower','dash_lower_panel'),('dash_lower','dash_upper'))}
bpy.ops.wm.read_factory_settings(use_empty=True);O=[];src={}
for p in('shell','panel','console'):
    f=f'{ROOT}/work/dash_{p}.blend'
    if not os.path.exists(f):raise SystemExit('missing '+f)
    with bpy.data.libraries.load(f) as(s,d):want=list(s.objects);d.objects=list(want)
    for n in want:src.setdefault(n,[]).append(p)
    O+=[o for o in d.objects if o.type=='MESH']
twice={n:p for n,p in src.items() if len(p)>1};odd=[n for n in src if not n.startswith('dash_') or n[-4:-3]=='.']
if twice or odd:raise SystemExit(f'NAMES twice {twice} odd {odd}')
print('NAMES ok:',len(src),'objects, each once')
def solids(o):
    """closed pieces of an object in car coordinates, number of open ones (prints, stitches, sheets)"""
    me=o.data;me.calc_loop_triangles();A=np.array(o.matrix_basis);v=np.array([tuple(x.co) for x in me.vertices])@A[:3,:3].T+A[:3,3];t=np.array([tuple(x.vertices) for x in me.loop_triangles])
    try:                                                                # one clean solid (all pieces together)
        q=m3.Mesh64(v,t.astype('uint64'));q.merge();g=m3.Manifold(q)
        if not g.is_empty() and g.volume()>0:return [g],0
    except Exception:pass
    _,w=np.unique(np.round(v,4),axis=0,return_inverse=True);w=w.ravel();n=w.max()+1;T=w[t]
    _,l=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(n,n)),False);k=l[T[:,0]];S=[];bad=0
    for c in np.unique(k):
        u,i=np.unique(t[k==c],return_inverse=True)
        try:q=m3.Mesh64(v[u],i.reshape(-1,3).astype('uint64'));q.merge();g=m3.Manifold(q);ok=not g.is_empty() and g.volume()>0
        except Exception:ok=False
        if ok:S.append(g)
        else:bad+=1
    return S,bad
G={o.name:solids(o) for o in O}
nb=lambda a,b:all(a[i]<=b[i+3]+1e-6 and b[i]<=a[i+3]+1e-6 for i in range(3))
hits=thr=seat=pairs=0
for a,b in itertools.combinations(sorted(G),2):
    if a in NOW and b in NEW or a in NEW and b in NOW:continue
    v=0;bb=None;near=0
    for g in G[a][0]:
        for h in G[b][0]:
            if nb(g.bounding_box(),h.bounding_box()):
                near=1;x=g^h;w=x.volume()
                if w>1e-6:v+=w;y=x.bounding_box();bb=y if bb is None else tuple(min(p,q) for p,q in zip(bb[:3],y[:3]))+tuple(max(p,q) for p,q in zip(bb[3:],y[3:]))
    pairs+=near
    if v<=TINY:continue
    t=any(w in a+b for w in THREAD)
    if t and v<=LIM:thr+=1;print(f'  thread  {a} x {b} {v:.3f} cm3');continue
    if frozenset((a,b)) in SEATED and v<SEAT:seat+=1;print(f'  seated  {a} x {b} {v:.3f} cm3');continue
    hits+=1;print(f'OVERLAP {a} x {b} {v:.3f} cm3 at',[round(float(q),2) for q in bb])
print(f'CHECK {pairs} pairs with touching boxes, {thr} threads, {seat} seated, {hits} overlaps')
tot=0
for o in sorted(O,key=lambda o:o.name):
    t=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=t;s,b=G[o.name];print(f'  {o.name:32s}{src[o.name][0]:8s}{t:7d} tris  {len(s)} closed'+(f', {b} open' if b else ''))
# shading: what comes off first is hidden while the parts below it are baked. swap: the car as it is now / with the factory panel
LATE={8:('dash_shift_knob','dash_console_screw_cover_l','dash_console_screw_cover_r'),7:('dash_console','dash_shift_boot','dash_console_screw_side_l','dash_console_screw_side_r'),6:('dash_console_screws_bin','dash_console_screw_switch'),
 5:('dash_center_panel','dash_center_panel_cut','dash_airbag_switch','dash_airbag_switch_key','dash_lighter_socket','dash_lighter_plug','dash_transceiver','dash_transceiver_screws','dash_transceiver_bracket'),4:('dash_center_panel_screws','dash_radio_trim','dash_heater_covers','dash_lower_panel','dash_lower_panel_screw','dash_transceiver_cable'),3:('dash_shift_lever_bolts','dash_shift_dust_boot','dash_radio','dash_heater_panel'),2:('dash_radio_plug','dash_radio_loom','dash_airbag_switch_plug','dash_lighter_connector')}
for k,v in LATE.items():
    for n in v:bpy.data.objects.get(n)['late']=k
for n in NOW:bpy.data.objects[n]['swap']='old'
for n in NEW:bpy.data.objects[n]['swap']='new'
f=f'{ROOT}/work/x_dash.blend';bpy.data.libraries.write(f,set(O),fake_user=True)
print('SAVED',f,len(O),'objects',tot,'triangles');sys.exit(1 if hits else 0)
