"""Bay wiring: meshes, grommets, .blend.  python3 x_bay.py (after x_bay_routes.py)"""
import sys;sys.path.insert(0,'/root/pl/z4/f1')
import mesh as M;from mesh import *
O='/root/pl/z4/f1/'
def grommet(n,at,d,rh,wall,rs,front,rear,flange=.45,seg=28):
    """rubber grommet: groove holds the sheet (wall = thickness), sleeves front/rear cm long with inner radius rs. at = middle of the hole on the rear face, d = from the front to the rear"""
    w=wall;ro=rs+.2;P=[(rs,-w-front),(ro-.04,-w-front),(ro,-w-front+.05),(ro,-w-.75),(rh*.62+ro*.38,-w-.45),(rh+flange-.06,-w-.32),(rh+flange,-w-.24),(rh+flange,-w-.02),(rh,-w-.02),(rh,.02),(rh+flange,.02),(rh+flange,.24),(rh+flange-.06,.32),(rh*.62+ro*.38,.45),(ro,.75),(ro,rear-.05),(ro-.04,rear),(rs,rear),(rs,-w-front)]
    return lathe(n,P,V(at),V(d),'wire_rubber',seg)
def extra(LM):
    r=lambda n,i,a,v:float(max(LM[n][i].R[np.abs(LM[n][i].c[:,a]-v).argmin()]))
    o={'wire_firewall_grommet':grommet('wire_firewall_grommet',(-62,54,-18),(0,1,0),2.1,2.,1.55,1.5,2.2),
       'lamp_firewall_grommet':grommet('lamp_firewall_grommet',(65.6,54,-7.6),(0,1,0),.85,2.,.62,1.5,2.4,.4,20)}
    l=LM['lamp_loom_front_left'][1];i=int(np.abs(l.c[:,0]-61.3).argmin());R=float(l.R[i].max())+.06;c=l.c[i];o['lamp_fender_grommet']=grommet('lamp_fender_grommet',(61.42,c[1],c[2]),(1,0,0),R+.35,.12,R,.55,.5,.35,22);print('fender grommet at',c.round(2),'tube radius',round(R,2),'hole',round(2*R+.7,2),'direction',l.T[i].round(2))
    j=lambda a,b,at,d,s,t='bore':{'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at],'dir':list(d),'size':round(s,2),'src':'estimate','by':'itself'}
    J={'wire.firewall_grommet':j('body','wire_firewall_grommet',(-62,54,-18),(0,1,0),4.2),'bay.lamp_firewall_grommet':j('body','lamp_firewall_grommet',(65.6,54,-7.6),(0,1,0),1.7),'bay.lamp_fender_grommet':j('inner_fender_left','lamp_fender_grommet',(61.3,c[1],c[2]),(-1,0,0),2*R+.7),
       'bay.lamp_fender_grommet.loom':j('lamp_fender_grommet','lamp_loom_front_left',(61.3,c[1],c[2]),(-1,0,0),2*R)}
    W=D['wires']
    for g,n in(('passenger','wire_firewall_grommet'),('driver','lamp_firewall_grommet')):
        for w,L in W.items():
            for i,s in enumerate(L):
                for e,q in(('a',0),('b',-1)):
                    if s[e]=='grommet:'+g:J[f'bay.{n}.{w}.{i}']=j(n,w,s['pts'][q],(0,1,0),3.1 if g=='passenger' else 1.24)
    return o,J
D=json.load(open(O+'lines.json'))
# lighter meshes than the default: the bay may have 130 000 triangles, wires and parts together
M.TP=.68;M.PITCH=2.3;_w=M.wire;M.wire=lambda n,p,r,code,tol=.03:_w(n,p,r,code,tol)
objs,LM,MM=M.run(D,O+'x_bay_wires.blend',O+'anchors.json.wires',extra)
pickle.dump({n:(v,t,[tuple(objs[n].data.materials[p.material_index].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) for p in objs[n].data.loop_triangles]) for n,(v,t) in MM.items()},open(O+'w/mine.pkl','wb'))

for n,L in LM.items():                                   # strands that come through a cover
    for i,l in enumerate(L):
        bad={}
        for w,S_ in D['wires'].items():
            for k,s in enumerate(S_):
                p=np.array(s['pts']);d,j=cKDTree(l.c).query(p);
                for a in np.where(d<2)[0]:
                    c=j[a];
                    if c<4 or c>len(l.c)-5:continue
                    v=p[a]-l.c[c];x,y=v@l.X[c],v@l.Y[c];r=np.hypot(x,y);R=np.interp(math.atan2(y,x)%(2*np.pi),np.r_[l.F,2*np.pi],np.r_[l.R[c],l.R[c][0]])-(.055 if l.style=='tube' else 0)
                    if r<R and r+s['od']/2>R+.01:
                        q=(round(r+s['od']/2-R,2),p[a].round(1).tolist());bad[(w,k)]=max(bad.get((w,k),(0,)),q)
        if bad:print('THROUGH',n,i,bad)
print('clip legs',{n:[c['leg'] for c in L] for n,L in D['clips'].items()});pickle.dump({n:[(l.c,l.R,l.L) for l in L] for n,L in LM.items()},open(O+'w/looms.pkl','wb'))
