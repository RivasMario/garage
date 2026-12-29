"""Brings the trunk floor to its measured places: spare wheel well (deeper, longer, sloped), battery well on the passenger's side, frame rails that fall towards the rear.
One edit of the finished meshes in jobs/rear-body/x_rear_trunk.blend; it refuses to run twice.
./b.sh jobs/rear-body/scripts/deep_well.py [OUT.blend]      cm: x driver's side, y rearward, z up
Not measured: floor of the battery well (battery height from its lid), its two holes, the driver's side pocket (left as it was)."""
import os,sys;SRC=os.path.abspath(__file__).rsplit('/jobs/',1)[0];sys.path.insert(0,SRC+'/model')
import bpy,csg,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as PC
from part import Part
from csg import rod,union
from tex_here import tex_here
FILE=f'{SRC}/jobs/rear-body/x_rear_trunk.blend';OUT=sys.argv[-1] if sys.argv[-1].endswith('.blend') else FILE
# ------------------------------------------------------------------ measured places
SPARE=np.array((2.6,288.6,-29.9));AX=np.array((.009,.129,.992));AX/=np.linalg.norm(AX);SEAT=-7.36     # spare wheel: middle, axis, floor under its tire along the axis
WELL=PC((255,262,272,282,290,300,330),(-32.6,-33.2,-36,-37,-39,-40.2,-40.4))                              # well floor beside the spare
RAIL=PC((230,256,262,267,277,288.3,296,302,311,330),(-21.42,-21.42,-23.2,-23.9,-25.2,-26.6,-27.6,-27.6,-23.65,-23.65))   # top of the floor over the frame rails
BOLT=(-42.2,288.3,-26.6);BATT=-43.9;VENT=(-51.5,301.6,.65);GROUND=(-58.0,303.0)                          # battery: rail bolt, well floor, hose hole, ground bolt
# ------------------------------------------------------------------ the floor as it was
LOW=-33.1;DECK=-21.42;T=.25
S=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));mix=lambda a,b,w:a+(b-a)*w
OLD_RAIL=PC((230,267.2,268.5,272.5,273.6,330),(DECK,DECK,-21.5,-23.55,-23.65,-23.65))
YW=PC((225,235,250,268.2,274.2,294.7,308,319.5,325),(225,235,246.5,258.8,262.4,287.8,305.5,319.5,325))        # well: front wall forward, its middle under the spare
beam=lambda x:-31.2-4.8*S((33-np.abs(x))/7)                                                              # top of the rear crossmember of the subframe (jobs/chassis/src/low_exhaust.py)
def low(x,y):
    a=np.abs(x);seat=SPARE[2]+(SEAT-AX[0]*(x-SPARE[0])-AX[1]*(y-SPARE[1]))/AX[2];r=np.hypot(x-SPARE[0],y-SPARE[1]+.9)
    w=np.maximum(S((26.4-r)/2),S((275-y)/3));z=mix(WELL(y),seat,w)+.55*S((1.5-np.abs(r-13.6))/1.1)
    z=mix(z,np.maximum(z,beam(x)+.75),S((275.5-y)/2.5))
    z=mix(z,LOW,S((y-312.9)/4.4))                                                                        # up to the end panel's edge
    d=np.hypot(x-30.4,y-276.6);z=mix(LOW,z,S((d-2.4)/4.5)*(x>0)+(x<=0))                                    # the exhaust hanger on the driver's side keeps its flat place
    p=np.where(x<0,mix(LOW,BATT,S((y-275.7)/1.6)*(1-S((y-306.3)/3.4))),LOW)
    return np.where(a<40.5,z,p)
def move(p):
    """old point of the sheet's top (or something standing on it) -> new place"""
    x,y,z=p.T;a=np.abs(x);w=1-S((a-36)/9);y2=y+(YW(y)-y)*w;d=np.hypot(x/30,(y-294.7)/24);x2=x+2.55*(1-S(d))
    b=z-LOW;off=(b>0)&(b<.95)&(a<33.4)&(y>274.4)&(y<316)&(np.hypot(x-30.4,y-276.6)>3)&(np.hypot(x2-2.55,y2-287.8)>5.6);z=np.where(off,LOW,z)      # the old beads and ring go, low() has the new ring
    ho=mix(DECK,OLD_RAIL(y),S((a-33.2)/1.6));hn=mix(DECK,RAIL(y2),S((a-33.2)/1.6));hn=np.where(y2<255,ho,hn)
    d=np.hypot(x2-BOLT[0],y2-BOLT[1]);hn=mix(BOLT[2],hn,S((d-1.6)/1.6))
    ln=low(x2,y2);f=(z-LOW)/(ho-LOW);zf=np.where(f<=0,ln+(z-LOW),np.where(f>=1,hn+(z-ho),mix(ln,hn,f)))
    zf=np.where((a>49)&(y>273),z+(ln-LOW),zf);keep=(y<232)|((a>47.9)&(y<273))
    return np.where(keep[:,None],p,np.c_[x2,y2,zf])
def floor(o):
    P=Part(o);n0=len(P.t);c=P.co[P.t].mean(1);P.repaint(((np.hypot(c[:,0]-17.5,c[:,1]-299.8)<2)|(np.hypot(c[:,0]+22.5,c[:,1]-275.8)<2))&(P.mi==P.names.index('rubber')),'body')      # two plugs lay on slopes and rings of the new shape
    P.g=P.g.refine_to_length(.7);v,t,mi=P.arrays()
    u,i=np.unique(np.round(v,6),axis=0,return_inverse=True);v,t=u,i.ravel()[t];k=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0]);t,mi=t[k],mi[k]
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);l=np.linalg.norm(n,axis=1);up=(n[:,2]/np.maximum(l,1e-12)>.06)&(l>1e-9);tt=t[up]
    new=move(v);vn=np.zeros_like(v);m=np.cross(new[tt[:,1]]-new[tt[:,0]],new[tt[:,2]]-new[tt[:,0]])
    for k in range(3):np.add.at(vn,tt[:,k],m)
    vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-12)[:,None]
    B=BVHTree.FromPolygons(v.tolist(),tt.tolist());onto=np.zeros(len(v),bool);onto[tt.ravel()]=True;r=new.copy();c=0
    for i in np.nonzero(~onto)[0]:                                          # underside: as far behind the new top as it was behind the old one
        q=V(v[i]);h,nn,f,d=B.find_nearest(q,.75)
        if h is None or (q-h).dot(nn)>-.02 or (q-h).normalized().dot(nn)>-.7:continue
        A,b,e=(np.array(v[j]) for j in tt[f]);h=np.array(h);M_=np.array([b-A,e-A]).T;st=np.linalg.lstsq(M_,h-A,rcond=None)[0];w=np.array((1-st.sum(),*st));N=w@vn[tt[f]];N/=np.linalg.norm(N);r[i]=w@new[tt[f]]-N*d;c+=1
    P.co,P.t=r,t;P.g=P.solid(mi);print('floor',n0,'->',len(t),'offset',c,'volume',round(P.g.volume(),1))
    return P
def finish(P):
    import manifold3d as m
    pt=P.paint;c=SPARE+AX*-6.0;g=P.g
    zone=lambda x,y,r,a,b:rod((x,y,a),(x,y,b),r,28)
    old=SPARE+AX*SEAT;g=g-pt(rod(old+AX*.75,old+AX*6,2.6,40),'body')                                         # the old stud of the spare wheel
    g=union([g,pt(rod(old+AX*.86,old+AX*1.11,2.75,40),'body'),pt(rod(c-AX*1.6,c,1.25,32,1.05),'body')]);g=g-pt(rod(c-AX*1.8,c+AX,.40,20),'steel')
    # battery well: the old hole, plug and nut go, flat sheet instead, then the new places
    for x,y,r in((-50.3,299.19,1.3),(-57.5,304.49,1.3),(-50.6,304.2,1.35)):
        g=g-pt(union([zone(x,y,r,BATT+.0005,BATT+3),zone(x,y,r,BATT-3,BATT-T+.0005)]),'body');g=union([g,pt(zone(x,y,r+.1,BATT-T,BATT),'body')])
    x,y,r=VENT;g=g-pt(zone(x,y,r,BATT-2,BATT+2),'body')
    for (x,y),z in((GROUND,BATT),(BOLT[:2],BOLT[2])):
        g=union([g,pt(rod((x,y,z-T-.55),(x,y,z-T+.05),.6,6),'zinc')]);g=g-pt(zone(x,y,.3,z-T-1,z+.6),'steel')
    P.g=max(g.decompose(),key=lambda q:q.volume());print('left out',[(round(q.volume(),4),[round(k,1) for k in q.bounding_box()]) for q in sorted(g.decompose(),key=lambda q:-q.volume())[1:]])
def shade(o,fine):
    """the thin mesh takes its shading from the fine one, so that the wide bends look smooth"""
    me=o.data;co=np.empty(len(fine.vertices)*3);fine.vertices.foreach_get('co',co);co=co.reshape(-1,3);F=np.array([p.vertices[:] for p in fine.polygons]);cn=np.empty(len(fine.loops)*3);fine.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3)
    B=BVHTree.FromPolygons(co.tolist(),F.tolist());out=[];k=0
    for f in me.polygons:
        c=f.center
        for j in f.loop_indices:
            p=me.vertices[me.loops[j].vertex_index].co;q=p.lerp(c,.02);n=me.corner_normals[j].vector.copy();best=.12
            for h,nn,i,d in B.find_nearest_range(q,.12):
                if d<best and nn.dot(f.normal)>.6:
                    a,b,e=co[F[i]];st=np.linalg.lstsq(np.array([b-a,e-a]).T,np.array(h)-a,rcond=None)[0];w=np.clip((1-st.sum(),*st),0,1);m=V(w@cn[i]).normalized()
                    if m.dot(f.normal)>.88:n=m;best=d
            k+=best<.12;out.append(n)
    me.normals_split_custom_set(out);print('shading from the fine mesh',k,'of',len(out))
def dark_below(P):
    """what faces down has the darker paint"""
    v,t,mi=P.arrays();n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
    B,D=P.names.index('body'),P.names.index('bodydk');mi=np.where((mi==B)&(n[:,2]<-.12),D,np.where((mi==D)&(n[:,2]>.12),B,mi));P.co,P.t=v,t;P.g=P.solid(mi)
def thin(P,n):
    """the fewest triangles that still follow the sheet"""
    P.g=P.g.simplify(.006);P.write();o=P.ob;fine=o.data.copy();m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(o.data.polygons);m.use_collapse_triangulate=True
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me;return Part(o),fine
def rail(o):
    me=o.data;co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M_=np.array(o.matrix_world);assert np.allclose(M_,np.eye(4)),o.name
    x,y,z=co.T.copy();top=OLD_RAIL(y)-T;bot=np.interp(y,(269.7,272.4),(-29.5,-33.4));f=np.clip((z-bot)/(top-bot),0,1.2);new=np.minimum(RAIL(y)-T-.02,top);d=np.hypot(np.abs(x)-42.2,y-288.3)
    if o.name.endswith('right'):new=mix(BOLT[2]-T-.02,new,S((d-1.6)/1.6))
    z2=np.where(y>250,z+f*(new-top),z);co[:,2]=z2;me.vertices.foreach_set('co',co.ravel());me.update();print(o.name,'lowered up to',round(float((z-z2).max()),2))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(FILE) as(a,b):b.objects=a.objects
    ALL=list(b.objects)
    for o in ALL:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();f=bpy.data.objects['trunk_floor'];assert min(v.co.z for v in f.data.vertices)>-36,'the well is deep already';assert np.allclose(np.array(f.matrix_world),np.eye(4))
    P,fine=thin(floor(f),30000);finish(P);P.weld();P.g=P.g.simplify(.01);dark_below(P);print('triangles',P.g.num_tri(),'pieces',len(P.g.decompose()));P.write(flat=True);shade(f,fine)
    for s in('left','right'):rail(bpy.data.objects['rear_frame_rail_'+s])
    tex_here();bpy.data.libraries.write(OUT,set(ALL),compress=True)
